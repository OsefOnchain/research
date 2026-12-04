# Mid-Tier Lending Liquidation Screen — Verdict (2026-11-24 22:35 UTC, liq-midtier-2026-11-24a)

- Pre-registration SHA-256: `92ac290c146d5c107b1a5f25f00d9c8671baa053dc24826864f9ecaefa94f4db` (OK (unchanged across runs))
- Rules (qualifying = net >= $10, gross <= $100k; Ethereum gated on net_ex_bribe): 1) >= 30 qual/90d; 2) >= 15 active UTC days; 3) drop-top-2 net >= $900/90d; 4) top-3 < 70% AND >= 3 bots >= $50; 5) same-block oracle < 80% AND >= 20% at tx_index >= 3.

## Chain Summary

| Chain | Cov% | Days | Qual/90d | ActDays | Drop2 $/90d | Med Net | Top-3 | Bots>=$50 | SameBlkOrc | txi>=3 | Unpriced | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arbitrum | 100.0% | 90 | 108 | 7 | $6,499 | $25.9 | 73% | 9 | 61% | 78% | 287/1483 | FAIL (2:days,4:conc) |
| avalanche | 100.0% | 90 | 0 | 0 | $0 | $0.0 | 100% | 0 | 100% | 0% | 1/1 | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| base | 100.0% | 90 | 98 | 14 | $3,914 | $30.3 | 58% | 10 | 59% | 85% | 230/897 | FAIL (2:days) |
| ethereum | 100.0% | 90 | 114 | 17 | $514,848 | $78.4 | 59% | 22 | 49% | 80% | 219/1019 | **PASS** |
| polygon | 100.0% | 90 | 114 | 9 | $2,846 | $24.7 | 92% | 4 | 91% | 96% | 7/392 | FAIL (2:days,4:conc,5:access) |
| sonic | 100.0% | 90 | 2 | 1 | $0 | $527.9 | 100% | 1 | 0% | 50% | 0/4 | FAIL (1:count,2:days,3:drop2,4:conc) |

## Protocol Breakdown

| Chain | Protocol | Cov% | Qual/90d | ActDays | Drop2 $/90d | Top-3 | SameBlkOrc | txi>=3 | Unpriced | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| arbitrum | dolomite | 100.0% | 1 | 1 | $0 | 100% | 0% | 0% | 113/140 | UNMEASURED (unpriced>=50%) |
| arbitrum | euler_v2 | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | 2/8 | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| arbitrum | fluid | 100.0% | 107 | 6 | $6,485 | 73% | 62% | 79% | 172/1335 | FAIL (2:days,4:conc) |
| avalanche | euler_v2 | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | 1/1 | UNMEASURED (unpriced>=50%) |
| base | euler_v2 | 100.0% | 5 | 5 | $54 | 100% | 0% | 100% | 19/75 | FAIL (1:count,2:days,3:drop2,4:conc) |
| base | fluid | 100.0% | 91 | 13 | $3,706 | 60% | 64% | 85% | 99/491 | FAIL (2:days) |
| base | seamless | 100.0% | 2 | 2 | $0 | 100% | 0% | 50% | 112/331 | FAIL (1:count,2:days,3:drop2,4:conc) |
| ethereum | euler_v2 | 100.0% | 1 | 1 | $0 | 100% | 0% | 100% | 44/81 | UNMEASURED (unpriced>=50%) |
| ethereum | fluid | 100.0% | 99 | 15 | $451,167 | 61% | 46% | 79% | 136/815 | **PASS** |
| ethereum | sparklend | 100.0% | 16 | 6 | $11,029 | 90% | 75% | 88% | 39/126 | FAIL (1:count,2:days,4:conc) |
| polygon | euler_v2 | 100.0% | 2 | 2 | $0 | 100% | 50% | 100% | 1/6 | FAIL (1:count,2:days,3:drop2,4:conc) |
| polygon | fluid | 100.0% | 112 | 7 | $2,801 | 94% | 92% | 96% | 6/386 | FAIL (2:days,4:conc,5:access) |
| sonic | euler_v2 | 100.0% | 2 | 1 | $0 | 100% | 0% | 50% | 0/4 | FAIL (1:count,2:days,3:drop2,4:conc) |

## arbitrum — FAIL (2:days,4:conc)

- Window: blocks 498,055,774..526,649,901 (90.0 days); chunk min cov 100.00%, receipts 1483/1483 (100.00%).
- Total parsed liqs: 1483 (0 excluded > $100k; 287 unpriced); qualifying (>= $10): 108 (atomic 100%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $11,031; drop-top-2 $6,499; drop-top-5 $5,037; median $25.86.
- Median block position: 0.40; same-block Chainlink oracle: 61.1%; tx_index >= 3: 77.8%.
- Top liquidators (qual net share / 90d $): `0x48daab9f…` 35% / $3,872; `0xb9aea51c…` 23% / $2,578; `0x55b3c308…` 14% / $1,588; `0xfcc581d0…` 12% / $1,341; `0x5ac9bc14…` 10% / $1,156
- Positive verified flows (excl >$100k): WETH $4,382, USDC $4,200, USDt0 $1,798, WBTC $1,518, wstETH $3, weETH $0

## avalanche — FAIL (1:count,2:days,3:drop2,4:conc,5:access)

- Window: blocks 93,611,151..101,113,483 (90.0 days); chunk min cov 100.00%, receipts 2/2 (100.00%).
- Total parsed liqs: 1 (0 excluded > $100k; 1 unpriced); qualifying (>= $10): 0 (atomic 0%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $0; drop-top-2 $0; drop-top-5 $0; median $0.00.
- Median block position: 0.00; same-block Chainlink oracle: 100.0%; tx_index >= 3: 0.0%.
- Top liquidators (qual net share / 90d $): none
- Positive verified flows (excl >$100k): 

## base — FAIL (2:days)

- Window: blocks 50,413,327..61,008,121 (90.0 days); chunk min cov 100.00%, receipts 897/897 (100.00%).
- Total parsed liqs: 897 (0 excluded > $100k; 230 unpriced); qualifying (>= $10): 98 (atomic 100%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $4,278; drop-top-2 $3,914; drop-top-5 $3,471; median $30.32.
- Median block position: 0.19; same-block Chainlink oracle: 59.2%; tx_index >= 3: 84.7%.
- Top liquidators (qual net share / 90d $): `0x87623465…` 24% / $1,012; `0x336ef792…` 21% / $879; `0x5ac9bc14…` 14% / $594; `0xfdedb9ae…` 13% / $559; `0xf000042d…` 7% / $296
- Positive verified flows (excl >$100k): USDC $5,682, cbBTC $306, WETH $215, cbETH $27, wstETH $5, USDbC $1

## ethereum — **PASS**

- Window: blocks 25,828,484..26,474,105 (90.0 days); chunk min cov 100.00%, receipts 1022/1022 (100.00%).
- Total parsed liqs: 1022 (3 excluded > $100k; 219 unpriced); qualifying (>= $10): 114 (atomic 82%, EOA-direct 0%).
- 90d qualifying net (ex-bribe): total $705,411; drop-top-2 $514,848; drop-top-5 $278,959; median $78.38.
- Median block position: 0.17; same-block Chainlink oracle: 49.1%; tx_index >= 3: 79.8%.
- Top liquidators (qual net share / 90d $): `0xbc034f23…` 23% / $160,468; `0x03d1c0eb…` 22% / $153,816; `0x81463b0f…` 15% / $104,770; `0xe2536231…` 13% / $89,399; `0x05725eba…` 10% / $69,546
- Positive verified flows (excl >$100k): USDC $276,245, WBTC $255,782, DAI $241,383, WETH $161,131, USDT $9,642, USDS $7,183

## polygon — FAIL (2:days,4:conc,5:access)

- Window: blocks 92,607,315..97,791,020 (90.0 days); chunk min cov 100.00%, receipts 392/392 (100.00%).
- Total parsed liqs: 392 (0 excluded > $100k; 7 unpriced); qualifying (>= $10): 114 (atomic 100%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $3,036; drop-top-2 $2,846; drop-top-5 $2,679; median $24.71.
- Median block position: 0.29; same-block Chainlink oracle: 91.2%; tx_index >= 3: 95.6%.
- Top liquidators (qual net share / 90d $): `0xf000042d…` 78% / $2,355; `0xa0000470…` 10% / $291; `0x5ac9bc14…` 5% / $158; `0x10e3c6c0…` 2% / $75; `0xb2b8c7c8…` 1% / $44
- Positive verified flows (excl >$100k): USDT0 $2,427, USDC $783, USDC.e $186, WBTC $184, WPOL $22, WETH $3

## sonic — FAIL (1:count,2:days,3:drop2,4:conc)

- Window: blocks 78,104,400..82,985,831 (90.0 days); chunk min cov 100.00%, receipts 4/4 (100.00%).
- Total parsed liqs: 4 (0 excluded > $100k; 0 unpriced); qualifying (>= $10): 2 (atomic 100%, EOA-direct 100%).
- 90d qualifying net (after-gas): total $1,056; drop-top-2 $0; drop-top-5 $0; median $527.93.
- Median block position: 0.14; same-block Chainlink oracle: 0.0%; tx_index >= 3: 50.0%.
- Top liquidators (qual net share / 90d $): `0x82cfdff2…` 100% / $1,056
- Positive verified flows (excl >$100k): USDC $1,056

