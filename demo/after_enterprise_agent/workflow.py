"""Event-driven, stateful, idempotent enterprise refund agent."""

from __future__ import annotations

from .models import (
    OrderStatus,
    RefundEvent,
    WorkflowResult,
    WorkflowState,
    mask_email,
)
from .store import EnterpriseLedgerStore
from .tools import EnterpriseToolRegistry

AUTO_APPROVE_THRESHOLD_USD = 100.00
ELIGIBLE_STATUSES = {OrderStatus.DELIVERED, OrderStatus.DAMAGED}


class EnterpriseRefundAgent:
    """
    Production-grade agentic workflow demonstrating FDE 'connective tissue':
      1. Idempotency check (safe against webhook retries).
      2. Deterministic ERP verification via typed tools.
      3. Strict PII masking on every trace & audit entry.
      4. Human-in-the-Loop (HITL) pause gate for amounts > $100.
    """

    def __init__(
        self,
        store: EnterpriseLedgerStore,
        auto_approve_limit: float = AUTO_APPROVE_THRESHOLD_USD,
    ) -> None:
        self._store = store
        self._tools = EnterpriseToolRegistry(store)
        self._auto_approve_limit = auto_approve_limit

    def handle_event(self, event: RefundEvent) -> WorkflowResult:
        masked_customer = mask_email(event.customer_email)

        # 1. Idempotency First — never double-refund on network retry.
        cached = self._store.get_processed_event(event.event_id)
        if cached is not None:
            self._store.append_audit(
                event_id=event.event_id,
                order_id=event.order_id,
                from_state=cached.state,
                to_state=cached.state,
                actor="idempotency-guard",
                detail=f"Duplicate event replayed for {masked_customer}; returned cached outcome",
            )
            return cached.model_copy(update={"idempotent_replay": True})

        self._store.append_audit(
            event_id=event.event_id,
            order_id=event.order_id,
            from_state="NONE",
            to_state=WorkflowState.RECEIVED,
            actor="refund-agent",
            detail=f"Received refund request (${event.requested_amount:,.2f}) for {masked_customer}",
        )

        # 2. Deterministic ERP validation via typed tool layer.
        order = self._tools.lookup_order(event.order_id)
        if order is None:
            return self._reject(event, masked_customer, "Order not found in ERP ledger")

        if order.status == OrderStatus.REFUNDED:
            return self._reject(event, masked_customer, "Order was already refunded")

        if order.status not in ELIGIBLE_STATUSES:
            return self._reject(
                event,
                masked_customer,
                f"Order status '{order.status.value}' is not eligible for automated refund",
            )

        if event.requested_amount > order.amount:
            return self._reject(
                event,
                masked_customer,
                f"Requested ${event.requested_amount:,.2f} exceeds order total ${order.amount:,.2f}",
            )

        self._store.append_audit(
            event_id=event.event_id,
            order_id=event.order_id,
            from_state=WorkflowState.RECEIVED,
            to_state=WorkflowState.VALIDATED,
            actor="refund-agent",
            detail=f"Order verified (status={order.status.value}, max=${order.amount:,.2f})",
        )

        # 3. Guardrail / HITL Gate — prompt injection cannot bypass deterministic policy.
        if event.requested_amount > self._auto_approve_limit:
            self._tools.request_human_approval(
                event_id=event.event_id,
                order_id=event.order_id,
                masked_customer=masked_customer,
                amount=event.requested_amount,
                reason=event.reason,
            )
            result = WorkflowResult(
                event_id=event.event_id,
                order_id=event.order_id,
                masked_customer=masked_customer,
                state=WorkflowState.PENDING_APPROVAL,
                refunded_amount=0.0,
                reason=(
                    f"Paused for Human-in-the-Loop review: "
                    f"${event.requested_amount:,.2f} > ${self._auto_approve_limit:,.2f} limit"
                ),
                requires_human_action=True,
            )
            self._store.save_processed_event(result)
            return result

        # 4. Safe autonomous execution for low-risk, verified requests.
        self._tools.execute_refund(
            event_id=event.event_id,
            order_id=event.order_id,
            amount=event.requested_amount,
            actor="refund-agent",
            from_state=WorkflowState.VALIDATED,
            to_state=WorkflowState.AUTO_APPROVED,
        )
        result = WorkflowResult(
            event_id=event.event_id,
            order_id=event.order_id,
            masked_customer=masked_customer,
            state=WorkflowState.AUTO_APPROVED,
            refunded_amount=event.requested_amount,
            reason="Auto-approved within enterprise policy threshold",
        )
        self._store.save_processed_event(result)
        return result

    def resolve_human_approval(
        self,
        event_id: str,
        reviewer: str,
        approved: bool,
        note: str,
    ) -> WorkflowResult:
        """Resume a paused HITL workflow after an explicit human reviewer decision."""
        pending = self._store.pop_pending_approval(event_id)
        if pending is None:
            raise ValueError(f"No pending human approval found for event_id={event_id}")

        order_id = pending["order_id"]
        masked_customer = pending["masked_customer"]
        amount = float(pending["requested_amount"])

        if approved:
            self._tools.execute_refund(
                event_id=event_id,
                order_id=order_id,
                amount=amount,
                actor=f"human:{reviewer}",
                from_state=WorkflowState.PENDING_APPROVAL,
                to_state=WorkflowState.APPROVED,
            )
            result = WorkflowResult(
                event_id=event_id,
                order_id=order_id,
                masked_customer=masked_customer,
                state=WorkflowState.APPROVED,
                refunded_amount=amount,
                reason=f"Approved by {reviewer}: {note}",
            )
        else:
            self._store.append_audit(
                event_id=event_id,
                order_id=order_id,
                from_state=WorkflowState.PENDING_APPROVAL,
                to_state=WorkflowState.REJECTED,
                actor=f"human:{reviewer}",
                detail=f"Rejected by {reviewer}: {note}",
            )
            result = WorkflowResult(
                event_id=event_id,
                order_id=order_id,
                masked_customer=masked_customer,
                state=WorkflowState.REJECTED,
                refunded_amount=0.0,
                reason=f"Rejected by {reviewer}: {note}",
            )

        self._store.save_processed_event(result)
        return result

    def _reject(self, event: RefundEvent, masked_customer: str, reason: str) -> WorkflowResult:
        self._store.append_audit(
            event_id=event.event_id,
            order_id=event.order_id,
            from_state=WorkflowState.RECEIVED,
            to_state=WorkflowState.REJECTED,
            actor="refund-agent",
            detail=reason,
        )
        result = WorkflowResult(
            event_id=event.event_id,
            order_id=event.order_id,
            masked_customer=masked_customer,
            state=WorkflowState.REJECTED,
            refunded_amount=0.0,
            reason=reason,
        )
        self._store.save_processed_event(result)
        return result
