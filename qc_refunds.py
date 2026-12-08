"""Daily QC for refunds, following the Client A refund SOP."""
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("qc_refunds")

TIME_FMT = "%Y-%m-%d %H:%M"


def check_note(row):
    """R1: a refund note of at least 10 characters must exist."""
    if len(row["note"].strip()) < 10:
        return {"rule": "R1", "severity": "Major", "message": "Refund note missing or too short"}
    return None


def check_approval(row):
    """R2: refunds over $50 need a manager approval ID."""
    if float(row["amount"]) > 50 and not row["approval_id"].strip():
        return {"rule": "R2", "severity": "Critical",
                "message": f"${row['amount']} refund has no manager approval"}
    return None


def check_on_time(row):
    """R3: refund processed within 24 hours of the request."""
    requested = datetime.strptime(row["requested_at"], TIME_FMT)
    processed = datetime.strptime(row["processed_at"], TIME_FMT)
    hours = (processed - requested).total_seconds() / 3600
    if hours > 24:
        return {"rule": "R3", "severity": "Minor", "message": f"Processed after {hours:.1f} hours"}
    return None

def check_max_amount(row):
    """R4: no single refund may be more than $500."""
    if float(row["amount"]) > 500:
        return {"rule": "R4", "severity": "Critical",
                "message": f"${row['amount']} refund is over the $500 limit"}
    return None

CHECKS = [check_note, check_approval, check_on_time, check_max_amount]


def run_qc(path):
    findings, total = [], 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            total += 1
            for check in CHECKS:
                try:
                    result = check(row)
                except (ValueError, KeyError) as e:
                    # Bad data is itself a finding: never crash the whole run on one row
                    result = {"rule": check.__name__, "severity": "Data",
                              "message": f"Could not check: {e}"}
                if result:
                    result.update(order_id=row.get("order_id"), va=row.get("va_name"))
                    findings.append(result)
    failed = len({f["order_id"] for f in findings})
    summary = {"total": total, "failed": failed,
               "pass_rate": round(100 * (total - failed) / total, 1) if total else None}
    return summary, findings


if __name__ == "__main__":
    summary, findings = run_qc("clients/acme/refunds.csv")
    log.info("Checked %s refunds, %s failed", summary["total"], summary["failed"])
    with open("findings.json", "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "findings": findings}, f, indent=2)
    for item in findings:
        print(f"[{item['severity']}] Order {item['order_id']} ({item['va']}): {item['message']}")
