# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `alerts.csv not found` | `analyze.py` run before the data exists | Run `python3 make_alerts.py` first, or pass `--input` with a real export |
| `KeyError: 'verdict'` (or another field) | The input CSV is missing a required column | Check the header against [detection-specification.md](detection-specification.md); map your SIEM's fields to these names |
| `ValueError: time data ... does not match` | `created`/`closed` are not `YYYY-MM-DD HH:MM` | Reformat the timestamps, or adjust `FMT` in `analyze.py` to your export's format |
| A tiny rule sits at the top of the table | The table ranks every rule by false-positive rate | Expected — the **tuning candidates** list applies the `--min-alerts` floor; tune off that list, not the raw table |
| No tuning candidates reported | No rule is 50%+ false over the floor | Nothing to tune, or lower `--min-alerts` to inspect smaller rules |
| A fresh `make_alerts.py` differs from the committed data | A different Python build changed `random` output | The committed data was generated on CPython 3; the seed guarantees reproducibility on the same major version |
| `report.md` not written | No write permission in the working directory | Pass `--output` with a writable path |

## Using it on real data

- Export closed alerts from the SIEM to CSV and map the columns to the field names in
  [detection-specification.md](detection-specification.md).
- Run `python3 analyze.py --input your-export.csv`.
- Treat the output as a starting point for a detection review, not an automatic change —
  every exclusion or threshold change still needs an analyst's eyes and an approval.
