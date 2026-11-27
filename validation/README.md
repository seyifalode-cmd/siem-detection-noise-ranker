# Validation

Run from the repository root (needs `bash` and `python3`; no network, no external data):

```bash
validation/check_project.sh
```

What it checks:

1. Every Python module compiles and every shell script parses.
2. The generator is **deterministic** — a fresh run reproduces the committed
   [alerts.csv](../data/alerts.csv) byte for byte.
3. The analyzer ranks the three seeded-noisy rules into the top three, puts the
   *curl downloaded and executed script* rule first, and names exactly three tuning
   candidates.
4. The **low-volume guard** works: a 2-alert, 100%-false rule is *not* a tuning
   candidate by default, while an 11-alert 91%-false rule is; lowering `--min-alerts`
   to 1 surfaces the tiny rule. This is the guard against the limitation the original
   walkthrough names — ranking on false-positive rate alone can float a tiny rule to
   the top.
5. The source document matches the SHA-256 in
   [source-manifest.json](../evidence/source-manifest.json).
6. Every relative Markdown link in the repository resolves.

**Scope.** The data is synthetic and the checks are offline. Passing them shows the
generator and analyzer behave as documented. A saved run is in
[../evidence/local-validation/validation.txt](../evidence/local-validation/validation.txt).
