# PM-2 Verdict Report — Kalshi <-> Polymarket US Cross-Venue Screen (Option A)

- **Effective Verdict:** `INVALID_RUN (FAIL)`
- **Primary Decision Table Verdict:** `FAIL`
- **Crypto Sub-Cohort (R5):** `N/A`
- **Analyzed UTC:** `2026-12-03T22:52:13.191891+00:00`

## 1. Binding Validity Gate (§5.1)

| Check | Value | Threshold | Pass |
|---|---:|---:|:---:|
| Wall-clock duration | 70.77 h (active 67.38 h) | >= 71.50 h | False |
| Tier-A sweep coverage | 90.50% | >= 95.00% | False |
| Tier-B sweep coverage | 90.82% | >= 90.00% | True |
| Sync & CDN freshness pass rate | 84.56% (1224922/1448541) | >= 85.00% | False |

## 2. Primary Verdict Gates (`IDENTICAL` FLOW, `tau=31s`, `API_FLAT`, `$25k+$25k`)

| Gate | Result | Metric |
|---|:---:|---|
| Gate 1: ROCL_port_50k >= 15.0% | **False** | `0.0000%` (`$0.00/mo`, `0` admitted fills, util K=`0.00%`, P=`0.00%`, bind=`none`) |
| Gate 2: R6 Event Independence | **False** | `0` events >= 5%; max event `None` = `0.00%` (cap 50%) |
| Gate 3: Temporal Breadth | **False** | `0/18` 4h UTC buckets >= 2.5% |
| Gate 4: Leave-One-Out >= 15.0% | **False** | drop bucket `None` -> `0.0000%`; drop pair `None` -> `0.0000%` |

## 3. STOCK (Non-Gating) & Legging-Risk Audit

- **STOCK (first valid snapshot, never annualized):** `0` directions, net `$0.0000` on `$0.00` (`0.0000%` HTM).
- **Legging-Risk (1-snapshot vanishing runs):** `1` / `2` started runs; moved leg = `{'PolyUS': 1, 'Kalshi': 0, 'Both': 0, 'Neither': 0}`; median adverse move PolyUS=`2.44c`, Kalshi=`0.00c`.
- **R5 BTC-USD 72h Vol Context:** `{'available': True, 'obs_annual_vol': 0.8614509899096309, 'n_ref_windows': 360, 'ref_median_vol': 0.36358083376146416, 'ref_p25_vol': 0.2984830231646866, 'percentile': 96.66666666666667}`

## 4. Sensitivities (Descriptive)

| Scenario | Admitted Fills | ROCL (%) | Monthly ($) | Binding |
|---|---:|---:|---:|---|
| tau = 62s (3 snaps) | 0 | 0.0000% | $0.00 | none |
| PolyUS WEB_TIER1 (0.11) | 0 | 0.0000% | $0.00 | none |
| PolyUS API_PROMO_30PCT (exp Dec 2026) | 0 | 0.0000% | $0.00 | none |
| Kalshi per-level ceil upper bound | 0 | 0.0000% | $0.00 | none |
| Pooled $50k bankroll | 0 | 0.0000% | $0.00 | none |
| Scaling $100k ($50k+$50k) | 0 | 0.0000% | $0.00 | none |
| Scaling $100k (pooled) | 0 | 0.0000% | $0.00 | none |
| Exclude fed_tail_nuance | 0 | 0.0000% | $0.00 | none |

## 5. Failure Mode 1 (`AMBIGUOUS` vs `IDENTICAL`) & Kalshi Side-Channel

- **IDENTICAL** hurdle-positive snapshot rate: `0.0002%` (`0` FLOW fills).
- **AMBIGUOUS** hurdle-positive snapshot rate: `0.0013%` (`1` FLOW fills; non-gating).
- **Kalshi Intra-Venue Side-Channel:** `28` net-positive violations across `3568` 64s bins (`{'exhaustive_ask_sum': 28}`, max single `$0.9830`).
