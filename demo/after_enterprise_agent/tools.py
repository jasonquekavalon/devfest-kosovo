"""Deterministic MCP-style tool layer separating reasoning from enterprise side effects."""

from __future__ import annotations

from typing import Optional

from .models import OrderRecord, OrderStatus, WorkflowState
from .store import EnterpriseLedgerStore


class EnterpriseToolRegistry:
    """
    Encapsulates all external system actions behind typed, auditable contracts.

    In a full deployment, each method maps 1:1 to an MCP (Model Context Protocol) tool
    exposed to Google Antigravity or a production Vertex AI / Cloud Run agent.
    """

    def __init__(self, store: EnterpriseLedgerStore) -> None:
        self._store = store

    def lookup_order(self, order_id: str) -> Optional[OrderRecord]:
        """Read-only ERP order lookup."""
        return self._store.get_order(order_id)

    def execute_refund(
        self,
        event_id: str,
        order_id: str,
        amount: float,
        actor: str,
        from_state: WorkflowState,
        to_state: WorkflowState,
    ) -> None:
        """Atomically mark the order REFUNDED and record an immutable audit entry."""
        self._store.update_order_status(order_id, OrderStatus.REFUNDED)
        self._store.append_audit(
            event_id=event_id,
            order_id=order_id,
            from_state=from_state,
            to_state=to_state,
            actor=actor,
            detail=f"Issued refund of ${amount:,.2f}",
        )

    def request_human_approval(
        self,
        event_id: str,
        order_id: str,
        masked_customer: str,
        amount: float,
        reason: str,
    ) -> None:
        """Pause high-value payouts in the HITL queue instead of auto-executing."""
        self._store.enqueue_human_approval(
            event_id=event_id,
            order_id=order_id,
            masked_customer=masked_customer,
            requested_amount=amount,
            reason=reason,
        )
        self._store.append_audit(
            event_id=event_id,
            order_id=order_id,
            from_state=WorkflowState.VALIDATED,
            to_state=WorkflowState.PENDING_APPROVAL,
            actor="refund-agent",
            detail=f"Amount ${amount:,.2f} exceeds auto-approval threshold; queued for HITL review",
        )
