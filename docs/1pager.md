# Submission 1-pager — TriageDesk

**Challenge:** Cut the manual cost of repetitive operational work with
AI/automation — measurably, feasibly, and safely.
**Participant:** Innocent Chukwuebuka Mba — solo, AI and automation

## The problem (value)

A support inbox of ~400 tickets/month is mostly the same eight questions,
yet each ticket costs an agent ~6 minutes to read, classify, route and
answer — **40 hours/month** of skilled time on copy-paste work (baseline
stated openly; any team can re-measure it in a day with a stopwatch and 20
tickets). Worse than the hours: misrouted tickets bounce between teams, and
the tickets that matter most — a furious customer, a possible outage, a
security scare — wait in the same queue as "where's my parcel?".

## What we built (execution)

TriageDesk (`demo/triage.py`, Python, zero dependencies, no API keys):
ticket in → category + confidence + evidence keywords → priority + team
queue → personalised reply draft in a **human-approval queue**, or straight
to a human with a reason if the ticket is risky or the model is unsure.
What runs today: the full pipeline on sample data, producing
`approval_queue.json`, `escalations.json`, `metrics.json` and an HTML
approval report. What's deliberately simple: classification is transparent
keyword scoring instead of an LLM, so every decision is auditable and the
demo runs anywhere — the drafter interface is where an LLM swaps in later
without changing the safety design.

## Why it works (feasibility)

- Implementation effort: **3 days** (1 day tuning rules/templates on real
  tickets, 1 day helpdesk API wiring, 1 day shadow-mode rollout + training)
- Runs on: Python 3.9+ and the helpdesk API the company already has
- Risks + mitigations: wrong drafts → human approval bounds the cost to one
  glance; unseen vocabulary → low-confidence tickets route to humans and
  feed a weekly rule review; over-escalation → escalation list is explicit
  and tunable, and recall matters more than precision here.

## Measured impact (68-ticket labelled sample, demo run)

| Metric | Before | After | Evidence |
|---|---|---|---|
| Handling time / ticket | 6.0 min | 2.3 min blended | `demo/output/metrics.json` + stated 6-min manual baseline |
| Handling time @ 400 tickets/mo | 40.0 h | 15.3 h (**24.7 h saved, −62%**) | Sample rates scaled to 400 |
| Draft coverage / accuracy | 0% | 82.4% drafted, 100% of drafts correctly categorised | 56/68 drafted; draft accuracy vs gold labels |
| Classification accuracy | — | 100% on ordinary tickets (92.6% overall) | 56/56 non-escalation tickets vs gold labels; escalation tickets route to humans regardless |
| Risky-ticket escalation recall | — | 100% (12/12), 0 false alarms | Gold escalation set in sample data |
| Processing speed | — | 0.43 ms/ticket | Timed run |

## Adoption path (clarity)

1. **Owner:** support lead owns templates + escalation list.
2. **Monday:** shadow mode on last month's tickets; compare routing, tune.
3. **Week 1:** drafts appear as internal notes; agents approve/edit/reject.
4. **Measure:** edit rate per category, escalation precision, handling time.
5. **Rollback:** disable draft creation — routing labels keep working.

## If we had another week

From the scorecard (`docs/scorecard.md`): meeting-notes → action items
(10.5 h/month), weekly report generation (13.5 h/month), then invoice
reconciliation flags (16 h/month + duplicate-payment prevention). TriageDesk
first because it pays back in week one and generates the labelled data the
others need.
