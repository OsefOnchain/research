# Base Post-Denim Verdict Report (Tests N1 & N2) — 2026-11-25 07:43 UTC

- **PREREG_BASE_POSTDENIM.md SHA-256:** `d1a2281857448a52491c21db68bc5142f1baa4380faf12269610b655cd4ee9ba` (verified match at runtime)
- **run_postdenim.py SHA-256:** `fc2f4a9d0cb32f22200adea8bd0dbcd5614223423d2f0f26b30d972e938a0810`
- **Denim Boundary (`B_DENIM`):** block `53,556,127` (`ts = 1793901601`, `2026-11-05 18:00:01 UTC`, `2.0s -> 0.2s` full blocks)
- **Window:** Pre-Denim `[50,413,327, 53,556,126]` (`72.75d`); Post-Denim `[53,556,127, 61,008,121]` (`17.25d`, monthly scale `1.7391x`)
- **DB Access:** strictly read-only (`mode=ro`) on `liq.sqlite` and `longtail.sqlite`; zero edits to prior screens.

---

## Headline Verdicts

| Test | Scope | Verdict | Key Metric | Gate / Reason |
|---|---|---|---|---|
| **N1 (Primary)** | `base/morpho` post-Denim `<$5` gas | **FAIL** | `80/139` (`57.6%`) at `delay>=2`; `$12,364/mo`; op Top-3 `91.5%` (n=80) | op_top3=91.5% >= 70% (n=80>=50) |
| **N2a (`base/morpho` `<$5`)** | Post-Denim `n=139` | **PASS** | Entrants `51/139` (`36.7%` ev) / `$791` (`10.1%` net) | entrants won 36.7% events / 10.1% net (>=15%) |
| **N2b (`base/morpho` all tiers)** | Post-Denim `n=660` | **PASS** | Entrants `338/660` (`51.2%` ev) / `$75,482` (`40.1%` net) | entrants won 51.2% events / 40.1% net (>=15%) |
| **N2c (Test 5 Base long-tail)** | Post-Denim `n=1` | **INCONCLUSIVE** | Entrants `1/1` (`100.0%` ev) / `$25` (`100.0%` net) | n_post=1 < 50 (R1/R3 underpowered) |

---

## Test N1: Post-Denim 200ms Block-Delay Distribution (`base/morpho`)

| Gas Tier | Post-Denim n | Resolved (Cov%) | Total Net ($ / $/mo) | Med / P75 / P90 Delay (blks) | `delay>=1` (%) | `delay>=2` (`>=400ms`) n (%) | `delay>=2` Net ($ / $/mo) | `delay>=2` Op Top-3 (n_ops) |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| `<$1` | 56 | 56 (100.0%) | $5,241 / $9,115 | 7 / 212 / 258 | 78.6% | 42 (75.0%) | $5,111 / $8,888 | 93.8% (13) |
| `$1-$5` | 83 | 83 (100.0%) | $2,583 / $4,492 | 0 / 3 / 6 | 47.0% | 38 (45.8%) | $1,998 / $3,476 | 92.7% (14) |
| `<$5 (PRIMARY)` | 139 | 139 (100.0%) | $7,824 / $13,608 | 2 / 7 / 212 | 59.7% | 80 (57.6%) | $7,109 / $12,364 | 91.5% (24) |
| `$5-$25` | 205 | 205 (100.0%) | $6,433 / $11,188 | 0 / 0 / 0 | 9.3% | 18 (8.8%) | $1,360 / $2,364 | 83.3% (10) |
| `<$25 (Max draft)` | 344 | 344 (100.0%) | $14,257 / $24,795 | 0 / 2 / 7 | 29.7% | 98 (28.5%) | $8,469 / $14,728 | 81.2% (30) |
| `>$25 (sample 50)` | 50/316 (samp) | 50 (100.0%) | $16,794 / $29,206 | 0 / 0 / 0 | 4.0% | 1 (2.0%) | $25 / $43 | 100.0% (1) |

- **Secondary N1 Transparency Benchmarks (non-gating):**
  - `<$1` alone: **PASS** (All gates met)
  - `<$25` combined (Max's draft scope): **FAIL** (share(delay>=2)=28.5% < 30%; op_top3=81.2% >= 70% (n=98>=50))
- **IRM `borrowRateView` fallbacks:** `0`

### N1 Block-Delay Histogram (200ms per block)

| Delay Bin | `<$1` n ($) | `$1-$5` n ($) | `<$5` n ($) | `$5-$25` n ($) | `>$25` n ($) |
|---|---:|---:|---:|---:|---:|
| `0 (0ms)` | 12 ($109) | 44 ($565) | 56 ($674) | 186 ($5,040) | 48 ($16,538) |
| `1 (200ms)` | 2 ($22) | 1 ($19) | 3 ($41) | 1 ($33) | 1 ($231) |
| `2 (400ms)` | 3 ($292) | 12 ($129) | 15 ($421) | 6 ($356) | 1 ($25) |
| `3-4 (0.6-0.8s)` | 6 ($3,605) | 10 ($112) | 16 ($3,718) | 9 ($378) | 0 ($0) |
| `5-9 (1.0-1.8s)` | 9 ($315) | 13 ($1,672) | 22 ($1,988) | 2 ($612) | 0 ($0) |
| `10-24 (2.0-4.8s)` | 0 ($0) | 0 ($0) | 0 ($0) | 0 ($0) | 0 ($0) |
| `25-49 (5.0-9.8s)` | 0 ($0) | 0 ($0) | 0 ($0) | 0 ($0) | 0 ($0) |
| `50-149 (10-30s)` | 5 ($536) | 1 ($16) | 6 ($551) | 0 ($0) | 0 ($0) |
| `>=150 (>=30s)` | 19 ($362) | 2 ($69) | 21 ($432) | 1 ($14) | 0 ($0) |

### N1 Trigger Breakdown & Top Morpho Markets (`<$5` Primary Slice)

- **Triggers (`<$5`):** `oracle_drop`=137, `censored_gt_5000`=1, `state_change`=1
- **Top Morpho markets (`<$5`):** `cbXRP/USDC` (40 txs, $4,702), `cbBTC/USDC` (48 txs, $2,303), `cbDOGE/USDC` (8 txs, $326), `cbETH/USDC` (22 txs, $325), `WETH/USDC` (13 txs, $97), `weETH/WETH` (1 txs, $15), `cbADA/USDC` (2 txs, $14), `cbZEC/USDC` (1 txs, $13)
- **Top operators in `<$5` `delay>=2` slice:** `0x08ac8991…` ($4,060), `0x025c5f5b…` ($1,935), `0x7098ea96…` ($510), `0x7ea012de…` ($158), `0x07a89ce5…` ($81)

### N1 5-Transaction Exact HF Spot-Check

| Tx | Block | Market (LLTV) | Gas / Net | Delay (blks) | Trigger | `HF(B_first-1)` | `HF(B_first)` | `oracle.price()` Transition |
|---|---:|---|---:|---:|---|---:|---:|---|
| `0x168bb4b099…` | 55082085 | `cbETH/USDC` (0.770) | $2.74 / $5.1 | **0** | `oracle_drop` | 1.000164 | in-block | `2406447954000000000000000000 -> 2402769402980000000000000000` |
| `0x5b4f2850ee…` | 54922849 | `cbETH/USDC` (0.770) | $0.41 / $9.1 | **1** | `oracle_drop` | 1.006536 | 0.996467 | `2473192331020000000000000000 -> 2448451205980000000000000000` |
| `0xc5b8744e6f…` | 54923104 | `WETH/USDC` (0.860) | $4.57 / $11.4 | **2** | `oracle_drop` | 1.025811 | 0.997155 | `2140848364467484019912026559 -> 2081044542209382349989019948` |
| `0xdc48705a58…` | 56699202 | `cbBTC/USDC` (0.860) | $4.19 / $9.2 | **3** | `oracle_drop` | 1.001138 | 0.996698 | `709957000000000000000000000000000000000 -> 706808364587400000000000000000000000000` |
| `0x6b447b939f…` | 54923178 | `cbXRP/USDC` (0.625) | $0.02 / $8.5 | **239** | `oracle_drop` | 1.003338 | 0.985328 | `1118250000000000000000000000000000000 -> 1098177800000000000000000000000000000` |

---

## Test N2: Pre-Denim vs. Post-Denim Operator Turnover on Base

- **Contract & Deployer Resolution:** `226` contracts (`207` direct CREATE, `3` factory log, `16` unresolved factory), `0` EOAs, `2` EIP-7702 EOAs.
- **Shared factories flagged & excluded from merging (`> 20` contracts or keyless):** `[]`

| Sub-test | Pre n ($ / Ops / Top-3) | Post n ($ / Ops / Top-3) | Post-Denim Entrant Ops | Entrant Events (%) | Entrant Net ($ / %) | Post-Created Contracts (All / New-Op Net%) | Cross-Proto Reclass | Verdict |
|---|---|---|---:|---:|---:|---|---:|---|
| N2a: `base/morpho` `<$5` (GATED) | 383 ($36,999 / 57 / 59%) | 139 ($7,824 / 41 / 83%) | 24 | 51/139 (36.7%) | $791 (10.1%) | 8.0% / 5.1% | 4 | **PASS** |
| N2b: `base/morpho` all (GATED) | 616 ($183,573 / 74 / 49%) | 660 ($188,075 / 86 / 36%) | 53 | 338/660 (51.2%) | $75,482 (40.1%) | 61.3% / 36.5% | 6 | **PASS** |
| N2c: Test 5 Base long-tail (GATED) | 22 ($1,471 / 13 / 88%) | 1 ($25 / 1 / 100%) | 1 | 1/1 (100.0%) | $25 (100.0%) | 0.0% / 0.0% | 0 | **INCONCLUSIVE** |
| Ctx: `base/morpho` `<$1` | 249 ($30,204 / 41 / 70%) | 56 ($5,241 / 19 / 91%) | 11 | 20/56 (35.7%) | $374 (7.1%) | 4.7% / 4.3% | 2 | **PASS** |
| Ctx: `base/morpho` `<$25` | 511 ($57,636 / 66 / 46%) | 344 ($14,257 / 67 / 51%) | 42 | 153/344 (44.5%) | $3,332 (23.4%) | 19.0% / 9.7% | 5 | **PASS** |
| Ctx: Test 5 Base all arbs | 24 ($1,720 / 15 / 81%) | 1 ($25 / 1 / 100%) | 1 | 1/1 (100.0%) | $25 (100.0%) | 0.0% / 0.0% | 0 | **INCONCLUSIVE** |

### Top Post-Denim Operators: `base/morpho` `<$5`

| Operator Cluster | Post Txs | Post Net ($) | Share | Entrant? | Post-Created Contract? | Cluster Addrs | Earliest Block |
|---|---:|---:|---:|---|---|---:|---:|
| `0x08ac8991b3…` | 24 | $4,060 | 51.9% | no | no | 38 | 50,483,152 |
| `0x025c5f5b36…` | 18 | $1,935 | 24.7% | no | no | 47 | 51,354,208 |
| `0x7098ea9621…` | 2 | $510 | 6.5% | no | no | 5 | 50,534,668 |
| `0x7ea012de84…` | 1 | $158 | 2.0% | YES | YES | 2 | 54,923,114 |
| `0x074c3b1810…` | 7 | $148 | 1.9% | YES | YES | 12 | 54,922,701 |
| `0x091e7dd353…` | 11 | $130 | 1.7% | no | YES | 13 | 53,069,199 |
| `0x07a89ce566…` | 7 | $81 | 1.0% | YES | YES | 6 | 54,922,702 |
| `0x00e04c4d1d…` | 5 | $71 | 0.9% | no | no | 9 | 53,485,941 |

### Top Post-Denim Operators: `base/morpho` All Tiers

| Operator Cluster | Post Txs | Post Net ($) | Share | Entrant? | Post-Created Contract? | Cluster Addrs | Earliest Block |
|---|---:|---:|---:|---|---|---:|---:|
| `0x0f7fa49f82…` | 1 | $28,567 | 15.2% | no | no | 2 | 53,485,941 |
| `0x00befef6df…` | 22 | $20,279 | 10.8% | no | YES | 19 | 53,032,824 |
| `0x4b0da80719…` | 6 | $19,447 | 10.3% | YES | YES | 4 | 60,207,789 |
| `0x03b38abaf0…` | 29 | $17,615 | 9.4% | no | YES | 33 | 52,620,815 |
| `0x2f1367d368…` | 5 | $14,605 | 7.8% | YES | YES | 5 | 57,496,604 |
| `0x33814e4f91…` | 25 | $8,925 | 4.7% | no | YES | 20 | 53,032,839 |
| `0x130bc2f5ff…` | 17 | $8,229 | 4.4% | YES | YES | 13 | 55,160,612 |
| `0x11d0137bd8…` | 5 | $6,881 | 3.7% | no | YES | 15 | 52,620,814 |
