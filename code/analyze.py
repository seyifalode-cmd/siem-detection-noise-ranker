#!/usr/bin/env python3
"""
analyze.py - rank detection rules by how much analyst time they waste.

Reads a CSV of past alerts, groups them by rule, and for each rule works out the
false-positive rate, true positives, average minutes-to-close, and the busiest
host. The noisiest rule (highest false-positive rate) sorts first, and the worst
offenders are named as tuning candidates with a suggested action and a review date.

This is a detection-review meeting in a script: it pre-ranks the tuning candidates
so analysts spend the meeting deciding, not counting.

Standard library only:
    python3 analyze.py                      # reads alerts.csv, writes report.md
    python3 analyze.py --input export.csv   # a different alert export
    python3 analyze.py --min-alerts 10      # ignore tiny rules as candidates
"""
import argparse
import csv
import datetime
import sys
from collections import defaultdict

# A rule needs at least this many alerts before we call it a tuning candidate.
# Without a floor, a two-alert rule that is 100% false can out-rank a rule that
# fires 400 times - an artefact, not a finding. (Noted as a limitation in the
# original walkthrough; this is the guard against it.)
DEFAULT_MIN_ALERTS = 10
CANDIDATE_FP_RATE = 50  # a candidate must be at least this noisy, in percent

FMT = "%Y-%m-%d %H:%M"


def minutes_between(start, end):
    """Minutes from the created time to the closed time."""
    return (datetime.datetime.strptime(end, FMT)
            - datetime.datetime.strptime(start, FMT)).total_seconds() / 60


def load(path):
    """Read every alert from the CSV into a list of dicts."""
    try:
        with open(path, newline="") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        sys.exit(f"error: {path} not found. Run make_alerts.py first, "
                 f"or pass --input with a real alert export.")


def summarise(alerts):
    """Group alerts by rule and compute one row of metrics per rule."""
    by_rule = defaultdict(list)
    for a in alerts:
        by_rule[a["rule_name"]].append(a)

    report = []
    for rule, items in by_rule.items():
        total = len(items)
        fp = sum(1 for a in items if a["verdict"] == "false_positive")
        tp = sum(1 for a in items if a["verdict"] == "true_positive")
        host_counts = defaultdict(int)
        for a in items:
            host_counts[a["host"]] += 1
        report.append({
            "rule": rule,
            "total": total,
            "fp_rate": round(100 * fp / total),
            "tp": tp,
            "avg_close": round(sum(minutes_between(a["created"], a["closed"])
                                   for a in items) / total),
            "top_host": max(host_counts, key=host_counts.get),
        })

    # Noisiest first; on a tie, the higher-volume rule wins (it wastes more time).
    report.sort(key=lambda r: (r["fp_rate"], r["total"]), reverse=True)
    return report


def render(report, total_alerts, min_alerts):
    """Build the Markdown report as a single string."""
    lines = ["# Detection noise report", ""]
    lines.append(f"Total alerts: {total_alerts} | Rules: {len(report)}")
    lines.append("")
    lines.append("| Rule | Alerts | False-positive rate | True positives "
                 "| Avg mins to close | Busiest host |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for r in report:
        lines.append(f"| {r['rule']} | {r['total']} | {r['fp_rate']}% "
                     f"| {r['tp']} | {r['avg_close']} | {r['top_host']} |")
    lines.append("")

    lines.append("## Tuning candidates (worst offenders)")
    candidates = [r for r in report
                  if r["fp_rate"] >= CANDIDATE_FP_RATE and r["total"] >= min_alerts]
    if not candidates:
        lines.append(f"_No rule is at least {CANDIDATE_FP_RATE}% false positive "
                     f"over {min_alerts}+ alerts. Nothing to tune._")
    for r in candidates[:3]:
        lines.append(
            f"- **{r['rule']}**: {r['fp_rate']}% false positives across "
            f"{r['total']} alerts. Suggest excluding the verified source on "
            f"{r['top_host']}, or raising the threshold. Review in 3 months.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Rank noisy detection rules.")
    parser.add_argument("--input", default="alerts.csv", help="alert CSV to read")
    parser.add_argument("--output", default="report.md", help="report file to write")
    parser.add_argument("--min-alerts", type=int, default=DEFAULT_MIN_ALERTS,
                        help="minimum alerts before a rule is a tuning candidate")
    args = parser.parse_args()

    alerts = load(args.input)
    if not alerts:
        sys.exit(f"error: {args.input} has no rows.")

    report = summarise(alerts)
    text = render(report, len(alerts), args.min_alerts)
    print(text)
    with open(args.output, "w") as f:
        f.write(text + "\n")
    print(f"\n(saved to {args.output})")


if __name__ == "__main__":
    main()
