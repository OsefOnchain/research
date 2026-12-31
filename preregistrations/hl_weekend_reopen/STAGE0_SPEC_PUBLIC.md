# Blind Stage-0 Specification (Public Copy): Hyperliquid `xyz:` Weekend Perps vs. CME Sunday Reopen

*(Note: Path-redacted public copy of `STAGE0_SPEC.md`, whose untouched original SHA-256 is `7a34bc76d02b459f78e925e8b24bcdc150d2f797af9ee7207030cc740e6a4404`.)*

- **Track ID:** `hl_weekend_reopen`
- **Domain:** `cross-venue`
- **Date:** `2026-12-30`
- **Mode:** Strictly Zero-Peeking Blind Stage-0 (counts, timestamps, bar coverage, trade counts, and constant-scalar notional volume ONLY).

## 1. Zero-Peeking Boundary
Stage-0 must **never** compute, inspect, or print OHLC prices, returns, weekend price gaps, correlations, or P&L.
- **Hyperliquid `candleSnapshot` permitted fields:** `t` (open ms), `T` (close ms), `n` (trade count), `v` (base volume).
- **Hyperliquid `candleSnapshot` prohibited fields:** `o`, `h`, `l`, `c`.
- **Yahoo Finance `chart` permitted fields:** `timestamp` and boolean `has_close = (close[i] is not None)`.
- **Yahoo Finance `chart` prohibited fields:** numeric `open`, `high`, `low`, `close`, `adjclose`.
- **Notional volume conversion:** Uses one constant scalar `ref_px_const` per asset (rounded to 2 significant digits from current `markPx` if returned, or fixed fallback constant), never a price time series.

## 2. Endpoints & Sealed Archive
- **Hyperliquid Info API:** `POST https://api.hyperliquid.xyz/info`
  - `{"type": "perpDexs"}`
  - `{"type": "metaAndAssetCtxs", "dex": "xyz"}` (fallback `{"type": "meta", "dex": "xyz"}`)
  - `{"type": "candleSnapshot", "req": {"coin": <coin>, "interval": "2h" | "1h", "startTime": 0, "endTime": <now_ms>}}`
- **Yahoo Finance Chart API:** `GET https://query1.finance.yahoo.com/v8/finance/chart/<sym>?interval=1h&range=730d`
  - Symbols: `NQ=F` (Nasdaq-100), `GC=F` (Gold), `SI=F` (Silver), `CL=F` (Crude Oil).
- **Sealed Raw Archive:** `../_archives/hl_weekend_reopen_stage0_raw_20261230.tar.gz` (not opened for return/outcome analysis until a pre-registration is publicly hash-committed).

## 3. Blind Go / Kill Gates
For each asset, a **weekend** runs from Friday `17:00 ET` to Sunday `18:00 ET` (excluding any incomplete in-progress weekend).
- **Per-asset PASS:**
  1. `full_weekends_2h >= 40` for Nasdaq-100 (`>= 30` for Gold, Silver, Crude Oil).
  2. `median_weekend_vol_usd >= 5,000,000`.
  3. `pct_preopen_bar_50plus_trades >= 90.0%` (last full `2h` bar ending at or before Sunday `18:00 ET` has `n >= 50` trades).
  4. `pct_yahoo_aligned >= 95.0%` (Yahoo `1h` has non-null `16:00 ET` Friday, `18:00 ET` Sunday, and `19:00 ET` Sunday bars).
- **Overall `STAGE0_GO`:** Nasdaq passes AND at least 2 of `{Gold, Silver, Crude}` pass (`>= 3` assets total).
- **Overall `STAGE0_KILL`:** Fewer than 3 assets pass (or Nasdaq fails).
