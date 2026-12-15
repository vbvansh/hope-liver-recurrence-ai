# EXP-011a step 4: tumour labels (counts only)

Rule D4: already there = IoU >= 0.1 or overlap >= 10 % of the smaller tumour; new = > 10 mm from every aligned earlier tumour, fully covered by the earlier scan, not touching an earlier ignore region; otherwise unsure (neutral). Pairs with a flagged or poorly judged alignment: all unsure.

| Set | Split | Pairs | Pairs with a new tumour | Tumours | New | Already there | Unsure |
|---|---|---|---|---|---|---|---|
| main | test | 33 | 12 | 166 | 65 | 74 | 27 |
| main | train | 166 | 89 | 767 | 239 | 432 | 96 |
| main | val | 51 | 39 | 302 | 85 | 169 | 48 |

| Label | < 10 mm | 10-19 | 20-29 | >= 30 |
|---|---|---|---|---|
| already there | 156 | 206 | 115 | 198 |
| new | 213 | 136 | 30 | 10 |
| unsure | 98 | 51 | 10 | 12 |

Reasons for unsure: within 10 mm of an earlier tumour, no real overlap 132, touches an earlier ignore region 29, alignment judged poor 9, not fully covered by the earlier scan 1

Pairs: new 140, none (only already-there tumours) 92, unsure only 18; earlier tumours gone (no current match): 381
Already-there tumours, volume ratio later / earlier: median 0.98 (IQR 0.64-1.34)
