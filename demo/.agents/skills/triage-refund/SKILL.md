---
name: triage-refund
description: Standard operating playbook for triaging enterprise refund events, enforcing policy thresholds, checking idempotency, and verifying tests before deployment.
---

# Refund Triage FDE Playbook

Use this skill whenever asked to inspect, extend, or debug the enterprise refund triage workflow.

## Workflow State Machine

```text
RECEIVED ──► VALIDATED ──► AUTO_APPROVED   (amount <= $100 and eligible status)
                 │
                 ├──► PENDING_APPROVAL     (amount > $100 — requires Human-in-the-Loop)
                 │        ├──► APPROVED    (human reviewer approves)
                 │        └──► REJECTED    (human reviewer rejects)
                 │
                 └──► REJECTED             (policy violation: unknown order, already refunded, or ineligible status)
```

## Checklist Before Shipping Any Change
1. Confirm the change honors `.agents/rules/enterprise-guardrails.md`.
2. Ensure all tool calls go through `after_enterprise_agent/tools.py` (never mutate SQLite directly from prompt/agent logic).
3. Verify PII masking on all log and CLI outputs.
4. Run the automated verification suite (`python3 -m unittest discover -s after_enterprise_agent/tests -v` or `pytest`) and confirm 100% pass rate before concluding.
