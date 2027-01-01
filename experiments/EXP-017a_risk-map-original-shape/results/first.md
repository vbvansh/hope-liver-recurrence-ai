# EXP-017a (last scan in its original shape, every contrast phase): where will the cancer come back?

Mean per patient (95 % interval over patients); tumour centres against random places of the same liver; 0.5 = guessing.

## Training + validation patients, five-fold (99 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.751 (0.707 to 0.795) | 0.550 (0.481 to 0.618) | 0.973 (85 patients) | 0.490 (71 patients) |
| Learned from the places only (no scan) | 0.765 (0.720 to 0.806) | 0.568 (0.493 to 0.641) | 0.959 (85 patients) | 0.526 (71 patients) |
| Learned from the scan only (no memory map) | 0.819 (0.779 to 0.856) | 0.617 (0.548 to 0.683) | 0.860 (85 patients) | 0.752 (71 patients) |
| Risk map: scan + memory map | 0.850 (0.817 to 0.882) | 0.676 (0.616 to 0.738) | 0.954 (85 patients) | 0.727 (71 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.100 (+0.063 to +0.136) | +0.126 (+0.078 to +0.183) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | +0.014 (-0.008 to +0.037) | +0.018 (-0.010 to +0.053) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.086 (+0.056 to +0.119) | +0.108 (+0.054 to +0.166) |

Without a known earlier place (39 patients), scan only: AUROC 0.744.

## Test patients (22 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.782 (0.701 to 0.861) | 0.506 (0.336 to 0.669) | 0.970 (16 patients) | 0.539 (14 patients) |
| Learned from the places only (no scan) | 0.783 (0.693 to 0.860) | 0.510 (0.353 to 0.691) | 0.956 (16 patients) | 0.564 (14 patients) |
| Learned from the scan only (no memory map) | 0.786 (0.695 to 0.871) | 0.491 (0.315 to 0.669) | 0.833 (16 patients) | 0.724 (14 patients) |
| Risk map: scan + memory map | 0.833 (0.755 to 0.910) | 0.643 (0.477 to 0.803) | 0.931 (16 patients) | 0.721 (14 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.051 (-0.032 to +0.128) | +0.137 (-0.005 to +0.287) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | +0.001 (-0.028 to +0.026) | +0.004 (-0.071 to +0.066) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.050 (-0.015 to +0.123) | +0.133 (+0.020 to +0.274) |

Without a known earlier place (9 patients), scan only: AUROC 0.620.

**Rule of the card (risk map − simple rule, AUROC interval above 0): met.**

---

# Only tumours whose place was not already dark

148 of 879 tumour centres were already dark on the last scan (chance: 5 %); they are left out here.

## Training + validation patients, five-fold (90 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.716 (0.665 to 0.763) | 0.488 (0.410 to 0.565) | 0.966 (68 patients) | 0.502 (67 patients) |
| Learned from the places only (no scan) | 0.727 (0.672 to 0.779) | 0.505 (0.427 to 0.586) | 0.948 (68 patients) | 0.536 (67 patients) |
| Learned from the scan only (no memory map) | 0.771 (0.729 to 0.810) | 0.503 (0.424 to 0.579) | 0.819 (68 patients) | 0.723 (67 patients) |
| Risk map: scan + memory map | 0.802 (0.759 to 0.844) | 0.564 (0.490 to 0.642) | 0.933 (68 patients) | 0.695 (67 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.085 (+0.049 to +0.121) | +0.076 (+0.022 to +0.129) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | +0.011 (-0.018 to +0.040) | +0.017 (-0.015 to +0.056) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.074 (+0.041 to +0.110) | +0.059 (+0.002 to +0.115) |

Without a known earlier place (38 patients), scan only: AUROC 0.726.

## Test patients (19 patients with a known earlier place)

| Method | AUROC | Tumours inside the riskiest 10 % of the liver | AUROC, local | AUROC, elsewhere |
|---|---|---|---|---|
| Simple rule: near the place where cancer was | 0.742 (0.657 to 0.828) | 0.427 (0.252 to 0.605) | 0.962 (13 patients) | 0.524 (14 patients) |
| Learned from the places only (no scan) | 0.744 (0.655 to 0.831) | 0.430 (0.254 to 0.604) | 0.944 (13 patients) | 0.558 (14 patients) |
| Learned from the scan only (no memory map) | 0.734 (0.642 to 0.827) | 0.361 (0.177 to 0.554) | 0.770 (13 patients) | 0.701 (14 patients) |
| Risk map: scan + memory map | 0.791 (0.701 to 0.880) | 0.559 (0.386 to 0.730) | 0.908 (13 patients) | 0.695 (14 patients) |

| Difference | AUROC | Inside the riskiest 10 % |
|---|---|---|
| Risk map: scan + memory map − Simple rule: near the place where cancer was | +0.049 (-0.047 to +0.139) | +0.132 (-0.020 to +0.290) |
| Learned from the places only (no scan) − Simple rule: near the place where cancer was | +0.002 (-0.029 to +0.032) | +0.004 (-0.088 to +0.074) |
| Risk map: scan + memory map − Learned from the places only (no scan) | +0.047 (-0.033 to +0.128) | +0.128 (+0.001 to +0.289) |

Without a known earlier place (9 patients), scan only: AUROC 0.609.

**Rule of the card (risk map − simple rule, AUROC interval above 0): met.**
