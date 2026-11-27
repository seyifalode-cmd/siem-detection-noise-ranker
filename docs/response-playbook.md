# Tuning playbook: acting on a noise ranking

The report names the worst offenders. This is how to act on one without opening a
detection blind spot — the SOC equivalent of an incident playbook, for the "too many
false positives" incident.

## 1. Confirm the rule is noisy, not just busy

Open the rule at the top of the ranking. A high false-positive rate over a healthy
volume (the `--min-alerts` floor already filtered out tiny rules) is the signal. Check
the **busiest host** column: concentrated noise on one asset is a tuning problem;
noise spread evenly across many hosts is more likely a rule-logic problem.

## 2. Find out why it fires

Pull a handful of the rule's false-positive alerts for the busiest host and read them.
The usual causes:

- a sanctioned tool or script that looks like the technique (a deployment agent that
  uses `curl`, a VPN that trips impossible-travel, an MDM that registers MFA devices);
- a threshold set too tight for this environment;
- a data-quality issue (a field parsed wrong) making benign activity look malicious.

## 3. Choose the safe fix

| Cause | Fix | Risk to watch |
|---|---|---|
| One verified source on one host | Exclude that source for that rule | Scope the exclusion to the host/process, never the whole rule |
| Threshold too tight | Raise the threshold to this environment's normal | Keep it below real attack volume |
| Field parsed wrong | Fix the parser / field mapping | Re-test on historical alerts |

Never silence a rule outright to make the number go down. An exclusion must be narrow
and named — *this* source, on *this* host, for *this* rule — so the rule still fires for
everyone and everything else.

## 4. Record it and set a review date

Every tuning change gets a note: the rule, the exact exclusion or threshold, who
approved it, and a review date (the report suggests three months). The review re-runs
this tool: if the rule dropped off the ranking, the fix worked; if it climbed back, the
exclusion was too narrow or the cause moved.

## 5. Re-measure

Run the tool again on the next alert export. The ranking is the scoreboard: a good
tuning cycle moves rules *down* the list and frees analyst time for the alerts that
matter. Keep the old reports — the trend over months is the evidence that detection
engineering is working.
