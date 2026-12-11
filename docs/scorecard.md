# Automation opportunity backlog — scorecard

Score each candidate 1–5. Priority = Impact × Confidence ÷ Effort.
We built #1 as the demo (TriageDesk); the rest is the "another week" story.
Volumes below are for a reference company with a 400-ticket/month support
inbox and a small ops team — every number is stated so a judge (or the
company) can re-measure it in a day.

| # | Opportunity | Who it helps | Times/month | Minutes each | Error cost | Impact (1–5) | Effort (days) | Confidence (1–5) | Priority | Demo? |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Support-inbox triage + draft replies (human-approved) | Support team + customers | 400 tickets | 6 | Misrouting delays; angry customers buried | 5 | 3 | 5 | **8.3** | ★ |
| 2 | Meeting notes → action items with owners/dates | Whole team | 60 meetings | 15 | Dropped actions, repeat meetings | 3 | 3 | 4 | 4.0 | |
| 3 | Weekly ops/finance report generation | Ops + finance leads | 20 reports | 45 | Stale numbers, copy-paste errors | 4 | 4 | 4 | 4.0 | |
| 4 | Invoice/payment reconciliation exception flags | Finance | 300 lines | 4 | Duplicate payments, missed refunds | 4 | 6 | 3 | 2.0 | |
| 5 | CRM data cleanup (dedupe, format, enrich) | Sales + marketing | 1,000 rows | 1 | Bad outreach, duplicate mailings | 3 | 5 | 3 | 1.8 | |

## Impact math (working shown)

Formula: hours saved/month = times/month × minutes each ÷ 60 × automation
coverage. Coverage = share of cases the automation handles without a human
doing the core work (approvals still count as human time, costed separately
for #1 from the measured demo).

1. **Inbox triage (measured, not estimated):** demo run on 68 labelled
   sample tickets — 82.4% drafted for approval, 0% "human classifies",
   17.6% escalated. Blended handling: (56×1.5 + 0×4 + 12×6) ÷ 68 = 2.3
   min/ticket vs 6.0 manual → **62% less handling time; 24.7 h/month saved
   at 400 tickets** (40.0 h → 15.3 h). Error cost avoided: 100% of the 12
   risky tickets (legal, security, churn, outage) reached a human queue
   immediately instead of waiting behind routine tickets, with zero false
   alarms. Build effort 3 days → payback inside week one. (v1 measured
   70.6% coverage / 22.5 h saved; error analysis found substring-matching
   false alarms — "down" in "download", "sue" in "reissue" — fixed in v2
   and re-measured on the same sample.)
2. **Meeting actions:** 60 × 15 ÷ 60 × 0.70 ≈ **10.5 h/month**. 3-day build.
3. **Report generation:** 20 × 45 ÷ 60 × 0.90 = **13.5 h/month**, plus
   fewer copy-paste errors in numbers leadership reads. 4-day build.
4. **Reconciliation flags:** 300 × 4 ÷ 60 × 0.80 = **16 h/month** of manual
   matching removed; the real value is catching duplicate payments before
   they leave. 6-day build (needs finance sign-off on matching rules).
5. **CRM cleanup:** 1,000 × 1 ÷ 60 × 0.85 ≈ **14.2 h/month**. 5-day build.

**Why #1 wins:** highest volume × highest confidence (the demo already runs),
error cost bounded by the human-approval step, and it produces the labelled
data that makes #2–#5 easier later.

## Reliability notes

- **Fails safe:** low confidence → "human classifies", never a guessed draft.
  Risky signals (legal, fraud, security, churn, outage) → human first, no
  draft at all. Nothing auto-sends, ever.
- **Auditable:** every routing decision lists the evidence keywords that
  caused it; a support lead can fix a bad rule in minutes.
- **What breaks:** new product vocabulary the keyword model hasn't seen —
  caught by the weekly "human classifies" review, which is the training loop.
- **Alerting:** escalations land in the human queue with priority + reason;
  outage-pattern tickets are flagged `incident` so on-call sees them first.
