# Track 3: small useful tests for paper B

**The three tracks of paper B (data lead, 2026-12-31).** Track 1: comparison and ablation. Track 2: EXP-016, then EXP-017, then EXP-018 and so on. Track 3: small useful tests. Each track runs on its own.

| Test | Question | State |
|---|---|---|
| nnU-Net with the memory map (dataset 522) | Does the memory map also help a standard network? | trained and predicted, not scored |
| nnU-Net without the map (dataset 521) | the counterpart | trained, predicting (2026-12-31) |

Both use both scans, the same training pairs and the same schedule. Scored with the same evaluation as everything else:

```
qsub -N hope_direct_test experiments/EXP-016_searcher/train_direct.sh test
qsub -N hope_nn_eval -hold_jid 8152059 experiments/EXP-016_searcher/evaluate.sh nnunet_map "EXP-016-nnunet:521=nnU-Net" "EXP-016-nnunet-map:522=nnU-Net + memory map"
```

`hope_direct_test` is a technical test for track 1: predictions without huge files must equal the normal ones. **Passed 2026-12-31 (job 8156447): 55 and 55 marks on 5 pairs, largest difference 0.0.** Scoring: job 8156448.
On disk these runs are called `EXP-016-nnunet` and `EXP-016-nnunet-map`; they do not belong to EXP-016.

---
No patient IDs, no private paths, no images or per-case tables in this card.
