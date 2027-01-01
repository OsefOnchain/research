"""Render Substack-ready PNG tables for Article 2 strictly from data/.

Substack does not natively render Markdown pipe tables. This script generates
Substack-scaled (~1680px wide) C2 Outcome Badges PNG tables in figures/article2/
reading strictly from frozen files in data/ (never modifies data/).
"""
from __future__ import annotations

import json
import os
import pathlib
import textwrap

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures" / "article2"
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp" / "mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

if "text.parse_math" in plt.rcParams:
    plt.rcParams["text.parse_math"] = False

BG = "#F7F7F5"
INK = "#0B0B0E"
MUTED = "#6B6F76"
HDR_BG = "#2A1F31"
HDR_FG = "#FFFFFF"
ROW_EVEN = "#FFFFFF"
ROW_ODD = "#E7E7E2"
RULE = "#94969B"

FONT_SERIF = ["Georgia", "Cambria", "serif"]
FONT_SANS = ["Franklin Gothic Medium", "Arial", "sans-serif"]
FONT_MONO = ["Consolas", "monospace"]

plt.rcParams.update({
    "font.family": FONT_SANS,
    "figure.facecolor": BG,
    "savefig.facecolor": BG,
    "savefig.dpi": 200,
})


def badge_colors(txt_lower: str) -> tuple[str, str, str]:
    if "invalid run" in txt_lower:
        return "#EFE5F4", "#541864", "#AE81BD"
    if "ruled out" in txt_lower or "stage-0" in txt_lower:
        return "#EAEAE5", "#3A3D42", "#B5B7B2"
    if "inconclusive" in txt_lower:
        return "#EFE5F4", "#541864", "#AE81BD"
    return "#E6E8EB", "#2B303A", "#AEB3BA"


def render_c2_table(
    out_path: pathlib.Path,
    title: str,
    subtitle: str,
    source: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    col_aligns: list[str],
    wrap_widths: list[int],
    outcome_col_idx: int,
    muted_rows: set[int] | None = None,
    mono_cols: set[int] | None = None,
    accent_cells: set[tuple[int, int]] | None = None,
    subtags: dict[int, str] | None = None,
    fig_w: float = 8.4,
    font_size: float = 8.4,
) -> None:
    muted_rows = muted_rows or set()
    mono_cols = mono_cols or set()
    accent_cells = accent_cells or set()
    subtags = subtags or {}

    wrapped_rows, row_lines = [], []
    for r_idx, r in enumerate(rows):
        wr, ml = [], 1
        for c_idx, (c, w) in enumerate(zip(r, wrap_widths)):
            wc = "\n".join(
                textwrap.fill(part, width=w, break_long_words=False, break_on_hyphens=False)
                for part in c.split("\n")
            )
            if c_idx == 0 and r_idx in subtags:
                wc = f"{wc}\n{subtags[r_idx]}"
            wr.append(wc)
            ml = max(ml, wc.count("\n") + 1)
        wrapped_rows.append(wr)
        row_lines.append(ml)

    wrapped_headers = [
        textwrap.fill(h, width=w, break_long_words=False, break_on_hyphens=False)
        for h, w in zip(headers, wrap_widths)
    ]
    header_lines = max(h.count("\n") + 1 for h in wrapped_headers)
    line_h = 0.21
    header_h = header_lines * line_h + 0.24
    row_heights = [n * line_h + 0.16 for n in row_lines]
    total_table_h = header_h + sum(row_heights)
    top_margin, bottom_margin = 0.92, 0.42
    fig_h = top_margin + total_table_h + bottom_margin

    fig = plt.figure(figsize=(fig_w, fig_h), facecolor=BG)
    ax = fig.add_axes([0.025, bottom_margin / fig_h, 0.95, total_table_h / fig_h], facecolor=BG)
    total_w = sum(col_widths)
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_table_h)
    ax.axis("off")

    fig.text(0.025, 1.0 - 0.18 / fig_h, title, fontfamily=FONT_SERIF, fontsize=13.2, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.025, 1.0 - 0.54 / fig_h, subtitle, fontfamily=FONT_SANS, fontsize=8.8, color=MUTED, ha="left", va="top")
    fig.text(0.025, 0.11 / fig_h, source, fontfamily=FONT_SANS, fontsize=8.0, color=MUTED, ha="left", va="bottom")

    x_starts = [0.0]
    for w in col_widths[:-1]:
        x_starts.append(x_starts[-1] + w)

    y_top = total_table_h
    y_hdr_bot = y_top - header_h
    ax.add_patch(Rectangle((0, y_hdr_bot), total_w, header_h, facecolor=HDR_BG, edgecolor="none", zorder=1))
    for h_txt, x0, w, al in zip(wrapped_headers, x_starts, col_widths, col_aligns):
        hx = (x0 + w - 0.10) if al == "right" else (x0 + w / 2 if al == "center" else x0 + 0.10)
        ax.text(hx, y_hdr_bot + header_h / 2, h_txt, fontfamily=FONT_SANS, fontsize=font_size + 0.2, fontweight="bold", color=HDR_FG, ha=al, va="center", linespacing=1.22, zorder=3)

    cur_y = y_hdr_bot
    for i, (wr, rh) in enumerate(zip(wrapped_rows, row_heights)):
        y_bot = cur_y - rh
        rbg = ROW_ODD if i % 2 == 1 else ROW_EVEN
        ax.add_patch(Rectangle((0, y_bot), total_w, rh, facecolor=rbg, edgecolor="none", zorder=1))
        ax.plot([0, total_w], [y_bot, y_bot], color=RULE, linewidth=0.9, zorder=2)

        is_muted_row = i in muted_rows
        for j, (ct, x0, w, al) in enumerate(zip(wr, x_starts, col_widths, col_aligns)):
            if j == outcome_col_idx:
                bg_b, fg_b, ec_b = badge_colors(ct.lower())
                n_pill_lines = ct.count("\n") + 1
                pill_h = min(rh - 0.12, n_pill_lines * 0.20 + 0.14)
                pill_y = y_bot + (rh - pill_h) / 2
                pad_x = 0.07
                pill = FancyBboxPatch(
                    (x0 + pad_x, pill_y),
                    w - 2 * pad_x,
                    pill_h,
                    boxstyle="round,pad=0.0,rounding_size=0.06",
                    facecolor=bg_b, edgecolor=ec_b, linewidth=0.9, zorder=3,
                )
                ax.add_patch(pill)
                ax.text(x0 + 0.13, y_bot + rh / 2, ct, fontfamily=FONT_SANS, fontsize=font_size - 0.5, fontweight="bold", color=fg_b, ha="left", va="center", linespacing=1.18, zorder=4)
                continue

            if j == 0 and i in subtags:
                main_part, tag_part = ct.rsplit("\n", 1)
                ax.text(x0 + 0.10, y_bot + rh / 2 + 0.08, main_part, fontfamily=FONT_SANS, fontsize=font_size, fontweight="bold", color=INK, ha=al, va="center", linespacing=1.18, zorder=3)
                ax.text(x0 + 0.10, y_bot + rh / 2 - (main_part.count("\n") + 1) * 0.10 - 0.06, tag_part, fontfamily=FONT_SANS, fontsize=font_size - 1.0, color=MUTED, ha=al, va="center", zorder=3)
                continue

            is_accent = (i, j) in accent_cells
            wt = "bold" if (j == 0 or is_accent) else "normal"
            ff = FONT_MONO if j in mono_cols else FONT_SANS
            col = "#7B2D8E" if is_accent else (MUTED if (is_muted_row and j in {1, 2, 3, 4}) else INK)
            cx = (x0 + w - 0.10) if al == "right" else (x0 + w / 2 if al == "center" else x0 + 0.10)
            ax.text(cx, y_bot + rh / 2, ct, fontfamily=ff, fontsize=font_size - (0.3 if j in mono_cols else 0.0), fontweight=wt, color=col, ha=al, va="center", linespacing=1.22, zorder=3)
        cur_y = y_bot

    ax.add_patch(Rectangle((0, 0), total_w, total_table_h, facecolor="none", edgecolor=HDR_BG, linewidth=1.6, zorder=5))
    fig.savefig(out_path)
    plt.close(fig)


def make_s1_1_scorecard() -> None:
    """Table 1 (s1_1_scorecard.png): Complete US prediction-market scorecard in C2 Badges style."""
    pm1 = json.loads((DATA_DIR / "tracks/11_pm1_kalshi_maker/pm1_results.json").read_text(encoding="utf-8"))
    pm2 = json.loads((DATA_DIR / "tracks/13_pm2_crossvenue/pm2_results.json").read_text(encoding="utf-8"))
    gc = json.loads((DATA_DIR / "tracks/13_pm2_crossvenue/pm2_gross_crossing_summary.json").read_text(encoding="utf-8"))
    assert pm1["validity_gate"]["volume_markets_checked"] == 26832
    assert pm1["analysis"]["gating_verdict_counts"] == {"FAIL": 14, "INCONCLUSIVE (R1)": 26, "INCONCLUSIVE (R6)": 2}
    assert round(pm2["validity_gates"]["active_hours"], 2) == 67.38
    assert gc["gross_lt_1_00_direction_snapshots_total"] == 84514

    dev_path = DATA_DIR / "governance/DEVIATIONS_PHASE3_PUBLIC.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if dev_path.exists():
        dev_txt = dev_path.read_text(encoding="utf-8")
        assert "0/511" in dev_txt and "-11.62c/trade" in dev_txt and "34.7%" in dev_txt
    elif notes_path.exists():
        pre = json.loads(notes_path.read_text(encoding="utf-8"))["article2_prechecks"]
        assert pre["pm3_deribit"]["strikes_ge_3c_edge"] == 0
        assert pre["pm3_deribit"]["daily_weekly_strikes"] == 511
        assert pre["f1_aaa_gas"]["oos_mean_cents_per_trade"] == -11.62
        assert pre["f2_weekend_iv"]["btc_kalshi_sat_iv_pct"] == 34.7
    else:
        raise FileNotFoundError("Missing DEVIATIONS_PHASE3_PUBLIC.md and exploratory_audit_notes.json")

    headers = ["Study", "What was tested", "Main finding", "Outcome"]
    subtags = {
        0: "Pre-registered",
        1: "Pre-registered",
        2: "Quick pre-check",
        3: "Quick pre-check",
        4: "Quick pre-check",
    }
    rows = [
        [
            "Kalshi static passive market making",
            "60 days (Sep 21–Nov 19, 2026), 26,832 settled single-outcome markets, 9 categories",
            "0/42 non-sports cells passed (14 failed, 26 thin, 2 single-day); 31/34 negative 1-hour markout (median cell −4.85¢); top positive-CI favorite CIs $78–$336 and $94–$367/mo",
            "Closed — no pass",
        ],
        [
            "Kalshi ↔ Polymarket US taker arbitrage",
            "72h scheduled live order-book log (67.38h active after Dec 3 network outage), 258 identical non-sports contracts",
            "84,514 gross <$1.00 crossings → 2 single-tick hits → 0 fills ≥31s ($0/mo) across all 9 models at 96.7th-percentile BTC vol",
            "Invalid run (fail) — not re-powered; practical kill",
        ],
        [
            "Crypto strikes vs. Deribit options",
            "Live scan: 585 Kalshi BTC/ETH strikes (511 daily/wkly) + 45 Polymarket US BTC markets vs. Deribit",
            "0/511 daily/weekly strikes ≥3¢ net taker edge (0.5¢ median gap, 1.0¢ spread); Polymarket US top-of-book depth $4–$8",
            "Ruled out in pre-check",
        ],
        [
            "Daily AAA gas vs. lagged RBOB",
            "121 daily AAA gas prints (Jul–Nov 2026) vs. prior-day 18:00 quotes (32 out-of-sample trades, 15 events)",
            "Next-day AAA tracked prior 3-day drift (+0.622) and lagged RBOB (+0.413), yet averaged −11.62¢/trade out of sample (5/15 events positive)",
            "Ruled out in pre-check",
        ],
        [
            "BTC/ETH weekend implied volatility",
            "2025–2026 realized weekend vol vs. single Nov 28 Saturday Kalshi strike snapshot",
            "Weekend realized vol fell to 0.68× (BTC) and 0.77× (ETH), and Kalshi already slashes Sat IV (BTC 34.7% vs. 54.4%; ETH 41.9% vs. 62.5%)",
            "Ruled out in pre-check",
        ],
    ]

    render_c2_table(
        out_path=FIG_DIR / "s1_1_scorecard.png",
        title="Table 1. Summary of US prediction-market screens and pre-checks",
        subtitle="Two pre-registered studies and three quick live pre-checks across Kalshi and Polymarket US (strictly read-only).",
        source="Source: OsefOnchain/research · Pre-registered results, spot checks, and live pre-check logs.",
        headers=headers,
        rows=rows,
        col_widths=[1.85, 2.20, 2.65, 1.70],
        col_aligns=["left", "left", "left", "left"],
        wrap_widths=[22, 27, 34, 20],
        outcome_col_idx=3,
        subtags=subtags,
        fig_w=8.4,
        font_size=8.2,
    )


def make_s2_3_pm1_top_cells() -> None:
    """Table 2 (s2_3_pm1_top_cells.png): Why the strongest Kalshi passive maker niches still didn't pass."""
    pm1 = json.loads((DATA_DIR / "tracks/11_pm1_kalshi_maker/pm1_results.json").read_text(encoding="utf-8"))
    cells = pm1["analysis"]["cells"]

    specs = [
        ("S2_crypto_long|B6_deep_fav", "Crypto daily/wkly (95–99¢)", "Inconclusive (thin sample; below $500/mo floor; 1-upset fragile)"),
        ("S5_politics_world|B6_deep_fav", "Politics & world (95–99¢)", "Inconclusive (thin sample; below $500/mo floor; 0 upsets seen)"),
        ("S6_culture_ent|B5_favorite", "Culture & ent. (85–95¢)", "Inconclusive (only 8 episodes, 10 markets; CI < $500/mo)"),
        ("S6_culture_ent|B6_deep_fav", "Culture & ent. (95–99¢)", "Inconclusive (3.4% ann. < 11.5% bar; only 13 markets)"),
    ]

    rows = []
    for key, label, reason in specs:
        h2 = cells[key]["h2"]
        imp = h2["sensitivities"]["improve_1c"]
        mo = h2["monthly_usd"]
        lo = h2["monthly_usd_ci_lo"]
        hi = h2["monthly_usd_ci_hi"]
        imp_mo = imp["monthly_usd"]
        imp_rocl = imp["rocl_port"] * 100.0
        rows.append([
            label,
            f"{h2['filled_markets']}",
            f"+${mo:,.0f}/mo\n(${lo:,.0f}–${hi:,.0f})",
            f"${h2['k_eff_50k']:,.0f}",
            f"{'+' if imp_mo >= 0 else '−'}${abs(imp_mo):,.0f}/mo\n({f'{imp_rocl:+.1f}'.replace('-', '−')}% ann.)",
            reason,
        ])

    headers = ["Market niche", "Markets", "Base P&L (95% CI)", "Peak capital", "+1¢ bid lift", "Outcome"]
    render_c2_table(
        out_path=FIG_DIR / "s2_3_pm1_top_cells.png",
        title="Table 2. Why the strongest Kalshi passive maker niches still didn't pass",
        subtitle="The four leading non-sports favorite niches under a $50,000 cap (60 days, 1¢ trade-through fill model).",
        source="Source: OsefOnchain/research · Excludes 2 daily Financials cells (4 & 6 markets) distorted by a 256× sampling weight; unweighted edge was flat.",
        headers=headers,
        rows=rows,
        col_widths=[1.70, 0.72, 1.55, 0.98, 1.30, 2.15],
        col_aligns=["left", "center", "left", "right", "left", "left"],
        wrap_widths=[19, 8, 18, 11, 16, 25],
        outcome_col_idx=5,
        mono_cols={1, 2, 3, 4},
        accent_cells={(0, 4)},
        fig_w=8.4,
        font_size=8.2,
    )


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_s1_1_scorecard()
    make_s2_3_pm1_top_cells()
    print(f"Generated 2 Substack-scaled Article 2 PNG tables in {FIG_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
