# base_revert_ci - 3-block raw-RPC spot check (Tier 1, 2026-11-25)

Independent read-only script (temporary, not committed; re-implemented from the PREREG text, does not import `run_revert_ci.py`). Inputs: fresh `eth_getBlockByNumber` + `eth_getBlockReceipts` from public Base RPC, `liq_screen/data/liq.sqlite` (`mode=ro`), `liq_screen/prices.csv`, and the VM block cache / `revert_ci_results.json`. Manifest `MANIFEST_REVERT_CI.sha256` verified OK locally and on the VM (3/3 files); local copies of `verdict_revert_ci.md` / `revert_ci_results.json` hash-match the VM originals.

Blocks (rule: first `post|5to25` block with known reverts, a small low-revert `post|5to25` block, the largest-revert-count `post|gt25` block):

| Block | Tier | (a) winners: status==1 and gas_usd == DB | (b) reverts known / broad (L2 gas) vs cache | (c) claim window B..B+2 |
|---|---|---|---|---|
| 53799563 | post, $5-$25 | 1/1 OK ($15.7474 = $15.7474) | 25 reverts; known 8 ($5.3084), broad 10 ($8.9031) in B; window known $9.4387 (n=34), broad $13.3369 (n=37) - exact match | OK: [B, B+1, B+2], no winning block inside |
| 58753102 | post, $5-$25 | 1/1 OK ($7.4338 = $7.4338) | 2 reverts; known 1 ($0.5989) in B; window known $0.6019 (n=2), broad $1.7187 (n=3) - exact match (B+1 shows broad > known via `>= $0.25` rule) | OK: [B, B+1, B+2] |
| 57502713 | post, >$25 | 4/4 OK (multi-winner block; $331.54, $28.53, $277.06, $92.30 all equal DB) | 101 reverts; known 4 ($0.2462), broad 6 ($1.2617) in B; window known $0.3064 (n=6), broad $1.3219 (n=8) - exact match | OK: [B, B+1, B+2] |

Additional link check (cache -> published JSON), recomputed with the independent code: stratum `known_w2` totals - `post|5to25` $732.5857, `post|gt25` $10,370.0796, `post|lt1` $507.4277 - all equal `revert_ci_results.json` `totals.known_w2`.

**Result: 3/3 blocks match on all of (a), (b), (c) (9/9 checks). Zero mismatches** (receipt counts equal header tx counts; L2 gas, `tx.to in K` and `broad` classification, and revert counts identical to the cache to 1e-9 USD).

Scope note: this verifies measurement plumbing only (receipts, gas pricing, classification, claim windows); it does not re-judge the verdict or the sampling.
