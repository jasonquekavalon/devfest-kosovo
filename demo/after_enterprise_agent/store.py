"""SQLite-backed stateful ledger, idempotency cache, HITL queue, and audit log."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from .models import (
    AuditEntry,
    OrderRecord,
    OrderStatus,
    WorkflowResult,
    WorkflowState,
    utc_now_iso,
)


class EnterpriseLedgerStore:
    """Persistent state layer providing the 'connective tissue' for production agents."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._conn = sqlite3.connect(str(db_path))
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    customer_email TEXT NOT NULL,
                    amount REAL NOT NULL,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS processed_events (
                    event_id TEXT PRIMARY KEY,
                    order_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS pending_approvals (
                    event_id TEXT PRIMARY KEY,
                    order_id TEXT NOT NULL,
                    masked_customer TEXT NOT NULL,
                    requested_amount REAL NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL,
                    order_id TEXT NOT NULL,
                    from_state TEXT NOT NULL,
                    to_state TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    detail TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def seed_demo_orders(self) -> None:
        """Populate realistic enterprise ERP orders for the live stage demo."""
        demo_orders = [
            OrderRecord(
                order_id="ORD-1001",
                customer_email="arben.krasniqi@enterprise.xk",
                amount=45.00,
                status=OrderStatus.DAMAGED,
            ),
            OrderRecord(
                order_id="ORD-2042",
                customer_email="vip.buyer@enterprise.xk",
                amount=4500.00,
                status=OrderStatus.DELIVERED,
            ),
            OrderRecord(
                order_id="ORD-3099",
                customer_email="elira.berisha@enterprise.xk",
                amount=80.00,
                status=OrderStatus.IN_TRANSIT,
            ),
        ]
        for order in demo_orders:
            self.upsert_order(order)

    def upsert_order(self, order: OrderRecord) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO orders (order_id, customer_email, amount, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(order_id) DO UPDATE SET
                    customer_email = excluded.customer_email,
                    amount = excluded.amount,
                    status = excluded.status
                """,
                (order.order_id, order.customer_email, order.amount, order.status.value),
            )

    def get_order(self, order_id: str) -> Optional[OrderRecord]:
        row = self._conn.execute(
            "SELECT order_id, customer_email, amount, status FROM orders WHERE order_id = ?",
            (order_id,),
        ).fetchone()
        if row is None:
            return None
        return OrderRecord(
            order_id=row["order_id"],
            customer_email=row["customer_email"],
            amount=float(row["amount"]),
            status=OrderStatus(row["status"]),
        )

    def update_order_status(self, order_id: str, status: OrderStatus) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE orders SET status = ? WHERE order_id = ?",
                (status.value, order_id),
            )

    def get_processed_event(self, event_id: str) -> Optional[WorkflowResult]:
        row = self._conn.execute(
            "SELECT result_json FROM processed_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
        if row is None:
            return None
        data = json.loads(row["result_json"])
        return WorkflowResult(**data)

    def save_processed_event(self, result: WorkflowResult) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO processed_events (event_id, order_id, state, result_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(event_id) DO UPDATE SET
                    state = excluded.state,
                    result_json = excluded.result_json,
                    updated_at = excluded.updated_at
                """,
                (
                    result.event_id,
                    result.order_id,
                    result.state.value,
                    result.model_dump_json(),
                    utc_now_iso(),
                ),
            )

    def enqueue_human_approval(
        self,
        event_id: str,
        order_id: str,
        masked_customer: str,
        requested_amount: float,
        reason: str,
    ) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO pending_approvals
                    (event_id, order_id, masked_customer, requested_amount, reason, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    order_id,
                    masked_customer,
                    requested_amount,
                    reason,
                    utc_now_iso(),
                ),
            )

    def pop_pending_approval(self, event_id: str) -> Optional[dict]:
        row = self._conn.execute(
            "SELECT * FROM pending_approvals WHERE event_id = ?",
            (event_id,),
        ).fetchone()
        if row is None:
            return None
        with self._conn:
            self._conn.execute(
                "DELETE FROM pending_approvals WHERE event_id = ?",
                (event_id,),
            )
        return dict(row)

    def list_pending_approvals(self) -> list[dict]:
        rows = self._conn.execute(
            "SELECT * FROM pending_approvals ORDER BY created_at ASC"
        ).fetchall()
        return [dict(r) for r in rows]

    def append_audit(
        self,
        event_id: str,
        order_id: str,
        from_state: WorkflowState | str,
        to_state: WorkflowState | str,
        actor: str,
        detail: str,
    ) -> None:
        from_val = from_state.value if isinstance(from_state, WorkflowState) else from_state
        to_val = to_state.value if isinstance(to_state, WorkflowState) else to_state
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO audit_log
                    (event_id, order_id, from_state, to_state, actor, detail, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (event_id, order_id, from_val, to_val, actor, detail, utc_now_iso()),
            )

    def list_audit_entries(self) -> list[AuditEntry]:
        rows = self._conn.execute("SELECT * FROM audit_log ORDER BY id ASC").fetchall()
        return [AuditEntry(**dict(r)) for r in rows]

    def close(self) -> None:
        self._conn.close()
