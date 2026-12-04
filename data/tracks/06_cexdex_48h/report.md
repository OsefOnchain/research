# Live 48-Hour CEX-DEX Mid-Cap Spread Screen — Verdict (2026-11-26 19:29 UTC, cexdex-48h-2026-11-23a)

- Pre-registration SHA-256: `f17d98e544336798343c16698cc6c34662e0d3c33e1a4060aae88db378232ded` (OK (unchanged across runs))
- Run duration: `48.00h` (OK); expected ticks ~`86,400`.
- Rules (capturable = net >= $2 at $1,000 size, duration >= 4.0s, blocks >= 2; cex_spot gated at 10 bps, hyperliquid at 4.5 bps): 1) >= 10 capturable eps/48h; 2) >= 6/12 four-hour buckets; 3) median 48h |mid div| <= 50 bps; 4) drop-top-2 peak net >= $30/48h; 5) median duration >= 6.0s.

## Summary (Gated per `(pool, venue)` at $1,000 Size)

| Pool | Venue | Cov% | CaptEps | 4hBkts | MedDiv(bps) | Drop2 $/48h | MedDur(s) | MedBlks | Retail35 $/48h (ref) | $5k $/48h (ref) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| arb_ARB_uv3 | cex_spot | 99.8% | 0 | 0/12 | 14.7 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_ARB_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 15.0 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_GMX_uv3 | cex_spot | 99.8% | 0 | 0/12 | 17.7 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_GMX_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 17.2 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_PENDLE_uv3 | cex_spot | 99.8% | 0 | 0/12 | 18.2 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_PENDLE_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 17.5 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_LINK_uv3 | cex_spot | 99.8% | 0 | 0/12 | 36.4 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_LINK_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 44.1 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_UNI_uv3 | cex_spot | 99.8% | 0 | 0/12 | 21.5 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_UNI_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 17.9 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| arb_AAVE_uv3 | cex_spot | 99.8% | 269 | 8/12 | 48.5 | $1,013.3 | 8.0s | 31 | $362.7 | $0.0 | **PASS** |
| arb_AAVE_uv3 | hyperliquid | 99.8% | 115 | 7/12 | 41.9 | $391.3 | 8.0s | 27 | $81.8 | $0.0 | **PASS** |
| base_AERO_uv3 | cex_spot | 99.8% | 0 | 0/12 | 4.8 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_AERO_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 6.3 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_LINK_uv3 | cex_spot | 99.8% | 0 | 0/12 | 15.4 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_LINK_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 14.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_MORPHO_uv3 | cex_spot | 99.8% | 0 | 0/12 | 52.3 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,3:stale,4:drop2,5:dur) |
| base_MORPHO_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 49.8 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_VIRT_uv3 | cex_spot | 99.8% | 0 | 0/12 | 15.9 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| base_VIRT_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 15.9 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| op_OP_uv3 | cex_spot | 99.7% | 0 | 0/12 | 17.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| op_OP_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 17.2 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| op_LINK_uv3 | cex_spot | 99.7% | 0 | 0/12 | 66.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,3:stale,4:drop2,5:dur) |
| op_LINK_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 66.0 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,3:stale,4:drop2,5:dur) |
| avax_AVAX_uv3 | cex_spot | 99.7% | 0 | 0/12 | 3.1 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| avax_AVAX_uv3 | hyperliquid | 99.8% | 0 | 0/12 | 4.3 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| avax_AVAX_phar | cex_spot | 99.7% | 0 | 0/12 | 3.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| avax_AVAX_phar | hyperliquid | 99.8% | 0 | 0/12 | 4.8 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| sonic_S_shad | cex_spot | 99.7% | 0 | 0/12 | 13.4 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| sonic_S_shad | hyperliquid | 99.8% | 0 | 0/12 | 12.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| hevm_HYPE_hs | cex_spot | 99.7% | 0 | 0/12 | 15.6 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |
| hevm_HYPE_hs | hyperliquid | 99.8% | 0 | 0/12 | 15.9 | $0.0 | 0.0s | 0 | $0.0 | $0.0 | FAIL (1:eps,2:bkts,4:drop2,5:dur) |

## Active / Passing Pair Details

### arb_AAVE_uv3 (cex_spot) — **PASS**
- Coverage: 99.8% (86,198 valid ticks); median 48h |mid div| = 48.5 bps.
- Episodes: 673 total qualifying -> **269 capturable** (>= 4s & >= 2 blks) across 8/12 four-hour buckets (0 BUY_DEX / 269 SELL_DEX).
- Profit ($1k size, 1 fill/ep): total $1,028.2, **drop-top-2 $1,013.3**, retail-35bps ref $362.7, $5k ref $0.0.
- Persistence: median 8.0s (31 blocks), max 54.0s.

### arb_AAVE_uv3 (hyperliquid) — **PASS**
- Coverage: 99.8% (86,219 valid ticks); median 48h |mid div| = 41.9 bps.
- Episodes: 800 total qualifying -> **115 capturable** (>= 4s & >= 2 blks) across 7/12 four-hour buckets (0 BUY_DEX / 115 SELL_DEX).
- Profit ($1k size, 1 fill/ep): total $406.1, **drop-top-2 $391.3**, retail-35bps ref $81.8, $5k ref $0.0.
- Persistence: median 8.0s (27 blocks), max 36.0s.

