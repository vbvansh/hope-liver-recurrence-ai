# EXP-013 test check: does the finder + judge (without own liver) add to nnU-Net?

Rule fixed before the test: confirmed when the 95 % interval of the main measure (FROC mean, targets < 20 mm, joined - nnU-Net alone) lies above 0.

| Paper | Cases | Small targets | nnU-Net alone | + finder and judge | Difference (95 % interval over patients) | Confirmed? |
|---|---|---|---|---|---|---|
| Paper A (main): nnU-Net portal-venous, EXP-007b | 170 | 78 | 0.798 | 0.815 | **+0.017 (-0.017 to +0.044)** | **no** |
| Paper A, second table: nnU-Net 4 phases, EXP-007a | 170 | 78 | 0.760 | 0.806 | **+0.046 (+0.002 to +0.081)** | second table, no rule |
| Paper B (main): model B, new tumours, strict view | 222 | 674 | 0.666 | 0.749 | **+0.083 (+0.056 to +0.112)** | **yes** |

## Paper A (main): nnU-Net portal-venous, EXP-007b

| | nnU-Net alone | nnU-Net + finder and judge |
|---|---|---|
| All targets: FROC mean | 0.869 | 0.882 |
| All targets: AP | 0.852 | 0.869 |
| Small targets found at 0.5 false alarm(s) per case, of 78 | 61 | 62 |
| Small targets found at 1 false alarm(s) per case, of 78 | 64 | 66 |
| Small targets found at 2 false alarm(s) per case, of 78 | 66 | 67 |
| ... of the 12 small ones nnU-Net never marks, at 0.5 | 0 | 1 |
| ... of the 12 small ones nnU-Net never marks, at 1 | 0 | 2 |
| ... of the 12 small ones nnU-Net never marks, at 2 | 0 | 2 |
| At the frozen pass mark: found, of 257 | 197 | 202 |
| ... missed (< 20 mm) | 60 (34) | 55 (33) |
| ... false alarms per case | 0.07 | 0.09 |

Difference, all targets: FROC mean +0.013 (-0.003 to +0.025), AP +0.016 (+0.003 to +0.031).

## Paper A, second table: nnU-Net 4 phases, EXP-007a

| | nnU-Net alone | nnU-Net + finder and judge |
|---|---|---|
| All targets: FROC mean | 0.869 | 0.893 |
| All targets: AP | 0.853 | 0.881 |
| Small targets found at 0.5 false alarm(s) per case, of 78 | 61 | 65 |
| Small targets found at 1 false alarm(s) per case, of 78 | 62 | 65 |
| Small targets found at 2 false alarm(s) per case, of 78 | 62 | 67 |
| ... of the 16 small ones nnU-Net never marks, at 0.5 | 0 | 4 |
| ... of the 16 small ones nnU-Net never marks, at 1 | 0 | 4 |
| ... of the 16 small ones nnU-Net never marks, at 2 | 0 | 5 |
| At the frozen pass mark: found, of 257 | 204 | 203 |
| ... missed (< 20 mm) | 53 (31) | 54 (33) |
| ... false alarms per case | 0.08 | 0.08 |

Difference, all targets: FROC mean +0.023 (+0.008 to +0.035), AP +0.028 (+0.014 to +0.041).

## Paper B (main): model B, new tumours, strict view

| | nnU-Net alone | nnU-Net + finder and judge |
|---|---|---|
| All targets: FROC mean | 0.654 | 0.732 |
| All targets: AP | 0.699 | 0.778 |
| Small targets found at 0.5 false alarm(s) per case, of 674 | 420 | 487 |
| Small targets found at 1 false alarm(s) per case, of 674 | 509 | 533 |
| Small targets found at 2 false alarm(s) per case, of 674 | 547 | 560 |
| ... of the 100 small ones nnU-Net never marks, at 0.5 | 0 | 0 |
| ... of the 100 small ones nnU-Net never marks, at 1 | 0 | 0 |
| ... of the 100 small ones nnU-Net never marks, at 2 | 0 | 3 |
| At the frozen pass mark: found, of 744 | 541 | 564 |
| ... missed (< 20 mm) | 203 (177) | 180 (150) |
| ... false alarms per case | 0.80 | 0.84 |

Difference, all targets: FROC mean +0.078 (+0.052 to +0.106), AP +0.080 (+0.054 to +0.101).
