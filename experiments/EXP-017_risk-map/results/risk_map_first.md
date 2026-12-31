# EXP-017: where will the cancer come back?

Mean per patient (95 % interval over patients); tumour centres against random places of the same liver; 0.5 = guessing.

## Training + validation patients, five-fold (68 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.758 (0.708 to 0.805) | 0.547 (0.464 to 0.630) | 0.982 (57 patients) | 0.514 (52 patients) |
| Learned from the places only (no scan) | 0.780 (0.735 to 0.822) | 0.542 (0.459 to 0.624) | 0.980 (57 patients) | 0.548 (52 patients) |
| Learned from the scan only (no memory map) | 0.819 (0.769 to 0.863) | 0.625 (0.536 to 0.704) | 0.884 (57 patients) | 0.731 (52 patients) |
| Risk map: scan + memory map | 0.844 (0.801 to 0.887) | 0.675 (0.596 to 0.755) | 0.970 (57 patients) | 0.715 (52 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.086 (+0.044 to +0.130) | +0.128 (+0.059 to +0.194) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | +0.023 (-0.002 to +0.051) | -0.006 (-0.019 to +0.006) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.064 (+0.030 to +0.100) | +0.133 (+0.064 to +0.199) |

Without a known earlier place (15 patients), scan only: AUROC 0.819.

## Test patients (14 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.718 (0.613 to 0.819) | 0.436 (0.237 to 0.630) | 0.970 (10 patients) | 0.485 (11 patients) |
| Learned from the places only (no scan) | 0.715 (0.591 to 0.838) | 0.474 (0.284 to 0.675) | 0.965 (10 patients) | 0.493 (11 patients) |
| Learned from the scan only (no memory map) | 0.756 (0.650 to 0.856) | 0.438 (0.214 to 0.651) | 0.835 (10 patients) | 0.674 (11 patients) |
| Risk map: scan + memory map | 0.813 (0.714 to 0.905) | 0.658 (0.468 to 0.825) | 0.968 (10 patients) | 0.647 (11 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.095 (-0.007 to +0.206) | +0.222 (+0.057 to +0.418) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | -0.002 (-0.046 to +0.036) | +0.038 (+0.000 to +0.090) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.098 (-0.020 to +0.214) | +0.184 (+0.015 to +0.380) |

Without a known earlier place (5 patients), scan only: AUROC 0.417.

**Rule of the card (risk map − simple rule, AUROC interval above 0): met.**
