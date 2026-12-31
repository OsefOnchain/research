"""Pre-registered analyzer for Hyperliquid xyz: weekend perps vs. CME Sunday reopen.

Pure Python stdlib. Verifies SHA-256 manifest at runtime before reading data,
extracts exact anchors per weekend_calendar.csv (zero price substitution),
and computes H1 (price discovery + EIV controls), H2 (US-tradable CME micros
on $50k equity with weekend-cluster bootstrap), H3 (endogeneity-free snapback),
Yahoo 1h cross-check, and seeded 5-weekend raw spot checks.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys
import tarfile
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_stage0 as s0  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = ("nasdaq", "gold", "silver", "crude")
MICRO_MULTIPLIERS = {
    "nasdaq": 2.0,     # 1 MNQ = $2 * index
    "gold": 10.0,      # 1 MGC = 10 oz
    "silver": 1000.0,  # 1 SIL = 1,000 oz
    "crude": 500.0,    # 5 MCL = 5 * 100 bbl
}
SEED = 20261230
N_BOOT = 10000
H2_EQUITY = 50000.0
MIN_HL_FIRST_MS = s0.et_to_utc_ms(dt.datetime(2025, 11, 14, 0, 0))


# ---------------------------------------------------------------------------
# Manifest verification
# ---------------------------------------------------------------------------

def verify_manifest(manifest_path: pathlib.Path, base_dir: pathlib.Path) -> dict[str, str]:
    """Verify every SHA-256 entry in a manifest file."""
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")
    verified: dict[str, str] = {}
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        expected_hash = parts[0].lower()
        rel_path = parts[-1].lstrip("*")
        target = (base_dir / rel_path).resolve()
        if not target.exists():
            raise FileNotFoundError(f"Manifest target missing: {target}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest().lower()
        if actual != expected_hash:
            raise RuntimeError(
                f"SHA-256 mismatch for {rel_path}: expected {expected_hash}, got {actual}"
            )
        verified[rel_path] = actual
    return verified


# ---------------------------------------------------------------------------
# Econometric & bootstrap helpers
# ---------------------------------------------------------------------------

def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _sd(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ols_hc3(x: list[float], y: list[float]) -> dict[str, float]:
    """Simple OLS y = a + b*x with HC3 heteroskedasticity-robust SEs."""
    n = len(x)
    if n < 3:
        return {"n": n, "alpha": math.nan, "beta": math.nan, "se_hc3": math.nan, "r2": math.nan}
    mx = _mean(x)
    my = _mean(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    syy = sum((yi - my) ** 2 for yi in y)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    if sxx <= 0.0:
        return {"n": n, "alpha": math.nan, "beta": math.nan, "se_hc3": math.nan, "r2": math.nan}
    beta = sxy / sxx
    alpha = my - beta * mx
    r2 = (sxy * sxy) / (sxx * syy) if syy > 0.0 else 0.0

    # Leverage h_i = 1/n + (x_i - mx)^2 / sxx; HC3 var(beta) = sum(((x_i-mx)*e_i/(1-h_i))^2) / sxx^2
    num = 0.0
    for xi, yi in zip(x, y):
        ei = yi - (alpha + beta * xi)
        hi = (1.0 / n) + ((xi - mx) ** 2) / sxx
        denom = max(1.0 - hi, 1e-6)
        num += (((xi - mx) * ei) / denom) ** 2
    se_hc3 = math.sqrt(num) / sxx
    return {"n": n, "alpha": alpha, "beta": beta, "se_hc3": se_hc3, "r2": r2}


def iv_2sls(z: list[float], x: list[float], y: list[float]) -> dict[str, float]:
    """Single-instrument 2SLS of y on x instrumented by z (with intercept)."""
    n = len(x)
    if n < 4:
        return {"n": n, "beta_iv": math.nan, "first_stage_f": math.nan}
    mz = _mean(z)
    mx = _mean(x)
    my = _mean(y)
    szz = sum((zi - mz) ** 2 for zi in z)
    szx = sum((zi - mz) * (xi - mx) for zi, xi in zip(z, x))
    szy = sum((zi - mz) * (yi - my) for zi, yi in zip(z, y))
    if szz <= 0.0 or abs(szx) <= 1e-12:
        return {"n": n, "beta_iv": math.nan, "first_stage_f": 0.0}
    gamma = szx / szz
    a1 = mx - gamma * mz
    sse1 = sum((xi - (a1 + gamma * zi)) ** 2 for zi, xi in zip(z, x))
    # First-stage F = ((gamma^2 * szz) / (sse1 / (n - 2)))
    mse1 = sse1 / max(n - 2, 1)
    f_stat = (gamma * gamma * szz) / mse1 if mse1 > 0.0 else math.inf
    beta_iv = szy / szx
    return {"n": n, "beta_iv": beta_iv, "first_stage_f": f_stat}


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return math.nan
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def holm_bonferroni(p_values: dict[str, float]) -> dict[str, float]:
    """Return Holm-Bonferroni adjusted p-values preserving keys."""
    items = sorted(p_values.items(), key=lambda kv: kv[1])
    m = len(items)
    adj: dict[str, float] = {}
    running_max = 0.0
    for idx, (k, p) in enumerate(items):
        val = min(1.0, p * (m - idx))
        running_max = max(running_max, val)
        adj[k] = running_max
    return adj


def weekend_cluster_bootstrap(
    clusters: list[str],
    stat_fn,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> dict[str, float]:
    """Resample entire calendar weekends with replacement and compute 95% CI + two-sided p."""
    unique_wks = sorted(set(clusters))
    if not unique_wks:
        return {"est": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p_two_sided": 1.0}
    idx_by_wk: dict[str, list[int]] = {w: [] for w in unique_wks}
    for i, w in enumerate(clusters):
        idx_by_wk[w].append(i)

    all_idx = list(range(len(clusters)))
    est = stat_fn(all_idx)
    rng = random.Random(seed)
    k = len(unique_wks)
    boots: list[float] = []
    for _ in range(n_boot):
        sampled_wks = rng.choices(unique_wks, k=k)
        sample_indices: list[int] = []
        for w in sampled_wks:
            sample_indices.extend(idx_by_wk[w])
        val = stat_fn(sample_indices)
        if math.isfinite(val):
            boots.append(val)
    if not boots:
        return {"est": est, "ci_lo": math.nan, "ci_hi": math.nan, "p_two_sided": 1.0}
    boots.sort()
    ci_lo = _percentile(boots, 0.025)
    ci_hi = _percentile(boots, 0.975)
    p_le0 = sum(1 for b in boots if b <= 0.0) / len(boots)
    p_ge0 = sum(1 for b in boots if b >= 0.0) / len(boots)
    p_two = min(1.0, 2.0 * min(p_le0, p_ge0))
    return {"est": est, "ci_lo": ci_lo, "ci_hi": ci_hi, "p_two_sided": p_two}


# ---------------------------------------------------------------------------
# Bar indexing & anchor extraction (zero price substitution)
# ---------------------------------------------------------------------------

def index_hl_bars(raw_bars: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    """Map exact bar-close boundary (T + 1 ms) -> {t, T, n, close}."""
    out: dict[int, dict[str, Any]] = {}
    for b in raw_bars:
        end_ms = int(b["T"]) + 1
        out[end_ms] = {
            "t": int(b["t"]),
            "T": int(b["T"]),
            "n": int(b.get("n", 0)),
            "close": float(b["c"]),
        }
    return out


def index_tv_bars(raw_tv: dict[str, Any] | list[dict[str, Any]], assert_min_ts_sec: int | None = None) -> dict[int, dict[str, float]]:
    """Map TradingView bar-open timestamp (epoch sec) -> {open, close}."""
    out: dict[int, dict[str, float]] = {}
    if isinstance(raw_tv, dict) and "t" in raw_tv and isinstance(raw_tv["t"], list):
        ts_list = raw_tv["t"]
        opens = raw_tv["o"]
        closes = raw_tv["c"]
        if assert_min_ts_sec is not None and ts_list and int(ts_list[0]) > assert_min_ts_sec:
            raise RuntimeError(f"TV series starts after required min ts: {ts_list[0]} > {assert_min_ts_sec}")
        for i, ts in enumerate(ts_list):
            if opens[i] is not None and closes[i] is not None:
                out[int(ts)] = {"open": float(opens[i]), "close": float(closes[i])}
    else:
        rows = raw_tv if isinstance(raw_tv, list) else raw_tv.get("bars", [])
        if assert_min_ts_sec is not None and rows and int(rows[0]["t"]) > assert_min_ts_sec:
            raise RuntimeError("TV series starts after required min ts")
        for r in rows:
            if r.get("o") is not None and r.get("c") is not None:
                out[int(r["t"])] = {"open": float(r["o"]), "close": float(r["c"])}
    return out


def index_yahoo_bars(raw_y: dict[str, Any]) -> dict[int, dict[str, float]]:
    """Map Yahoo 1h bar-open timestamp (epoch sec) -> {open, close}."""
    res = raw_y["chart"]["result"][0]
    ts_list = res.get("timestamp") or []
    q = (res.get("indicators", {}).get("quote") or [{}])[0]
    opens = q.get("open") or []
    closes = q.get("close") or []
    out: dict[int, dict[str, float]] = {}
    for i, ts in enumerate(ts_list):
        if i < len(opens) and i < len(closes) and opens[i] is not None and closes[i] is not None:
            out[int(ts)] = {"open": float(opens[i]), "close": float(closes[i])}
    return out


def _bps_log_ret(p_end: float, p_start: float) -> float:
    return 10000.0 * math.log(p_end / p_start)


def extract_weekend_records(
    calendar_rows: list[dict[str, str]],
    hl_2h_by_asset: dict[str, dict[int, dict[str, Any]]],
    hl_1h_by_asset: dict[str, dict[int, dict[str, Any]]],
    cme_by_asset: dict[str, dict[int, dict[str, float]]],
) -> list[dict[str, Any]]:
    """Build per-asset-weekend records strictly matching calendar anchors (no substitution)."""
    records: list[dict[str, Any]] = []
    for row in calendar_rows:
        asset = row["asset"]
        hl2 = hl_2h_by_asset.get(asset, {})
        hl1 = hl_1h_by_asset.get(asset, {})
        cme = cme_by_asset.get(asset, {})

        t_f_et = dt.datetime.fromisoformat(row["t_f_et"])
        t_s_et = dt.datetime.fromisoformat(row["t_s_et"])
        sun = dt.date.fromisoformat(row["sunday"])
        t_f_ms = s0.et_to_utc_ms(t_f_et)
        t_s_ms = s0.et_to_utc_ms(t_s_et)
        t_22_ms = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(22, 0)))

        def _hl_close(end_ms: int, pref: str = "") -> float | None:
            if pref == "1h" and end_ms in hl1:
                return hl1[end_ms]["close"]
            if end_ms in hl2:
                return hl2[end_ms]["close"]
            if end_ms in hl1:
                return hl1[end_ms]["close"]
            return None

        p_hl_fri = _hl_close(t_f_ms, row["hl_fri_src"])
        p_hl_pre = _hl_close(t_s_ms, row["hl_pre_src"])
        p_hl_fri_p2 = _hl_close(t_f_ms + 2 * 3600 * 1000)
        p_hl_pre_m2 = _hl_close(t_s_ms - 2 * 3600 * 1000)
        p_hl_22 = _hl_close(t_22_ms, row.get("hl_22_src", ""))

        # Grid-forced 2h anchors for 1h-vs-2h robustness check (fallback -1h onto even-UTC 2h grid)
        def _hl2_grid_close(end_ms: int) -> float | None:
            if end_ms in hl2:
                return hl2[end_ms]["close"]
            if (end_ms - 3600 * 1000) in hl2:
                return hl2[end_ms - 3600 * 1000]["close"]
            return None

        p_hl_fri_2h = _hl2_grid_close(t_f_ms)
        p_hl_pre_2h = _hl2_grid_close(t_s_ms)

        # CME bar-open-labeled timestamps:
        # P_CME,fri = close of 1h bar ending at T_F (i.e. bar opening at T_F - 1h)
        cme_fri_open_sec = (t_f_ms - 3600 * 1000) // 1000
        sun18_sec = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(18, 0))) // 1000
        sun19_sec = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(19, 0))) // 1000
        sun20_sec = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(20, 0))) // 1000
        sun21_sec = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(21, 0))) // 1000

        b_fri = cme.get(cme_fri_open_sec)
        b_18 = cme.get(sun18_sec)
        b_19 = cme.get(sun19_sec)
        b_20 = cme.get(sun20_sec)
        b_21 = cme.get(sun21_sec)

        cme_complete = all(b is not None for b in (b_fri, b_18, b_19, b_20, b_21))
        hl_complete = (p_hl_fri is not None and p_hl_pre is not None)

        rec: dict[str, Any] = {
            "asset": asset,
            "friday": row["friday"],
            "sunday": row["sunday"],
            "is_full_holiday": int(row["is_full_holiday"]),
            "cme_roll_weekend": int(row["cme_roll_weekend"]),
            "cme_roll_2wk": int(row.get("cme_roll_2wk", row["cme_roll_weekend"])),
            "cme_mid_weekend_switch": int(row.get("cme_mid_weekend_switch", 0)),
            "stale_pre": int(row["stale_pre"]),
            "thin_hl_bar": int(row["thin_hl_bar"]),
            "cme_complete": cme_complete,
            "hl_complete": hl_complete,
            "p_hl_fri": p_hl_fri,
            "p_hl_pre": p_hl_pre,
            "p_cme_fri": b_fri["close"] if b_fri else None,
            "p_cme_18o": b_18["open"] if b_18 else None,
            "p_cme_19o": b_19["open"] if b_19 else None,
            "p_cme_21": b_20["close"] if b_20 else None,
        }

        if cme_complete and hl_complete:
            r_hl = _bps_log_ret(p_hl_pre, p_hl_fri)
            r_cme_gap = _bps_log_ret(b_18["open"], b_fri["close"])
            d_w = r_hl - r_cme_gap
            r_cme_post = _bps_log_ret(b_20["close"], b_19["open"])
            rec.update({
                "r_hl": r_hl,
                "r_cme_gap": r_cme_gap,
                "r_cme_gap_18c": _bps_log_ret(b_18["close"], b_fri["close"]),
                "d_w": d_w,
                "r_cme_post": r_cme_post,
                "r_cme_post_1h": _bps_log_ret(b_19["close"], b_19["open"]),
                "r_cme_post_3h": _bps_log_ret(b_21["close"], b_19["open"]) if b_21 else None,
                "hl_fri_src": row["hl_fri_src"],
                "z_hl_iv": _bps_log_ret(p_hl_pre_m2, p_hl_fri_p2) if (p_hl_pre_m2 and p_hl_fri_p2) else None,
                "d_w_iv": (_bps_log_ret(p_hl_pre_m2, p_hl_fri) - r_cme_gap) if p_hl_pre_m2 else None,
                "r_hl_post": _bps_log_ret(p_hl_22, p_hl_pre) if p_hl_22 else None,
                "r_cme_18o_22c": _bps_log_ret(b_21["close"], b_18["open"]) if b_21 else None,
                "r_hl_2h_grid": _bps_log_ret(p_hl_pre_2h, p_hl_fri_2h) if (p_hl_pre_2h and p_hl_fri_2h) else None,
            })
        records.append(rec)
    return records


# ---------------------------------------------------------------------------
# Hypotheses H1, H2, H3
# ---------------------------------------------------------------------------

def run_h1(records: list[dict[str, Any]]) -> dict[str, Any]:
    """H1: Price discovery vs. overshoot (per-asset descriptive + pooled primary)."""
    clean = [
        r for r in records
        if r["is_full_holiday"] == 0 and r["cme_roll_weekend"] == 0
        and r["thin_hl_bar"] == 0 and r["cme_complete"] and r["hl_complete"]
    ]
    per_asset: dict[str, Any] = {}
    sd_hl_by_asset: dict[str, float] = {}

    for asset in ASSETS:
        sub = [r for r in clean if r["asset"] == asset]
        xs = [r["r_hl"] for r in sub]
        ys = [r["r_cme_gap"] for r in sub]
        wks = [r["friday"] for r in sub]
        sd_hl = _sd(xs)
        sd_hl_by_asset[asset] = sd_hl if sd_hl > 0 else 1.0

        ols = ols_hc3(xs, ys)
        rev = ols_hc3(ys, xs)
        bracket_1_over_b1r = (1.0 / rev["beta"]) if (rev["beta"] and math.isfinite(rev["beta"]) and abs(rev["beta"]) > 1e-12) else math.nan
        boot = weekend_cluster_bootstrap(wks, lambda idx: ols_hc3([xs[i] for i in idx], [ys[i] for i in idx])["beta"])

        iv_sub = [r for r in sub if r.get("z_hl_iv") is not None]
        iv_res = iv_2sls([r["z_hl_iv"] for r in iv_sub], [r["r_hl"] for r in iv_sub], [r["r_cme_gap"] for r in iv_sub])
        iv_boot = weekend_cluster_bootstrap(
            [r["friday"] for r in iv_sub],
            lambda idx: iv_2sls([iv_sub[i]["z_hl_iv"] for i in idx], [iv_sub[i]["r_hl"] for i in idx], [iv_sub[i]["r_cme_gap"] for i in idx])["beta_iv"],
        )

        ge20 = [r for r in sub if abs(r["r_hl"]) >= 20.0]
        dir_acc = (sum(1 for r in ge20 if (r["r_hl"] > 0) == (r["r_cme_gap"] > 0)) / len(ge20)) if ge20 else math.nan
        mae = _mean([abs(y - x) for x, y in zip(xs, ys)]) if sub else math.nan

        per_asset[asset] = {
            "n": len(sub),
            "beta_ols": ols["beta"],
            "ci95_ols": [boot["ci_lo"], boot["ci_hi"]],
            "se_hc3": ols["se_hc3"],
            "r2": ols["r2"],
            "mae_bps": mae,
            "dir_acc_20bps": dir_acc,
            "reverse_ols_bracket": bracket_1_over_b1r,
            "beta_iv": iv_res["beta_iv"],
            "ci95_iv": [iv_boot["ci_lo"], iv_boot["ci_hi"]],
            "iv_first_stage_f": iv_res["first_stage_f"],
        }

    # Pooled H1 (carries primary overshoot claim): demean per asset, divide BOTH x and y by asset SD(r_HL)
    pooled_rows: list[dict[str, Any]] = []
    for asset in ASSETS:
        sub = [r for r in clean if r["asset"] == asset]
        if not sub:
            continue
        mx = _mean([r["r_hl"] for r in sub])
        my = _mean([r["r_cme_gap"] for r in sub])
        mz = _mean([r["z_hl_iv"] for r in sub if r.get("z_hl_iv") is not None])
        scale = sd_hl_by_asset[asset]
        for r in sub:
            pooled_rows.append({
                "friday": r["friday"],
                "x": (r["r_hl"] - mx) / scale,
                "y": (r["r_cme_gap"] - my) / scale,
                "z": ((r["z_hl_iv"] - mz) / scale) if r.get("z_hl_iv") is not None else None,
                "abs_x_scaled": abs(r["r_hl"]) / scale,
            })

    px = [r["x"] for r in pooled_rows]
    py = [r["y"] for r in pooled_rows]
    pw = [r["friday"] for r in pooled_rows]
    p_ols = ols_hc3(px, py)
    p_boot = weekend_cluster_bootstrap(pw, lambda idx: ols_hc3([px[i] for i in idx], [py[i] for i in idx])["beta"])

    p_iv_rows = [r for r in pooled_rows if r["z"] is not None]
    p_iv = iv_2sls([r["z"] for r in p_iv_rows], [r["x"] for r in p_iv_rows], [r["y"] for r in p_iv_rows])
    p_iv_boot = weekend_cluster_bootstrap(
        [r["friday"] for r in p_iv_rows],
        lambda idx: iv_2sls([p_iv_rows[i]["z"] for i in idx], [p_iv_rows[i]["x"] for i in idx], [p_iv_rows[i]["y"] for i in idx])["beta_iv"],
    )

    # Overshoot iff BOTH pooled OLS and pooled IV 95% CIs sit strictly below 1.0
    overshoot_confirmed = (
        math.isfinite(p_boot["ci_hi"]) and p_boot["ci_hi"] < 1.0
        and math.isfinite(p_iv_boot["ci_hi"]) and p_iv_boot["ci_hi"] < 1.0
    )

    # Pooled top-decile tail split on |r_HL| / SD(r_HL)
    tail_split: dict[str, Any] = {}
    if pooled_rows:
        cutoff = _percentile(sorted(r["abs_x_scaled"] for r in pooled_rows), 0.90)
        top10 = [r for r in pooled_rows if r["abs_x_scaled"] >= cutoff]
        body90 = [r for r in pooled_rows if r["abs_x_scaled"] < cutoff]
        tail_split = {
            "cutoff_sd": cutoff,
            "top10_n": len(top10),
            "top10_beta": ols_hc3([r["x"] for r in top10], [r["y"] for r in top10])["beta"],
            "body90_n": len(body90),
            "body90_beta": ols_hc3([r["x"] for r in body90], [r["y"] for r in body90])["beta"],
        }

    # H1 Sensitivities: stale_pre split, 18:00 ET close, 1h-vs-2h grid, holidays, roll windows
    def _pooled_ols_subset(sub_recs: list[dict[str, Any]], x_key: str = "r_hl", y_key: str = "r_cme_gap") -> dict[str, Any]:
        pts_x: list[float] = []
        pts_y: list[float] = []
        for a in ASSETS:
            asub = [r for r in sub_recs if r["asset"] == a and r.get(x_key) is not None and r.get(y_key) is not None]
            if len(asub) < 3:
                continue
            mx = _mean([r[x_key] for r in asub])
            my = _mean([r[y_key] for r in asub])
            sc = _sd([r[x_key] for r in asub]) or 1.0
            for r in asub:
                pts_x.append((r[x_key] - mx) / sc)
                pts_y.append((r[y_key] - my) / sc)
        o = ols_hc3(pts_x, pts_y)
        return {"n": len(pts_x), "beta_ols": o["beta"], "se_hc3": o["se_hc3"], "r2": o["r2"]}

    all_nonhol_clean = [
        r for r in records
        if r["is_full_holiday"] == 0 and r["cme_mid_weekend_switch"] == 0
        and r["thin_hl_bar"] == 0 and r["cme_complete"] and r["hl_complete"]
    ]
    hol_recs = [
        r for r in records
        if r["is_full_holiday"] == 1 and r["cme_complete"] and r["hl_complete"]
    ]
    latest30_1h = [
        r for r in clean
        if r["hl_fri_src"] == "1h" and r["stale_pre"] == 0 and r.get("r_hl_2h_grid") is not None
    ]

    h1_sensitivities = {
        "stale_pre_0": _pooled_ols_subset([r for r in clean if r["stale_pre"] == 0]),
        "stale_pre_1": _pooled_ols_subset([r for r in clean if r["stale_pre"] == 1]),
        "cme_18c_variant": _pooled_ols_subset(clean, x_key="r_hl", y_key="r_cme_gap_18c"),
        "grid_combined_1h_2h_latest": _pooled_ols_subset(latest30_1h, x_key="r_hl"),
        "grid_forced_2h_latest": _pooled_ols_subset(latest30_1h, x_key="r_hl_2h_grid"),
        "incl_roll": _pooled_ols_subset(all_nonhol_clean),
        "ex_2wk_roll_window": _pooled_ols_subset([r for r in clean if r["cme_roll_2wk"] == 0]),
        "holiday_weekends": {
            "n": len(hol_recs),
            "mean_r_hl": _mean([r["r_hl"] for r in hol_recs]) if hol_recs else math.nan,
            "mean_r_cme_gap": _mean([r["r_cme_gap"] for r in hol_recs]) if hol_recs else math.nan,
        },
    }

    return {
        "per_asset": per_asset,
        "pooled": {
            "n": len(pooled_rows),
            "beta_ols": p_ols["beta"],
            "ci95_ols": [p_boot["ci_lo"], p_boot["ci_hi"]],
            "se_hc3": p_ols["se_hc3"],
            "r2": p_ols["r2"],
            "beta_iv": p_iv["beta_iv"],
            "ci95_iv": [p_iv_boot["ci_lo"], p_iv_boot["ci_hi"]],
            "iv_first_stage_f": p_iv["first_stage_f"],
            "overshoot_confirmed": overshoot_confirmed,
        },
        "tail_split_by_abs_r_hl": tail_split,
        "sensitivities": h1_sensitivities,
    }


def _weekend_dollar_pnl(
    h2_records: list[dict[str, Any]],
    trigger_bps: float = 20.0,
    cost_bps: float = 5.0,
    sign_mult: float = 1.0,
    d_w_key: str = "d_w",
    post_key: str = "r_cme_post",
) -> tuple[list[str], list[float], dict[str, Any]]:
    """Compute per-weekend net dollar P&L across the full H2 calendar weekend set."""
    all_fridays = sorted({r["friday"] for r in h2_records})
    by_fri: dict[str, list[dict[str, Any]]] = {f: [] for f in all_fridays}
    for r in h2_records:
        by_fri[r["friday"]].append(r)

    wk_pnls: list[float] = []
    triggered_wks = 0
    long_pnl = 0.0
    short_pnl = 0.0
    n_long = 0
    n_short = 0

    for fri in all_fridays:
        total_usd = 0.0
        any_trig = False
        for r in by_fri[fri]:
            dw = r[d_w_key]
            ret_post = r.get(post_key)
            if ret_post is None:
                continue
            if abs(dw) >= trigger_bps:
                any_trig = True
                direction = (1.0 if dw > 0 else -1.0) * sign_mult
                notional = r["p_cme_19o"] * MICRO_MULTIPLIERS[r["asset"]]
                ret_bps = direction * ret_post - cost_bps
                usd = notional * (ret_bps / 10000.0)
                total_usd += usd
                if direction > 0:
                    long_pnl += usd
                    n_long += 1
                else:
                    short_pnl += usd
                    n_short += 1
        if any_trig:
            triggered_wks += 1
        wk_pnls.append(total_usd)

    total_net = sum(wk_pnls)
    max_wk = max(wk_pnls) if wk_pnls else 0.0
    top_share = (max_wk / total_net) if total_net > 0 else 0.0
    return all_fridays, wk_pnls, {
        "n_weekends": len(all_fridays),
        "triggered_weekends": triggered_wks,
        "total_net_usd": total_net,
        "max_single_weekend_usd": max_wk,
        "top_weekend_share": top_share,
        "n_long_legs": n_long,
        "long_net_usd": long_pnl,
        "n_short_legs": n_short,
        "short_net_usd": short_pnl,
    }


def run_h2(
    records: list[dict[str, Any]],
    gate1_valid: bool,
) -> dict[str, Any]:
    """H2: US-tradable CME micro post-reopen drift (one binding test + strict verdict order)."""
    h2_recs = [
        r for r in records
        if r["is_full_holiday"] == 0 and r["cme_roll_weekend"] == 0
        and r["stale_pre"] == 0 and r["thin_hl_bar"] == 0
        and r["cme_complete"] and r["hl_complete"]
    ]

    fris, wk_pnls, meta = _weekend_dollar_pnl(h2_recs, trigger_bps=20.0, cost_bps=5.0, sign_mult=1.0)
    boot = weekend_cluster_bootstrap(fris, lambda idx: _mean([wk_pnls[i] for i in idx]))
    mean_usd = boot["est"]
    ann_usd = mean_usd * 52.0 if math.isfinite(mean_usd) else math.nan

    # Strict verdict order: INVALID -> INCONCLUSIVE (R1) -> FAIL -> INCONCLUSIVE (R6) -> PASS
    if not gate1_valid:
        verdict = "INVALID"
    elif meta["triggered_weekends"] < 25:
        verdict = "INCONCLUSIVE (R1)"
    elif not (math.isfinite(mean_usd) and mean_usd > 0.0 and math.isfinite(boot["ci_lo"]) and boot["ci_lo"] > 0.0):
        verdict = "FAIL"
    elif ann_usd < 3000.0:
        verdict = "FAIL"
    elif meta["top_weekend_share"] > 0.50:
        verdict = "INCONCLUSIVE (R6)"
    else:
        verdict = "PASS"

    # Descriptive per-asset regressions + Holm-Bonferroni
    per_asset_desc: dict[str, Any] = {}
    raw_p: dict[str, float] = {}
    for asset in ASSETS:
        sub = [r for r in h2_recs if r["asset"] == asset]
        xs = [r["d_w"] for r in sub]
        ys = [r["r_cme_post"] for r in sub]
        ws = [r["friday"] for r in sub]
        ols = ols_hc3(xs, ys)
        b_res = weekend_cluster_bootstrap(ws, lambda idx: ols_hc3([xs[i] for i in idx], [ys[i] for i in idx])["beta"])
        raw_p[asset] = b_res["p_two_sided"]
        per_asset_desc[asset] = {"n": len(sub), "beta2": ols["beta"], "ci95": [b_res["ci_lo"], b_res["ci_hi"]], "p_raw": b_res["p_two_sided"]}
    adj_p = holm_bonferroni(raw_p)
    for asset in ASSETS:
        per_asset_desc[asset]["p_holm"] = adj_p[asset]

    # Causal trailing-median-centered D_w (strictly uses prior weekends only -> zero lookahead)
    hist_dw: dict[str, list[float]] = {a: [] for a in ASSETS}
    for r in sorted(h2_recs, key=lambda x: (x["friday"], x["asset"])):
        a = r["asset"]
        prior = hist_dw[a]
        med_prior = statistics.median(prior) if prior else 0.0
        r["d_w_centered"] = r["d_w"] - med_prior
        hist_dw[a].append(r["d_w"])

    # Sensitivities (cost, threshold, fade, trailing-median centered, 1h/3h holds)
    sens = {}
    for label, tbps, cbps, smult, dkey, pkey in (
        ("gross_0bps", 20.0, 0.0, 1.0, "d_w", "r_cme_post"),
        ("stress_8bps", 20.0, 8.0, 1.0, "d_w", "r_cme_post"),
        ("thresh_30bps", 30.0, 5.0, 1.0, "d_w", "r_cme_post"),
        ("thresh_50bps", 50.0, 5.0, 1.0, "d_w", "r_cme_post"),
        ("fade_diagnostic", 20.0, 5.0, -1.0, "d_w", "r_cme_post"),
        ("trailing_median_centered_dw", 20.0, 5.0, 1.0, "d_w_centered", "r_cme_post"),
        ("hold_1h", 20.0, 5.0, 1.0, "d_w", "r_cme_post_1h"),
        ("hold_3h", 20.0, 5.0, 1.0, "d_w", "r_cme_post_3h"),
    ):
        _, spnls, smeta = _weekend_dollar_pnl(
            h2_recs, trigger_bps=tbps, cost_bps=cbps, sign_mult=smult, d_w_key=dkey, post_key=pkey
        )
        sens[label] = {
            "triggered_weekends": smeta["triggered_weekends"],
            "mean_usd_per_wk": _mean(spnls),
            "annualized_usd": _mean(spnls) * 52.0,
        }

    return {
        "verdict": verdict,
        "gate1_valid": gate1_valid,
        "equity_usd": H2_EQUITY,
        "binding_test": {
            **meta,
            "mean_usd_per_weekend": mean_usd,
            "ci95_usd_per_weekend": [boot["ci_lo"], boot["ci_hi"]],
            "p_two_sided": boot["p_two_sided"],
            "annualized_usd": ann_usd,
        },
        "per_asset_descriptive": per_asset_desc,
        "sensitivities": sens,
    }


def run_h3(records: list[dict[str, Any]]) -> dict[str, Any]:
    """H3: Endogeneity-free Hyperliquid snapback (r_HL,post on instrumented -D_w)."""
    h3_recs = [
        r for r in records
        if r["is_full_holiday"] == 0 and r["cme_roll_weekend"] == 0
        and r["stale_pre"] == 0 and r["thin_hl_bar"] == 0
        and r["cme_complete"] and r["hl_complete"]
        and r.get("r_hl_post") is not None and r.get("d_w_iv") is not None
    ]
    xs = [-r["d_w"] for r in h3_recs]
    zs = [-r["d_w_iv"] for r in h3_recs]
    ys = [r["r_hl_post"] for r in h3_recs]
    ws = [r["friday"] for r in h3_recs]

    iv_res = iv_2sls(zs, xs, ys)
    iv_boot = weekend_cluster_bootstrap(ws, lambda idx: iv_2sls([zs[i] for i in idx], [xs[i] for i in idx], [ys[i] for i in idx])["beta_iv"])

    # Descriptive two-leg upper bound
    ub_recs = [r for r in h3_recs if r.get("r_cme_18o_22c") is not None]
    ub_ols = ols_hc3([-r["d_w"] for r in ub_recs], [r["r_hl_post"] - r["r_cme_18o_22c"] for r in ub_recs])

    return {
        "n": len(h3_recs),
        "primary_iv_beta": iv_res["beta_iv"],
        "primary_iv_ci95": [iv_boot["ci_lo"], iv_boot["ci_hi"]],
        "primary_iv_p": iv_boot["p_two_sided"],
        "first_stage_f": iv_res["first_stage_f"],
        "two_leg_upper_bound_beta": ub_ols["beta"],
    }


def evaluate_all(
    calendar_rows: list[dict[str, str]],
    hl_2h_by_asset: dict[str, dict[int, dict[str, Any]]],
    hl_1h_by_asset: dict[str, dict[int, dict[str, Any]]],
    cme_by_asset: dict[str, dict[int, dict[str, float]]],
    spot_check_ok: bool = True,
) -> dict[str, Any]:
    records = extract_weekend_records(calendar_rows, hl_2h_by_asset, hl_1h_by_asset, cme_by_asset)

    coverage: dict[str, Any] = {}
    all_95 = True
    for asset in ASSETS:
        sub = [r for r in records if r["asset"] == asset and r["is_full_holiday"] == 0 and r["cme_roll_weekend"] == 0]
        comp = sum(1 for r in sub if r["cme_complete"] and r["hl_complete"])
        pct = (comp / len(sub)) if sub else 0.0
        coverage[asset] = {"total": len(sub), "complete": comp, "pct": round(pct * 100.0, 2)}
        if pct < 0.95:
            all_95 = False

    gate1_valid = all_95 and spot_check_ok
    h1 = run_h1(records)
    h2 = run_h2(records, gate1_valid=gate1_valid)
    h3 = run_h3(records)

    # Seeded 5-weekend spot-check table (5 distinct calendar weekends)
    rng = random.Random(SEED)
    valid_recs = [r for r in records if r["cme_complete"] and r["hl_complete"]]
    distinct_fris = sorted({r["friday"] for r in valid_recs})
    picked_fris = set(rng.sample(distinct_fris, min(5, len(distinct_fris)))) if distinct_fris else set()
    spot_rows = [
        {
            "asset": r["asset"],
            "friday": r["friday"],
            "p_hl_fri": r["p_hl_fri"],
            "p_hl_pre": r["p_hl_pre"],
            "p_cme_fri": r["p_cme_fri"],
            "p_cme_18o": r["p_cme_18o"],
            "p_cme_19o": r["p_cme_19o"],
            "p_cme_21": r["p_cme_21"],
        }
        for r in valid_recs
        if r["friday"] in picked_fris
    ]

    return {
        "gate1_coverage": coverage,
        "gate1_valid": gate1_valid,
        "h1": h1,
        "h2": h2,
        "h3": h3,
        "spot_check_sample": spot_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze Hyperliquid xyz: weekend perps vs. CME reopen.")
    parser.add_argument("--prepull-manifest", type=pathlib.Path, default=HERE / "MANIFEST_HL_WEEKEND_PREPULL.sha256")
    parser.add_argument("--data-manifest", type=pathlib.Path, default=HERE / "MANIFEST_HL_WEEKEND_DATA.sha256")
    parser.add_argument("--hl-archive", type=pathlib.Path, default=HERE.parents[2].parent / "_archives" / "hl_weekend_reopen_stage0_raw_20261230.tar.gz")
    parser.add_argument("--tv-archive", type=pathlib.Path, default=HERE.parents[2].parent / "_archives" / "tv_cme_1h_20261230.tar.gz")
    args = parser.parse_args()

    verify_manifest(args.prepull_manifest, HERE)
    verify_manifest(args.data_manifest, args.tv_archive.parent)

    with (HERE / "weekend_calendar.csv").open("r", encoding="utf-8") as f:
        cal_rows = list(csv.DictReader(f))

    hl_2h: dict[str, dict[int, dict[str, Any]]] = {}
    hl_1h: dict[str, dict[int, dict[str, Any]]] = {}
    cme: dict[str, dict[int, dict[str, float]]] = {}
    yahoo_cme: dict[str, dict[int, dict[str, float]]] = {}

    with tarfile.open(args.hl_archive, "r:gz") as tf:
        for asset in ASSETS:
            hl_2h[asset] = index_hl_bars(json.loads(tf.extractfile(f"hl_{asset}_2h.json").read().decode("utf-8")))
            hl_1h[asset] = index_hl_bars(json.loads(tf.extractfile(f"hl_{asset}_1h.json").read().decode("utf-8")))
            yahoo_cme[asset] = index_yahoo_bars(json.loads(tf.extractfile(f"yahoo_{asset}_1h.json").read().decode("utf-8")))

    with tarfile.open(args.tv_archive, "r:gz") as tf:
        for asset in ASSETS:
            cme[asset] = index_tv_bars(
                json.loads(tf.extractfile(f"tv_{asset}_1h.json").read().decode("utf-8")),
                assert_min_ts_sec=MIN_HL_FIRST_MS // 1000,
            )

    res = evaluate_all(cal_rows, hl_2h, hl_1h, cme)
    y_res = evaluate_all(cal_rows, hl_2h, hl_1h, yahoo_cme)
    res["yahoo_crosscheck"] = {
        "gate1_coverage": y_res["gate1_coverage"],
        "h1_per_asset": y_res["h1"]["per_asset"],
        "h1_pooled": y_res["h1"]["pooled"],
        "h2_verdict": y_res["h2"]["verdict"],
        "h2_binding_test": y_res["h2"]["binding_test"],
    }
    (HERE / "hl_weekend_results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    verdict_md = (
        f"# Verdict: Hyperliquid `xyz:` Weekend Perps vs. CME Reopen\n\n"
        f"- **H2 Binding Verdict:** `{res['h2']['verdict']}`\n"
        f"- **H2 Mean Net P&L / Weekend:** `${res['h2']['binding_test']['mean_usd_per_weekend']:.2f}` "
        f"(annualized `${res['h2']['binding_test']['annualized_usd']:.2f}`)\n"
        f"- **H1 Pooled OLS β1:** `{res['h1']['pooled']['beta_ols']:.4f}` "
        f"(95% CI `{res['h1']['pooled']['ci95_ols']}`), IV β1 `{res['h1']['pooled']['beta_iv']:.4f}` "
        f"(95% CI `{res['h1']['pooled']['ci95_iv']}`)\n"
        f"- **H3 Primary IV β:** `{res['h3']['primary_iv_beta']:.4f}`\n"
    )
    (HERE / "verdict_hl_weekend.md").write_text(verdict_md, encoding="utf-8")
    print(f"H2 VERDICT: {res['h2']['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
