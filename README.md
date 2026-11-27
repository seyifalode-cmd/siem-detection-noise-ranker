# SIEM Detection Noise Ranker — Finding the Rules That Waste Analyst Time

**Detection Engineering · SOC Alert Triage · False-Positive Reduction · Python · $0 Budget**

Oluwaseyi Michael Falode | Cybersecurity & Cloud Security Engineer | Toronto, ON | November 2026

![Python](https://img.shields.io/badge/Python-stdlib_only-3776AB?style=flat&logo=python&logoColor=white)
![SIEM](https://img.shields.io/badge/SIEM-detection_tuning-4B2E83?style=flat)
![MITRE ATT&CK](https://img.shields.io/badge/MITRE_ATT%26CK-mapped-c9252a?style=flat)
![Validation](https://img.shields.io/badge/offline_checks-14_passing-107C41?style=flat)
![Cost](https://img.shields.io/badge/Cost-%240-107C41?style=flat)

---

A Security Operations Centre drowns in alerts. If one detection rule fires 400 times a
month and 390 are false alarms, analysts stop trusting it — and eventually close a real
one by reflex. That is not a comfort problem; it is a detection gap.

This is a small Python tool that reads a pile of past alerts and ranks detection rules by
how much analyst time they waste. It turns a vague feeling — *"that rule is noisy"* — into
evidence: **"this rule is 89% false positives across 54 alerts, mostly from one host."**
That is the kind of statement that settles an argument in a detection review meeting. It
uses only the Python standard library, so it runs anywhere with no installation.

> **Scope:** all alert data here is **synthetic** — real exports are confidential. A seeded
> generator builds 400 fake alerts with three rules deliberately made noisy, so the tool
> has something real to find. The tool is never told which three; it discovers them from
> the numbers. Figures are taken from the original
> [walkthrough document](docs/Detection_Noise_Report_Walkthrough.docx).

## Project at a Glance

| | |
|---|---|
| **Problem** | Noisy detection rules burn analyst time and erode trust in alerts |
| **Input** | A CSV of closed alerts (rule, verdict, timestamps, host) |
| **Output** | A ranked Markdown report + named tuning candidates with actions |
| **Key metric** | False-positive rate = false alarms ÷ total alerts, per rule |
| **The catch it handles** | A low-volume guard stops a 2-alert, 100%-false rule from topping the list |
| **Data** | 400 synthetic alerts, 8 rules, seeded and reproducible |
| **Dependencies** | Python standard library only — no install |
| **Validation** | 14 offline checks, all passing |
| **Maps to** | A detection review meeting, pre-ranked so analysts decide instead of count |
| **Cost** | $0, runs on one laptop |

## Contents

- [Why This Matters for a SOC Analyst](#why-this-matters-for-a-soc-analyst)
- [How It Works, in Five Steps](#how-it-works-in-five-steps)
- [Phase 1: Build the Practice Data](#phase-1-build-the-practice-data)
- [Phase 2: Rank the Rules](#phase-2-rank-the-rules)
- [The Sample Output](#the-sample-output)
- [The Fix for the Obvious Flaw](#the-fix-for-the-obvious-flaw)
- [MITRE ATT&CK Mapping](#mitre-attck-mapping)
- [Results](#results)
- [Reproduce It](#reproduce-it)
- [Repository Structure](#repository-structure)
- [Honest Limitations](#honest-limitations)
- [What It Maps to on the Job](#what-it-maps-to-on-the-job)
- [Skills Shown](#skills-shown)

## Why This Matters for a SOC Analyst

Alert fatigue is a real attack surface. A rule that cries wolf 390 times teaches analysts
to disbelieve it the one time the wolf is real. The job of detection engineering is to
keep the signal high: tune the loud rules down without creating a blind spot.

The hard part of a detection review is knowing *which* rule to tune first. Done by memory,
the loudest voice in the meeting wins and effort lands on the wrong rule. This tool ranks
the candidates with numbers before the meeting starts, so the meeting is spent deciding,
not counting.

## How It Works, in Five Steps

1. **Read** every alert from the CSV into a list.
2. **Group** the alerts into piles, one per rule — the Python version of `comp count() by
   rule` in XQL.
3. **Measure** each rule: total alerts, false-positive rate, true positives, average
   minutes to close, and the busiest host.
4. **Sort** so the noisiest rule (highest false-positive rate) is first.
5. **Name** the worst offenders as tuning candidates, each with a suggested action and a
   review date.

The key number is the **false-positive rate**: false alarms divided by total alerts, as a
percentage. 89% means nearly nine of every ten alerts from that rule wasted an analyst's
time.

## Phase 1: Build the Practice Data

Real alert exports can't be published, so [code/make_alerts.py](code/make_alerts.py)
generates a realistic stand-in: 400 alerts across eight rules, with three rules seeded as
noisy. The run is seeded (`random.seed(7)`), so the data is identical every time and the
committed [data/alerts.csv](data/alerts.csv) is reproducible byte for byte.

![Generating 400 fake alerts, then viewing the first rows of alerts.csv](screenshots/01-generate-and-inspect-alerts.png)

*Generating the practice data and checking it.*

## Phase 2: Rank the Rules

[code/analyze.py](code/analyze.py) reads the CSV, computes the metrics, prints the ranked
table, and saves it to `report.md`:

![The ranked table and the named tuning candidates](screenshots/02-ranked-noise-report.png)

*The tool's terminal output: the ranked table and the named tuning candidates.*

## The Sample Output

Running the tool on the sample data produces this ranking, noisiest first:

| Rule | Alerts | False-positive rate | True positives | Avg mins to close | Busiest host |
|---|---:|---:|---:|---:|---|
| curl downloaded and executed script | 54 | 89% | 1 | 100 | MAC-ENG-11 |
| Impossible travel sign-in | 50 | 86% | 2 | 95 | SRV-APP-02 |
| New MFA device added | 44 | 84% | 3 | 92 | MAC-DEV-07 |
| Office app spawned a shell | 51 | 47% | 24 | 78 | MAC-DEV-07 |
| Credential file read | 53 | 43% | 23 | 98 | MAC-FIN-03 |
| Okta password spray from single IP | 52 | 29% | 26 | 85 | SRV-APP-02 |
| Suspicious PowerShell encoded command | 61 | 25% | 32 | 84 | MAC-DEV-01 |
| New IAM user created | 35 | 20% | 24 | 81 | MAC-DEV-07 |

The three rules secretly seeded as noisy — *curl downloaded and executed script*,
*Impossible travel sign-in*, and *New MFA device added* — rise to the top on their own.
The tool **discovers** the noise rather than guessing. The busiest-host column turns each
one into an action: the top rule is 89% false and most of that noise is one host, so the
fix is to exclude that verified source or raise the threshold there, then review in three
months.

## The Fix for the Obvious Flaw

Ranking purely by false-positive rate has a known failure: a tiny rule — two alerts, both
false — scores 100% and floats above a rule that fires 400 times. That is an artefact, not
a finding. The original walkthrough names this limitation honestly; this version **guards
against it**.

A rule becomes a *tuning candidate* only when it clears a volume floor (`--min-alerts`,
default 10) as well as a 50% false-positive rate. The full table still shows every rule,
but the actionable list stays pointed at rules whose noise is worth a tuning cycle. The
floor is adjustable, and [validation/check_project.sh](validation/check_project.sh) proves
it: a 2-alert 100%-false rule is suppressed by default, an 11-alert 91%-false rule is
flagged, and lowering the floor to 1 surfaces the tiny rule on demand.

## MITRE ATT&CK Mapping

The sample rules map to techniques a SOC watches daily, so the noise ranking is realistic:

| Rule | Technique |
|---|---|
| curl downloaded and executed script | [T1105](https://attack.mitre.org/techniques/T1105/) Ingress Tool Transfer |
| Impossible travel sign-in | [T1078](https://attack.mitre.org/techniques/T1078/) Valid Accounts |
| New MFA device added | [T1098.005](https://attack.mitre.org/techniques/T1098/005/) Account Manipulation: Device Registration |
| Office app spawned a shell | [T1059](https://attack.mitre.org/techniques/T1059/) Command and Scripting Interpreter |
| Credential file read | [T1552](https://attack.mitre.org/techniques/T1552/) Unsecured Credentials |
| Okta password spray from single IP | [T1110](https://attack.mitre.org/techniques/T1110/) Brute Force |
| Suspicious PowerShell encoded command | [T1059](https://attack.mitre.org/techniques/T1059/) Command and Scripting Interpreter |
| New IAM user created | [T1136](https://attack.mitre.org/techniques/T1136/) Create Account |

## Results

- **Three noisy rules found with evidence**, not opinion — 89%, 86%, and 84% false
  positive — each tied to a specific host to tune.
- **A safe-tuning recommendation per candidate**: exclude the verified source or raise the
  threshold, with a three-month review date.
- **The tiny-rule trap closed**: the candidate list ignores rules below a volume floor, so
  it never sends an analyst to tune a two-alert rule.
- **Fully reproducible and verified offline**: 14 checks pass with no network and no
  external data ([saved run](evidence/local-validation/validation.txt)).

## Reproduce It

```bash
cd data
python3 ../code/make_alerts.py   # writes alerts.csv (400 synthetic alerts)
python3 ../code/analyze.py       # prints the ranking and writes report.md
```

Run the offline checks from the repository root:

```bash
validation/check_project.sh
```

On real data, export closed alerts to CSV, map the columns to the field names in
[docs/detection-specification.md](docs/detection-specification.md), and run
`python3 analyze.py --input your-export.csv`.

## Repository Structure

```
siem-detection-noise-ranker/
├── code/
│   ├── make_alerts.py      # generates 400 synthetic alerts (seeded, reproducible)
│   └── analyze.py          # ranks rules by noise, names tuning candidates
├── data/
│   ├── alerts.csv          # the generated sample alerts
│   └── report.md           # the ranked noise report
├── docs/
│   ├── Detection_Noise_Report_Walkthrough.docx   # original walkthrough (unaltered)
│   ├── case-study.md
│   ├── detection-specification.md
│   ├── response-playbook.md   # how to act on a candidate safely
│   ├── evidence-register.md
│   └── troubleshooting.md
├── screenshots/            # the two figures, with provenance
├── evidence/
│   ├── source-manifest.json        # SHA-256 of the source document
│   └── local-validation/           # saved validation run
└── validation/
    ├── check_project.sh    # 14 offline checks
    └── fixtures/           # a tiny-rule fixture for the low-volume guard
```

## Honest Limitations

- The data is **synthetic**. On the job the same logic runs on a real export from a SIEM
  such as Palo Alto XSIAM, Splunk, or Microsoft Sentinel — only the input file changes.
- The tool ranks and recommends; it does not change anything. Every exclusion or threshold
  change still needs an analyst's review and an approval.
- False-positive rate is the headline metric, with volume as a floor and a tiebreak. A
  fuller model could also weight severity and the average time-to-close to estimate total
  analyst hours saved per tuning.

## What It Maps to on the Job

This is a detection review meeting in a script: pre-ranking tuning candidates so analysts
spend the meeting deciding, not counting. The suggested fix — exclude a verified source,
or raise a threshold, with a review date — mirrors how you tune a noisy rule safely
without creating a blind spot. Keeping the reports over time turns detection tuning into a
trend you can show: rules moving *down* the ranking as the signal gets cleaner.

## Skills Shown

Detection engineering · SOC alert triage · false-positive reduction · metric design ·
Python (standard library) · MITRE ATT&CK mapping · reproducible, evidence-backed analysis

---

*Tool and write-up by Oluwaseyi Michael Falode · Cybersecurity & Cloud Security Engineer ·
Toronto, ON. All alert data is synthetic.*
