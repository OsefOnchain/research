"""Synthetic unit tests for analyze_hl_weekend.py (zero real data touched)."""
from __future__ import annotations

import datetime as dt
import math
import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import analyze_hl_weekend as an  # noqa: E402
import run_stage0 as s0  # noqa: E402


def _make_synthetic_dataset(
    n_weekends: int = 32,
    beta_true: float = 1.0,
    drift_bps: float = 0.0,
    spike_last_weekend_bps: float = 0.0,
    drop_cme_frac: float = 0.0,
    pure_18o_noise_sd: float = 0.0,
    seed: int = 42,
):
    rng = random.Random(seed)
    base_fri = dt.date(2026, 5, 15)
    cal_rows = []
    hl_2h = {a: {} for a in an.ASSETS}
    hl_1h = {a: {} for a in an.ASSETS}
    cme = {a: {} for a in an.ASSETS}

    base_px = {"nasdaq": 28000.0, "gold": 3600.0, "silver": 42.0, "crude": 79.0}

    for w_idx in range(n_weekends):
        fri = base_fri + dt.timedelta(days=7 * w_idx)
        sun = fri + dt.timedelta(days=2)
        t_f_et = dt.datetime.combine(fri, dt.time(17, 0))
        t_s_et = dt.datetime.combine(sun, dt.time(18, 0))
        t_f_ms = s0.et_to_utc_ms(t_f_et)
        t_s_ms = s0.et_to_utc_ms(t_s_et)
        t_22_ms = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(22, 0)))

        for a in an.ASSETS:
            p0 = base_px[a]
            # Latent weekend move + pre-open noise
            latent_bps = rng.gauss(0.0, 55.0)
            p_hl_fri = p0
            p_hl_fp2 = p0 * math.exp((latent_bps * 0.15) / 10000.0)
            p_hl_sm2 = p0 * math.exp((latent_bps * 0.85) / 10000.0)
            p_hl_pre = p0 * math.exp(latent_bps / 10000.0)
            p_hl_22 = p_hl_pre  # zero true HL snapback unless specified

            cme_gap_bps = beta_true * latent_bps + (rng.gauss(0.0, pure_18o_noise_sd) if pure_18o_noise_sd > 0 else 0.0)
            # Ensure D_w triggers often when drift_bps != 0
            if drift_bps != 0.0 and pure_18o_noise_sd == 0.0:
                cme_gap_bps = latent_bps - (40.0 if latent_bps >= 0 else -40.0)

            p_cme_fri = p0
            p_cme_fair = p0 * math.exp((beta_true * latent_bps) / 10000.0)
            p_cme_18o = p0 * math.exp(cme_gap_bps / 10000.0)
            dw = latent_bps - cme_gap_bps
            direction = 1.0 if dw >= 0 else -1.0
            post_bps = direction * drift_bps
            if spike_last_weekend_bps > 0 and w_idx == n_weekends - 1:
                post_bps = direction * spike_last_weekend_bps
            p_cme_19o = p_cme_fair if pure_18o_noise_sd > 0 else p_cme_18o
            p_cme_21 = p_cme_19o * math.exp(post_bps / 10000.0)
            p_cme_22 = p_cme_21

            hl_1h[a][t_f_ms] = {"t": t_f_ms - 3600000, "T": t_f_ms - 1, "n": 100, "close": p_hl_fri}
            hl_1h[a][t_f_ms + 2 * 3600000] = {"t": t_f_ms + 3600000, "T": t_f_ms + 2 * 3600000 - 1, "n": 100, "close": p_hl_fp2}
            hl_1h[a][t_s_ms - 2 * 3600000] = {"t": t_s_ms - 3 * 3600000, "T": t_s_ms - 2 * 3600000 - 1, "n": 100, "close": p_hl_sm2}
            hl_1h[a][t_s_ms] = {"t": t_s_ms - 3600000, "T": t_s_ms - 1, "n": 100, "close": p_hl_pre}
            hl_1h[a][t_22_ms] = {"t": t_22_ms - 3600000, "T": t_22_ms - 1, "n": 100, "close": p_hl_22}

            skip_cme = (drop_cme_frac > 0 and w_idx < int(n_weekends * drop_cme_frac))
            if not skip_cme:
                cme[a][(t_f_ms - 3600000) // 1000] = {"open": p_cme_fri, "close": p_cme_fri}
                cme[a][t_s_ms // 1000] = {"open": p_cme_18o, "close": p_cme_18o}
                cme[a][(t_s_ms + 3600000) // 1000] = {"open": p_cme_19o, "close": p_cme_19o}
                cme[a][(t_s_ms + 2 * 3600000) // 1000] = {"open": p_cme_21, "close": p_cme_21}
                cme[a][(t_s_ms + 3 * 3600000) // 1000] = {"open": p_cme_22, "close": p_cme_22}

            cal_rows.append({
                "asset": a,
                "friday": fri.isoformat(),
                "sunday": sun.isoformat(),
                "is_full_holiday": "0",
                "cme_roll_weekend": "0",
                "cme_roll_2wk": "0",
                "t_f_et": t_f_et.isoformat(),
                "hl_fri_src": "1h",
                "t_s_et": t_s_et.isoformat(),
                "hl_pre_src": "1h",
                "stale_pre": "0",
                "hl_22_src": "1h",
                "thin_hl_bar": "0",
            })

    return cal_rows, hl_2h, hl_1h, cme


class TestAnalyzeHlWeekend(unittest.TestCase):
    def test_pooled_h1_recovers_beta_gt_1(self) -> None:
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, beta_true=1.25)
        res = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertAlmostEqual(res["h1"]["pooled"]["beta_ols"], 1.25, places=2)
        self.assertAlmostEqual(res["h1"]["pooled"]["beta_iv"], 1.25, places=2)
        self.assertFalse(res["h1"]["pooled"]["overshoot_confirmed"])

    def test_h2_verdict_states(self) -> None:
        # PASS
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, drift_bps=25.0)
        res_pass = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res_pass["h2"]["verdict"], "PASS")

        # FAIL (statistical edge <= 0)
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, drift_bps=2.0)
        res_fail = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res_fail["h2"]["verdict"], "FAIL")

        # INCONCLUSIVE (R1) (< 25 triggered weekends)
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=20, drift_bps=25.0)
        res_r1 = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res_r1["h2"]["verdict"], "INCONCLUSIVE (R1)")

        # INCONCLUSIVE (R6) (> 50% in single weekend)
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, drift_bps=6.0, spike_last_weekend_bps=500.0)
        res_r6 = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res_r6["h2"]["verdict"], "INCONCLUSIVE (R6)")

        # INVALID (coverage < 95%)
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, drift_bps=25.0, drop_cme_frac=0.15)
        res_inv = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res_inv["h2"]["verdict"], "INVALID")

    def test_h3_endogeneity_trap_avoided(self) -> None:
        # Pure 18:00 ET white noise: two-leg OLS spuriously reads ~1.0, primary IV stays ~0.0
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=40, beta_true=1.0, pure_18o_noise_sd=40.0)
        res = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertGreater(res["h3"]["two_leg_upper_bound_beta"], 0.85)
        self.assertLess(abs(res["h3"]["primary_iv_beta"]), 0.15)

    def test_sensitivities_and_causal_centering(self) -> None:
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=32, drift_bps=25.0)
        res1 = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertIn("stale_pre_0", res1["h1"]["sensitivities"])
        self.assertIn("ex_2wk_roll_window", res1["h1"]["sensitivities"])
        self.assertIn("hold_1h", res1["h2"]["sensitivities"])
        self.assertIn("hold_3h", res1["h2"]["sensitivities"])
        self.assertIn("trailing_median_centered_dw", res1["h2"]["sensitivities"])

        # Causality check: wildly mutate the final weekend's CME 18:00 open;
        # earlier weekends' centered signals must remain untouched.
        last_fri = cal[-1]["friday"]
        last_sun = dt.date.fromisoformat(last_fri) + dt.timedelta(days=2)
        last_18_sec = s0.et_to_utc_ms(dt.datetime.combine(last_sun, dt.time(18, 0))) // 1000
        for a in an.ASSETS:
            cme[a][last_18_sec]["open"] *= 1.5
        res2 = an.evaluate_all(cal[:-4], hl2, hl1, cme)
        # Subset excluding last weekend must have identical centered & uncentered P&L
        res1_excl = an.evaluate_all(cal[:-4], hl2, hl1, _make_synthetic_dataset(n_weekends=32, drift_bps=25.0)[3])
        self.assertAlmostEqual(
            res2["h2"]["sensitivities"]["trailing_median_centered_dw"]["mean_usd_per_wk"],
            res1_excl["h2"]["sensitivities"]["trailing_median_centered_dw"]["mean_usd_per_wk"],
            places=6,
        )

    def test_missing_sun21_triggers_invalid_and_list_tv_input(self) -> None:
        cal, hl2, hl1, cme = _make_synthetic_dataset(n_weekends=30, drift_bps=25.0)
        # Drop Sun 21:00 ET bar on 3 weekends -> coverage 27/30 = 90% < 95% -> INVALID
        for w_idx in range(3):
            sun = dt.date.fromisoformat(cal[w_idx * 4]["sunday"])
            s21_sec = s0.et_to_utc_ms(dt.datetime.combine(sun, dt.time(21, 0))) // 1000
            cme["nasdaq"].pop(s21_sec, None)
        res = an.evaluate_all(cal, hl2, hl1, cme)
        self.assertEqual(res["h2"]["verdict"], "INVALID")

        # List-format TV JSON must index cleanly without AttributeError
        tv_list = [{"t": 1700000000, "o": 100.0, "c": 101.0}]
        idx = an.index_tv_bars(tv_list)
        self.assertIn(1700000000, idx)


if __name__ == "__main__":
    unittest.main()
