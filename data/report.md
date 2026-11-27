# Detection noise report

Total alerts: 400 | Rules: 8

| Rule | Alerts | False-positive rate | True positives | Avg mins to close | Busiest host |
| --- | --- | --- | --- | --- | --- |
| curl downloaded and executed script | 54 | 89% | 1 | 100 | MAC-ENG-11 |
| Impossible travel sign-in | 50 | 86% | 2 | 95 | SRV-APP-02 |
| New MFA device added | 44 | 84% | 3 | 92 | MAC-DEV-07 |
| Office app spawned a shell | 51 | 47% | 24 | 78 | MAC-DEV-07 |
| Credential file read | 53 | 43% | 23 | 98 | MAC-FIN-03 |
| Okta password spray from single IP | 52 | 29% | 26 | 85 | SRV-APP-02 |
| Suspicious PowerShell encoded command | 61 | 25% | 32 | 84 | MAC-DEV-01 |
| New IAM user created | 35 | 20% | 24 | 81 | MAC-DEV-07 |

## Tuning candidates (worst offenders)
- **curl downloaded and executed script**: 89% false positives across 54 alerts. Suggest excluding the verified source on MAC-ENG-11, or raising the threshold. Review in 3 months.
- **Impossible travel sign-in**: 86% false positives across 50 alerts. Suggest excluding the verified source on SRV-APP-02, or raising the threshold. Review in 3 months.
- **New MFA device added**: 84% false positives across 44 alerts. Suggest excluding the verified source on MAC-DEV-07, or raising the threshold. Review in 3 months.
