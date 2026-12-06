# ADAPT.md — reframe this entry in 20 minutes

This entry (Shape A: automation backlog + TriageDesk demo) was built before
the exact challenge brief was visible. If the brief differs, reframe — don't
rebuild. The assets that transfer to every shape: a scored backlog with
shown math, a working demo with measured numbers, a human-in-the-loop
safety story, and a Monday-morning adoption path.

## If the brief is Shape B (release quality / reliability)

Reframe TriageDesk as a **release quality gate**:

1. Rename the story: tickets → change requests; categories → risk classes
   (config change, schema change, dependency bump, hotfix); queues → gate
   owners (QA, SRE, security review).
2. The classifier becomes the **gate checker**: evidence keywords become
   evidence checks (tests present? migration reversible? feature flag?
   rollback plan linked?). Confidence floor → "human reviews the gate".
3. Escalations → **failed gates**: legal/security signals become
   "blocked: security sign-off required"; outage category becomes
   "incident-risk change — deploy freeze".
4. Metrics swap: draft coverage → % of changes auto-cleared; draft accuracy
   → gate precision; escalation recall → % of risky changes caught pre-merge.
   Impact story: escaped defects and rollback frequency instead of hours.
5. Demo move: relabel `data/sample_tickets.json` as sample change requests
   (15 min of text edits), rerun, regenerate report. README/1-pager: swap
   Problem + Impact sections using the numbers above.

## If the brief is Shape C (security / access hardening)

Reframe TriageDesk as an **access-review triage**:

1. Tickets → access requests / audit findings; categories → finding types
   (stale account, over-privileged role, missing MFA, shared credential).
2. Escalation signals are already security-flavoured (hacked, unauthorized,
   data breach) — promote them to the headline: "the system finds the
   findings a human must see first".
3. Drafts → remediation drafts (disable account, require MFA reset) waiting
   for admin approval — same human-approval safety story, now for security.
4. Metrics swap: escalation recall → % of critical findings surfaced;
   coverage → % of findings with a ready remediation. Impact: findings by
   severity, effort per fix, residual risk after the queue is cleared.
5. Add a 5-line threat model to the 1-pager (assets, actors, top 3 threats,
   mitigations = the queues above). Demo: relabel sample data as findings.

## If the brief is a specific company process

Keep the skeleton, swap the nouns: the scorecard's five rows become five
steps of *their* process (ask: volume × minutes × error cost), the demo's
categories become their ticket/step types, templates become their standard
replies/documents. The measured-impact method (labelled sample → accuracy,
coverage, blended handling time vs stated manual baseline) works unchanged
for any queue-shaped process: invoices, applications, complaints, orders.

## What never changes

- Human approval before anything customer-facing or irreversible.
- Low confidence → human decides; the system is allowed to be unsure.
- Every number shows its method; sample data is labelled as sample data.
- Adoption starts in shadow mode; rollback is one switch.
