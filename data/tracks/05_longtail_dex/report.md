# Cross-Chain Long-Tail DEX Arb Candidate Screen — Verdict (2026-11-24 19:22 UTC, longtail-2026-11-23a)

- Pre-registration SHA-256: `c9433aba06461fa718d8b360c878f023ffaed6936cd2f29bc248cc4164347d25` (OK (unchanged across runs))
- Rules (qualifying long-tail = `is_longtail=1`, priced, `gross <= $100k`, gating net `>= $5`; BNB gated on `net_ex_bribe`): 1) bootstrap 95% CI lo >= $500/day AND drop-top-3 >= $500/day; 2) >= 45/90 active UTC days AND >= 20 qual arbs/day; 3) top-3 bots < 65% AND >= 5 net-positive bots after all gas (incl. reverts); 4) median block position >= 0.10.

## Summary (Gated on Long-Tail Arbs `is_longtail = 1`)

| Chain | Runs | Days | LT $/day | 95% CI Lo | Drop3 $/d | LT/day | ActDays | Top-3 | Net+Bots | MedPos | BC $/day (ref) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arbitrum | 540/540 | 90/90 | $0 | $0 | $0 | 0.0 | 0/90 | 100% | 0 | 0.00 | $0 | FAIL (1:size,2:freq,3:conc,4:pos) |
| avalanche | 540/540 | 90/90 | $0 | $0 | $0 | 0.0 | 0/90 | 100% | 0 | 0.00 | $1,505 | FAIL (1:size,2:freq,3:conc,4:pos) |
| base | 540/540 | 90/90 | $12,410 | $1,683 | $2,606 | 202.0 | 11/90 | 83% | 15 | 0.37 | $1,992 | FAIL (2:freq,3:conc) |
| bnb | 540/540 | 90/90 | $800 | $0 | $0 | 71.1 | 2/90 | 100% | 2 | 0.58 | $0 | FAIL (1:size,2:freq,3:conc) |
| hyperevm | 540/540 | 90/90 | $0 | $0 | $0 | 0.0 | 0/90 | 100% | 0 | 0.00 | $0 | FAIL (1:size,2:freq,3:conc,4:pos) |
| optimism | 540/540 | 90/90 | $0 | $0 | $0 | 0.0 | 0/90 | 100% | 0 | 0.00 | $0 | FAIL (1:size,2:freq,3:conc,4:pos) |
| polygon | 540/540 | 90/90 | $60 | $0 | $0 | 10.7 | 1/90 | 100% | 1 | 0.21 | $0 | FAIL (1:size,2:freq,3:conc) |
| sonic | 540/540 | 90/90 | $0 | $0 | $0 | 0.0 | 0/90 | 100% | 0 | 0.00 | $0 | FAIL (1:size,2:freq,3:conc,4:pos) |

## arbitrum — FAIL (1:size,2:freq,3:conc,4:pos)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 155 (0 excluded > $100k; 17 unpriced profit). Qualifying (>=$5): 0 long-tail, 0 blue-chip.
- Long-tail stratified net (after-gas): $0/day (95% cluster-boot CI [$0, $0]); drop-top-3: $0/day; median/tx: $0.00.
- Frequency & access: 0.0 qual/day across 0/90 sampled days; median block pos 0.00.
- Competition: top-3 share 100.0%; 0 net-positive bots after all gas (incl. reverts). 
- Profit quote tokens (qual LT, $/day, excl >$100k): 
- Distinct long-tail tokens touched in qual arbs: 0

## avalanche — FAIL (1:size,2:freq,3:conc,4:pos)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 982 (0 excluded > $100k; 9 unpriced profit). Qualifying (>=$5): 0 long-tail, 5 blue-chip.
- Long-tail stratified net (after-gas): $0/day (95% cluster-boot CI [$0, $0]); drop-top-3: $0/day; median/tx: $0.00.
- Frequency & access: 0.0 qual/day across 0/90 sampled days; median block pos 0.00.
- Competition: top-3 share 100.0%; 0 net-positive bots after all gas (incl. reverts). 
- Profit quote tokens (qual LT, $/day, excl >$100k): 
- Distinct long-tail tokens touched in qual arbs: 0

## base — FAIL (2:freq,3:conc)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 9346 (0 excluded > $100k; 151 unpriced profit). Qualifying (>=$5): 23 long-tail, 2 blue-chip.
- Long-tail stratified net (after-gas): $12,410/day (95% cluster-boot CI [$1,683, $30,724]); drop-top-3: $2,606/day; median/tx: $12.92.
- Frequency & access: 202.0 qual/day across 11/90 sampled days; median block pos 0.37.
- Competition: top-3 share 82.7%; 15 net-positive bots after all gas (incl. reverts). Top bots: `0x3d383b71…` $8,464/d; `0x1bf28070…` $1,019/d; `0xb6f270ce…` $783/d; `0xec76e763…` $644/d; `0xcdbdc59a…` $564/d
- Profit quote tokens (qual LT, $/day, excl >$100k): USDC $10,485/d, WETH $2,212/d
- Distinct long-tail tokens touched in qual arbs: 16

## bnb — FAIL (1:size,2:freq,3:conc)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 2761 (0 excluded > $100k; 252 unpriced profit). Qualifying (>=$5): 2 long-tail, 0 blue-chip.
- Long-tail stratified net (ex-bribe): $800/day (95% cluster-boot CI [$0, $1,956]); drop-top-3: $0/day; median/tx: $11.25.
- Frequency & access: 71.1 qual/day across 2/90 sampled days; median block pos 0.58.
- Competition: top-3 share 100.0%; 2 net-positive bots after all gas (incl. reverts). Top bots: `0x4d99671c…` $443/d; `0xf41df3fe…` $357/d
- Profit quote tokens (qual LT, $/day, excl >$100k): USDC $444/d, USDT $358/d
- Distinct long-tail tokens touched in qual arbs: 3

## hyperevm — FAIL (1:size,2:freq,3:conc,4:pos)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 1060 (0 excluded > $100k; 31 unpriced profit). Qualifying (>=$5): 0 long-tail, 0 blue-chip.
- Long-tail stratified net (after-gas): $0/day (95% cluster-boot CI [$0, $0]); drop-top-3: $0/day; median/tx: $0.00.
- Frequency & access: 0.0 qual/day across 0/90 sampled days; median block pos 0.00.
- Competition: top-3 share 100.0%; 0 net-positive bots after all gas (incl. reverts). 
- Profit quote tokens (qual LT, $/day, excl >$100k): 
- Distinct long-tail tokens touched in qual arbs: 0

## optimism — FAIL (1:size,2:freq,3:conc,4:pos)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 5447 (0 excluded > $100k; 625 unpriced profit). Qualifying (>=$5): 0 long-tail, 0 blue-chip.
- Long-tail stratified net (after-gas): $0/day (95% cluster-boot CI [$0, $0]); drop-top-3: $0/day; median/tx: $0.00.
- Frequency & access: 0.0 qual/day across 0/90 sampled days; median block pos 0.00.
- Competition: top-3 share 100.0%; 0 net-positive bots after all gas (incl. reverts). 
- Profit quote tokens (qual LT, $/day, excl >$100k): 
- Distinct long-tail tokens touched in qual arbs: 0

## polygon — FAIL (1:size,2:freq,3:conc)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 979 (0 excluded > $100k; 69 unpriced profit). Qualifying (>=$5): 1 long-tail, 0 blue-chip.
- Long-tail stratified net (after-gas): $60/day (95% cluster-boot CI [$0, $181]); drop-top-3: $0/day; median/tx: $5.65.
- Frequency & access: 10.7 qual/day across 1/90 sampled days; median block pos 0.21.
- Competition: top-3 share 100.0%; 1 net-positive bots after all gas (incl. reverts). Top bots: `0xe34eb516…` $60/d
- Profit quote tokens (qual LT, $/day, excl >$100k): USDT0 $61/d
- Distinct long-tail tokens touched in qual arbs: 1

## sonic — FAIL (1:size,2:freq,3:conc,4:pos)

- Coverage: 540/540 runs across 90/90 UTC days (5,400 blocks).
- Detected arbs (all): 839 (0 excluded > $100k; 21 unpriced profit). Qualifying (>=$5): 0 long-tail, 0 blue-chip.
- Long-tail stratified net (after-gas): $0/day (95% cluster-boot CI [$0, $0]); drop-top-3: $0/day; median/tx: $0.00.
- Frequency & access: 0.0 qual/day across 0/90 sampled days; median block pos 0.00.
- Competition: top-3 share 100.0%; 0 net-positive bots after all gas (incl. reverts). 
- Profit quote tokens (qual LT, $/day, excl >$100k): 
- Distinct long-tail tokens touched in qual arbs: 0

