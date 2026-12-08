"""Run daily QC for every active client. One failure never stops the others."""
import json
import logging
import os
from datetime import date

from qc_refunds import run_qc

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("run_all")
RUNS_FILE = "logs/runs.json"


def load_runs():
    if os.path.exists(RUNS_FILE):
        with open(RUNS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_runs(runs):
    with open(RUNS_FILE, "w", encoding="utf-8") as f:
        json.dump(runs, f, indent=2)


def post_results(client, summary, findings):
    # Replace this print with post_to_teams(...) from Module 5 when you have a webhook
    log.info("[%s] would post to Teams: %s, %d findings", client, summary, len(findings))


def main():
    os.makedirs("logs", exist_ok=True)
    today = date.today().isoformat()
    with open("clients.json", encoding="utf-8") as f:
        clients = json.load(f)
    runs = load_runs()
    ok, failed = 0, 0
    for name, cfg in clients.items():
        if not cfg.get("active"):
            continue
        key = f"{name}:{today}"
        if runs.get(key) == "posted":
            log.info("[%s] already posted today, skipping", name)  # idempotency
            continue
        try:
            summary, findings = run_qc(cfg["data"])
            if summary["total"] == 0:
                raise ValueError("no rows loaded - source may be broken")
            post_results(name, summary, findings)
            runs[key] = "posted"
            ok += 1
        except Exception as e:  # catch everything per client, then carry on
            log.error("[%s] QC failed: %s", name, e)
            runs[key] = f"failed: {e}"
            failed += 1
    save_runs(runs)
    log.info("Run complete: %d ok, %d failed", ok, failed)


if __name__ == "__main__":
    main()
