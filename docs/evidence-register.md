# Evidence register

What backs every claim in this repository, so a reviewer can verify it independently.

| Claim | Evidence |
|---|---|
| The tool uses only the Python standard library | [code/analyze.py](../code/analyze.py) and [code/make_alerts.py](../code/make_alerts.py) — imports are `csv`, `datetime`, `argparse`, `sys`, `collections` only |
| The sample data is reproducible | [code/make_alerts.py](../code/make_alerts.py) is seeded; the validator diffs a fresh run against the committed [data/alerts.csv](../data/alerts.csv) |
| The three seeded-noisy rules rise to the top | [data/report.md](../data/report.md); checked by [validation/check_project.sh](../validation/check_project.sh) |
| The ranking matches the walkthrough figures | [screenshots/02-ranked-noise-report.png](../screenshots/02-ranked-noise-report.png) vs [data/report.md](../data/report.md) |
| The low-volume guard prevents a tiny rule from topping the list | [validation/fixtures/tiny-rule.csv](../validation/fixtures/tiny-rule.csv) + the guard checks in [validation/check_project.sh](../validation/check_project.sh) |
| The source document is unaltered | SHA-256 in [evidence/source-manifest.json](../evidence/source-manifest.json), verified by the validator |
| All checks pass offline | Saved run in [evidence/local-validation/validation.txt](../evidence/local-validation/validation.txt) |

## Source document

The original walkthrough is kept verbatim at
[docs/Detection_Noise_Report_Walkthrough.docx](Detection_Noise_Report_Walkthrough.docx).
Its SHA-256 and byte length are recorded in [source-manifest.json](../evidence/source-manifest.json);
the validator recomputes the hash and fails if a single byte changed.

## A note on the data

Every host, user, and alert in this repository is synthetic. No real alert export,
account, or machine is represented. The figures were checked for leaked tokens or
credentials before publishing; there are none — the screenshots show generated data and
terminal output only.
