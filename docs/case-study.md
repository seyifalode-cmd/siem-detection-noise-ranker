# Case study: turning "that rule is noisy" into evidence

## The problem

A Security Operations Centre runs on trust in its alerts. When one detection rule fires
400 times a month and 390 of those are false alarms, two things happen. Analysts stop
reading that rule's alerts closely, and — the real danger — they start closing the
occasional true positive by reflex, because the rule has trained them to expect noise.
Alert fatigue is not a comfort problem; it is a detection gap.

In a detection review meeting, the argument is usually opinion against opinion: "that
rule is noisy," "no it isn't, it caught something last week." Without numbers the
loudest voice wins, and tuning effort goes to the wrong rule.

## The approach

This tool replaces the opinion with a measurement. It reads a pile of past alerts,
groups them by rule, and for each rule computes:

- **false-positive rate** — false alarms divided by total alerts, as a percentage;
- **true positives** — how many real findings the rule actually produced;
- **average minutes to close** — how much analyst time each alert costs;
- **busiest host** — where the noise concentrates, which usually names the fix.

It sorts the noisiest rule first and names the worst offenders as tuning candidates,
each with a concrete suggested action and a review date.

## What the sample run shows

On 400 synthetic alerts across eight rules, three rules surface at the top on their own:

| Rule | Alerts | False-positive rate | Busiest host |
|---|---:|---:|---|
| curl downloaded and executed script | 54 | 89% | MAC-ENG-11 |
| Impossible travel sign-in | 50 | 86% | SRV-APP-02 |
| New MFA device added | 44 | 84% | MAC-DEV-07 |

These three were deliberately seeded as noisy when the sample data was built — but the
tool is not told that. It discovers them from the numbers. The busiest-host column turns
each one into an action: *curl downloaded and executed script* is 89% false and most of
that noise is one host, so the fix is to exclude that verified source or raise the
threshold there, then review in three months.

## Why it matters on the job

This is a detection review meeting compressed into a script. Instead of spending the
meeting counting, analysts walk in with the tuning candidates already ranked and spend
it deciding. The suggested fix — exclude a verified source, or raise a threshold, with a
review date — is how you tune a noisy rule safely, lowering the volume without opening a
blind spot. The same code runs unchanged on a real SIEM export; only the input file
changes.
