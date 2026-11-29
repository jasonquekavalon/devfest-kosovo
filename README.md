# The Gravity of Action: Forward Deployed Engineering & Google Antigravity

> **DevFest Kosovo 2026** — Talk Repo, Live Demo & Junior FDE Starter Blueprint

In 2026, the tech industry is winning the **Model Race** and losing the **Delivery Race**. Millions of AI chatbots sit trapped in **"Pilot Purgatory"** because chatting is weightless, while enterprise action has gravity: state, money, permissions, retries, and compliance.

This repository accompanies the DevFest Kosovo session exploring the **30-year evolution of enterprise software** (Legacy Consultancies → Google's Hyperscale & SRE Playbook → Palantir's Forward Deployed Engineering → 2026 Agent-First FDE) and how **junior engineers** can use **Google Antigravity** to build the production **"connective tissue"** companies desperately need.

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [talk/outline-and-script.md](talk/outline-and-script.md) | Full 32-minute speaker script, timing map, historical notes, and Q&A bank |
| [slides/deck.md](slides/deck.md) | 27-slide Marp presentation source (exportable to PDF/PPTX/HTML) |
| [slides/presentation.html](slides/presentation.html) | Zero-dependency standalone HTML slideshow (open directly in any browser) |
| [demo/DEMO_RUNBOOK.md](demo/DEMO_RUNBOOK.md) | Step-by-step live stage script + offline fallback guide |
| [demo/before_pilot_chatbot.py](demo/before_pilot_chatbot.py) | The "Pilot Purgatory" anti-pattern (loses $4,590 on 3 Monday-morning events) |
| [demo/after_enterprise_agent/](demo/after_enterprise_agent/) | Production-grade stateful, idempotent, HITL-gated agent + tests |
| [demo/.agents/](demo/.agents/) | Google Antigravity workspace Rules & Skills encoding enterprise guardrails |

---

## Quickstart: Run the Demo in 30 Seconds (100% Offline)

Requires **Python 3.11+** and `pydantic` (or `uv`). Zero cloud keys or internet access required.

```bash
cd demo

# 1. Watch "Pilot Purgatory" fail spectacularly ($4,590 lost + PII leaked)
python3 before_pilot_chatbot.py

# 2. Watch the FDE enterprise agent stop every failure mode + log an immutable audit trail
python3 -m after_enterprise_agent.cli

# 3. Verify all 5 production guardrails pass automatically
python3 -m unittest discover -s after_enterprise_agent/tests -v
```

Using `uv` + `pytest`:
```bash
cd demo
uv run --with pytest pytest -v
```

---

## The 4 Pillars of Production "Connective Tissue"

1. **Workspace Rules & Skills (`.agents/rules/`, `.agents/skills/`):** Encode enterprise laws of physics directly in version control—never rely on a giant prompt to protect real money.
2. **Typed Tool Contracts (MCP Boundary):** Separate probabilistic LLM reasoning from deterministic side effects (`after_enterprise_agent/tools.py`).
3. **Event-Driven State & Idempotency:** Model workflows as explicit state machines (`RECEIVED → VALIDATED → AUTO_APPROVED | PENDING_APPROVAL | REJECTED`) keyed by `event_id` so network retries never double-execute.
4. **Human-in-the-Loop (HITL) & Automated Verification:** Treat autonomy as a dial (auto-approve low risk, pause high risk for human review), redact PII before logging, and verify every invariant with automated tests.

---

## Enterprise Software Evolution at a Glance

1. **1990s–2000s (Consultancy / ERP Era):** Multi-year specs thrown over the wall; engineers isolated from end users.
2. **2000s–2010s (The Google Playbook):** Planet-scale APIs, self-serve cloud, and **SRE** (deterministic reliability, error budgets, automation over toil).
3. **2005–2020s (The Palantir Playbook):** Birth of **Forward Deployed Engineers ("Deltas")**—embedding engineers in messy real-world environments, mapping company reality into an **Ontology**, and turning **"gravel roads into paved highways"** (Gotham → Foundry → AIP).
4. **2026 (The Convergence):** Enterprise AI fuses Palantir's field-embedded FDE mindset with Google's SRE rigor—supercharged by **Google Antigravity** (agent-first IDE, Antigravity 2.0, CLI, Rules, Skills, MCP & Terminal Sandbox).

---

## What Is an "Ontology"? (Junior Cheat Sheet)

Don't let the fancy Greek word intimidate you. A company's raw database looks like unmarked LEGO bricks (`VBAK_04`, `ORD_HDR_99`). An **Ontology** is simply the **shared digital map of how the business actually works**, made of 4 simple pieces:

- **Objects (Nouns):** Real things people talk about (`Order`, `Customer`, `Warehouse`, `RefundClaim`) → see [`demo/after_enterprise_agent/models.py`](demo/after_enterprise_agent/models.py).
- **Links (Arrows):** How those things connect (`Customer` *places* `Order` → *ships from* `Warehouse`).
- **Actions (Verbs):** The legal operations allowed on them (`lookup_order`, `execute_refund`, `request_human_approval`) → see [`demo/after_enterprise_agent/tools.py`](demo/after_enterprise_agent/tools.py).
- **Rules (Physics):** Invariants that never bend (idempotency, PII redaction, `$100` HITL gate) → see [`demo/.agents/rules/enterprise-guardrails.md`](demo/.agents/rules/enterprise-guardrails.md).

### How to Map Reality → Ontology (5 Human Questions to Ask Over Coffee)

Never walk up to an operations manager and ask *"What are your database entities and foreign keys?"* Ask human questions and translate the answers into code:

| Human Question | What You Map Into Your Ontology |
| :--- | :--- |
| *"Walk me through your worst Tuesday morning—what tabs are open on your screen?"* | **Objects (Nouns)** |
| *"When something breaks, what other spreadsheet or app do you open to double-check it?"* | **Links (Relationships)** across hidden silos |
| *"What can you approve yourself vs. when do you have to message your boss?"* | **Actions (Verbs)** + **HITL Guardrail Thresholds** |
| *"What's the unwritten rule everyone knows that isn't written in any PDF?"* | **Workspace Rules** (`.agents/rules/`) |
| *"If a Day-1 intern sat in your chair today, what mistake would cost real money?"* | **Deterministic Guardrails & Unit Tests** |

---

## The 30-Day Junior FDE Starter Blueprint

Want to stand out in interviews in 2026? Replace generic *"Chat with PDF"* demos on your GitHub with **one** boring, bulletproof enterprise workflow:

- **Week 1 — Map Reality:** Pick a real workflow (expense reimbursement, student club budgets, support triage, internship pipeline). Draw its state machine and list 5 ways it fails on Monday morning.
- **Week 2 — Build Deterministic Tools & State:** Create Pydantic models, a SQLite/Postgres state table with **idempotency keys**, and a typed tool layer (ready to expose via MCP).
- **Week 3 — Add Guardrails & Google Antigravity:** Author `.agents/rules/` and `.agents/skills/`, add a **Human-in-the-Loop** approval pause for high-risk actions, and mask all PII in logs.
- **Week 4 — Prove It Works:** Write automated tests covering duplicate webhooks, invalid states, prompt-injection strings, and PII redaction. Record a 90-second terminal/IDE walkthrough and put it at the top of your README.

---

## Exporting Slides to PDF / PPTX (Optional)

You can present directly by opening `slides/presentation.html` in Chrome/Safari (arrow keys to navigate, `N` to toggle speaker notes), or export `slides/deck.md` via [Marp CLI](https://github.com/marp-team/marp-cli):

```bash
npx @marp-team/marp-cli slides/deck.md --pdf -o slides/devfest-kosovo-2026.pdf
npx @marp-team/marp-cli slides/deck.md --pptx -o slides/devfest-kosovo-2026.pptx
```
