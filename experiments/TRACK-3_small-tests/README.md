# Track 3: small useful tests for paper B

**The three tracks of paper B (data lead, 2026-12-31).** Track 1: comparison and ablation. Track 2: EXP-016, then EXP-017, then EXP-018 and so on. Track 3: small useful tests. Each track runs on its own.

| Test | Question | State |
|---|---|---|
| nnU-Net with the memory map (dataset 522) | Does the memory map also help a standard network? | **done 2026-12-31** |
| nnU-Net without the map (dataset 521) | the counterpart | **done 2026-12-31** |

**Answer: yes, clearly, for finding recurrences; no for the yes / no question** (one training each, `../EXP-016_searcher/results/nnunet_map.md`):

| Test set | nnU-Net | with the memory map | Difference (95 % interval) |
|---|---|---|---|
| Recurrence group, FROC mean | 0.437 | 0.643 | +0.206 (+0.088 to +0.347) |
| Recurrences found, local / elsewhere | 9 of 44 / 14 of 42 | 24 of 44 / 17 of 42 | |
| "Is it back?" AUROC | 0.674 | 0.537 | −0.136 (−0.289 to +0.028) |
| Clean pairs with a false alarm | 48 of 73 | 67 of 73 | |
| All new tumours, FROC mean | 0.503 | 0.618 | +0.115 (+0.079 to +0.147) |

Validation, recurrence group: 0.483 and 0.599 (+0.116, +0.040 to +0.186).

Both use both scans, the same training pairs and the same schedule. Scored with the same evaluation as everything else:

```
qsub -N hope_direct_test experiments/EXP-016_searcher/train_direct.sh test
qsub -N hope_nn_eval -hold_jid 8152059 experiments/EXP-016_searcher/evaluate.sh nnunet_map "EXP-016-nnunet:521=nnU-Net" "EXP-016-nnunet-map:522=nnU-Net + memory map"
```

`hope_direct_test` is a technical test for track 1: predictions without huge files must equal the normal ones. **Passed 2026-12-31 (job 8156447): 55 and 55 marks on 5 pairs, largest difference 0.0.** Scoring: job 8156448.
On disk these runs are called `EXP-016-nnunet` and `EXP-016-nnunet-map`; they do not belong to EXP-016.

---
No patient IDs, no private paths, no images or per-case tables in this card.
