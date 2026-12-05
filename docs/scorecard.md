# Automation opportunity backlog — scorecard

Score each candidate 1–5. Priority = Impact × Confidence ÷ Effort.
Build the top item as the demo; the rest is the "another week" story.

| # | Opportunity | Who it helps | Times/month | Minutes each | Error cost | Impact (1–5) | Effort (days) | Confidence (1–5) | Priority | Demo? |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | | ★ |
| 2 | | | | | | | | | | |
| 3 | | | | | | | | | | |
| 4 | | | | | | | | | | |
| 5 | | | | | | | | | | |

## Impact math (show your working — judges score this)

- Hours saved/month = times/month × minutes each ÷ 60 × automation coverage %
- Error cost avoided/month = times/month × error rate × cost per error
- Payback = build effort (days) vs hours saved/month — state both, no rounding games
- Reliability note: what breaks, how the automation fails safe, who gets alerted

## Worked example (replace on the day)

A support inbox gets 400 tickets/month; 60% are 5 repeat questions taking
6 minutes each. Automating triage + draft replies at 80% coverage saves
400 × 0.6 × 6 ÷ 60 × 0.8 ≈ 19 hours/month. Build effort 3 days. Payback
inside the first month; drafts stay human-approved, so error risk is bounded.
