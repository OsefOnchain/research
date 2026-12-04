# Base Post-Denim Historical DEX Unwind Profitability Audit (`B_first` vs `B_first + 1` vs `B_win - 1`)

- **Date:** 2026-11-25 UTC
- **Scope:** Strictly read-only `$0` historical DEX unwind check on Base post-Denim `<$5`-gas `delay >= 2` Morpho liquidations (testing Bear vs. Bull hypothesis before designing `N4`).
- **Audit Script:** `postdenim_base/unwind_check.py` (SHA-256: `4b3dc2b798db1420bc347c37249eb5b168d3cc6b08f443e8f8d0ae0679f89575`)
- **Archive RPC Calls:** `3,048` calls on Base mainnet archive RPCs (`QuoterV2` cross-check: `102` quotes, median error **`0.000000 bps`**, max error **`0.000000 bps`**).
- **Guardrails Verified:** Strictly read-only (`mode=ro` on `liq.sqlite`); zero wallets/keys/txs; zero edits to any frozen file or `cexdex_screen/`.

---

## 1. Executive Verdict: Split Two-Regime Result (Bear Case Kills `63.8%` of Sample Dollars; Bull Case Survives on `36.2%` With a `cbBTC` PGA Caveat)

The N1 headline `<$5`-gas `delay >= 2` slice (`80` txs, `$7,109.14` in `17.25d` = **`$12,364/mo`**) is heavily concentrated in just **3 crash clusters** (`96.6%` of all dollars): `cbXRP/USDC` at `b_first=54922939` (`30` txs, `$4,579.12`), `cbBTC/USDC` at `b_first=60217546` (`19` txs, `$1,995.45`), and `cbDOGE/USDC` at `b_first=54923112` (`3` txs, `$291.87`), with all other `18` episodes combined totaling `$242.70` (`3.4%`). Our primary 25-tx sample (`Top 15` in `2–9` blks + `Top 10` in `>= 10` blks) covers **`$6,402.66` (`90.1%`)** of the entire `$7,109.14` slice.

### Headline Findings

1. **Bear Case Confirmed & Worse Than Expected on `cbXRP/USDC` (`63.8%` of Primary-25 Dollars = `$4,087.31` UNCAPTURABLE on Public Base DEXs):**
   - **Tx #1 (`0xf20af899…`, `cbXRP/USDC`, `delay=3`, `$3,576.86` — `50.3%` of ALL `$7,109` in `N1`!) was NOT a public DEX unwind.** Its receipt contains **zero DEX `Swap` events**. Operator `0x87a67c80` swapped `30,530.30 cbXRP -> 33,333.00 USDC` (`$1.0918/cbXRP`, only `0.58%` below Morpho's `$1.0982` oracle) directly against private inventory/CEX-arb vault **`0x3af37c57…`** (owned by `0x7680dd0d…`, holding `$139,890 USDC` + `39,355 cbXRP` pre-tx). On **all public Base DEXs combined** (optimal 10-chunk split across UniV3 1%, AeroD `WETH/cbXRP`, and CL `cbXRP/cbBTC`), unwinding `30,530 cbXRP` loses **`-$10,723.36` at `B_first`**, **`-$8,899.41` at `B_first + 1`**, and **`-$9,262.63` at `B_win - 1`**.
   - **Tx #16 (`0x058cffe9…`, `delay=136`, `$493.36` — `50.2%` of the entire `>= 10` blk bin) & Tx #24 (`0x84dbb1dc…`, `delay=309`, `$17.09`) were Off-Chain RFQ Hybrids.** Bot `0x7e6aa1d7` routed `cbXRP -> VIRTUAL` via KyberSwap MetaAggregationRouterV2 (`0x6131b5fa`) against Gnosis Safe RFQ/PMM wallet **`0x7c4c7ac3…`**, then swapped `VIRTUAL -> WETH -> USDC` on-chain. On public Base DEXs alone, Tx #16 loses **`-$739.85` / `-$153.46` / `-$496.71`** and Tx #24 loses **`-$706.75` / `-$155.76` / `-$589.24`**.
   - **The Entire `>= 10` Block Bin (`0/10` profitable at `B_first`) Is a `cbXRP` Liquidity-Refill Queue, Not Sleeping Bots.** At `B_first = 54922939`, massive same-block `delay=0` liquidations (`gas = $52–$245`) smashed every live public `cbXRP` DEX pool down to breakeven (`$0.973–$0.978` vs. `$0.9746` breakeven), leaving **0/10** profitable at `B_first`. By `B_first + 1 = 54922940` (`200ms` later), CEX–DEX arbers refilled `0xb90fe999` (`WETH/cbXRP`) to `$1.022`, making `8/10` smaller txs (`$15–$63`, `$300.79` total) *individually* profitable (`+$33` to `+$68`) — **but** our cumulative capacity curve proves ALL public `cbXRP` pools combined could absorb at most **`~5,000 cbXRP` (`~$4,873` debt, `+$65` total wave profit)** before marginal profit turned negative (`7,500 cbXRP = -$116.83`). With `30` `cbXRP` positions (`>70,000 cbXRP`) liquidatable at once, bots had to wait 27–62 seconds (`135–309` blks) for repeated CEX–DEX arb refills to clear the queue.
2. **Bull Case Confirmed on `cbBTC/USDC` + `cbDOGE/USDC` + Supplementary Markets (`14/15` in `2–9` blks = `$2,014.57`, plus `6/6` supplementary = `$92.13`), WITH a Critical `cbBTC` PGA Caveat:**
   - **`cbDOGE/USDC` (`b_first=54923112`, Txs #4 & #7, `delay=2`, `$283.25`):** **Pure Bull Case.** Profitable on public DEXs at both `B_first` (`+$176.81`, `+$126.63`) and `B_first + 1` (`+$166.80`, `+$117.31`) at `<$1` gas with zero high-gas PGA spike.
   - **Supplementary `cbETH/USDC`, `WETH/USDC`, and Non-`60217546` `cbBTC/USDC` (`6/6` txs, `$92.13`):** **Pure Bull Case.** All 6 were multi-position batched liquidations (`4–16` Morpho positions/tx) and **6/6 (`100%`)** were identically profitable (`>= $9.26`, `0.00%–0.06%` spot drift) at `B_first`, `B_first + 1`, and `B_win - 1`. Total pool across all 18 small episodes outside the 3 main crashes is only `$242.70` (`~$422/mo`).
   - **`cbBTC/USDC` (`b_first=60217546`, Txs #2, #3, #5, #6, #8–#15, `12` txs = `$1,731.32`, `delay=6–9`):** **DEX Liquidity Was Deep & Profitable (`12/12` pass at `B_first` AND `B_first + 1` via Best-Public-DEX!), BUT Delayed by PGA Competition + `UniV3_500` Dip.** Base public `cbBTC` DEXs could absorb `3.0 cbBTC` (`$161k` debt) for `+$3,854` gross at `B_first` and `+$1,178` gross at `B_first + 1`. However, `0xcee74050` was **NOT** running a slow `1.2s` polling loop: blocks `60217546–60217551` (`delay=0..5`) saw **30+ high-gas liquidations (`gas = $29–$990`, up to `$2,222` net)** — including `0xcee74050` itself landing at `delay=3` (`60217549`) paying `$5.37–$7.58` gas! Those `delay=0..1` liquidations temporarily smashed `UniV3_500` (`0xfbb6eed8`) from `$56,062` to `$53,621` at `B_first + 1` (`60217547`), making `5/12` same-route `UniV3_500`-only quotes slightly negative (`-$3` to `-$17`) at `B_first + 1`, while smart multi-pool routing (`PCS_100 + UniV3_3000 + WETH-hop`) remained `+$137–$540` profitable. Once the PGA gas spike subsided at `delay=6` (`60217552`), `0xcee74050` swept the remaining `12` positions at `$0.87–$2.46` gas.

### Summary Scorecard (`Same-Route` vs. `Best-Public-DEX`)

| Cohort | n (DEX / Non-AMM) | Actual Net ($) | Same-Route `>= $5` at `B_first` | Same-Route `>= $5` at `B_first+1` | Best-Public-DEX `>= $5 & >= 70%` at `B_first` | Best-Public-DEX `>= $5 & >= 70%` at `B_first+1` |
|---|---:|---:|---:|---:|---:|---:|
| **Primary 25 (All)** | 25 (22 DEX / 3 Non-AMM) | $6,402.66 | 14/25 ($2,015, 31.5%) | 15/25 ($1,336, 20.9%) | 14/25 ($2,015, 31.5%) | 22/25 ($2,315, 36.2%) |
| Primary `2–9` blks (Top 15) | 15 (14 DEX / 1 Non-AMM) | $5,591.42 | 14/15 ($2,015, 36.0%) | 9/15 ($1,096, 19.6%) | 14/15 ($2,015, 36.0%) | 14/15 ($2,015, 36.0%) |
| Primary `>= 10` blks (Top 10) | 10 (8 DEX / 2 Non-AMM) | $811.23 | 0/10 ($0, 0.0%) | 6/10 ($239, 29.5%) | 0/10 ($0, 0.0%) | 8/10 ($301, 37.1%) |
| Supplementary (`cbETH`/`WETH`/other `cbBTC`) | 6 (6 DEX / 0 Non-AMM) | $92.13 | 6/6 ($92, 100.0%) | 6/6 ($92, 100.0%) | 6/6 ($92, 100.0%) | 6/6 ($92, 100.0%) |

### Re-Estimated Public-DEX Addressable TAM (`<$5`-Gas `delay >= 2` Base Morpho)

| Component of N1 `$7,109` (`$12,364/mo`) Slice | 17.25d Net ($) | Annualized ($/mo) | Share | Public-DEX Unwind Verdict |
|---|---:|---:|---:|---|
| Non-AMM Private Vault (Tx #1 `0x3af37c57`, `cbXRP`) | $3,576.86 | $6,221/mo | 50.3% | **UNCAPTURABLE** (`-$8.9k` to `-$10.7k` on public DEXs) |
| Off-Chain Kyber RFQ Hybrid (Txs #16 & #24 `0x7c4c7ac3`, `cbXRP`) | $510.45 | $888/mo | 7.2% | **UNCAPTURABLE** (`-$153` to `-$740` on public DEXs) |
| `cbBTC/USDC` `60217546` Crash Wave (`19` txs) | $1,995.45 | $3,470/mo | 28.1% | **DEX-PROFITABLE**, but blocks `0–5` had `$29–$990` PGA gas competition |
| Remaining Small `cbXRP/USDC` Queue (`27` txs) | $491.81 | $855/mo | 6.9% | **LIQUIDITY-CAPPED** (`~$65`/wave ceiling; `0/10` at `B_first`, queue refills at `B_first+1..309`) |
| `cbDOGE/USDC` `54923112` (`3` txs) | $291.87 | $508/mo | 4.1% | **PURE BULL** (profitable at `B_first` & `B_first+1`, `<$1` gas) |
| All Other 18 Episodes (`cbETH`/`WETH`/`cbBTC`, `28` txs) | $242.70 | $422/mo | 3.4% | **PURE BULL** (`6/6` batched txs profitable at `B_first` & `B_first+1`) |
| **Total Public-DEX-Unwindable Ceiling (excl. Vault/RFQ)** | **$3,021.83** | **$5,255/mo** | **42.5%** | **Down `57.5%` from `$12,364/mo` headline; `~$1,000–$1,800/mo` without winning `cbBTC` PGAs** |

---

## 2. Calibration, Methodology & Forensic Verification

- **State Timing Convention:** On EVM chains, `eth_call` at block `B` evaluates state at the **end of block `B`** (= **top of block `B + 1`**). Therefore:
  - `B_first` = state immediately after the oracle update landed (what a `newHeads` bot sees when targeting `B_first + 1`).
  - `B_first + 1` = state `200ms` later (what a bot targeting `B_first + 2` sees).
  - `B_win - 1` = state immediately before the winning block `B_win` (calibration benchmark against the winning tx's actual receipt `amountOut`).
- **Bit-Exact Multi-Tick Quoter Verification:** Because Base liquidators route across 5 distinct CL factories (`UniV3 0x33128a…`, `AeroCL v1 0x5e7bb1…`, `PCSv3 0x0bfbcf…`, dynamic-fee Slipstream `0xf8f2eb49…` and `0x9cb22058…`) plus `UniV4 PoolManager 0x498581ff…`, `unwind_check.py` implements exact Solidity-equivalent V3 `SwapMath`/`SqrtPriceMath`/`TickMath` reading historical `slot0()`, `liquidity()`, dynamic `fee()`, `tickBitmap()`, and `ticks()` at block `blk` (plus `UniV4 StateView 0xa3c0c9b6…` for Tx #4). Across **102 direct cross-checks** against on-chain `UniV3 QuoterV2` (`0x3d4e44Eb…`) and `AeroCL QuoterV2` (`0x254cF9E1…`), median discrepancy is **`0.000000 bps`** and max discrepancy is **`0.000000 bps`**.
- **Receipt Calibration at `B_win - 1`:**
  - **Isolated single-tx blocks calibrate to `0.00 bps`:** Tx #4 `cbDOGE` (`+0.00 bp`, `$158.81` vs `$158.81`), Tx #8 `cbBTC` (`+0.00 bp`, `$121.68` vs `$121.68`), Tx #19 `cbXRP` (`-0.10 bp`, `$50.76` vs `$50.79`, WETH-retained profit), Tx #20 `cbXRP` (`+0.00 bp`, `$45.76` vs `$45.76`), Tx #23 `cbXRP` (`-0.02 bp`, `$17.56` vs `$17.56`), Tx #25 `cbXRP` (`-0.00 bp`, `$16.34` vs `$16.34`), and all 6 supplementary batched txs (`-9.26` to `+5.46 bp`).
  - **Multi-tx crash blocks show exact expected intra-block ordering:** In block `60217552` (Txs #2, #3, #5, #12 at `txIdx = 76, 101, 103, 106`), earlier liquidations progressively pushed `UniV3_500` (`0xfbb6eed8`) down within the block, causing monotonic `B_win - 1` diffs of `+19 -> +55 -> +119 -> +190 bp`. Conversely, in block `60217553` (`txIdx = 85, 92, 95, 101, 154`) and blocks `54923074` / `54923177` (Txs #22, #18), a top-of-block CEX–DEX arb lifted the pool *before* the liquidation landed in the same block (confirmed by `after_tick < pre_tick` in the receipt `Swap` log while selling `cbXRP`), explaining negative `B_win - 1` diffs (`-149` to `-498 bp`).
- **Forensic Exclusion of Phantom Pool `0xa6da283c`:** Factory scanning initially surfaced `AeroCL v1 cbXRP/WETH ts=2000` (`0xa6da283c…`), whose `slot0` appeared stale at `$1.097` at `blk=54922939`. Direct on-chain verification via `AeroCL QuoterV2` (`0x254cF9E1…`) on `mainnet.base.org` confirmed `0xa6da283c` **reverts (`execution reverted`) even for `10 cbXRP`** and had `0` swap events in `54922935..54922960` — zero bots used it. Excluding it ensures `Best-Public-DEX` quotes reflect strictly swappable, receipt-verified Base pools.

---

## 3. Primary 25-Transaction Verified Unwind Table

### 3A. Top 15 by `net_usd` in `2–9` Block (`0.4s–1.8s`) Bin

| # | Tx | Block (`txIdx`) | `B_first` (Delay) | Market | Actual Net / Gross | Route Kind & Bot Route | Same `B_first` | Same `B_first+1` | Same `B_win-1` | Best-DEX `B_first` | Best-DEX `B_first+1` | Best-DEX `B_win-1` | Cal (`B_win-1` bp) | Spot `Bf->Pre` |
|---:|---|---:|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `0xf20af8991b…` | 54922942 (`85`) | 54922939 (`3`) | `cbXRP/USDC` | $3,576.86 / $3,577.17 | `NON_AMM_VAULT`: Direct private vault 0x3af37c57 (no DEX Swap) | NON-AMM | NON-AMM | NON-AMM | -$10,723.36 | -$8,899.41 | -$9,262.63 | n/a | +3.77% |
| 2 | `0x5098742642…` | 60217552 (`76`) | 60217546 (`6`) | `cbBTC/USDC` | $462.46 / $464.92 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) -> cbBTC->WETH(U3:... | $281.70 | -$17.22 | $497.42 | $662.74 | $539.99 | $509.13 | +19.32 | +0.21% |
| 3 | `0xa5e3a143ab…` | 60217552 (`101`) | 60217546 (`6`) | `cbBTC/USDC` | $220.58 / $222.51 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) -> cbBTC->MENTE(U3... | $293.74 | $44.56 | $278.03 | $412.48 | $378.04 | $317.23 | +54.60 | +0.21% |
| 4 | `0x3901887e60…` | 54923114 (`9`) | 54923112 (`2`) | `cbDOGE/USDC` | $158.11 / $158.81 | `DEX_EXACT`: cbDOGE->cbBTC(U4:0xe0bd16) -> cbBTC->USDC(U... | $176.81 | $158.81 | $158.81 | $176.81 | $166.80 | $166.80 | +0.00 | +1.35% |
| 5 | `0x9fade27527…` | 60217552 (`103`) | 60217546 (`6`) | `cbBTC/USDC` | $155.18 / $156.96 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) -> cbBTC->MENTE(U3... | $291.59 | $44.52 | $276.00 | $409.30 | $375.66 | $314.78 | +118.77 | +0.21% |
| 6 | `0x72dde03ed3…` | 60217553 (`85`) | 60217546 (`7`) | `cbBTC/USDC` | $148.02 / $149.43 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) | $143.37 | -$8.35 | $54.09 | $211.57 | $208.56 | $162.44 | -187.28 | -1.68% |
| 7 | `0xf10317faf2…` | 54923114 (`21`) | 54923112 (`2`) | `cbDOGE/USDC` | $125.14 / $125.29 | `DEX_EXACT`: cbDOGE->cbBTC(Aero1:0x363d16) -> cbBTC->USD... | $78.94 | $102.66 | $102.66 | $126.63 | $117.31 | $117.31 | -189.98 | +1.35% |
| 8 | `0x9477d3675d…` | 60217555 (`42`) | 60217546 (`9`) | `cbBTC/USDC` | $120.54 / $121.68 | `DEX_EXACT`: cbBTC->WETH(PCS3:0xc211e1) -> WETH->USDC(U3... | $38.24 | $29.53 | $121.68 | $155.89 | $155.32 | $121.68 | +0.00 | +0.25% |
| 9 | `0x4b29e99bb8…` | 60217553 (`92`) | 60217546 (`7`) | `cbBTC/USDC` | $117.46 / $118.62 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) | $119.16 | -$5.72 | $45.79 | $176.81 | $175.57 | $134.77 | -173.02 | -1.68% |
| 10 | `0x819add3ec8…` | 60217553 (`95`) | 60217546 (`7`) | `cbBTC/USDC` | $107.38 / $108.48 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) | $113.40 | -$5.18 | $43.76 | $168.54 | $167.59 | $128.20 | -161.89 | -1.68% |
| 11 | `0xaa323c298b…` | 60217552 (`113`) | 60217546 (`6`) | `cbBTC/USDC` | $93.63 / $94.93 | `DEX_EXACT`: cbBTC->USDC(PCS3:0xb94b22) -> cbBTC->USDC(U... | $150.37 | $118.17 | $35.93 | $154.10 | $153.59 | $116.94 | -162.30 | +0.21% |
| 12 | `0x67de9bf8cb…` | 60217552 (`106`) | 60217546 (`6`) | `cbBTC/USDC` | $85.35 / $87.13 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) -> cbBTC->MENTE(U3... | $291.16 | $44.51 | $275.59 | $408.67 | $375.18 | $314.29 | +189.66 | +0.21% |
| 13 | `0x43f6382ce4…` | 60217553 (`101`) | 60217546 (`7`) | `cbBTC/USDC` | $82.99 / $83.89 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) | $91.61 | -$3.35 | $35.92 | $137.08 | $136.89 | $103.41 | -149.23 | -1.68% |
| 14 | `0xe9a4287264…` | 60217552 (`128`) | 60217546 (`6`) | `cbBTC/USDC` | $68.89 / $70.89 | `DEX_EXACT`: cbBTC->USDC(PCS3:0xb94b22) -> cbBTC->USDC(U... | $134.34 | $105.75 | $34.94 | $137.74 | $137.54 | $104.31 | -111.71 | +0.21% |
| 15 | `0x4e47ec1545…` | 60217553 (`154`) | 60217546 (`7`) | `cbBTC/USDC` | $68.83 / $69.69 | `DEX_EXACT`: cbBTC->USDC(U3:0xfbb6ee) -> cbBTC->MENTE(U3... | $134.72 | $29.26 | -$7.07 | $186.82 | $185.21 | $142.75 | -174.24 | -1.68% |

### 3B. Top 10 by `net_usd` in `>= 10` Block (`>= 2s`) Bin

| # | Tx | Block (`txIdx`) | `B_first` (Delay) | Market | Actual Net / Gross | Route Kind & Bot Route | Same `B_first` | Same `B_first+1` | Same `B_win-1` | Best-DEX `B_first` | Best-DEX `B_first+1` | Best-DEX `B_win-1` | Cal (`B_win-1` bp) | Spot `Bf->Pre` |
|---:|---|---:|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | `0x058cffe93a…` | 54923075 (`269`) | 54922939 (`136`) | `cbXRP/USDC` | $493.36 / $499.86 | `RFQ_HYBRID`: Off-chain RFQ 0x7c4c7ac3 + DEX[VIRTUAL->WET... | NON-AMM | NON-AMM | NON-AMM | -$739.85 | -$153.46 | -$496.71 | n/a | +1.19% |
| 17 | `0x2d8e7a3039…` | 54923175 (`4`) | 54922939 (`236`) | `cbXRP/USDC` | $63.32 / $62.16 *(WETH)* | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> WETH->USDC(U... | -$110.48 | $59.70 | $43.36 | -$42.09 | $61.69 | $49.00 | -84.77 | +3.75% |
| 18 | `0x878d88fad1…` | 54923177 (`39`) | 54922939 (`238`) | `cbXRP/USDC` | $61.54 / $65.79 | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> cbXRP->USDC(... | -$29.40 | $54.12 | -$26.92 | -$27.97 | $56.31 | -$19.14 | -498.21 | +0.42% |
| 19 | `0x86c9ef1f5e…` | 54923128 (`7`) | 54922939 (`189`) | `cbXRP/USDC` | $52.22 / $50.79 *(WETH)* | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> WETH->USDC(P... | -$148.20 | $61.16 | $50.76 | -$49.81 | $63.89 | $56.48 | -0.10 | +4.05% |
| 20 | `0x794ea115f0…` | 54923204 (`18`) | 54922939 (`265`) | `cbXRP/USDC` | $45.64 / $45.76 | `DEX_EXACT`: cbXRP->cbBTC(CLD2:0x63e2f4) -> cbBTC->USDC(... | -$2,053.97 | -$1,467.11 | $45.76 | -$37.77 | $60.45 | $66.18 | +0.00 | +4.52% |
| 21 | `0xb3d5e298d3…` | 54923151 (`24`) | 54922939 (`212`) | `cbXRP/USDC` | $23.83 / $23.99 *(WETH)* | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> WETH->USDC(P... | -$301.71 | $61.43 | $67.92 | -$74.31 | $68.47 | $78.85 | +158.37 | +4.65% |
| 22 | `0x0aa7faf3ca…` | 54923074 (`37`) | 54922939 (`135`) | `cbXRP/USDC` | $21.29 / $21.39 | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> WETH->cbBTC(... | -$32.65 | $37.24 | -$31.29 | -$17.08 | $48.96 | -$13.37 | -367.99 | -0.08% |
| 23 | `0x530751f413…` | 54923179 (`9`) | 54922939 (`240`) | `cbXRP/USDC` | $17.28 / $17.56 *(WETH)* | `DEX_EXACT`: cbXRP->WETH(AeroD:0xb90fe9) -> WETH->USDC(P... | -$41.20 | $54.10 | $17.56 | -$24.35 | $54.11 | $18.50 | -0.02 | +2.30% |
| 24 | `0x84dbb1dcea…` | 54923248 (`99`) | 54922939 (`309`) | `cbXRP/USDC` | $17.09 / $25.86 | `RFQ_HYBRID`: Off-chain RFQ 0x7c4c7ac3 + DEX[VIRTUAL->WET... | NON-AMM | NON-AMM | NON-AMM | -$706.75 | -$155.76 | -$589.24 | n/a | +0.70% |
| 25 | `0x08757d1e4d…` | 54923151 (`6`) | 54922939 (`212`) | `cbXRP/USDC` | $15.66 / $16.34 | `DEX_EXACT`: cbXRP->USDC(U3:0x3733cb) | -$23.52 | $4.86 | $16.34 | -$5.18 | $33.36 | $35.32 | -0.00 | +4.65% |

> **Note on `*(WETH)*` rows (Txs #17, #19, #21, #23):** Operator `0x87a67c80` swapped `cbXRP -> WETH` on `0xb90fe999`, converted only the exact Morpho `repaid` amount from `WETH -> USDC`, and retained the surplus profit in `WETH`. `Actual Gross` includes `leftover_weth * eth_px`, bringing isolated-tx calibration (`#19`, `#23`) to `-0.10 bp` and `-0.02 bp`.

---

## 4. Supplementary Market-Coverage Check (`cbETH/USDC`, `WETH/USDC`, Non-`60217546` `cbBTC/USDC`)

Because strict Top-15 selection in `2–9` blks is dominated by `cbBTC/USDC` (`60217546`), `cbDOGE/USDC` (`54923112`), and Tx #1 `cbXRP/USDC`, we also audited the top 2 `cbETH/USDC`, top 2 `WETH/USDC`, and top 2 non-`60217546` `cbBTC/USDC` txs in `2–9` blks. All 6 were batched multi-position txs (`4–16` Morpho liquidations/tx) and **6/6 (`100%`)** were cleanly profitable at `B_first` and `B_first + 1` with virtually zero DEX price movement (`-0.03%` to `+0.06%`):

| # | Tx | Block (`txIdx`) | `B_first` (Delay) | Market (`n_liqs`) | Actual Net / Gross | Bot Route | Same `B_first` | Same `B_first+1` | Same `B_win-1` | Best-DEX `B_first` | Cal (`B_win-1` bp) | Spot `Bf->Pre` |
|---:|---|---:|---:|---|---:|---|---:|---:|---:|---:|---:|---:|
| 26 | `0x9c31f7d596…` | 54922999 (`21`) | 54922997 (`2`) | `cbETH/USDC` (`8`) | $27.94 / $32.38 | cbETH->cbBTC(CLD2:0x5e3c50) -> cbBTC->USD... | $32.05 | $32.05 | $32.05 | $32.05 | -9.26 | +0.02% |
| 27 | `0x656f2c436a…` | 54922999 (`53`) | 54922997 (`2`) | `cbETH/USDC` (`8`) | $9.02 / $10.36 | cbETH->cbBTC(CLD2:0x5e3c50) -> cbBTC->USD... | $10.30 | $10.30 | $10.30 | $10.30 | -5.93 | +0.02% |
| 28 | `0xc5b8744e6f…` | 54923104 (`45`) | 54923102 (`2`) | `WETH/USDC` (`11`) | $11.42 / $15.98 | WETH->USDC(PCS3:0x72ab38) | $16.07 | $16.06 | $16.06 | $16.07 | +3.74 | -0.03% |
| 29 | `0xf7a9a45043…` | 54923105 (`16`) | 54923102 (`3`) | `WETH/USDC` (`4`) | $8.03 / $9.24 | WETH->USDC(U3:0xb4cb80) | $9.26 | $9.26 | $9.24 | $9.26 | +0.00 | +0.00% |
| 30 | `0xe4d05e8f2a…` | 56524651 (`7`) | 56524649 (`2`) | `cbBTC/USDC` (`16`) | $22.75 / $26.47 | cbBTC->USDC(PCS3:0xb94b22) | $26.52 | $26.52 | $26.52 | $26.55 | +0.73 | +0.00% |
| 31 | `0x466ffbbf17…` | 54922808 (`22`) | 54922805 (`3`) | `cbBTC/USDC` (`5`) | $12.97 / $14.31 | cbBTC->WETH(U3:0x7aea2e) -> WETH->USDC(U3... | $14.36 | $14.51 | $14.51 | $15.13 | +5.46 | +0.06% |

---

## 5. Cumulative Single-Wave Public DEX Capacity Curves (`cbXRP` vs. `cbBTC`)

Testing individual small txs in isolation can mask aggregate liquidity exhaustion when `20–30` borrowers go liquidatable in the same block. Below is the exact single-wave public DEX unwind PnL across **all verified public Base pools combined** (10-chunk optimal split) at Morpho liquidation breakeven:

### `cbXRP/USDC` Wave (`b_first = 54922939`, Oracle `$1.0982`, Breakeven `$0.9746/cbXRP`, Queue `>70,000 cbXRP`)

| Cumulative Size | Repaid Debt | `B_first` (`54922939`) | `B_first + 1` (`54922940`) | `B_first + 2` (`54922941`) |
|---|---:|---:|---:|---:|
| `1,000 cbXRP` | $975 | -$7.58 | $37.78 | $30.56 |
| `2,500 cbXRP` | $2,437 | -$54.65 | $65.07 | $54.87 |
| `5,000 cbXRP` | $4,873 | -$281.09 | $61.81 | $40.98 |
| `7,500 cbXRP` | $7,310 | -$684.81 | -$116.83 | -$162.35 |
| `10,000 cbXRP` | $9,746 | -$1,290.89 | -$463.96 | -$533.89 |
| `15,000 cbXRP` | $14,619 | -$2,977.68 | -$1,698.61 | -$1,756.24 |
| `30,530 cbXRP` | $29,755 | -$10,723.11 | -$8,899.16 | -$9,262.38 |

### `cbBTC/USDC` Wave (`b_first = 60217546`, Oracle `$55,944.17`, Breakeven `$53,594.52/cbBTC`)

| Cumulative Size | Repaid Debt | `B_first` (`60217546`) | `B_first + 1` (`60217547`) | `B_win - 1` (`60217551`) |
|---|---:|---:|---:|---:|
| `0.1 cbBTC` | $5,359 | $228.57 | $224.32 | $174.68 |
| `0.3 cbBTC` | $16,078 | $652.35 | $532.97 | $501.18 |
| `0.5 cbBTC` | $26,797 | $1,049.57 | $748.58 | $807.84 |
| `1.0 cbBTC` | $53,595 | $1,918.26 | $1,090.91 | $1,533.97 |
| `1.5 cbBTC` | $80,392 | $2,623.28 | $1,379.02 | $2,193.82 |
| `2.0 cbBTC` | $107,189 | $3,151.32 | $1,468.37 | $2,780.10 |
| `3.0 cbBTC` | $160,784 | $3,854.46 | $1,178.23 | $3,774.76 |

---

## 6. Strategic Implications for `N4` (Before Building Any Bot)

1. **Do NOT Underwrite `N4` on `$12,364/mo`:** Over half (`57.5%`, `$4,087` / `$7,109`) of the `N1` `<$5`-gas `delay >= 2` slice was captured via **private CEX-inventory / off-chain RFQ liquidity** (`0x3af37c57` and `0x7c4c7ac3`) on `cbXRP/USDC`, where public Base DEX unwinds lose `-$153` to `-$10,723`. The true public-DEX-unwindable ceiling in that 17.25d window was **`$3,022` (`~$5,256/mo`)**.
2. **`>= 10` Block (`>= 2s`) Delays Are NOT Free Lunch:** `0/10` were profitable at `B_first`; they are thin-pool `cbXRP` positions waiting on CEX–DEX arb refills (`~$65/wave` public DEX capacity cap). Winning them requires **backrunning CEX–DEX arb swaps** (`txIdx` ordering inside the refill block, as seen in Txs #18 and #22), NOT merely a faster oracle watcher.
3. **`cbBTC/USDC` (`$3,470/mo`) Requires Multi-Pool Routing + PGA Strategy, Not Just `<200ms` Latency:** Public DEX depth (`+$1,178–$3,854` for `3.0 cbBTC`) WAS there at `B_first` and `B_first + 1`, **but** blocks `0–5` of `60217546` had `$29–$990` gas PGA competition and temporarily depressed `UniV3_500`. An `N4` forward paper-trader on Base Morpho MUST log (a) **actual Base block priority fee (`effectiveGasPrice`)** during crash blocks, (b) **multi-pool split quotes** (`PCS_100 + UniV3_3000 + WETH-hop`, not just `UniV3_500`), and (c) **true net margin after competing gas** rather than assuming `<$5` gas gets included at `B_first + 1`.
4. **Pure Zero-PGA Low-Latency Tail (`cbDOGE` + `cbETH`/`WETH`/small `cbBTC`) Is Real But Modest (`~$930/mo`):** Outside the two extreme crashes (`54922939` and `60217546`), `8/8` audited txs (`cbDOGE` + all 6 supplementary rows) were genuinely profitable at `B_first` and `B_first + 1` with `<$1` gas — proving small, low-latency (`400ms–600ms`) Morpho liquidations DO exist on Base post-Denim, just at **`~$0.9k–$1.8k/mo`** scale rather than `$12.4k/mo` unless a bot also captures `cbBTC` crash waves.

