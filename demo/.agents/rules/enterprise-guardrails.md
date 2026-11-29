# Enterprise Agent Guardrails (Google Antigravity Workspace Rule)

These rules govern **all** agentic workflows and code modifications in the Refund & Order Triage service.

## 1. Idempotency First
- Every incoming event MUST carry a unique `event_id` (UUID or ERP ledger key).
- Before executing any state mutation (refund, ledger update, notification), check the SQLite `processed_events` table.
- Re-delivering the same `event_id` MUST return the cached result without issuing a duplicate refund.

## 2. Human-in-the-Loop (HITL) Financial Threshold
- Refunds **<= $100.00** for verified `DELIVERED` or `DAMAGED` orders may be auto-approved (`AUTO_APPROVED`).
- Refunds **> $100.00** MUST transition to `PENDING_APPROVAL` and wait for an explicit human reviewer decision (`approve` / `reject`). Never auto-execute high-value payouts.

## 3. Data Privacy & PII Redaction
- Never log raw customer emails, credit card last-4 digits, or street addresses to stdout or audit logs.
- All user identifiers in logs and agent traces MUST be masked (e.g., `a***@example.com`).

## 4. Deterministic Audit Trail
- Every state transition MUST append an immutable record to `audit_log` with `event_id`, `order_id`, `from_state`, `to_state`, `actor`, and UTC timestamp.
- Never silently swallow tool errors; transition failed workflows to `ESCALATED` with a clear error code.
