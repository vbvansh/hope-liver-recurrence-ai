# EXP-011a: follow-up pairs (counts only)

Consecutive distinct dates of a patient; sets and rules in make_pairs.py (choices D1-D3, 14 Dec 2026). v2 tumour counts are provisional until its outline review.

| Version | Usable dated scans | Patients | Pairs | main | other_phase | prior_not_outlined | prior_fragments_only | not_used |
|---|---|---|---|---|---|---|---|---|
| v1 | 1746 | 522 | 1222 | 250 | 355 | 161 | 12 | 444 |
| v2 | 2804 | 1186 | 1446 | 590 | 343 | 180 | 17 | 316 |

| Version | Set | Pairs | Patients | train / val / test pairs | Gap days median (IQR) | Tumours on the later scans |
|---|---|---|---|---|---|---|
| v1 | main | 250 | 104 | 166 / 51 / 33 | 88 (56-120) | 1235 |
| v1 | other_phase | 355 | 169 | 260 / 25 / 70 | 85 (41-116) | 1510 |
| v1 | prior_fragments_only | 12 | 12 | 9 / 2 / 1 | 130 (79-198) | 26 |
| v1 | prior_not_outlined | 161 | 116 | 121 / 15 / 25 | 169 (93-338) | 563 |
| v2 | main | 590 | 284 | 396 / 70 / 124 | 90 (57-170) | 7016 |
| v2 | other_phase | 343 | 210 | 232 / 27 / 84 | 85 (42-169) | 4160 |
| v2 | prior_fragments_only | 17 | 16 | 15 / 0 / 2 | 110 (60-196) | 127 |
| v2 | prior_not_outlined | 180 | 167 | 131 / 19 / 30 | 199 (83-395) | 1587 |

Phase pairs in other_phase (earlier -> later): portal_venous -> arterial_late 130, arterial_late -> arterial_late 129, arterial_late -> portal_venous 124, portal_venous -> arterial_early 55, arterial_early -> portal_venous 45, arterial_early -> arterial_late 31, venous -> venous 31, arterial_late -> arterial_early 26

Pairs where a date had more than one scan (one chosen by the rule): 64
