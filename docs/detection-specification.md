# Metric specification

How each number in the report is defined, so a reviewer can trust it and reproduce it.

## Input

A CSV of closed alerts. Required fields:

| Field | Meaning |
|---|---|
| `rule_name` | the detection rule that fired |
| `verdict` | analyst disposition: `true_positive`, `false_positive`, or `benign_expected` |
| `created` | when the alert fired (`YYYY-MM-DD HH:MM`) |
| `closed` | when the analyst closed it (`YYYY-MM-DD HH:MM`) |
| `host` | the asset the alert fired on |

`severity`, `user`, and `technique` are carried through for context but are not used in
the metrics.

## Per-rule metrics

For each distinct `rule_name`:

- **Total alerts** — count of rows for the rule.
- **False positives (fp)** — rows where `verdict == "false_positive"`.
- **True positives (tp)** — rows where `verdict == "true_positive"`.
- **False-positive rate** — `round(100 * fp / total)`, in percent. This is the headline
  number: the share of the rule's alerts that wasted analyst time.
- **Average minutes to close** — the mean of `closed - created` over the rule's alerts,
  in whole minutes. A proxy for the analyst time the rule costs per alert.
- **Busiest host** — the `host` value that appears most for the rule. Usually the place
  a tuning exclusion should target.

`benign_expected` alerts count toward the total but are neither a false positive nor a
true positive — they are known, accepted activity, so they dilute the false-positive
rate honestly rather than inflating it.

## Ranking

Rules are sorted by false-positive rate, highest first. Ties break on total volume
(the higher-volume rule wastes more time, so it ranks first).

## Tuning candidates

A rule is named a tuning candidate when **both** hold:

- its false-positive rate is at least **50%**, and
- it has at least **`--min-alerts` (default 10)** alerts.

The volume floor is deliberate. Ranking on false-positive rate alone can float a tiny
rule — two alerts, both false, 100% — above a rule that fires hundreds of times. The
floor keeps the candidate list pointed at rules whose noise is worth a tuning cycle. The
floor is adjustable (`--min-alerts`) so a reviewer can widen or narrow it.

The top three qualifying candidates are reported, each with a suggested action
(exclude the verified source on the busiest host, or raise the threshold) and a
three-month review date.

## MITRE ATT&CK context

The sample rules map to techniques a SOC watches daily, so the noise ranking is realistic:

| Rule | Technique |
|---|---|
| curl downloaded and executed script | T1105 Ingress Tool Transfer |
| Impossible travel sign-in | T1078 Valid Accounts |
| New MFA device added | T1098.005 Account Manipulation: Device Registration |
| Office app spawned a shell | T1059 Command and Scripting Interpreter |
| Credential file read | T1552 Unsecured Credentials |
| Okta password spray from single IP | T1110 Brute Force |
| Suspicious PowerShell encoded command | T1059 Command and Scripting Interpreter |
| New IAM user created | T1136 Create Account |
