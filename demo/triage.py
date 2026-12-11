#!/usr/bin/env python3
"""TriageDesk — support-inbox triage assistant (Evergreen hackathon demo).

Reads support tickets (JSON), then for each ticket:
  1. classifies it into a category with a confidence score,
  2. assigns priority + the right team queue,
  3. drafts a reply from an approved template (personalised with the
     customer's name and any order/account reference found in the text),
  4. routes it to a HUMAN-APPROVAL queue — nothing is ever auto-sent.

Low-confidence or high-risk tickets (angry tone, legal/refund threats,
possible outages) are escalated to a human with NO draft, by design.

No external APIs, no API keys: classification is transparent keyword
scoring so a support lead can audit exactly why a ticket was routed.
An LLM drafter can be swapped in behind the same interface later.

Usage:
    python3 triage.py                  # run on data/sample_tickets.json
    python3 triage.py --input my.json  # run on your own export
    python3 triage.py --report         # also write output/report.html

Outputs (output/):
    approval_queue.json  — drafts waiting for one-click human approval
    escalations.json     — tickets routed straight to a human, with reason
    metrics.json         — accuracy (if gold labels present), coverage, timing
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

# --------------------------------------------------------------------------
# Category model: keyword evidence weights. Deliberately transparent —
# every routing decision can be explained by listing matched keywords.
# --------------------------------------------------------------------------
CATEGORIES = {
    "password_reset": {
        "queue": "account-support",
        "keywords": {
            "password": 3, "forgot": 2, "reset": 3, "locked out": 4,
            "can't log in": 4, "cannot log in": 4, "login": 2, "sign in": 2,
            "2fa": 3, "two-factor": 3, "verification code": 3,
        },
        "draft": (
            "Hi {name}, thanks for reaching out. You can reset your password "
            "from the sign-in page by choosing 'Forgot password' — we'll email "
            "you a secure link that works for 30 minutes. If the email doesn't "
            "arrive within a few minutes, check spam, then reply here and we'll "
            "help you get back in. — Support"
        ),
    },
    "billing_invoice": {
        "queue": "billing",
        "keywords": {
            "invoice": 3, "invoices": 3, "charged": 3, "charge": 2, "billing": 3, "receipt": 3,
            "payment failed": 3, "card declined": 3, "subscription": 2,
            "price": 1, "vat": 2, "tax": 2, "renewal": 2,
        },
        "draft": (
            "Hi {name}, thanks for your message. You can download invoices and "
            "receipts any time under Settings → Billing → Invoices. If a charge "
            "looks wrong, reply with the date and amount and our billing team "
            "will review it within one business day. — Support"
        ),
    },
    "refund_request": {
        "queue": "billing",
        "keywords": {
            "refund": 4, "money back": 4, "cancel my": 3, "charged twice": 4,
            "double charged": 4, "want my money": 3, "charged again": 3,
            "cancelled my": 3,
        },
        "draft": (
            "Hi {name}, sorry for the trouble. I've passed your refund request "
            "to our billing team with your ticket details — they'll confirm "
            "eligibility and process it to your original payment method. "
            "You'll get an email confirmation once it's done. — Support"
        ),
    },
    "order_delivery": {
        "queue": "orders",
        "keywords": {
            "order": 2, "delivery": 3, "delivered": 3, "tracking": 3,
            "package": 2, "parcel": 2, "arrived": 2, "shipping": 2,
            "where is my": 3, "late": 1,
        },
        "draft": (
            "Hi {name}, thanks for checking in. {order_line}Tracking updates "
            "appear as soon as the carrier scans the parcel; if there's no "
            "movement for 48 hours, reply here and we'll chase the carrier "
            "for you. — Support"
        ),
    },
    "bug_report": {
        "queue": "product-support",
        "keywords": {
            "error": 3, "crash": 3, "broken": 3, "not working": 3, "bug": 3,
            "freezes": 3, "blank screen": 3, "keeps failing": 3, "glitch": 2,
            "doesn't load": 3, "won't load": 3,
        },
        "draft": (
            "Hi {name}, thanks for reporting this — sorry for the disruption. "
            "I've logged it for our product team with your details. To help us "
            "reproduce it, could you confirm your device/browser and the steps "
            "right before it happened? We'll update you here as soon as there's "
            "a fix or workaround. — Support"
        ),
    },
    "account_change": {
        "queue": "account-support",
        "keywords": {
            "change my email": 4, "update my email": 4, "new email": 3,
            "change my name": 3, "update my address": 3, "address": 1,
            "change my address": 3, "change the address": 3,
            "change my username": 3,
            "phone number": 2, "username": 2,
        },
        "draft": (
            "Hi {name}, happy to help. You can update your account details "
            "under Settings → Profile; email changes need a quick confirmation "
            "click on the new address. If anything there is greyed out, reply "
            "here and we'll make the change for you after a quick identity "
            "check. — Support"
        ),
    },
    "how_to": {
        "queue": "product-support",
        "keywords": {
            "how do i": 3, "how to": 3, "where can i": 2, "is it possible": 2,
            "can i": 1, "guide": 2, "tutorial": 2, "help me": 1,
            "help me understand": 2,
        },
        "draft": (
            "Hi {name}, great question. You'll find a short step-by-step guide "
            "in our Help Centre under the topic you mentioned; if you'd like, "
            "reply with what you're trying to achieve and we'll walk you "
            "through it here. — Support"
        ),
    },
    "outage_down": {
        "queue": "incident",
        "keywords": {
            "down": 3, "outage": 4, "offline": 3, "not loading for anyone": 4,
            "whole team": 3, "everyone": 2, "service unavailable": 4,
            "502": 3, "503": 3,
        },
        "draft": None,  # incidents never get a canned draft — human first
    },
}

# Escalate to a human with no draft when these signals appear, whatever the
# category: legal/regulatory risk, churn threats, or a furious customer.
ESCALATION_SIGNALS = {
    "lawyer": "legal threat", "legal action": "legal threat",
    "sue": "legal threat", "regulator": "regulatory mention",
    "cancel everything": "churn threat", "closing my account": "churn threat",
    "furious": "highly negative tone", "unacceptable": "highly negative tone",
    "worst": "highly negative tone", "scam": "fraud accusation",
    "data breach": "security incident", "hacked": "security incident",
    "unauthorized": "security incident",
}

URGENT_SIGNALS = ["urgent", "asap", "immediately", "deadline", "today",
                  "can't work", "cannot work", "blocked"]

ORDER_REF = re.compile(r"\b(?:order|ord)[\s#:-]*([A-Z0-9]{4,})\b", re.I)

CONFIDENCE_FLOOR = 0.45   # below this, a human classifies it — no draft
MARGIN_FLOOR = 1.5        # top category must beat runner-up by this score


def kw_hit(keyword: str, lowered_text: str) -> bool:
    """Word-boundary keyword match.

    Plain substring matching caused real misroutes in error analysis:
    "down" fired inside "download" (outage false alarm) and "sue" fired
    inside "reissue" (legal-threat false alarm), and "charge" double-
    counted inside "charged". Matching whole words/phrases fixes all
    three without changing the transparent scoring design.
    """
    return re.search(r"\b" + re.escape(keyword) + r"\b", lowered_text) is not None


def classify(text: str):
    """Return (category, confidence, evidence, runner_up_category)."""
    t = text.lower()
    scores = {}
    evidence = {}
    for cat, spec in CATEGORIES.items():
        hits = [kw for kw in spec["keywords"] if kw_hit(kw, t)]
        scores[cat] = sum(spec["keywords"][kw] for kw in hits)
        evidence[cat] = hits
    # "how_to" is the generic fallback category: when a concrete category
    # matches at least as strongly, the concrete route wins the tie —
    # "How do I set a new email?" is an account change, not a generic
    # how-to. The fallback still wins whenever it out-scores every
    # concrete category outright.
    concrete = {c: s for c, s in scores.items() if c != "how_to"}
    if concrete and max(concrete.values()) >= scores["how_to"] > 0:
        scores["how_to"] -= 1
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    top_cat, top_score = ranked[0]
    second_cat, second_score = ranked[1]
    total = sum(scores.values())
    confidence = (top_score / total) if total else 0.0
    return top_cat, confidence, evidence[top_cat], second_cat, top_score - second_score


def priority(text: str, category: str) -> str:
    t = text.lower()
    if category == "outage_down" or any(kw_hit(s, t) for s in URGENT_SIGNALS):
        return "high"
    if category in ("refund_request", "password_reset"):
        return "medium"
    return "normal"


def draft_reply(category: str, ticket: dict) -> str:
    template = CATEGORIES[category]["draft"]
    name = (ticket.get("customer_name") or "there").split()[0]
    order_line = ""
    m = ORDER_REF.search(ticket.get("body", "") + " " + ticket.get("subject", ""))
    if category == "order_delivery" and m:
        order_line = f"I can see order {m.group(1).upper()} on your account. "
    return template.format(name=name, order_line=order_line)


def triage(ticket: dict) -> dict:
    text = f"{ticket.get('subject', '')}\n{ticket.get('body', '')}"
    t = text.lower()
    cat, conf, evidence, runner_up, margin = classify(text)
    esc = [label for sig, label in ESCALATION_SIGNALS.items() if kw_hit(sig, t)]

    base = {
        "ticket_id": ticket.get("id"),
        "subject": ticket.get("subject", ""),
        "category": cat,
        "confidence": round(conf, 3),
        "evidence_keywords": evidence,
        "priority": priority(text, cat),
        "queue": CATEGORIES[cat]["queue"],
    }
    if esc:
        return {**base, "action": "escalate_to_human",
                "reason": f"escalation signal: {esc[0]}", "draft": None}
    if cat == "outage_down":
        return {**base, "action": "escalate_to_human",
                "reason": "possible outage — incident process, no canned draft",
                "draft": None}
    if conf < CONFIDENCE_FLOOR or margin < MARGIN_FLOOR:
        return {**base, "action": "human_classifies",
                "reason": (f"low confidence ({conf:.2f}) or close call vs "
                           f"{runner_up} — human decides, no draft"),
                "draft": None}
    return {**base, "action": "draft_for_approval",
            "reason": "confident classification; draft waits for human approval",
            "draft": draft_reply(cat, ticket)}


def run(tickets):
    started = time.perf_counter()
    results = [triage(t) for t in tickets]
    elapsed = time.perf_counter() - started

    gold = {t["id"]: t["gold_category"] for t in tickets if "gold_category" in t}
    scored = [r for r in results if r["ticket_id"] in gold]
    correct = sum(1 for r in scored if r["category"] == gold[r["ticket_id"]])
    drafted = [r for r in results if r["action"] == "draft_for_approval"]
    drafted_correct = sum(1 for r in drafted
                          if r["ticket_id"] in gold
                          and r["category"] == gold[r["ticket_id"]])
    escalated = [r for r in results if r["action"] == "escalate_to_human"]
    human_classifies = [r for r in results if r["action"] == "human_classifies"]
    gold_escalations = {t["id"] for t in tickets if t.get("gold_escalate")}
    esc_ids = {r["ticket_id"] for r in escalated}
    # Accuracy on ordinary tickets only: gold-escalation tickets are
    # routed to humans regardless of category, so their category label
    # is not a meaningful routing target.
    ordinary = [r for r in scored if r["ticket_id"] not in gold_escalations]
    ordinary_correct = sum(
        1 for r in ordinary if r["category"] == gold[r["ticket_id"]])

    metrics = {
        "tickets_processed": len(results),
        "processing_seconds_total": round(elapsed, 3),
        "processing_ms_per_ticket": round(elapsed * 1000 / max(len(results), 1), 2),
        "drafts_for_approval": len(drafted),
        "draft_coverage_pct": round(100 * len(drafted) / max(len(results), 1), 1),
        "escalated_to_human": len(escalated),
        "human_classifies": len(human_classifies),
        "classification_accuracy_pct": (
            round(100 * correct / len(scored), 1) if scored else None),
        "classification_accuracy_ordinary_pct": (
            round(100 * ordinary_correct / len(ordinary), 1)
            if ordinary else None),
        "draft_accuracy_pct": (
            round(100 * drafted_correct / len(drafted), 1) if drafted else None),
        "escalation_recall_pct": (
            round(100 * len(esc_ids & gold_escalations) / len(gold_escalations), 1)
            if gold_escalations else None),
        "escalation_false_alarms": len(esc_ids - gold_escalations),
    }
    return results, metrics


def write_report(results, metrics, outdir: Path):
    rows = []
    for r in results:
        draft = (r["draft"] or "").replace("<", "&lt;")
        rows.append(
            f"<tr><td>{r['ticket_id']}</td><td>{r['subject'][:60]}</td>"
            f"<td>{r['category']}</td><td>{r['confidence']:.2f}</td>"
            f"<td>{r['priority']}</td><td>{r['queue']}</td>"
            f"<td>{r['action']}</td><td class='draft'>{draft}</td></tr>")
    html = f"""<!doctype html><meta charset="utf-8">
<title>TriageDesk — approval queue</title>
<style>body{{font-family:system-ui;margin:2rem}}table{{border-collapse:collapse}}
td,th{{border:1px solid #ccc;padding:6px 8px;font-size:13px;vertical-align:top}}
.draft{{max-width:420px;color:#333}}</style>
<h1>TriageDesk — human approval queue</h1>
<p>Nothing here has been sent. A human approves, edits, or rejects each draft.
Metrics: {json.dumps(metrics)}</p>
<table><tr><th>ID</th><th>Subject</th><th>Category</th><th>Conf.</th>
<th>Priority</th><th>Queue</th><th>Action</th><th>Draft reply</th></tr>
{''.join(rows)}</table>"""
    (outdir / "report.html").write_text(html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    ap.add_argument("--input", default=str(here / "data" / "sample_tickets.json"))
    ap.add_argument("--outdir", default=str(here / "output"))
    ap.add_argument("--report", action="store_true", help="also write report.html")
    args = ap.parse_args()

    tickets = json.loads(Path(args.input).read_text(encoding="utf-8"))
    results, metrics = run(tickets)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "approval_queue.json").write_text(
        json.dumps([r for r in results if r["action"] == "draft_for_approval"],
                   indent=2), encoding="utf-8")
    (outdir / "escalations.json").write_text(
        json.dumps([r for r in results if r["action"] != "draft_for_approval"],
                   indent=2), encoding="utf-8")
    (outdir / "metrics.json").write_text(json.dumps(metrics, indent=2),
                                        encoding="utf-8")
    if args.report:
        write_report(results, metrics, outdir)

    print(f"Processed {metrics['tickets_processed']} tickets in "
          f"{metrics['processing_seconds_total']}s "
          f"({metrics['processing_ms_per_ticket']} ms/ticket)")
    print(f"Drafts awaiting human approval: {metrics['drafts_for_approval']} "
          f"({metrics['draft_coverage_pct']}% coverage)")
    print(f"Escalated to human: {metrics['escalated_to_human']} | "
          f"Human classifies: {metrics['human_classifies']}")
    if metrics["classification_accuracy_pct"] is not None:
        print(f"Classification accuracy vs gold labels: "
              f"{metrics['classification_accuracy_pct']}% | "
              f"Draft accuracy: {metrics['draft_accuracy_pct']}% | "
              f"Escalation recall: {metrics['escalation_recall_pct']}%")
    print(f"Outputs in {outdir}/ (approval_queue.json, escalations.json, metrics.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
