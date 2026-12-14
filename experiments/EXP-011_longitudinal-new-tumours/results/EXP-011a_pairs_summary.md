# EXP-011a: follow-up pairs (counts only)

Consecutive distinct dates of a patient; sets and rules in make_pairs.py (choices D1-D3, 14 Dec 2026). v2 tumour counts are provisional until its outline review.

| Version | Usable dated scans | Patients | Pairs | main | other_phase | prior_not_outlined | prior_fragments_only | not_used |
|---|---|---|---|---|---|---|---|---|
| v1 | 1746 | 522 | 1222 | 250 | 355 | 161 | 12 | 444 |

| Version | Set | Pairs | Patients | train / val / test pairs | Gap days median (IQR) | Tumours on the later scans |
|---|---|---|---|---|---|---|
| v1 | main | 250 | 104 | 166 / 51 / 33 | 88 (56-120) | 1235 |
| v1 | other_phase | 355 | 169 | 260 / 25 / 70 | 85 (41-116) | 1510 |
| v1 | prior_fragments_only | 12 | 12 | 9 / 2 / 1 | 130 (79-198) | 26 |
| v1 | prior_not_outlined | 161 | 116 | 121 / 15 / 25 | 169 (93-338) | 563 |

Phase pairs in other_phase (earlier -> later): arterial_late -> arterial_late 91, portal_venous -> arterial_late 66, arterial_late -> portal_venous 59, portal_venous -> arterial_early 25, arterial_early -> portal_venous 22, arterial_late -> arterial_early 18, arterial_early -> arterial_early 17, arterial_early -> arterial_late 17

Pairs where a date had more than one scan (one chosen by the rule): 6
