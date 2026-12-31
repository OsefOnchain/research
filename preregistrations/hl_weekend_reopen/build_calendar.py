"""Generate zero-peeking weekend_calendar.csv from sealed Hyperliquid metadata.

Reads ONLY t, T, n from hl_{key}_2h.json and hl_{key}_1h.json inside
hl_weekend_reopen_stage0_raw_20261230.tar.gz. Never reads o, h, l, c or Yahoo prices.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys
import tarfile
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_stage0 as s0  # noqa: E402

OUT_CSV = pathlib.Path(__file__).resolve().parent / "weekend_calendar.csv"

# Full-Friday CME closures (no CME bar opening >= 12:00 ET Friday)
FULL_FRIDAY_HOLIDAYS = {
    dt.date(2026, 4, 3): (dt.datetime(2026, 4, 2, 17, 0), "good_friday"),
    dt.date(2026, 12, 25): (dt.datetime(2026, 12, 24, 13, 0), "christmas"),
}

# Early-close Fridays where CME still has a bar opening >= 12:00 ET (closes ~13:00-13:15 ET)
EARLY_CLOSE_FRIDAYS = {
    dt.date(2025, 11, 28): (dt.datetime(2025, 11, 28, 13, 0), "black_friday_early"),
    dt.date(2026, 6, 19): (dt.datetime(2026, 6, 19, 13, 0), "juneteenth_early"),
    dt.date(2026, 7, 3): (dt.datetime(2026, 7, 3, 13, 0), "july4_observed_early"),
    dt.date(2026, 11, 27): (dt.datetime(2026, 11, 27, 13, 0), "black_friday_early"),
}

# Actual mid-weekend contract switches on TradingView 1! (from ZeroPeekVolMap_*_Full)
MID_WEEKEND_SWITCHES: dict[str, set[dt.date]] = {
    "nasdaq": {dt.date(2026, 6, 12)},
    "gold": {dt.date(2026, 3, 27)},
    "silver": {dt.date(2026, 6, 26)},
    "crude": set(),
}

# Deterministic 1-weekend-per-cycle roll-transition Fridays for continuous 1! exclusion
# (plus 2-week window sensitivity handled by checking exp - 14d..exp)
ROLL_FRIDAYS: dict[str, set[dt.date]] = {
    "nasdaq": {
        dt.date(2025, 12, 12),
        dt.date(2026, 3, 13),
        dt.date(2026, 6, 12),
        dt.date(2026, 9, 11),
        dt.date(2026, 12, 11),
    },
    "gold": {
        dt.date(2026, 1, 23),
        dt.date(2026, 3, 27),
        dt.date(2026, 5, 22),
        dt.date(2026, 7, 24),
        dt.date(2026, 11, 27),
    },
    "silver": {
        dt.date(2026, 2, 20),
        dt.date(2026, 4, 24),
        dt.date(2026, 6, 26),
        dt.date(2026, 8, 28),
        dt.date(2026, 11, 27),
    },
    "crude": {
        dt.date(2026, 1, 16),
        dt.date(2026, 2, 13),
        dt.date(2026, 3, 13),
        dt.date(2026, 4, 17),
        dt.date(2026, 5, 15),
        dt.date(2026, 6, 19),
        dt.date(2026, 7, 17),
        dt.date(2026, 8, 14),
        dt.date(2026, 9, 18),
        dt.date(2026, 10, 16),
        dt.date(2026, 11, 13),
        dt.date(2026, 12, 18),
    },
}


def _bar_end_map(bars: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    """Map exact bar close boundary (T + 1 ms, e.g. 18:00:00.000) -> bar metadata."""
    out: dict[int, dict[str, Any]] = {}
    for b in bars:
        end_ms = b["T"] + 1
        out[end_ms] = b
    return out


def _trades_in_2h_ending_at(
    end_ms: int,
    map_2h: dict[int, dict[str, Any]],
    map_1h: dict[int, dict[str, Any]],
) -> int:
    if end_ms in map_2h:
        return int(map_2h[end_ms]["n"])
    h1 = map_1h.get(end_ms)
    h0 = map_1h.get(end_ms - 3600 * 1000)
    if h1 is not None and h0 is not None:
        return int(h1["n"]) + int(h0["n"])
    if h1 is not None:
        return int(h1["n"])
    return 0


def build_calendar() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with tarfile.open(s0.ARCHIVE_PATH, "r:gz") as tf:
        for target in s0.TARGET_ASSETS:
            key = target["key"]
            raw_2h = json.loads(tf.extractfile(f"hl_{key}_2h.json").read().decode("utf-8"))
            raw_1h = json.loads(tf.extractfile(f"hl_{key}_1h.json").read().decode("utf-8"))
            bars_2h = s0._strip_hl_candles(raw_2h)
            bars_1h = s0._strip_hl_candles(raw_1h)

            map_2h = _bar_end_map(bars_2h)
            map_1h = _bar_end_map(bars_1h)
            min_ms = bars_2h[0]["t"]
            max_ms = bars_2h[-1]["T"]

            # Iterate all Fridays whose weekend Sun 22:00 ET falls inside sealed span
            for fri in s0._iter_fridays_in_span(min_ms, max_ms):
                sun = fri + dt.timedelta(days=2)
                if fri in FULL_FRIDAY_HOLIDAYS:
                    cme_halt_et, hol_class = FULL_FRIDAY_HOLIDAYS[fri]
                elif fri in EARLY_CLOSE_FRIDAYS:
                    cme_halt_et, hol_class = EARLY_CLOSE_FRIDAYS[fri]
                else:
                    cme_halt_et = dt.datetime.combine(fri, dt.time(17, 0))
                    hol_class = "regular"

                sun18_et = dt.datetime.combine(sun, dt.time(18, 0))
                sun22_et = dt.datetime.combine(sun, dt.time(22, 0))
                halt_ms = s0.et_to_utc_ms(cme_halt_et)
                sun18_ms = s0.et_to_utc_ms(sun18_et)
                sun22_ms = s0.et_to_utc_ms(sun22_et)

                # Must lie inside sealed 2h span (and before current incomplete week)
                if halt_ms - 4 * 3600 * 1000 < min_ms or sun22_ms > max_ms + 1:
                    continue

                # Find T_F: latest timestamp <= halt_ms where a sealed HL bar (1h or 2h) ends
                t_f_ms = None
                hl_fri_src = ""
                for lag_h in (0, 1, 2):
                    cand = halt_ms - lag_h * 3600 * 1000
                    if cand in map_1h:
                        t_f_ms = cand
                        hl_fri_src = "1h"
                        break
                    if cand in map_2h:
                        t_f_ms = cand
                        hl_fri_src = "2h"
                        break
                if t_f_ms is None:
                    continue

                # Find T_S: Sun 18:00 ET if sealed 1h or 2h bar ends at 18:00 ET, else 17:00 ET
                if sun18_ms in map_1h:
                    t_s_ms = sun18_ms
                    hl_pre_src = "1h"
                    stale_pre = 0
                elif sun18_ms in map_2h:
                    t_s_ms = sun18_ms
                    hl_pre_src = "2h"
                    stale_pre = 0
                elif (sun18_ms - 3600 * 1000) in map_2h:
                    t_s_ms = sun18_ms - 3600 * 1000
                    hl_pre_src = "2h"
                    stale_pre = 1
                else:
                    continue

                # Check H3 22:00 ET HL bar availability
                if sun22_ms in map_1h:
                    hl_22_src = "1h"
                elif sun22_ms in map_2h:
                    hl_22_src = "2h"
                else:
                    hl_22_src = ""

                fri_trades = _trades_in_2h_ending_at(t_f_ms, map_2h, map_1h)
                pre_trades = _trades_in_2h_ending_at(t_s_ms, map_2h, map_1h)
                thin_hl_bar = (fri_trades < 50) or (pre_trades < 50)
                is_roll = fri in ROLL_FRIDAYS[key]
                is_roll_2wk = is_roll or ((fri + dt.timedelta(days=7)) in ROLL_FRIDAYS[key])

                t_f_et = s0.utc_ms_to_et(t_f_ms)
                t_s_et = s0.utc_ms_to_et(t_s_ms)
                offset_min = int((halt_ms - t_f_ms) // 60000)

                rows.append({
                    "asset": key,
                    "hl_coin": f"xyz:{'XYZ100' if key == 'nasdaq' else ('CL' if key == 'crude' else key.upper())}",
                    "cme_symbol": f"{'CME_MINI:NQ1!' if key == 'nasdaq' else ('COMEX:GC1!' if key == 'gold' else ('COMEX:SI1!' if key == 'silver' else 'NYMEX:CL1!'))}",
                    "friday": fri.isoformat(),
                    "sunday": sun.isoformat(),
                    "holiday_class": hol_class,
                    "is_full_holiday": int(hol_class in ("good_friday", "christmas")),
                    "cme_roll_weekend": int(is_roll),
                    "cme_roll_2wk": int(is_roll_2wk),
                    "cme_mid_weekend_switch": int(fri in MID_WEEKEND_SWITCHES[key]),
                    "cme_fri_halt_et": cme_halt_et.isoformat(),
                    "t_f_et": t_f_et.isoformat(),
                    "hl_fri_src": hl_fri_src,
                    "hl_fri_offset_min": offset_min,
                    "hl_fri_2h_trades": fri_trades,
                    "t_s_et": t_s_et.isoformat(),
                    "hl_pre_src": hl_pre_src,
                    "stale_pre": stale_pre,
                    "hl_pre_2h_trades": pre_trades,
                    "hl_22_src": hl_22_src,
                    "thin_hl_bar": int(thin_hl_bar),
                })
    return rows


def main() -> int:
    rows = build_calendar()
    fieldnames = list(rows[0].keys())
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_CSV}")
    for key in ("nasdaq", "gold", "silver", "crude"):
        sub = [r for r in rows if r["asset"] == key]
        nonhol = [r for r in sub if r["is_full_holiday"] == 0]
        ex_roll = [r for r in nonhol if r["cme_roll_weekend"] == 0]
        clean_h1 = [r for r in ex_roll if r["thin_hl_bar"] == 0]
        clean_h2 = [r for r in clean_h1 if r["stale_pre"] == 0]
        print(
            f"  {key}: total={len(sub)}, nonhol={len(nonhol)}, "
            f"ex_roll={len(ex_roll)}, clean_h1={len(clean_h1)}, h2_h3_stale0={len(clean_h2)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
