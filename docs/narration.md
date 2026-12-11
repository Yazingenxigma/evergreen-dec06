# Live demo narration — TriageDesk (2 minutes)

Short bursts, pauses built in. If the live run hiccups, open
`demo/output/report.html` — it shows the same run.

- **0:00–0:20 — The problem.**
  "A support inbox gets hundreds of tickets a month, and most are the same
  eight questions. Each still costs an agent about six minutes — that's
  forty hours a month of copy-paste work. And the dangerous tickets, an
  outage or a furious customer, wait in the same queue as 'where's my
  parcel?'"

- **0:20–0:40 — The idea.**
  "We scored five automation opportunities by impact versus effort.
  Inbox triage won — highest volume, and the risk is bounded because a
  human approves every reply. This is TriageDesk."

- **0:40–1:30 — The demo.** *(Run `python3 triage.py --report`, open the report.)*
  "Sixty-eight sample tickets. It classifies each one, shows the evidence
  keywords behind the decision, sets priority and queue, and drafts the
  reply — personalised, with the order number pulled from the text.
  Fifty-six drafts are waiting for one-click approval. Twelve tickets
  got no draft at all — legal threats, a possible hack, outages — those
  went straight to a human, with the reason attached. Nothing is ever
  auto-sent."

- **1:30–1:50 — The numbers.**
  "Measured on this sample: handling time drops from six minutes a ticket
  to two-point-three — sixty-two percent less. At four hundred tickets a
  month that's just under twenty-five hours saved. Every draft was in the
  right category, and every risky ticket was caught — with zero false
  alarms, after we fixed a bug where the word 'download' looked like an
  outage. Build effort: three days."

- **1:50–2:00 — The close.**
  "The repo has the demo, the scorecard, the one-pager and the adoption
  playbook. A team can shadow-run it Monday morning. Happy to take
  questions."

## Backup plan

- `demo/output/report.html` pre-generated — open it if the terminal run lags.
- Screenshots: scorecard table + metrics line from the run.
- Repo link ready to paste: https://github.com/Yazingenxigma/evergreen-dec06
