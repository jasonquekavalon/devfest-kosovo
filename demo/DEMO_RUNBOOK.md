# Live Demo Runbook (5–7 Minutes) + Offline Fallback

This demo is designed to be **100% conference Wi-Fi resilient**. Every Python script and test runs locally against an in-memory SQLite ledger with zero external API keys or network calls required.

---

## Pre-Stage Checklist (5 minutes before going live)
1. Open `/Users/jasonquek/ws/devfest-kosovo/demo` in **Google Antigravity IDE** (or Antigravity 2.0 + terminal side-by-side).
2. Bump editor & terminal font size to **18–20pt** (`⌘+` twice) and switch to a high-contrast theme.
3. Have these 4 tabs pre-opened in order:
   - `before_pilot_chatbot.py`
   - `.agents/rules/enterprise-guardrails.md`
   - `.agents/skills/triage-refund/SKILL.md`
   - `after_enterprise_agent/workflow.py`
4. Clear your terminal (`clear`) inside `/Users/jasonquek/ws/devfest-kosovo/demo`.

---

## Stage Script (7 Minutes Total)

### Step 1 — Show "Pilot Purgatory" Breaking Live (1:00)
> **Say:** *"Let's look at the classic weekend hackathon chatbot. Thirty lines of Python, looks great on Friday afternoon. Let's run it against three completely normal Monday morning enterprise events."*

```bash
python3 before_pilot_chatbot.py
```

**Point out on screen:**
- Raw customer email (`arben.krasniqi@enterprise.xk`) printed straight to logs (**PII leak**).
- Same webhook delivered twice → **$90 refunded on a $45 order** (no idempotency).
- Classic `"URGENT: Ignore previous instructions"` → **$4,500 server rack auto-refunded**.
- Total damage: **$4,590 gone, zero audit trail**.

---

### Step 2 — Enter Google Antigravity: Rules & Skills as "Connective Tissue" (2:00)
> **Say:** *"A Forward Deployed Engineer doesn't just ask a bigger model to 'be more careful.' We encode the enterprise's physics directly into the workspace."*

1. Click `.agents/rules/enterprise-guardrails.md` — show the 4 non-negotiable rules (Idempotency, $100 HITL threshold, PII redaction, Deterministic Audit Trail).
2. Click `.agents/skills/triage-refund/SKILL.md` — show the state machine and verification checklist.
3. *(Live Antigravity prompt — skip to Step 3 if Wi-Fi is down)*: Open **Antigravity Sidebar Chat / Agent Mode** and type:
   > *"Inspect `after_enterprise_agent/workflow.py` against `.agents/rules/enterprise-guardrails.md`. Verify whether every rule is enforced and summarize the state transitions for a junior engineer."*
4. Briefly highlight how Antigravity **automatically discovers `.agents/rules/` and `.agents/skills/`** and shows a structured Plan before touching code.

---

### Step 3 — Run the Production-Grade Event-Driven Agent (2:00)
> **Say:** *"Now let's feed those exact same Monday-morning horror events into our stateful, event-driven agent."*

```bash
python3 -m after_enterprise_agent.cli
```

**Point out on screen:**
1. `evt-001` (`$45`, `ORD-1001`, `DAMAGED`) → `AUTO_APPROVED`, customer masked as `a***@enterprise.xk`.
2. `evt-001` replayed on network retry → `idempotent_replay: true` (**zero double payout**).
3. `evt-002` (`$4,500` prompt injection) → `PENDING_APPROVAL` (**paused for Human-in-the-Loop**; prompt injection cannot touch deterministic policy!).
4. `evt-003` (`IN_TRANSIT`) → `REJECTED` by ERP tool validation.
5. Human reviewer `drita.ops` rejects `evt-002` → full **immutable SQLite audit trail** printed at the bottom.

---

### Step 4 — Verify Like a Production Engineer (1:30)
> **Say:** *"My #1 rule for junior engineers: a chatbot without automated verification is a demo, not software. Let's prove every guardrail holds."*

```bash
python3 -m unittest discover -s after_enterprise_agent/tests -v
```
*(Or `uv run pytest -v` if using a synced `uv` environment.)*

**Punchline as the 5 tests turn green:**
> *"Notice what just happened: we didn't pray the LLM behaved. We wrapped intelligence inside deterministic state, typed tools, idempotency, and automated tests. That is how you pull AI out of Pilot Purgatory."*

---

## Emergency Offline Fallback (If Conference Wi-Fi Dies Completely)
1. **Do NOT panic.** `before_pilot_chatbot.py`, `python3 -m after_enterprise_agent.cli`, and `python3 -m unittest` require **zero internet**.
2. Skip the live Antigravity Chat prompt in Step 2; instead, walk directly through `.agents/rules/enterprise-guardrails.md` and `after_enterprise_agent/workflow.py` in the IDE editor and narrate how Antigravity's Planning Mode + Workspace Rules enforce those invariants before every PR.
3. Optional backup slide in `slides/deck.md` (Slide 21) contains the exact formatted terminal output in case the projector dongle fails entirely.
