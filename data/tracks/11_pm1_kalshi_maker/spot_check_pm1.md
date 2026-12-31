# PM-1 Independent Raw-API Spot Check (`PREREG §5.4`)

Verified `5` sampled markets directly against live `api.elections.kalshi.com/trade-api/v2` (bypassing SQLite cache), comparing raw market metadata (`result`, `volume_fp`), live `/series/{s}` `fee_type`/`fee_multiplier`, full deduped raw trade tape (`sum(count_fp)`, `taker_side` truth table, exact `Decimal` H1 maker P&L), and candlestick `yes_bid`/`yes_ask` close.

| # | Ticker | Tier | Result (Raw == Cache) | Series Fee (Raw == Cache) | Trades (Raw == Cache) | Vol Sum (Raw == Meta) | H1 Maker PnL (Raw == Stored) | Candle Check | Verdict |
|---|---|---|---|---|---:|---:|---:|---|---|
| 1 | `KXAAAGASD-26SEP21-4.4950` | `historical` | `no` (OK) | `quadratic x 1` (OK) | 64 (OK) | 14,569.51 (OK) | $+25.58 (OK) | ts=1789909200 bid=0.0200 ask=0.0300 (MATCH) | **PASS** |
| 2 | `KXBTC-26NOV0117-B78125` | `live` | `no` (OK) | `quadratic x 1` (OK) | 241 (OK) | 9,472.92 (OK) | $+249.15 (OK) | ts=1793480400 bid=0.0500 ask=0.1000 (MATCH) | **PASS** |
| 3 | `KXHIGHAUS-26NOV09-T71` | `live` | `no` (OK) | `quadratic x 1` (OK) | 24 (OK) | 507.03 (OK) | $+3.60 (OK) | ts=1794247200 bid=0.0000 ask=0.0100 (MATCH) | **PASS** |
| 4 | `KXCPICOMBO-26SEP-0501` | `live` | `no` (OK) | `quadratic x 1` (OK) | 171 (OK) | 10,345.12 (OK) | $+367.08 (OK) | ts=1791892800 bid=0.0700 ask=0.1300 (MATCH) | **PASS** |
| 5 | `KX10YRRATE15M-26NOV131530-30` | `live` | `no` (OK) | `quadratic x 1` (OK) | 114 (OK) | 2,312.41 (OK) | $-36.48 (OK) | ts=1794600960 bid=0.5400 ask=0.5800 (MATCH) | **PASS** |

**Overall Spot-Check Verdict:** `5/5 MATCH — PASS`

- **#1 `KXAAAGASD-26SEP21-4.4950` (`KXAAAGASD`, `historical`):** result=`no`, trades=64, vol=14,569.51==14,569.51, exact H1 maker P&L=`$+25.5819`, candle `ts=1789909200 bid=0.0200 ask=0.0300 (MATCH)`.
- **#2 `KXBTC-26NOV0117-B78125` (`KXBTC`, `live`):** result=`no`, trades=241, vol=9,472.92==9,472.92, exact H1 maker P&L=`$+249.1522`, candle `ts=1793480400 bid=0.0500 ask=0.1000 (MATCH)`.
- **#3 `KXHIGHAUS-26NOV09-T71` (`KXHIGHAUS`, `live`):** result=`no`, trades=24, vol=507.03==507.03, exact H1 maker P&L=`$+3.5999`, candle `ts=1794247200 bid=0.0000 ask=0.0100 (MATCH)`.
- **#4 `KXCPICOMBO-26SEP-0501` (`KXCPICOMBO`, `live`):** result=`no`, trades=171, vol=10,345.12==10,345.12, exact H1 maker P&L=`$+367.0816`, candle `ts=1791892800 bid=0.0700 ask=0.1300 (MATCH)`.
- **#5 `KX10YRRATE15M-26NOV131530-30` (`KX10YRRATE15M`, `live`):** result=`no`, trades=114, vol=2,312.41==2,312.41, exact H1 maker P&L=`$-36.4809`, candle `ts=1794600960 bid=0.5400 ask=0.5800 (MATCH)`.
