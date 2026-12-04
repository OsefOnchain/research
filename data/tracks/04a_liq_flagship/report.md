# Lending Liquidation Candidate Screen — Verdict (2026-11-24 19:18 UTC, liq-2026-11-23a)

- Pre-registration SHA-256: `032122814d33c140b659728b1623ff8936773092aea5a050ffe6cab6035a0da6` (OK (unchanged across runs))
- Rules (qualifying = net >= $10, gross <= $100k; Ethereum/BNB gated on net_ex_bribe): 1) >= 30 qual/90d; 2) >= 15 active UTC days; 3) drop-top-2 net >= $900/90d; 4) top-3 < 70% AND >= 3 bots >= $50; 5) same-block oracle < 80% AND >= 20% at tx_index >= 3.

## Chain Summary

| Chain | Cov% | Days | Qual/90d | ActDays | Drop2 $/90d | Med Net | Top-3 | Bots>=$50 | SameBlkOrc | txi>=3 | Unpriced | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arbitrum | 100.0% | 90 | 53 | 13 | $8,070 | $76.4 | 79% | 13 | 6% | 38% | 476/977 | FAIL (2:days,4:conc) |
| avalanche | 100.0% | 90 | 235 | 30 | $76,236 | $89.0 | 79% | 19 | 90% | 84% | 160/1335 | FAIL (4:conc,5:access) |
| base | 100.0% | 90 | 1664 | 60 | $497,657 | $52.0 | 22% | 205 | 39% | 95% | 3439/11515 | **PASS** |
| bnb | – | – | – | – | – | – | – | – | – | – | – | not screened (too_shallow) |
| ethereum | 100.0% | 90 | 181 | 34 | $687,542 | $167.1 | 42% | 65 | 78% | 85% | 348/1487 | **PASS** |
| optimism | 100.0% | 90 | 59 | 13 | $8,418 | $63.9 | 80% | 12 | 81% | 88% | 208/2857 | FAIL (2:days,4:conc,5:access) |
| polygon | 100.0% | 90 | 166 | 24 | $33,640 | $79.9 | 67% | 18 | 88% | 93% | 493/922 | FAIL (5:access) |
| sonic | 100.0% | 90 | 8 | 5 | $206 | $44.9 | 100% | 2 | 100% | 100% | 3/20 | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |

## Protocol Breakdown

| Chain | Protocol | Cov% | Qual/90d | ActDays | Drop2 $/90d | Top-3 | SameBlkOrc | txi>=3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| arbitrum | aave_v3 | 100.0% | 46 | 13 | $6,857 | 80% | 2% | 35% | FAIL (2:days,4:conc) |
| arbitrum | comp_v3_usdc | 100.0% | 6 | 3 | $249 | 93% | 33% | 67% | FAIL (1:count,2:days,3:drop2,4:conc) |
| arbitrum | comp_v3_usdce | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| arbitrum | comp_v3_usdt | 100.0% | 1 | 1 | $0 | 100% | 0% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| arbitrum | comp_v3_weth | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| avalanche | aave_v3 | 100.0% | 196 | 25 | $71,771 | 80% | 90% | 85% | FAIL (4:conc,5:access) |
| avalanche | benqi | 100.0% | 39 | 13 | $3,307 | 89% | 90% | 79% | FAIL (2:days,4:conc,5:access) |
| base | aave_v3 | 100.0% | 23 | 9 | $3,726 | 97% | 4% | 52% | FAIL (1:count,2:days,4:conc) |
| base | comp_v3_usdbc | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| base | comp_v3_usdc | 100.0% | 11 | 5 | $643 | 73% | 0% | 64% | FAIL (1:count,2:days,3:drop2,4:conc) |
| base | comp_v3_weth | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| base | moonwell | 100.0% | 369 | 39 | $59,919 | 82% | 20% | 93% | FAIL (4:conc) |
| base | morpho | 100.0% | 1261 | 46 | $421,716 | 20% | 45% | 97% | **PASS** |
| ethereum | aave_v3 | 100.0% | 102 | 27 | $339,354 | 49% | 81% | 90% | FAIL (5:access) |
| ethereum | comp_v3_usdc | 100.0% | 12 | 5 | $17,606 | 89% | 67% | 83% | FAIL (1:count,2:days,4:conc) |
| ethereum | comp_v3_usdt | 100.0% | 7 | 5 | $2,063 | 99% | 100% | 100% | FAIL (1:count,2:days,4:conc,5:access) |
| ethereum | comp_v3_weth | 100.0% | 1 | 1 | $0 | 100% | 0% | 100% | FAIL (1:count,2:days,3:drop2,4:conc) |
| ethereum | morpho | 100.0% | 68 | 20 | $204,443 | 75% | 75% | 78% | FAIL (4:conc) |
| optimism | aave_v3 | 100.0% | 47 | 10 | $6,972 | 83% | 85% | 89% | FAIL (2:days,4:conc,5:access) |
| optimism | comp_v3_usdc | 100.0% | 10 | 6 | $364 | 97% | 80% | 100% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| optimism | comp_v3_weth | 100.0% | 0 | 0 | $0 | 100% | 100% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| optimism | moonwell | 100.0% | 2 | 2 | $0 | 100% | 0% | 0% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |
| polygon | aave_v3 | 100.0% | 154 | 23 | $32,738 | 68% | 91% | 95% | FAIL (5:access) |
| polygon | comp_v3_usdc | 100.0% | 12 | 4 | $561 | 87% | 50% | 75% | FAIL (1:count,2:days,3:drop2,4:conc) |
| sonic | aave_v3 | 100.0% | 8 | 5 | $206 | 100% | 100% | 100% | FAIL (1:count,2:days,3:drop2,4:conc,5:access) |

## arbitrum — FAIL (2:days,4:conc)

- Window: blocks 498,055,774..526,649,901 (90.0 days); chunk min cov 100.00%, receipts 977/977 (100.00%).
- Total parsed liqs: 977 (0 excluded > $100k; 476 unpriced); qualifying (>= $10): 53 (atomic 98%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $10,719; drop-top-2 $8,070; drop-top-5 $5,788; median $76.45.
- Median block position: 0.07; same-block Chainlink oracle: 5.7%; tx_index >= 3: 37.7%.
- Top liquidators (qual net share / 90d $): `0x5ac9bc14…` 37% / $3,980; `0x44d8fa1e…` 36% / $3,876; `0xb1054f96…` 5% / $584; `0x42e4b0a4…` 5% / $577; `0x55b3c308…` 4% / $460
- Positive verified flows (excl >$100k): USDC $8,449, USDt0 $1,733, wstETH $729, WETH $541, USDC.e $315, WBTC $26

## avalanche — FAIL (4:conc,5:access)

- Window: blocks 93,611,151..101,113,483 (90.0 days); chunk min cov 100.00%, receipts 1335/1335 (100.00%).
- Total parsed liqs: 1335 (0 excluded > $100k; 160 unpriced); qualifying (>= $10): 235 (atomic 98%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $100,360; drop-top-2 $76,236; drop-top-5 $63,044; median $89.01.
- Median block position: 0.29; same-block Chainlink oracle: 90.2%; tx_index >= 3: 83.8%.
- Top liquidators (qual net share / 90d $): `0x2c08916e…` 47% / $46,782; `0x777e0fc6…` 20% / $19,761; `0x9759fa90…` 13% / $13,100; `0x6ebfb347…` 7% / $7,280; `0xc548d4fc…` 4% / $4,477
- Positive verified flows (excl >$100k): USDC $93,235, USDT $36,563, WETH.e $15,203, WAVAX $11,721, DAI.e $2,327, BTC.b $1,305

## base — **PASS**

- Window: blocks 50,413,327..61,008,121 (90.0 days); chunk min cov 100.00%, receipts 11527/11527 (100.00%).
- Total parsed liqs: 11515 (0 excluded > $100k; 3439 unpriced); qualifying (>= $10): 1664 (atomic 90%, EOA-direct 1%).
- 90d qualifying net (after-gas): total $550,791; drop-top-2 $497,657; drop-top-5 $459,549; median $52.01.
- Median block position: 0.27; same-block Chainlink oracle: 38.9%; tx_index >= 3: 95.3%.
- Top liquidators (qual net share / 90d $): `0x8407699e…` 9% / $50,941; `0x3e9a355f…` 6% / $34,658; `0x5d79b56c…` 6% / $33,016; `0x759915f8…` 5% / $29,382; `0x0f7fa49f…` 5% / $28,890
- Positive verified flows (excl >$100k): USDC $528,515, cbETH $313,478, WETH $165,494, cbBTC $19,085, weETH $548, wstETH $118

## ethereum — **PASS**

- Window: blocks 25,828,484..26,474,105 (90.0 days); chunk min cov 100.00%, receipts 1499/1499 (100.00%).
- Total parsed liqs: 1499 (12 excluded > $100k; 348 unpriced); qualifying (>= $10): 181 (atomic 76%, EOA-direct 0%).
- 90d qualifying net (ex-bribe): total $840,939; drop-top-2 $687,542; drop-top-5 $514,908; median $167.06.
- Median block position: 0.15; same-block Chainlink oracle: 77.9%; tx_index >= 3: 85.1%.
- Top liquidators (qual net share / 90d $): `0xbc034f23…` 18% / $150,490; `0x36d2572e…` 14% / $116,392; `0xf000042d…` 11% / $88,782; `0x43f3c246…` 10% / $83,681; `0xf2830772…` 9% / $79,462
- Positive verified flows (excl >$100k): wstETH $2,936,748, WETH $2,353,755, WBTC $1,122,802, weETH $479,063, USDT $185,763, USDC $111,154

## optimism — FAIL (2:days,4:conc,5:access)

- Window: blocks 156,008,612..159,896,611 (90.0 days); chunk min cov 100.00%, receipts 2859/2859 (100.00%).
- Total parsed liqs: 2857 (0 excluded > $100k; 208 unpriced); qualifying (>= $10): 59 (atomic 97%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $12,575; drop-top-2 $8,418; drop-top-5 $5,780; median $63.86.
- Median block position: 0.39; same-block Chainlink oracle: 81.4%; tx_index >= 3: 88.1%.
- Top liquidators (qual net share / 90d $): `0x5ac9bc14…` 48% / $5,979; `0x1ddd6864…` 28% / $3,464; `0xf000042d…` 5% / $676; `0xa4523d14…` 4% / $519; `0xf00003bf…` 4% / $508
- Positive verified flows (excl >$100k): wstETH $56,258, USDC $14,369, WETH $1,561, WBTC $727, USDT $284, USDC.e $239

## polygon — FAIL (5:access)

- Window: blocks 92,607,315..97,791,020 (90.0 days); chunk min cov 100.00%, receipts 922/922 (100.00%).
- Total parsed liqs: 922 (0 excluded > $100k; 493 unpriced); qualifying (>= $10): 166 (atomic 100%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $37,750; drop-top-2 $33,640; drop-top-5 $29,036; median $79.92.
- Median block position: 0.23; same-block Chainlink oracle: 88.0%; tx_index >= 3: 93.4%.
- Top liquidators (qual net share / 90d $): `0xa0000470…` 33% / $12,581; `0xe7da256e…` 22% / $8,362; `0x12c210d5…` 12% / $4,392; `0xf000042d…` 11% / $4,337; `0x5f699f52…` 6% / $2,186
- Positive verified flows (excl >$100k): USDC $16,995, USDT0 $10,957, WBTC $6,687, USDC.e $1,484, WETH $1,196, DAI $765

## sonic — FAIL (1:count,2:days,3:drop2,4:conc,5:access)

- Window: blocks 78,104,400..82,985,831 (90.0 days); chunk min cov 100.00%, receipts 20/20 (100.00%).
- Total parsed liqs: 20 (0 excluded > $100k; 3 unpriced); qualifying (>= $10): 8 (atomic 100%, EOA-direct 0%).
- 90d qualifying net (after-gas): total $357; drop-top-2 $206; drop-top-5 $71; median $44.93.
- Median block position: 0.57; same-block Chainlink oracle: 100.0%; tx_index >= 3: 100.0%.
- Top liquidators (qual net share / 90d $): `0xb9c8b7b4…` 84% / $300; `0x8e674ea5…` 16% / $58
- Positive verified flows (excl >$100k): wS $320, WETH $45, USDC $0

