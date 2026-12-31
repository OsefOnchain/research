# Pre-Registration (v3): Hyperliquid `xyz:` Weekend Perps vs. CME Sunday Reopen

- **Track ID:** `hl_weekend_reopen`
- **Domain:** `cross-venue`
- **Date:** `2026-12-30`
- **Status:** `FROZEN PRE-PULL (2026-12-30; zero OHLC prices/returns inspected)`

## 1. Zero-Peeking Attestation & Sealed Provenance
This is a **retrospective** empirical study on a pre-sealed raw Hyperliquid + Yahoo archive (`hl_weekend_reopen_stage0_raw_20261230.tar.gz`, `2,056,199` bytes, SHA-256 `4a0b029e78d09cd2af37402aec8d736e4880c04dcd9af9704de56f3640e3450d`).
- **Zero-peeking attestation:** No OHLC prices, weekend price gaps, returns, correlations, or P&L have been inspected prior to freezing and publicly hash-committing this document. During Stage-0 (`STAGE0_SPEC.md`, SHA-256 `7a34bc76d02b459f78e925e8b24bcdc150d2f797af9ee7207030cc740e6a4404`), `run_stage0.py` read one 2-significant-digit constant scalar `markPx` per asset from live `metaAndAssetCtxs` (confirmed all four came from `markPx`, not spec fallbacks) solely to convert base volume `v` into rough USD notional (`ref_px_const`: `28000.0`, `3600.0`, `42.0`, `79.0`).

### 1.1 Stage-0 Disclosure & Amended Coverage Gate
- **Initial Stage-0 Outcome (`stage0_report.json`):** Returned **`STAGE0_KILL`** (`0/4` assets passed) strictly because of `yahoo_aligned_95pct_ok` (`79.66%` NQ, `81.13%` GC, `81.13%` SI, `78.43%` CL vs. `>= 95%`), even though all Hyperliquid-side gates passed by wide margins (`59`/`53`/`53`/`51` full `2h` weekends, `$94.7M`/`$18.3M`/`$20.4M`/`$87.8M` median weekend volume, and `100.0%`/`100.0%`/`100.0%`/`94.12%` pre-open `2h` bar `>= 50` trades).
- **Cause of Initial Gate Failure:** The rigid Yahoo `16:00 ET` Friday + `18:00`/`19:00 ET` Sunday check had no US holiday/early-close carve-out, and Yahoo `1h` also had missing `18:00 ET` Sunday bars (`6`, `5`, `5`, and `6` missing `18:00 ET` bars for NQ, GC, SI, and CL respectively across the `59`/`53`/`53`/`51` weekends).
- **Amended Coverage Gate (Zero-Price TradingView Verification):** Amended Stage-0 to require `>= 95%` non-holiday coverage of all required bars (`T_F` Friday halt bar + `Sun 18:00–21:00 ET`) on CME feeds. Zero-price TradingView indicators verified:
  - **`1!` continuous series (`CME_MINI:NQ1!`, `COMEX:GC1!`, `COMEX:SI1!`, `NYMEX:CL1!`):** `ZeroPeekCoverage` confirmed **`60/60` Sundays (`100%`)** (`18:00 ET` and `19:00 ET`) present since `2025-11-09` across all 4 assets.
  - **Individual CME contracts (`ZeroPeekContracts_{NQ,GC,SI}`):** Confirmed **`57/57` (`100%`)** non-holiday weekends complete for `NQ` (`2` full-Friday holidays), **`51/51` (`100%`)** for `GC`, and **`51/51` (`100%`)** for `SI` (`CL` hit TradingView MCP's daily call cap).
  - **Pre-Manifest-1 `1!` Volume Map (`tv_volume_map_pine/volume_map_results.json`):** Zero-price TradingView indicators (`ZeroPeekVolMap_{NQ,GC,SI,CL}_Full`) compared `1!` hourly `volume` against all candidate individual contracts across `Fri >= 12:00 ET` and `Sun 18:00–21:00 ET`:
    - `CME_MINI:NQ1!`: **`57/57` (`100%`)** non-holiday complete, `0` unmatched, `1` mid-weekend switch (`2026-06-12`).
    - `COMEX:GC1!`: **`51/51` (`100%`)** non-holiday complete, `0` unmatched, **`gcv_cnt = 0`** (zero thin `GCV2026` weekends), `1` mid-weekend switch (`2026-03-27`).
    - `COMEX:SI1!`: **`51/51` (`100%`)** non-holiday complete, `0` unmatched, `1` mid-weekend switch (`2026-06-26`).
    - `NYMEX:CL1!`: **`49/49` (`100%`)** non-holiday complete, `0` unmatched, `0` mid-weekend switches (`sw_cnt = 0`).
    - All 3 mid-weekend switches (`NQ 2026-06-12`, `GC 2026-03-27`, `SI 2026-06-26`) are already flagged in `cme_roll_weekend == 1` and are also excluded from `incl_roll` via `cme_mid_weekend_switch == 1`.
- **Why 4-Call `1!` + Roll-Exclusion Architecture:** Pulling the `4` continuous `1!` series (`count=8000`, `format="columns"`, `1` call per asset) fits cleanly in a single TradingView quota window while **excluding pre-registered CME roll-transition & thin-contract weekends** eliminates roll-seam contamination, cross-checked against the already-sealed free Yahoo `1h` archive.

---

## 2. Universe, `trade.xyz` Oracle Mechanics & Roll-Exclusion Schedule

### 2.1 Core Asset Pairs
| Asset | Hyperliquid Perp | CME Continuous (`1!`) | Yahoo Cross-Check | `2h` Span | Total / Non-Hol / Ex-Roll (`H1` Clean) / `H2` (`stale_pre=0`) |
|---|---|---|---|---|---|
| **Nasdaq-100** | `xyz:XYZ100` | `CME_MINI:NQ1!` | `NQ=F` | `2025-11-14..2026-12-27` | `59` / `57` / `52` (`52`) / **`37`** |
| **Gold** | `xyz:GOLD` | `COMEX:GC1!` | `GC=F` | `2025-12-26..2026-12-27` | `53` / `51` / `46` (`46`) / **`37`** |
| **Silver** | `xyz:SILVER` | `COMEX:SI1!` | `SI=F` | `2025-12-26..2026-12-27` | `53` / `51` / `46` (`46`) / **`37`** |
| **Crude Oil** | `xyz:CL` | `NYMEX:CL1!` | `CL=F` | `2026-01-09..2026-12-27` | `51` / `49` / `37` (`33`) / **`31`** |

*(Exact per-weekend schedule and flags are frozen in [`weekend_calendar.csv`](./weekend_calendar.csv).)*

### 2.2 `trade.xyz` (`xyz:`) Oracle & Roll Mechanics
*(Verified `2026-12-30` from `docs.trade.xyz`, Hyperliquid HIP-3 specification, `blockworks.com`, and `galaxy.com`.)*
- **`xyz:GOLD` & `xyz:SILVER`:** Track continuous global spot XAU/XAG quotes during traditional market hours (Sun 18:00 ET–Fri 17:00 ET); **no dated futures contract roll exists**.
- **`xyz:XYZ100` & `xyz:CL`:** Reference underlying futures feeds during open weekday sessions and transition across contract months gradually over multi-business-day weekday windows (no discrete weekend roll jump). During weekend closures, `trade.xyz` switches to internal order-book pricing bounded by discovery price clamps/bands until CME reopens. Because `xyz:CL` may roll earlier than `CL1!`, `ex_2wk_roll_window` explicitly tests roll-timing divergence.

### 2.3 Deterministic CME `1!` Roll-Weekend Exclusion (`cme_roll_weekend`)
To ensure zero continuous-contract roll seams enter `r_CME,gap` or `r_CME,post`, primary analyses exclude `cme_roll_weekend == 1` Fridays (plus any mid-weekend `1!` switch, FND/LTD `<= 7d`, or `GCV2026` weekend identified by the pre-Manifest-1 volume map):
- **Nasdaq (`{H,M,U,Z}`):** 3rd Friday of Mar/Jun/Sep/Dec (`NQM2026` Thu `2026-06-18` due to Juneteenth); excludes `exp - 7d` Fridays (`2025-12-12`, `2026-03-13`, `2026-06-12`, `2026-09-11`, `2026-12-11` — `5` weekends).
- **Gold (`{G,J,M,Q,Z}`):** Excludes Fridays `1–7` days strictly before First Notice Day (`2026-01-23`, `2026-03-27`, `2026-05-22`, `2026-07-24`, `2026-11-27` — `5` weekends).
- **Silver (`{H,K,N,U,Z}`):** Excludes Fridays `1–7` days strictly before FND (`2026-02-20`, `2026-04-24`, `2026-06-26`, `2026-08-28`, `2026-11-27` — `5` weekends).
- **Crude Oil (monthly `F..Z`):** Excludes Fridays `1–7` days strictly before Last Trading Day (3rd business day prior to the 25th calendar day of the prior month, counting back from the last prior business day if the 25th is a non-business day): `2026-01-16`, `2026-02-13`, `2026-03-13`, `2026-04-17`, `2026-05-15`, `2026-06-19`, `2026-07-17`, `2026-08-14`, `2026-09-18`, `2026-10-16`, `2026-11-13`, `2026-12-18` (`12` weekends).
- **Sensitivities:** Report `incl_roll` (all non-holiday weekends, excluding any actual mid-weekend contract switch) and `ex_2wk_roll_window` (`cme_roll_2wk == 0`) alongside primary `ex_roll`.

---

## 3. Exact Calendar, `1h`+`2h` Anchors & Return Definitions
All timestamps use exact US Eastern Time (`America/New_York`, handling EST/EDT). All TradingView/Hyperliquid bars are **labeled by bar-open time** in ET.

### 3.1 Mechanical Holiday Definition
- **Primary sample (`is_full_holiday == 0`):** Any weekend where CME has a bar opening `>= 12:00 ET` Friday AND Sunday `18:00`, `19:00`, `20:00`, `21:00 ET` bars. Early-close Fridays (`2025-11-28`, `2026-06-19` Juneteenth, `2026-07-03` July 4th observed, `2026-11-27`) stay in the primary sample with CME halt `T_F = 13:00 ET` (`P_CME,fri` = close of the `12:00 ET` bar, ensuring HL is never read after CME's `13:00–13:15 ET` halt).
- **Holiday sensitivity (`is_full_holiday == 1`):** Good Friday (`2026-04-03`) and Christmas (`2026-12-25`), where CME has no Friday bar opening `>= 12:00 ET`, are excluded from primary and reported separately using the last CME bar prior to closure (`2026-04-02 17:00 ET` / `2026-12-24 13:00 ET`).

### 3.2 Exact Price Anchors (Combined `1h` + `2h` Sealed Hyperliquid Bars)
Matching `T_F` and `P_HL,pre` across both sealed `1h` and `2h` Hyperliquid bars eliminates UTC `2h` grid vs. DST misalignment on all weekends covered by `1h` bars (`2026-06-05` onward):

| Price | Definition |
|---|---|
| `T_F` | Latest timestamp `<=` CME's Friday halt (`17:00 ET` regular; `13:00 ET` early close) at which a sealed HL bar (`1h` or `2h`) ends. |
| `P_HL,fri`, `P_CME,fri` | Both venues' bar closes at `T_F` (on pre-`2026-06-05` EDT weekends where `T_F = 16:00 ET`, both `r_HL` and `r_CME,gap` include the `16:00–17:00 ET` live CME hour). |
| `P_HL,pre` | Close of HL bar ending Sunday `18:00 ET` (`stale_pre = 0`); if none, the `2h` bar ending `17:00 ET` (`stale_pre = 1`). |
| `P_CME,18o`, `P_CME,19o` | Opens of CME bars **opening at `18:00 ET` and `19:00 ET`**. |
| `P_CME,21` | Close of CME bar **opening at `20:00 ET`** (exact `2h` hold from `19:00 ET` open). |
| `P_HL,22`, `P_CME,22` | `H3` end: close of HL bar ending `22:00 ET`, and close of CME bar **opening at `21:00 ET`**. |

### 3.3 Log Returns (in bps: $10{,}000 \times \ln(P_{\text{end}} / P_{\text{start}})$)
- $r_{\text{HL},w} = 10{,}000 \ln(P_{\text{HL,pre},w} / P_{\text{HL,fri},w})$
- $r_{\text{CME,gap},w} = 10{,}000 \ln(P_{\text{CME,18o},w} / P_{\text{CME,fri},w})$ *(H1-only sensitivity: `18:00 ET` close)*
- $D_w = r_{\text{HL},w} - r_{\text{CME,gap},w}$ (Sunday-open disagreement)
- $r_{\text{CME,post},w} = 10{,}000 \ln(P_{\text{CME,21},w} / P_{\text{CME,19o},w})$ *(sensitivities: `19:00->20:00` 1h, `19:00->22:00` 3h)*
- $r_{\text{HL,post},w} = 10{,}000 \ln(P_{\text{HL,22},w} / P_{\text{HL,pre},w})$
- **Activity & staleness filters:** `H1` uses all `clean_h1` weekends (`ex_roll`, `is_full_holiday == 0`, `>= 50` trades in the `2h` ending at each HL anchor `thin_hl_bar == 0`), reporting `stale_pre = 0` and `stale_pre = 1` separately. **`H2` and `H3` strictly restrict to `stale_pre == 0` AND `thin_hl_bar == 0`** (`37` NQ, `37` GC, `37` SI, `31` CL; `41` distinct non-holiday calendar weekends). Any missing CME anchor drops that weekend with zero price substitution.

---

## 4. Governing Rules (`R1`, `R6`) & Pre-Registered Hypotheses (`H1–H3`)

### 4.0 Governing Rules
- **`R1` (Power-checked `INCONCLUSIVE`):** A strategy that passes Gate 1 (validity) but has fewer than `25` distinct triggered weekends in `H2` is labeled `INCONCLUSIVE (R1)`, whatever Gates 3–5 show.
- **`R6` (Episode independence & single-weekend cap):** All inferences cluster/resample by calendar weekend across all 4 assets jointly (`seed = 20261230`, `10,000` resamples). In `H2`, if the single largest weekend contributes `> 50%` of total net P&L, a candidate cannot `PASS` and is labeled `INCONCLUSIVE (R6)`.

### H1 — Price Discovery vs. Overshoot (Descriptive Core)
- **Primary OLS:** $r_{\text{CME,gap},w} = \alpha_1 + \beta_1 r_{\text{HL},w} + \varepsilon_w$.
  - Primary inference: `10,000` weekend-cluster paired bootstraps (`seed = 20261230`); HC3 robust SEs reported secondarily.
  - **Pooled `H1` (Carries Primary Overshoot Claim):** Includes asset fixed effects (demeaned per asset) and divides **both** $r_{\text{HL},w}$ and $r_{\text{CME,gap},w}$ by per-asset $\text{SD}(r_{\text{HL}})$, preserving the true slope $\beta_1$ without artificially bounding it at `<= 1.0`. Per-asset `H1` regressions are reported descriptively.
- **Errors-in-Variables (EIV) Controls:**
  1. **Reverse OLS bracket:** Regress $r_{\text{HL},w}$ on $r_{\text{CME,gap},w}$, reporting $1/\beta_{1r} = \beta_1 / R^2$ strictly as an upper-bound bracket (not a hypothesis test).
  2. **Both-ends-inward 2SLS IV:** Instrument $r_{\text{HL},w}$ with $z_{\text{HL},w} = 10{,}000 \ln(P_{\text{HL}}(T_S - 2\text{h}) / P_{\text{HL}}(T_F + 2\text{h}))$ so neither endpoint's bid-ask noise is shared. Report first-stage $F$-statistic, test against $\beta_1 = 1$, and **claim overshoot ONLY if both pooled OLS and pooled IV 95% CIs sit strictly below `1.0`**.
- **Additional metrics:** Directional accuracy on $|r_{\text{HL},w}| \ge 20$ bps, $R^2$, and MAE (bps).

### H2 — Post-Reopen CME Drift (US-Tradable Section 1256 — One Binding Test)
- **Portfolio & Contract Sizing (`$50,000` Account Equity):**
  - Fixed lots per triggering asset: **`1 MNQ`** (`~$56k` notional, `~$4.8k` overnight initial margin), **`1 MGC`** (`~$36k`, `~$3.4k` margin), **`1 SIL`** (`~$42k`, `~$4.1k` margin at ~10% CME metals rate), **`5 MCL`** (`~$39.5k`, `~$7.5k` margin). Max concurrent gross notional `~$173.5k` (`~3.5×` equity); peak combined exchange overnight initial margin `~$19.8k` (`~40%` of `$50k` equity).
  - *Transparency disclosure:* Because fixed-lot concurrent exposure can reach `3.5×` equity rather than splitting `$50k` notional, the break-even edge needed for `$3,000/yr` drops from `~11.5 bps` to `~3.3–6.7 bps` depending on concurrency.
- **Entry/Exit Rule:** On `H2` sample (`stale_pre == 0`, `thin_hl_bar == 0`, `ex_roll`), enter at `19:00 ET` open (`P_CME,19o`) in direction $\operatorname{sign}(D_w)$ whenever $|D_w| \ge 20$ bps *(sensitivities: `30`, `50` bps, trailing-median-centered `D_w`, separate long/short splits, and opposite-sign fade diagnostic)*, exit at `20:00 ET` bar close (`P_CME,21`), deducting `5` bps round-trip cost primary (`8` bps stress, `0` bps gross).
- **One Binding Test:** Compute net dollar P&L for every distinct calendar weekend in the `H2` sample (counting `$0` on weekends with no trigger). Test mean net dollar P&L/weekend at two-sided `α = 0.05` (`10,000` weekend-cluster resamples, `seed = 20261230`); annualized P&L = `mean × 52`. Per-asset results (`r_CME,post = α2 + β2 D_w`) are descriptive and Holm-Bonferroni adjusted across 4 assets (cannot produce a `PASS`).
- **Strict Verdict Order:**
  1. **Gate 1 (Validity):** `>= 95%` non-holiday ex-roll coverage on exact CME bar ending at `T_F` + `Sun 18:00–21:00 ET` for each asset + `5/5` seeded exact-match raw spot checks → else **`INVALID`**.
  2. **Gate 2 (Power):** `>= 25` distinct triggered calendar weekends → else **`INCONCLUSIVE (R1)`**.
  3. **Gate 3 (Statistical Edge):** Mean net `$` P&L `> 0` with weekend-cluster 95% lower CI `> 0` → else **`FAIL`**.
  4. **Gate 4 (Economic Bar):** Annualized net P&L (`mean × 52`) `>= $3,000/yr` → else **`FAIL`**.
  5. **Gate 5 (`R6` Concentration):** Largest single weekend share `<= 50%` of total net P&L → else **`INCONCLUSIVE (R6)`**.
  6. All 5 pass → **`PASS`**.

### H3 — Hyperliquid Snapback / Basis Convergence (Global Read-Only Microstructure)
- **Endogeneity-Free Primary Regression:** Regress `r_HL,post,w` alone (`T_S -> 22:00 ET`) on `-D_w`, instrumented via 2SLS using `-D_w` built from `P_HL(T_S - 2h)` (eliminating shared `P_HL,pre` noise and upward endogeneity bias). Keep the two-leg basis-change regression (`r_HL,post - 10,000 * ln(P_CME,22 / P_CME,18o)` on `-D_w`) strictly as a descriptive upper bound.

---

## 5. Pre-Registered Diagnostics & Two-Stage Public Commit Protocol
1. **`1h` grid sensitivity:** Re-run latest `30` weekends forcing anchors onto the `2h` grid and report the difference.
2. **Tail / price-band check:** Split pooled `H1` on **`|r_HL,w| / SD(r_HL)`** (top decile vs. remaining `90%` body — never on dependent variable).
3. **Yahoo `1h` public cross-check:** Replicate `H1–H2` on the sealed free Yahoo `1h` archive.
4. **Seeded `5`-weekend raw spot check:** Select 5 weekends with `seed = 20261230` and require exact match (`<= 1e-6` rounding) against raw untouched Hyperliquid JSON and TradingView `1!` bars.
5. **Two-Stage Public Commit Sequence:**
   - **Manifest 1 (`MANIFEST_HL_WEEKEND_PREPULL.sha256`):** Commit `PREREG_HL_WEEKEND.md`, `STAGE0_SPEC.md` (unchanged `7a34bc76...`, plus redacted path copy for public export), `stage0_report.json`, `ZeroPeekCoverage` / `ZeroPeekContracts` / `tv_volume_map_pine/` sources & counts, `weekend_calendar.csv`, `requirements_hl_weekend.txt`, fetcher/analyzer/test scripts, and archive hash `4a0b029e...` publicly to GitHub (plus independent OpenTimestamps proof) before pulling any CME OHLC prices.
   - **Manifest 2 (`MANIFEST_HL_WEEKEND_DATA.sha256`):** Pull the 4 unadjusted TradingView `1!` OHLCV series (`count=8000`, `format="columns"`, asserting first bar `<= 2025-11-14`), write raw responses straight to disk in a sealed archive, commit their SHA-256 hashes, and only then unseal & run `analyze_hl_weekend.py`. Publish raw HL JSON after the run; publish derived CME returns + hashes (respecting TradingView/Yahoo redistribution terms).
