"""Generate reproducible publication figures for Article 2 strictly from data/.

Reads strictly from frozen files inside data/ (never modifies data/).
Outputs 5 Substack-scaled (~1600px wide) Print Essay PNG charts into figures/article2/.
"""
from __future__ import annotations

import json
import os
import pathlib

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures" / "article2"
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp" / "mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
import numpy as np

# Print Essay House Theme
BG = "#F7F7F5"
INK = "#1B1B1F"
MUTED = "#6B6F76"
GRID = "#E1E2DF"
WASH = "#EDEDEA"
PLUM = "#7B2D8E"
PLUM_SOFT = "#A66DB5"
PLUM_BAND = "#F0E8F3"
OCHRE = "#C98A00"
GREY = "#9A9DA3"
BAR_GREY = "#C4C6C9"

FONT_SERIF = ["Georgia", "Cambria", "serif"]
FONT_SANS = ["Franklin Gothic Medium", "Arial", "sans-serif"]
FONT_MONO = ["Consolas", "monospace"]

HAS_PARSE_MATH = "text.parse_math" in plt.rcParams
rc_updates = {
    "font.family": FONT_SANS,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "savefig.dpi": 200,
}
if HAS_PARSE_MATH:
    rc_updates["text.parse_math"] = False
plt.rcParams.update(rc_updates)


def txt(s: str) -> str:
    """Prevent matplotlib mathtext from consuming literal '$' signs on older versions."""
    return s if HAS_PARSE_MATH else s.replace("$", r"\$")


def init_slide(
    title: str,
    subtitle: str,
    figsize: tuple[float, float] = (8.0, 4.3),
    rect: tuple[float, float, float, float] = (0.10, 0.16, 0.85, 0.64),
    source: str = "Source: OsefOnchain/research",
) -> tuple[plt.Figure, plt.Axes]:
    fig = plt.figure(figsize=figsize, facecolor=BG)
    ax = fig.add_axes(rect, facecolor=BG)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_axisbelow(True)
    fig.text(0.035, 0.945, txt(title), fontfamily=FONT_SERIF, fontsize=13.8, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.035, 0.875, txt(subtitle), fontfamily=FONT_SANS, fontsize=9.4, color=MUTED, ha="left", va="top")
    fig.text(0.035, 0.025, txt(source), fontfamily=FONT_SANS, fontsize=8.4, color=MUTED, ha="left", va="bottom")
    return fig, ax


def make_s2_1_pm1_adverse_selection() -> None:
    """1-hour post-fill markout (cents) across 5 multi-hour non-sports strata x 7 price buckets."""
    data = json.loads((DATA_DIR / "tracks/11_pm1_kalshi_maker/pm1_results.json").read_text(encoding="utf-8"))
    cells = data["analysis"]["cells"]

    strata = [
        ("S2_crypto_long", "Crypto (daily/wkly)"),
        ("S3_weather", "Weather"),
        ("S4a_fin_daily", "Financials (daily)"),
        ("S5_politics_world", "Politics & world"),
        ("S6_culture_ent", "Culture & ent."),
    ]
    buckets = [
        ("B0_deep_longshot", "1–5¢"),
        ("B1_longshot", "5–15¢"),
        ("B2_low_mid", "15–35¢"),
        ("B3_coinflip", "35–65¢"),
        ("B4_high_mid", "65–85¢"),
        ("B5_favorite", "85–95¢"),
        ("B6_deep_fav", "95–99¢"),
    ]

    vals = np.full((len(strata), len(buckets)), np.nan)
    counts = np.zeros((len(strata), len(buckets)), dtype=int)
    all_vals = []
    tot_fills = 0
    neg_count = 0
    for i, (sk, _) in enumerate(strata):
        for j, (bk, _) in enumerate(buckets):
            h2 = cells[f"{sk}|{bk}"]["h2"]
            cnt = h2["markout_1h_fill_count"]
            mk = h2["markout_1h_mean"]
            tot_fills += cnt
            counts[i, j] = cnt
            if cnt > 0 and mk is not None:
                v = mk * 100.0
                vals[i, j] = v
                all_vals.append(v)
                if v < 0:
                    neg_count += 1

    assert neg_count == 31 and len(all_vals) == 34
    assert round(float(np.median(all_vals)), 2) == -4.85
    assert tot_fills == 31228

    fig, ax = init_slide(
        "Static resting bids lost a median 4.85¢ within an hour of filling",
        "1-hour markout (cents) across 31,228 fills; 31 of 34 cells negative, most 35–85¢ cells lost 12–35¢",
        figsize=(8.0, 4.4),
        rect=(0.22, 0.17, 0.74, 0.62),
        source="Source: OsefOnchain/research · Dashed border = fewer than 100 fills",
    )
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(-0.5, len(buckets) - 0.5)
    ax.set_ylim(-0.5, len(strata) - 0.5)
    ax.invert_yaxis()

    cmap = LinearSegmentedColormap.from_list("plum_ramp", ["#F4EDF6", "#DEC5E6", "#A66DB5", "#6A1E7D"])

    for i in range(len(strata)):
        for j in range(len(buckets)):
            v = vals[i, j]
            cnt = counts[i, j]
            is_thin = (0 < cnt < 100)
            if np.isnan(v):
                bg_c, fg_c, label = WASH, MUTED, "n/a"
            elif v >= 0:
                bg_c, fg_c, label = "#F5E8C8", "#7A5200", f"+{v:.1f}¢"
            else:
                norm_v = min(1.0, max(0.0, abs(v) / 30.0))
                bg_c = cmap(norm_v)
                r_c, g_c, b_c = bg_c[:3]
                lum = 0.2126 * r_c + 0.7152 * g_c + 0.0722 * b_c
                fg_c = "#FFFFFF" if lum < 0.30 else INK
                if -0.1 < v < 0.0:
                    label = f"{v:.2f}¢".replace("-", "−")
                else:
                    label = f"{v:.1f}¢".replace("-", "−")

            edge_c = MUTED if is_thin else (GRID if np.isnan(v) else "none")
            ls = "--" if is_thin else "-"
            lw = 0.9 if is_thin else 0.6
            rect = FancyBboxPatch(
                (j - 0.45, i - 0.39), 0.90, 0.78,
                boxstyle="round,pad=0.0,rounding_size=0.03",
                facecolor=bg_c, edgecolor=edge_c, linestyle=ls, linewidth=lw, zorder=2
            )
            ax.add_patch(rect)
            ax.text(
                j, i, label,
                fontfamily=FONT_MONO, fontsize=8.8,
                fontweight="bold" if (not np.isnan(v) and (v <= -15.0 or v >= 0)) else "normal",
                color=fg_c, ha="center", va="center", zorder=3
            )

    ax.set_xticks(range(len(buckets)))
    ax.set_xticklabels([b[1] for b in buckets], fontfamily=FONT_MONO, fontsize=8.8, color=INK)
    ax.set_yticks(range(len(strata)))
    ax.set_yticklabels([s[1] for s in strata], fontfamily=FONT_SANS, fontsize=9.4, fontweight="bold", color=INK)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Maker resting-bid price bucket", fontsize=9.0, color=MUTED, labelpad=8)

    fig.savefig(FIG_DIR / "s2_1_pm1_adverse_selection.png")
    plt.close(fig)


def make_s2_2_pm1_tail_capacity() -> None:
    """Monthly net profit ($50k cap, 95% CIs) for top low-variance favorite cells vs. $500/mo floor."""
    data = json.loads((DATA_DIR / "tracks/11_pm1_kalshi_maker/pm1_results.json").read_text(encoding="utf-8"))
    cells = data["analysis"]["cells"]

    s2_b6 = cells["S2_crypto_long|B6_deep_fav"]["h2"]
    s5_b6 = cells["S5_politics_world|B6_deep_fav"]["h2"]
    s6_b5 = cells["S6_culture_ent|B5_favorite"]["h2"]
    s6_b6 = cells["S6_culture_ent|B6_deep_fav"]["h2"]
    imp_s2_b6 = s2_b6["sensitivities"]["improve_1c"]

    assert round(s2_b6["monthly_usd"]) == 193
    assert round(imp_s2_b6["monthly_usd"]) == -300
    assert round(s5_b6["monthly_usd"]) == 218
    assert round(s6_b5["monthly_usd"]) == 248
    assert round(s6_b6["monthly_usd"]) == 57

    rows = [
        ("Culture & ent. (95–99¢)\n13 filled markets", s6_b6["monthly_usd"], s6_b6["monthly_usd_ci_lo"], s6_b6["monthly_usd_ci_hi"], 0.0),
        ("Culture & ent. (85–95¢)\n10 filled markets", s6_b5["monthly_usd"], s6_b5["monthly_usd_ci_lo"], s6_b5["monthly_usd_ci_hi"], 1.0),
        ("Politics & world (95–99¢)\n33 filled markets", s5_b6["monthly_usd"], s5_b6["monthly_usd_ci_lo"], s5_b6["monthly_usd_ci_hi"], 2.0),
        ("Crypto daily/wkly (95–99¢)\n35 filled markets", s2_b6["monthly_usd"], s2_b6["monthly_usd_ci_lo"], s2_b6["monthly_usd_ci_hi"], 3.0),
    ]

    fig, ax = init_slide(
        "All four leading favorite niches stayed below $500/mo",
        "Simulated monthly net profit on a $50k cap over 60 days (95% CIs)",
        figsize=(8.0, 3.9),
        rect=(0.27, 0.16, 0.69, 0.62),
        source="Source: OsefOnchain/research · 1¢ bid sensitivity in Table 2",
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.axvspan(500, 620, color=WASH, zorder=0)
    ax.axvline(500.0, color=INK, linewidth=1.3, linestyle="--", zorder=2)

    for label, est, lo, hi, yi in rows:
        ax.plot([lo, hi], [yi, yi], color=OCHRE, linewidth=4.0, solid_capstyle="round", zorder=3)
        ax.scatter([est], [yi], s=66, color=INK, zorder=4)
        ax.text(
            est, yi + 0.21, txt(f"+${est:.0f}/mo (${lo:.0f}–${hi:.0f})"),
            fontfamily=FONT_MONO, fontsize=8.4, fontweight="bold", color=INK, va="bottom", ha="center", zorder=6
        )

    ax.text(490, 3.60, txt("← Below floor"), fontfamily=FONT_SANS, fontsize=8.4, color=MUTED, ha="right", va="bottom")
    ax.text(508, 3.60, txt("Meets floor →"), fontfamily=FONT_SANS, fontsize=8.4, fontweight="bold", color=INK, ha="left", va="bottom")

    ax.set_yticks([r[4] for r in rows])
    ax.set_yticklabels([r[0] for r in rows], fontfamily=FONT_SANS, fontsize=9.0, color=INK)
    ax.set_xlim(0, 620)
    ax.set_ylim(-0.45, 3.85)
    ax.set_xticks([0, 100, 200, 300, 400, 500, 600])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v:.0f}")))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(8.6)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Monthly net profit ($/month, ex-interest)", fontsize=9.0, color=MUTED, labelpad=6)

    fig.savefig(FIG_DIR / "s2_2_pm1_tail_capacity.png")
    plt.close(fig)


def make_s3_1_pm2_attrition_funnel() -> None:
    """Typographic numeric cascade across 1,069,327 valid identical snapshots in PM-2."""
    res = json.loads((DATA_DIR / "tracks/13_pm2_crossvenue/pm2_results.json").read_text(encoding="utf-8"))
    gc = json.loads((DATA_DIR / "tracks/13_pm2_crossvenue/pm2_gross_crossing_summary.json").read_text(encoding="utf-8"))

    n_valid = gc["identical_valid_snapshots"]
    n_gross = gc["gross_lt_1_00_direction_snapshots_total"]
    b = gc["gross_edge_buckets"]
    n_ge3c = b["3c_to_5c"] + b["ge_5c"]
    n_hurdle = res["ambiguous_failure_mode_1"]["identical_hurdle_pos_snaps"]
    n_fills = res["primary_verdict"]["portfolio_50k_segmented"]["n_fills_admitted"]

    assert n_valid == 1069327 and n_gross == 84514 and n_ge3c == 4906 and n_hurdle == 2 and n_fills == 0

    fig = plt.figure(figsize=(8.0, 4.3), facecolor=BG)
    ax = fig.add_axes([0.035, 0.08, 0.93, 0.72], facecolor=BG)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    fig.text(0.035, 0.945, txt("84,514 gross cross-venue crossings collapsed to zero capturable fills"), fontfamily=FONT_SERIF, fontsize=13.8, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.035, 0.875, txt("Kalshi vs. Polymarket US attrition on 258 identical non-sports contracts (Nov 30–Dec 3, 2026)"), fontfamily=FONT_SANS, fontsize=9.4, color=MUTED, ha="left", va="top")
    fig.text(0.035, 0.025, txt("Source: OsefOnchain/research"), fontfamily=FONT_SANS, fontsize=8.4, color=MUTED, ha="left", va="bottom")

    stages = [
        ("1,069,327", "Valid paired snapshots across 67.4 active hours", "Baseline", INK),
        ("84,514", "Combined asks below $1.00 before fees (either direction)", "÷13  (7.9%)", INK),
        ("4,906", "Gross spread ≥3¢ (minimum needed to approach fee breakeven)", "÷17  (5.8%)", PLUM),
        ("2", "Net positive after fees, lock-up, and $1 floor (US Measles > 7,500)", "÷2,453  (0.04%)", PLUM),
        ("0", "Capturable fills lasting ≥31s across all 9 fee and capital models", "None survived", PLUM),
    ]

    y_positions = [4.30, 3.32, 2.34, 1.36, 0.38]
    ax.text(9.85, 4.86, "vs. row above", fontfamily=FONT_SANS, fontsize=8.0, color=MUTED, ha="right", va="bottom")
    for idx, (yc, (num, desc, step, col)) in enumerate(zip(y_positions, stages)):
        if idx > 0:
            ax.plot([0.1, 9.9], [yc + 0.49, yc + 0.49], color=GRID, linewidth=0.9)
        ax.text(1.85, yc, num, fontfamily=FONT_MONO, fontsize=15.0, fontweight="bold", color=col, ha="right", va="center")
        ax.text(2.15, yc, txt(desc), fontfamily=FONT_SANS, fontsize=9.4, color=INK, ha="left", va="center")
        ax.text(9.85, yc, step, fontfamily=FONT_SANS, fontsize=9.0, fontweight="bold" if idx >= 2 else "normal", color=col if idx >= 2 else MUTED, ha="right", va="center")

    fig.savefig(FIG_DIR / "s3_1_pm2_attrition_funnel.png")
    plt.close(fig)


def make_s3_2_pm2_gross_buckets() -> None:
    """Distribution of the 84,514 gross <$1.00 direction-snapshots by spread bucket."""
    gc = json.loads((DATA_DIR / "tracks/13_pm2_crossvenue/pm2_gross_crossing_summary.json").read_text(encoding="utf-8"))
    b = gc["gross_edge_buckets"]
    tot = gc["gross_lt_1_00_direction_snapshots_total"]
    assert tot == 84514

    cats = [
        ("<1¢", b["lt_1c"], BAR_GREY),
        ("1–2¢", b["1c_to_2c"], BAR_GREY),
        ("2–3¢", b["2c_to_3c"], BAR_GREY),
        ("3–5¢", b["3c_to_5c"], PLUM_SOFT),
        ("≥5¢", b["ge_5c"], PLUM),
    ]
    lt3 = b["lt_1c"] + b["1c_to_2c"] + b["2c_to_3c"]
    ge3 = b["3c_to_5c"] + b["ge_5c"]
    assert lt3 == 79608 and ge3 == 4906

    fig, ax = init_slide(
        "94.2% of cross-venue crossings were under 3¢—too small for fees",
        "Breakdown of all 84,514 gross <$1.00 crossings on identical non-sports pairs",
        figsize=(8.0, 4.3),
        rect=(0.10, 0.16, 0.86, 0.64),
    )
    ax.grid(True, axis="y", color=GRID, linewidth=0.9)
    ax.axvspan(-0.45, 2.45, color=WASH, alpha=0.85, zorder=0)
    ax.axvline(2.5, color=INK, linewidth=1.1, linestyle="--", zorder=2)

    x = np.arange(len(cats))
    counts = [c[1] for c in cats]
    cols = [c[2] for c in cats]
    ax.bar(x, counts, width=0.56, color=cols, zorder=3)

    for xi, (_, cnt, _) in zip(x, cats):
        pct = cnt / tot * 100.0
        ax.text(
            xi, cnt + 1500, f"{cnt:,}\n({pct:.1f}%)",
            fontfamily=FONT_MONO, fontsize=8.6,
            fontweight="bold" if xi >= 3 else "normal",
            color=PLUM if xi >= 3 else INK,
            ha="center", va="bottom",
        )

    ax.text(
        1.0, 72500,
        "79,608 crossings (94.2%) under 3¢:\nwiped out by two-leg taker fees and lock-up",
        fontfamily=FONT_SANS, fontsize=8.8, fontweight="bold", color=MUTED, ha="center", va="center",
    )
    ax.plot([2.72, 2.72, 4.28, 4.28], [16000, 18500, 18500, 16000], color=PLUM, linewidth=0.9)
    ax.text(
        3.50, 22000,
        "4,906 crossings (5.8%) ≥3¢:\nmostly 0.01–0.02 contract dust\nor <31s single-tick flashes",
        fontfamily=FONT_SANS, fontsize=8.8, fontweight="bold", color=PLUM, ha="center", va="bottom",
    )

    ax.set_xticks(x)
    ax.set_xticklabels([c[0] for c in cats], fontfamily=FONT_MONO, fontsize=9.2, color=INK)
    ax.set_ylim(0, 82000)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{int(v/1000)}k" if v > 0 else "0"))
    for lab in ax.get_yticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(8.8)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Gross spread before fees ($1.00 minus combined asks)", fontsize=9.0, color=MUTED, labelpad=6)

    fig.savefig(FIG_DIR / "s3_2_pm2_gross_buckets.png")
    plt.close(fig)


def make_s4_1_weekend_iv_priced() -> None:
    """Horizontal dumbbell chart of weekday/Friday vs. weekend/Saturday vol (F2 Stage-0)."""
    dev_path = DATA_DIR / "governance/DEVIATIONS_PHASE3_PUBLIC.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if dev_path.exists():
        dev_txt = dev_path.read_text(encoding="utf-8")
        f2_line = [ln for ln in dev_txt.splitlines() if "`F2` (Kalshi BTC/ETH" in ln][0]
        assert "32.1%" in f2_line and "47.3%" in f2_line
        assert "34.7%" in f2_line and "54.4%" in f2_line
        assert "41.9%" in f2_line and "62.5%" in f2_line
        assert "0.77×" in f2_line
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))["article2_prechecks"]["f2_weekend_iv"]
        assert notes["btc_realized_weekend_pct"] == 32.1
        assert notes["btc_realized_weekday_pct"] == 47.3
        assert notes["btc_kalshi_sat_iv_pct"] == 34.7
        assert notes["btc_kalshi_fri_iv_pct"] == 54.4
        assert notes["eth_kalshi_sat_iv_pct"] == 41.9
        assert notes["eth_kalshi_fri_iv_pct"] == 62.5
        assert notes["eth_realized_ratio"] == 0.77
    else:
        raise FileNotFoundError("Missing DEVIATIONS_PHASE3_PUBLIC.md and exploratory_audit_notes.json")

    groups = [
        ("Kalshi ETH implied vol\n(single snapshot, Nov 28)", 62.5, 41.9),
        ("Kalshi BTC implied vol\n(single snapshot, Nov 28)", 54.4, 34.7),
        ("BTC realized vol\n(2025–2026 avg)", 47.3, 32.1),
    ]

    fig, ax = init_slide(
        "Kalshi Saturday books already slash implied volatility by a third",
        "Weekday/Friday vs. weekend/Saturday annualized volatility (%)",
        figsize=(8.0, 4.1),
        rect=(0.30, 0.21, 0.65, 0.59),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)

    y = np.arange(len(groups))
    for yi, (lbl, v_day, v_end) in zip(y, groups):
        ratio = v_end / v_day
        ax.annotate(
            "", xy=(v_end, yi), xytext=(v_day, yi),
            arrowprops=dict(arrowstyle="->", color=PLUM, lw=2.2), zorder=3
        )
        ax.scatter([v_day], [yi], s=75, color=GREY, zorder=4)
        ax.scatter([v_end], [yi], s=85, color=PLUM, zorder=5)
        ax.text(v_day + 1.2, yi, f"{v_day:.1f}%", fontfamily=FONT_MONO, fontsize=9.0, color=MUTED, va="center", ha="left")
        ax.text(v_end - 1.2, yi, f"{v_end:.1f}% ({ratio:.2f}×)", fontfamily=FONT_MONO, fontsize=9.0, fontweight="bold", color=PLUM, va="center", ha="right")

    ax.text(54.4, 2.38, "Weekday / Friday", fontfamily=FONT_SANS, fontsize=8.4, fontweight="bold", color=MUTED, ha="center", va="bottom")
    ax.text(32.1, 2.38, "Weekend / Saturday", fontfamily=FONT_SANS, fontsize=8.4, fontweight="bold", color=PLUM, ha="center", va="bottom")

    ax.text(
        43.0, -0.52,
        "ETH realized weekend vol fell to 0.77× weekday — Kalshi cut ETH IV even further (0.67×)",
        fontfamily=FONT_SANS, fontsize=8.5, color=MUTED, ha="center", va="top",
    )

    ax.set_yticks(y)
    ax.set_yticklabels([g[0] for g in groups], fontfamily=FONT_SANS, fontsize=9.2, fontweight="bold", color=INK)
    ax.set_xlim(18, 70)
    ax.set_ylim(-0.75, 2.65)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(8.8)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Annualized volatility (%)", fontsize=9.0, color=MUTED, labelpad=6)

    fig.savefig(FIG_DIR / "s4_1_weekend_iv_priced.png")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_s2_1_pm1_adverse_selection()
    make_s2_2_pm1_tail_capacity()
    make_s3_1_pm2_attrition_funnel()
    make_s3_2_pm2_gross_buckets()
    make_s4_1_weekend_iv_priced()
    print(f"Generated 5 Substack-scaled Article 2 charts in {FIG_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
