#!/usr/bin/env python3
"""
make_alerts.py - generate realistic but synthetic SOC alerts into alerts.csv.

Real alert exports are confidential, so this builds a stand-in: 400 fake alerts
across eight detection rules. Three rules are deliberately seeded as noisy (a high
share of false positives) so the ranking tool downstream has something to find.

The run is seeded, so the output is identical every time and the committed
alerts.csv / report.md can be reproduced exactly.

Standard library only:
    python3 make_alerts.py
"""
import csv
import datetime
import random

random.seed(7)

START = datetime.datetime(2026, 11, 1, 0, 0)
WINDOW_MINUTES = 30 * 24 * 60  # alerts land somewhere in a 30-day window

USERS = ["kayla", "tobi", "amara", "deepak", "lena", "marco"]
HOST_POOL = [
    "MAC-ENG-11", "SRV-APP-02", "MAC-DEV-07", "MAC-FIN-03",
    "MAC-DEV-01", "SRV-DB-01", "MAC-SEC-04", "SRV-WEB-03",
]

# name, severity, MITRE technique, total alerts, false positives, true positives,
# busiest host, average minutes-to-close target.
# The first three rules are the seeded-noisy ones. Totals sum to 400.
RULES = [
    ("curl downloaded and executed script",   "High",   "T1105",     54, 48,  1, "MAC-ENG-11", 101),
    ("Impossible travel sign-in",             "Medium", "T1078",     50, 43,  2, "SRV-APP-02",  91),
    ("New MFA device added",                  "Low",    "T1098.005", 44, 37,  3, "MAC-DEV-07",  90),
    ("Office app spawned a shell",            "Medium", "T1059",     51, 24, 24, "MAC-DEV-07",  77),
    ("Credential file read",                  "Medium", "T1552",     53, 23, 23, "MAC-FIN-03",  93),
    ("Okta password spray from single IP",    "High",   "T1110",     52, 15, 26, "SRV-APP-02",  85),
    ("Suspicious PowerShell encoded command", "Low",    "T1059",     61, 15, 32, "MAC-DEV-01",  93),
    ("New IAM user created",                  "Medium", "T1136",     35,  7, 24, "MAC-DEV-07",  81),
]


def a_host(busiest):
    """Pick a host: the rule's busiest one most of the time, otherwise anyone else."""
    if random.random() < 0.45:
        return busiest
    return random.choice([h for h in HOST_POOL if h != busiest])


def a_time(avg_minutes):
    """A created time in the window and a closed time about avg_minutes later."""
    created = START + datetime.timedelta(minutes=random.randint(0, WINDOW_MINUTES))
    duration = max(2, int(random.gauss(avg_minutes, avg_minutes * 0.25)))
    closed = created + datetime.timedelta(minutes=duration)
    fmt = "%Y-%m-%d %H:%M"
    return created.strftime(fmt), closed.strftime(fmt)


def build():
    rows = []
    for name, severity, technique, total, fp, tp, busiest, avg in RULES:
        benign = total - fp - tp
        verdicts = (["false_positive"] * fp
                    + ["true_positive"] * tp
                    + ["benign_expected"] * benign)
        random.shuffle(verdicts)
        for verdict in verdicts:
            created, closed = a_time(avg)
            rows.append({
                "rule_name": name,
                "severity": severity,
                "created": created,
                "closed": closed,
                "verdict": verdict,
                "host": a_host(busiest),
                "user": random.choice(USERS),
                "technique": technique,
            })

    random.shuffle(rows)
    for i, row in enumerate(rows):
        row["alert_id"] = f"A-{1000 + i}"

    fields = ["alert_id", "rule_name", "severity", "created", "closed",
              "verdict", "host", "user", "technique"]
    with open("alerts.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fields})
    return len(rows)


if __name__ == "__main__":
    n = build()
    print(f"wrote alerts.csv with {n} rows")
