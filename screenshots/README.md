# Image provenance

These two PNGs are the figures from the original
[walkthrough document](../docs/Detection_Noise_Report_Walkthrough.docx), extracted from
the embedded image objects. They keep the source pixels; nothing was re-captured or
annotated, and no redaction was needed — the figures show synthetic alert data only, no
tokens, credentials, or real host data.

| File | What it supports |
|---|---|
| [01-generate-and-inspect-alerts.png](01-generate-and-inspect-alerts.png) | Generating 400 fake alerts, then viewing the first rows of `alerts.csv` |
| [02-ranked-noise-report.png](02-ranked-noise-report.png) | The tool's terminal output: the ranked table and the named tuning candidates |

The committed [data/report.md](../data/report.md) is a fresh, deterministic run of the
same tool and matches these figures.
