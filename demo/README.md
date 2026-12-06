# TriageDesk demo

Support-inbox triage assistant: classifies tickets, routes them, drafts
replies for human approval, and escalates risky tickets to a human with a
reason. Nothing is auto-sent.

## Run it (one command)

```bash
python3 triage.py --report
```

Python 3.9+, zero dependencies, no API keys, no network. Then open
`output/report.html` to see the human-approval queue.

## What you get

- `output/approval_queue.json` — drafts waiting for a human to approve/edit
- `output/escalations.json` — tickets routed straight to a human, with reasons
- `output/metrics.json` — coverage, accuracy (vs gold labels), timing
- `output/report.html` — the approval queue as a page (with `--report`)

## Your own data

```bash
python3 triage.py --input path/to/tickets.json
```

Input format: a JSON list of `{"id", "customer_name", "subject", "body"}`
objects (see `data/sample_tickets.json`). Add `"gold_category"` to any
ticket to get accuracy metrics for it.

## Design notes

- Classification is transparent keyword scoring — every decision lists its
  evidence keywords, so a support lead can audit and tune it. An LLM drafter
  can replace the templates behind the same interface later.
- Confidence floors: below 0.45 confidence (or a close call vs the
  runner-up category) the ticket goes to "human classifies" with no draft.
- Escalation signals (legal, fraud, security, churn, outage) always win
  over drafting. The system is allowed to be unsure; it is not allowed to
  guess at a customer.
