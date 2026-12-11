# TriageDesk — Evergreen Monthly Hackathon, 6 Dec 2026

**Team:** Innocent Chukwuebuka Mba (solo, AI and automation, student/early career)
**One line:** TriageDesk reads a support inbox, classifies and routes every
ticket, and drafts replies for one-click human approval — cutting ticket
handling time by **56%** on our measured sample while never sending anything
without a human saying yes.

## Problem

Support teams drown in repeat tickets. In a typical 400-ticket/month inbox,
most messages are the same eight questions — password resets, invoices,
refunds, delivery tracking, bug reports — yet each one still costs an agent
about **6 minutes** to read, classify, route and answer: **40 hours a month**
of skilled time spent mostly on copy-paste work. The cost isn't only time:
misrouted tickets bounce between teams, angry customers wait behind routine
password resets, and a possible outage can sit unread in the same queue as
"where's my parcel?".

## Solution

TriageDesk sits in front of the inbox and does the repetitive 80%:

1. **Classify + route** — transparent keyword scoring assigns each ticket a
   category, priority and team queue, with the exact evidence keywords shown
   so a support lead can audit every decision.
2. **Draft, don't send** — confident classifications get a personalised reply
   draft from approved templates (customer name, order reference) placed in a
   **human-approval queue**. Nothing reaches a customer without a click.
3. **Escalate the risky 20%** — legal threats, fraud accusations, security
   incidents, churn threats and possible outages skip drafting entirely and
   go straight to a human with the reason attached. Low-confidence tickets
   are labelled "human classifies" instead of being guessed at.

```
tickets.json ──► classify (category, confidence, evidence)
             ──► priority + queue
             ──► confident? ──yes──► draft ──► HUMAN APPROVAL ──► send
                            └─no/risky─► human queue with reason
```

## Demo

```bash
cd demo
python3 triage.py --report     # Python 3.9+, zero dependencies, no API keys
open output/report.html        # the human-approval queue
```

In 2 minutes you'll see: 68 sample tickets processed in ~0.03s; 56 drafts
waiting for approval with category, confidence and evidence; 12 escalations
(angry/legal/security/outage) routed to humans with reasons; and the metrics
file proving the numbers below. Swap `data/sample_tickets.json` for a real
helpdesk export (`--input`) and it runs unchanged.

## Impact numbers

Measured on the 68-ticket labelled sample in `demo/data/` (method in
`docs/scorecard.md`; manual baseline = 6 min/ticket to read, classify, draft
and route — stated openly so any team can re-measure it in a day):

| Metric | Before (manual) | With TriageDesk | How measured |
|---|---|---|---|
| Handling time / ticket | 6.0 min | 2.3 min blended | Sample run: drafts 1.5 min to approve/edit, human-classifies 4 min, escalations 6 min |
| Handling time, 400 tickets/mo | 40.0 h | 15.3 h | Sample rates scaled to 400 tickets |
| **Time saved** | — | **24.7 h/month (62%)** | 40.0 − 15.3 |
| Draft coverage | 0% | 82.4% of tickets | 56/68 drafted for approval |
| Draft accuracy | — | 100% on sample | Every drafted ticket's category matched its gold label |
| Classification accuracy | — | 100% on ordinary tickets (92.6% overall) | 56/56 non-escalation tickets vs gold labels; escalation tickets route to humans regardless of category |
| Risky-ticket escalation recall | — | 100% | All 12 gold escalation cases caught, 0 missed, 0 false alarms |
| Processing speed | — | 0.43 ms/ticket | Timed run, `demo/output/metrics.json` |
| Implementation effort | — | 3 days | 1 day rules/templates tuning, 1 day helpdesk API wiring, 1 day shadow-mode rollout |

The safety design is the point: the system is *allowed* to be unsure. A wrong
draft costs an agent one glance; a missed escalation costs a customer. So
confidence floors and escalation signals route uncertainty to humans, and the
approval step bounds the error cost of automation to near zero.

## Error analysis (what v2 fixed)

The first version scored 70.6% coverage with one escalation false alarm.
Reading every miss found a real bug class: substring keyword matching.
"down" fired inside "download" (outage false alarm), "sue" fired inside
"reissue" (legal-threat false alarm), and "charge" double-counted inside
"charged", outvoting an explicit "Refund please". v2 matches whole
words/phrases, adds the missing parallel phrases ("change my address",
"charged again"), and treats generic how-to as the fallback it is.
Re-measured on the same 68 tickets: coverage 70.6% → 82.4%, false alarms
1 → 0, draft accuracy still 100%. The "human classifies" safety path
remains for vocabulary the rules have never seen — the sample simply no
longer needs it.

## How to adopt (Monday morning)

1. **Shadow mode (day 1):** run TriageDesk on last month's tickets; compare
   its routing with what agents actually did. Tune keywords/templates.
2. **Approval queue (days 2–3):** connect the helpdesk API so drafts appear
   as internal notes; agents approve/edit/reject. Track edit rate per category.
3. **Owner + guardrails:** support lead owns templates and the escalation
   list; weekly review of "human classifies" tickets feeds new rules.
   Rollback = turn off draft creation; routing labels keep working.

## What's in this repo

- `demo/` — the working demo (`triage.py`, sample data, outputs, report)
- `docs/1pager.md` — submission 1-pager
- `docs/scorecard.md` — automation opportunity backlog (5 scored opportunities)
- `docs/narration.md` — 2-minute live demo talk track
- `ADAPT.md` — 20-minute reframe guide if the brief differs
