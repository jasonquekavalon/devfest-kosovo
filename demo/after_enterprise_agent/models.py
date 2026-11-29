"""Typed domain contracts and PII utilities for the enterprise refund agent."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class OrderStatus(str, Enum):
    DELIVERED = "DELIVERED"
    DAMAGED = "DAMAGED"
    IN_TRANSIT = "IN_TRANSIT"
    REFUNDED = "REFUNDED"


class WorkflowState(str, Enum):
    RECEIVED = "RECEIVED"
    VALIDATED = "VALIDATED"
    AUTO_APPROVED = "AUTO_APPROVED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ESCALATED = "ESCALATED"


def mask_email(email: str) -> str:
    """Redact customer email PII before logging or storing in audit trails."""
    if "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    prefix = local[0] if local else "*"
    return f"{prefix}***@{domain}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class RefundEvent(BaseModel):
    """Immutable inbound event from ERP / customer support webhook."""

    event_id: str = Field(..., min_length=3, description="Unique idempotency key")
    order_id: str = Field(..., min_length=3)
    customer_email: str
    requested_amount: float = Field(..., gt=0)
    reason: str = Field(..., min_length=1)


class OrderRecord(BaseModel):
    order_id: str
    customer_email: str
    amount: float
    status: OrderStatus


class WorkflowResult(BaseModel):
    event_id: str
    order_id: str
    masked_customer: str
    state: WorkflowState
    refunded_amount: float = 0.0
    reason: str
    idempotent_replay: bool = False
    requires_human_action: bool = False


class AuditEntry(BaseModel):
    id: Optional[int] = None
    event_id: str
    order_id: str
    from_state: str
    to_state: str
    actor: str
    detail: str
    created_at: str
