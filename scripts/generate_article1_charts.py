"""Generate reproducible publication figures for Article 1 strictly from data/.

Reads strictly from frozen files inside data/ (never modifies data/).
Outputs 10 Print Essay PNG charts into figures/article1/ in section-gallery order (s2_1..s7_2).
"""
from __future__ import annotations

import json
import os
import pathlib
import re

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures" / "article1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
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
    figsize: tuple[float, float] = (11.0, 5.4),
    rect: tuple[float, float, float, float] = (0.09, 0.16, 0.85, 0.60),
    source: str = "Source: OsefOnchain/research",
) -> tuple[plt.Figure, plt.Axes]:
    fig = plt.figure(figsize=figsize, facecolor=BG)
    ax = fig.add_axes(rect, facecolor=BG)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_axisbelow(True)
    fig.text(0.04, 0.942, txt(title), fontfamily=FONT_SERIF, fontsize=16.5, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.875, txt(subtitle), fontfamily=FONT_SANS, fontsize=10.8, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.025, txt(source), fontfamily=FONT_SANS, fontsize=9.2, color=MUTED, ha="left", va="bottom")
    return fig, ax


def make_s2_1_cbxrp_dislocation() -> None:
    content = (DATA_DIR / "tracks/08_n5_cbalt_inventory/vault_identity_check.md").read_text(encoding="utf-8")
    sec = content.split("### 3.2 Base DEX vs. Coinbase Spot Dislocation Duration")[1]
    aerod_gap, univ3_gap = [], []
    for line in sec.splitlines():
        if not line.startswith("| `B_first"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        aerod = float(cols[2].replace("*", "").replace("`", "").replace("$", ""))
        univ3 = float(cols[3].replace("*", "").replace("`", "").replace("$", ""))
        cb = float(cols[4].replace("*", "").replace("`", "").replace("$", ""))
        aerod_gap.append((aerod / cb - 1.0) * 100.0)
        univ3_gap.append((univ3 / cb - 1.0) * 100.0)
    assert len(aerod_gap) == 12

    x = np.arange(12)
    x_labels = ["-0.2s", "0s", "+0.2s", "+2s", "+5s", "+20s", "+47s", "+60s", "+70s", "+2m", "+5m", "+10m"]

    fig, ax = init_slide(
        "Public DEX prices stayed 11–12% below Coinbase for over 70 seconds",
        "Nov 8 Base cbXRP cascade: public pool prices vs. Coinbase spot and private vault fill",
        rect=(0.08, 0.17, 0.62, 0.59),
    )
    ax.grid(True, axis="y", color=GRID, linewidth=0.9)
    ax.axvspan(1, 8, color=PLUM_BAND, alpha=0.85, zorder=0)
    ax.axhline(0.0, color=INK, linewidth=1.1, zorder=2)
    ax.axhline(-1.19, color=OCHRE, linestyle="--", linewidth=1.8, zorder=2)

    ax.plot(x, aerod_gap, color=PLUM, linewidth=2.6, marker="o", markersize=5.2, zorder=4)
    ax.plot(x, univ3_gap, color=PLUM_SOFT, linewidth=2.2, linestyle="--", marker="s", markersize=4.6, zorder=3)

    ax.text(11.35, 0.0, "Coinbase spot (0%)", fontsize=10.6, color=INK, va="center", ha="left")
    ax.text(11.35, -1.19, "Private vault (-1.19%)", fontsize=10.6, fontweight="bold", color=OCHRE, va="center", ha="left")
    ax.text(11.35, aerod_gap[-1] - 0.1, f"Aerodrome DEX ({aerod_gap[-1]:.1f}%)", fontsize=10.4, fontweight="bold", color=PLUM, va="center", ha="left")
    ax.text(11.35, univ3_gap[-1] - 0.55, f"Uniswap v3 DEX ({univ3_gap[-1]:.1f}%)", fontsize=10.4, color=PLUM_SOFT, va="center", ha="left")

    ax.text(4.5, -5.2, "Public DEXs stayed -11% to -12%\nfor >70s before gradual refill", fontsize=10.4, fontweight="bold", color=PLUM, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.38", facecolor=BG, edgecolor=PLUM, lw=0.9))

    ax.set_xticks(x)
    ax.set_xticklabels(x_labels, fontfamily=FONT_MONO, fontsize=9.8)
    ax.set_xlim(-0.4, 11.2)
    ax.set_ylim(-13.8, 2.0)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_yticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Time since borrower became liquidatable (non-linear milestone scale)", fontsize=10.2, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "s2_1_cbxrp_dislocation.png")
    plt.close(fig)


def make_s2_2_cbxrp_unwind_capacity() -> None:
    content = (DATA_DIR / "tracks/07_postdenim_base/unwind_check_results.md").read_text(encoding="utf-8")
    sec = content.split("### `cbXRP/USDC` Wave")[1].split("### `cbBTC/USDC` Wave")[0]
    sizes, pnl_b0, pnl_b1 = [], [], []
    for line in sec.splitlines():
        if not line.startswith("| `"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        sizes.append(int(cols[0].replace("`", "").replace("cbXRP", "").replace(",", "").strip()) / 1000.0)
        pnl_b0.append(float(cols[2].replace("$", "").replace(",", "")) / 1000.0)
        pnl_b1.append(float(cols[3].replace("$", "").replace(",", "")) / 1000.0)
    assert len(sizes) == 7

    fig, ax = init_slide(
        "Unwinding on public DEXs loses $8.9k–$10.7k; private vault made +$3,577",
        "Net profit/loss by trade size across all Base public pools combined vs. actual private vault fill",
        rect=(0.10, 0.16, 0.84, 0.60),
    )
    ax.grid(True, axis="both", color=GRID, linewidth=0.9)
    ax.axhline(0.0, color=INK, linewidth=1.2, zorder=2)

    ax.plot(sizes, pnl_b0, color=PLUM, linewidth=2.6, marker="o", markersize=5.5, zorder=4)
    ax.plot(sizes, pnl_b1, color=PLUM_SOFT, linewidth=2.3, linestyle="--", marker="s", markersize=5.0, zorder=3)
    ax.scatter([30.53], [3.577], s=180, color=OCHRE, marker="*", zorder=6)

    ax.text(29.8, 3.58, txt("Actual Trade #1 (30.5k cbXRP)\nvia private vault: +$3,577"), fontsize=10.6, fontweight="bold", color=OCHRE, ha="right", va="center",
            bbox=dict(boxstyle="round,pad=0.38", facecolor=BG, edgecolor=OCHRE, lw=1.0))
    ax.text(29.8, -6.3, "Refilled block (-$8,899)", fontsize=9.8, fontweight="bold", color=PLUM_SOFT, ha="right", va="bottom")
    ax.text(29.8, -10.9, "Initial block (-$10,723)", fontsize=9.8, fontweight="bold", color=PLUM, ha="right", va="top")
    ax.text(14.0, -9.8, txt("Same 30.5k trade on ALL public Base DEXs\nloses $8.9k to $10.7k"), fontsize=10.2, fontweight="bold", color=PLUM, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.38", facecolor=PLUM_BAND, edgecolor=PLUM, lw=0.9))
    ax.annotate(txt("Public wave cap:\n~5k cbXRP (+$65 peak)"), xy=(2.5, 0.065), xytext=(5.5, -3.2),
                fontsize=10.0, color=INK, arrowprops=dict(arrowstyle="->", color=INK, lw=1.1))

    ax.set_xlim(0, 32.5)
    ax.set_ylim(-12.5, 5.8)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"-${abs(v):.0f}k") if v < 0 else (txt(f"+${v:.0f}k") if v > 0 else txt("$0"))))
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}k"))
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Trade size unwound (thousands of cbXRP)", fontsize=10.4, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "s2_2_cbxrp_unwind_capacity.png")
    plt.close(fig)


def make_s3_1_inventory_concentration() -> None:
    """4 horizontal bars including US Spot 1s-low and Offshore Perp sensitivity benchmarks."""
    data = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))
    cell = data["results"]["cbXRP|all|ts|1.0|100000"]["regimes"]
    alt_total = data["results"]["ALT_ex_cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]["total"]

    bars = [
        ("Other 5 wrapped alts\n(US spot, 90d)", 0.0, alt_total, True),
        ("cbXRP — US spot\n(1s low hedge, 90d)", cell["US50_1sLOW"]["best"], cell["US50_1sLOW"]["total"] - cell["US50_1sLOW"]["best"], False),
        ("cbXRP — Offshore perp*\n(4.5 bps, 90d)", cell["Perp4.5_1sLOW"]["best"], cell["Perp4.5_1sLOW"]["total"] - cell["Perp4.5_1sLOW"]["best"], False),
        ("cbXRP — US spot\n(10m hedge, 90d)", cell["US50_10m"]["best"], cell["US50_10m"]["total"] - cell["US50_10m"]["best"], False),
    ]

    fig, ax = init_slide(
        "93.6% of the $100k inventory profit came from one day",
        "90-day net profit on leftover Base liquidations vs. $15,000 viability cutoff — ruled inconclusive",
        figsize=(11.0, 5.4),
        rect=(0.24, 0.16, 0.71, 0.60),
        source="Source: OsefOnchain/research · *Offshore perp is an analytical benchmark only.",
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.axvspan(15000, 16500, color=WASH, zorder=0)

    h = 0.54
    for y, (_, crash, rest, is_other) in enumerate(bars):
        if is_other:
            ax.barh([y], [rest], height=h, color=BAR_GREY, zorder=3)
            ax.text(rest + 240, y, txt(f"${rest:,.0f} across 14 episodes"), fontfamily=FONT_MONO, fontsize=10.2, color=MUTED, ha="left", va="center")
        else:
            tot = crash + rest
            sh = crash / tot * 100.0
            is_headline = (y == 3)
            ax.barh([y], [crash], height=h, color=PLUM if is_headline else PLUM_SOFT, zorder=3)
            ax.barh([y], [rest], left=[crash], height=h, color=INK, zorder=3)
            if is_headline:
                ax.text(crash / 2, y, txt(f"Nov 8 crash: ${crash:,.0f} ({sh:.1f}%)"), fontfamily=FONT_SANS, fontsize=10.2, color="white", ha="center", va="center", zorder=5)
            else:
                ax.text(crash / 2, y, txt(f"${crash:,.0f} ({sh:.1f}%)"), fontfamily=FONT_SANS, fontsize=9.8, color="white", ha="center", va="center", zorder=5)
            ax.text(tot + 240, y, txt(f"${tot:,.0f} total (${rest:,.0f} other 89d)"), fontfamily=FONT_MONO, fontsize=10.0, fontweight="bold" if is_headline else "normal", color=INK, ha="left", va="center")

    ax.axvline(15000, color=INK, linestyle="-", linewidth=1.6, zorder=4)
    ax.text(14750, 3.44, txt("90-day viability cutoff: $15,000"), fontfamily=FONT_SANS, fontsize=10.2, fontweight="bold", color=INK, ha="right", va="bottom")

    ax.set_yticks(np.arange(len(bars)))
    ax.set_yticklabels([b[0] for b in bars], fontfamily=FONT_SANS, fontsize=10.2, color=INK)
    ax.set_xlim(0, 16500)
    ax.set_ylim(-0.5, 3.72)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v/1000:.0f}k") if v > 0 else txt("$0")))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.0)
    ax.tick_params(axis="both", length=0, pad=6)
    fig.savefig(FIG_DIR / "s3_1_inventory_concentration.png")
    plt.close(fig)


def make_s3_2_inventory_market_share() -> None:
    diag = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))["diagnostics"]["cbXRP"]
    ev_non, ev_fam, ev_tot = diag["n_events"] - diag["n_family"], diag["n_family"], diag["n_events"]
    pr_non, pr_fam, pr_tot = diag["sum_realized_nonfamily"], diag["sum_realized_family"], diag["sum_realized_all"]

    non_pct = [pr_non / pr_tot * 100.0, ev_non / ev_tot * 100.0]
    fam_pct = [pr_fam / pr_tot * 100.0, ev_fam / ev_tot * 100.0]

    fig, ax = init_slide(
        "Public DEX bots already cleared 96.7% of events and 86.5% of profit",
        "90-day Base Morpho cbXRP market share: steady-state DEX bots vs. private vault family",
        figsize=(11.0, 4.7),
        rect=(0.21, 0.18, 0.72, 0.56),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    y = np.array([0.0, 1.0])
    h = 0.44
    ax.barh(y, non_pct, height=h, color=PLUM, zorder=3)
    ax.barh(y, fam_pct, left=non_pct, height=h, color=OCHRE, zorder=3)

    ax.text(non_pct[0] / 2, 0, txt(f"Public DEX bots: {non_pct[0]:.1f}%  (${pr_non:,.0f})"), fontsize=10.8, fontweight="bold", color="white", ha="center", va="center", zorder=5)
    ax.text(non_pct[1] / 2, 1, f"Public DEX bots: {non_pct[1]:.1f}%  ({ev_non:,} events)", fontsize=10.8, fontweight="bold", color="white", ha="center", va="center", zorder=5)

    ax.annotate(txt(f"Private vault: {fam_pct[0]:.1f}% (${pr_fam:,.0f})"), xy=(93.0, 0.23), xytext=(99.5, 0.48),
                fontsize=10.2, fontweight="bold", color=OCHRE, ha="right", va="center",
                arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.2))
    ax.annotate(f"Private vault: {fam_pct[1]:.1f}% ({ev_fam} events)", xy=(98.3, 1.23), xytext=(99.5, 1.48),
                fontsize=10.2, fontweight="bold", color=OCHRE, ha="right", va="center",
                arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.2))

    ax.set_yticks(y)
    ax.set_yticklabels([txt(f"Realized profit\n(${pr_tot:,.0f} total)"), f"Liquidation events\n({ev_tot:,} total)"], fontsize=10.8, color=INK)
    ax.set_xlim(0, 102)
    ax.set_ylim(-0.45, 1.72)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    fig.savefig(FIG_DIR / "s3_2_inventory_market_share.png")
    plt.close(fig)


def make_s4_1_base_revert_ci() -> None:
    res = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))["results"]
    specs = [
        ("post|lt1", "Gas under $1", 5, "Too few episodes to say", MUTED, True),
        ("post|1to5", "Gas $1–$5", 12, "Range spans 100%, inconclusive", MUTED, False),
        ("post|5to25", "Gas $5–$25 (headline test)", 18, "Range spans 100%, inconclusive", PLUM, False),
        ("post|gt25", "Gas above $25", 16, "Clearly profitable overall", OCHRE, False),
    ]

    fig, ax = init_slide(
        "Rival reverts don't clearly outweigh the winner's profit",
        "Wasted rival revert gas as a share of the winner's net profit. Dots show estimates; bars show 95% confidence ranges.",
        figsize=(11.2, 5.5),
        rect=(0.20, 0.16, 0.32, 0.59),
        source="Source: OsefOnchain/research · Base Morpho post-Denim liquidations",
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.axvspan(100.0, 255.0, color=WASH, zorder=0)
    ax.axhspan(1.58, 2.42, xmin=-0.56, xmax=2.38, color=PLUM_BAND, alpha=0.85, zorder=1, clip_on=False)

    ax.axvline(100.0, color=INK, linestyle="-", linewidth=1.6, zorder=2)
    ax.text(94.0, 3.55, "← Net profit overall", fontfamily=FONT_SANS, fontsize=10.2, fontweight="bold", color=OCHRE, ha="right", va="top")
    ax.text(106.0, 3.55, "Net loss (gas waste > profit) →", fontfamily=FONT_SANS, fontsize=10.2, fontweight="bold", color=INK, ha="left", va="top")

    for y, (key, label, eps, status, st_col, is_dashed) in enumerate(specs):
        rk = res[key]["w2"]["r_known"]
        pt, lo, hi = rk["point"] * 100.0, rk["lo"] * 100.0, rk["hi"] * 100.0
        is_h1 = (key == "post|5to25")
        is_gt25 = (key == "post|gt25")
        col = PLUM if is_h1 else (OCHRE if is_gt25 else GREY)

        ax.plot([lo, hi], [y, y], color=col, linewidth=4.2 if is_h1 else 3.2, linestyle="--" if is_dashed else "-", solid_capstyle="round", zorder=3)
        ax.scatter([pt], [y], s=110 if is_h1 else 88, color=col, edgecolor=BG, linewidth=1.5, zorder=5)

        ax.text(-16, y + 0.09, txt(label), fontfamily=FONT_SANS, fontsize=11.0, color=INK, ha="right", va="center")
        ax.text(-16, y - 0.16, f"{eps} episodes", fontfamily=FONT_SANS, fontsize=9.5, color=MUTED, ha="right", va="center")

        ax.text(266, y, f"{pt:4.1f}%  ({lo:.1f}%–{hi:.1f}%)", fontfamily=FONT_MONO, fontsize=10.2, fontweight="bold" if is_h1 else "normal", color=col if (is_h1 or is_gt25) else INK, ha="left", va="center", clip_on=False)
        ax.text(422, y, status, fontfamily=FONT_SANS, fontsize=10.3, color=st_col, ha="left", va="center", clip_on=False)

    ax.set_yticks([])
    ax.set_xlim(-6, 255)
    ax.set_ylim(-0.55, 3.68)
    ax.set_xticks([0, 50, 100, 150, 200, 250])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="x", length=0, pad=6)
    fig.savefig(FIG_DIR / "s4_1_base_revert_ci.png")
    plt.close(fig)


def make_s4_2_base_sequencer_take() -> None:
    """Sequencer take Before vs. After Denim with 95% CI whiskers on Post-Denim bars."""
    res = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))["results"]
    tiers = ["lt1", "1to5", "5to25", "gt25"]
    names = ["Under $1", "$1–$5", "$5–$25", "Above $25"]
    pre_v = [res[f"pre|{t}"]["w0"]["seq_take"]["point"] * 100.0 for t in tiers]
    post_d = [res[f"post|{t}"]["w2"]["seq_take"] for t in tiers]
    post_v = [d["point"] * 100.0 for d in post_d]
    err_lo = [d["point"] * 100.0 - d["lo"] * 100.0 for d in post_d]
    err_hi = [d["hi"] * 100.0 - d["point"] * 100.0 for d in post_d]

    fig, ax = init_slide(
        "Winner sequencer take jumped to 35%–37% after Denim in contested tiers",
        "Winning liquidator gas fee as a share of gross profit (whiskers show 95% confidence ranges after Denim)",
        figsize=(11.0, 5.5),
        rect=(0.08, 0.16, 0.87, 0.60),
    )
    ax.grid(True, axis="y", color=GRID, linewidth=0.9)
    x = np.arange(4)
    w = 0.34
    ax.bar(x - w / 2, pre_v, w, color=BAR_GREY, zorder=3)
    post_cols = [GREY, OCHRE, PLUM, PLUM]
    ax.bar(x + w / 2, post_v, w, color=post_cols, zorder=3)
    ax.errorbar(
        x + w / 2, post_v, yerr=[err_lo, err_hi],
        fmt="none", ecolor=INK, elinewidth=1.4, capsize=4.5, capthick=1.2, zorder=5,
    )

    for i, (pr, po, hi_e) in enumerate(zip(pre_v, post_v, err_hi)):
        ax.text(i - w / 2, pr + 0.9, f"{pr:.1f}%", fontfamily=FONT_MONO, fontsize=10.0, color=MUTED, ha="center", va="bottom")
        top_y = po + hi_e
        lbl_col = INK if i == 0 else (OCHRE if i == 1 else PLUM)
        ax.text(i + w / 2, top_y + 1.1, f"{po:.1f}%", fontfamily=FONT_MONO, fontsize=10.4, fontweight="bold", color=lbl_col, ha="center", va="bottom")

    ax.text(0 - w / 2, pre_v[0] + 6.0, "Before Denim\n(2s Flashblocks)", fontsize=9.8, color=MUTED, ha="center", va="bottom")
    ax.text(2 + w / 2, post_v[2] + err_hi[2] + 4.8, "After Denim\n(200 ms blocks)", fontsize=10.0, fontweight="bold", color=PLUM, ha="center", va="bottom")

    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=11.0, color=INK)
    ax.set_ylim(0, 62)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_yticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Winning liquidation gas tier", fontsize=10.4, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "s4_2_base_sequencer_take.png")
    plt.close(fig)


def make_s6_1_eth_fluid_bribes() -> None:
    pub_path = DATA_DIR / "governance/PUBLIC_RESEARCH_DRAFT_2026-11-25.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if pub_path.exists():
        pub = pub_path.read_text(encoding="utf-8")
        assert "8.48 ETH" in pub and "2.74 ETH" in pub and "7.39 ETH" in pub and "0.025 ETH" in pub
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        assert notes["eth_fluid_traces"]["bribes_eth"] == [8.48, 2.74, 7.39]
        assert notes["eth_fluid_traces"]["top_retention_eth"] == 0.025
    else:
        raise FileNotFoundError("Missing ETH Fluid trace audit source in data/")

    fig = plt.figure(figsize=(11.0, 5.1), facecolor=BG)
    fig.text(0.04, 0.942, "Block builders took 99.7% of the top Ethereum Fluid trade",
             fontfamily=FONT_SERIF, fontsize=16.5, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.875, "Direct ETH transfers to Beaverbuild invisible in standard ERC-20 token transfer logs",
             fontfamily=FONT_SANS, fontsize=10.8, color=MUTED, ha="left", va="top")

    ax1 = fig.add_axes([0.04, 0.59, 0.91, 0.19], facecolor=BG)
    for sp in ("top", "right", "left", "bottom"):
        ax1.spines[sp].set_visible(False)
    ax1.barh([0], [99.7], height=0.52, color=PLUM, zorder=3)
    ax1.barh([0], [0.3], left=[99.7], height=0.52, color=OCHRE, zorder=4)
    ax1.text(0.0, 0.40, "Top traced trade (#1): where the 8.505 ETH profit went", fontsize=10.8, color=INK, ha="left", va="bottom")
    ax1.text(48.0, 0.0, txt("99.7% paid directly to block builder  (8.48 ETH / ~$26.4k)"), fontsize=11.0, color="white", ha="center", va="center", zorder=5)
    ax1.annotate(txt("Bot kept 0.3% (0.025 ETH / ~$78)"), xy=(99.85, -0.26), xytext=(99.8, -0.58),
                 fontsize=10.4, color=OCHRE, fontweight="bold", ha="right", va="center",
                 arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.3))
    ax1.set_xlim(0, 100.5)
    ax1.set_ylim(-0.75, 0.62)
    ax1.set_xticks([])
    ax1.set_yticks([])

    ax2 = fig.add_axes([0.16, 0.14, 0.76, 0.31], facecolor=BG)
    for sp in ("top", "right", "left"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["bottom"].set_color(GRID)
    ax2.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax2.set_axisbelow(True)
    bribes = [2.74, 7.39, 8.48]
    lbls = ["Traced trade #2", "Traced trade #3", "Traced trade #1"]
    usd_s = ["~$8.5k", "~$23.0k", "~$26.4k"]
    y2 = np.arange(3)
    ax2.barh(y2, bribes, height=0.52, color=[BAR_GREY, PLUM_SOFT, PLUM], zorder=3)
    for i, (b, u) in enumerate(zip(bribes, usd_s)):
        ax2.text(b + 0.18, i, txt(f"{b:.2f} ETH to Beaverbuild ({u})"), fontfamily=FONT_MONO, fontsize=10.0, fontweight="bold" if i == 2 else "normal", color=INK, va="center", ha="left")
    ax2.set_yticks(y2)
    ax2.set_yticklabels(lbls, fontsize=10.6, color=INK)
    ax2.set_xlim(0, 12.8)
    for lab in ax2.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(9.8)
    ax2.tick_params(axis="both", length=0, pad=5)
    ax2.set_xlabel("Direct ETH paid to block builder (internal call traces)", fontsize=10.0, color=MUTED, labelpad=6)

    fig.text(0.04, 0.025, "Source: OsefOnchain/research · Ethereum Fluid internal trace audit", fontsize=9.2, color=MUTED)
    fig.savefig(FIG_DIR / "s6_1_eth_fluid_bribes.png")
    plt.close(fig)


def make_s6_2_eth_fluid_active_days() -> None:
    rep = (DATA_DIR / "tracks/04b_liq_midtier/report.md").read_text(encoding="utf-8")
    m = re.search(r"\|\s*ethereum\s*\|\s*fluid\s*\|\s*100\.0%\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*\$(\d[\d,]*)", rep)
    assert m is not None
    raw_qual, raw_days = int(m.group(1)), int(m.group(2))
    assert (raw_qual, raw_days) == (99, 15)

    fig, ax = init_slide(
        "Raw receipts showed 15 active days; true atomic trades show 13",
        "Ethereum Fluid liquidations fell below the 15-day minimum cutoff once multi-step trades were excluded",
        figsize=(11.0, 4.7),
        rect=(0.24, 0.18, 0.68, 0.56),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.barh([1.0], [raw_days], height=0.46, color=BAR_GREY, zorder=3)
    ax.barh([0.0], [13], height=0.46, color=OCHRE, zorder=3)
    ax.axvline(15.0, color=INK, linestyle="-", linewidth=1.6, zorder=4)
    ax.text(15.25, 1.36, "Minimum cutoff: 15 active days", fontsize=10.4, fontweight="bold", color=INK, ha="left", va="bottom")

    ax.text(15.35, 1.0, f"{raw_days} days ({raw_qual} raw trades) — met cutoff", fontfamily=FONT_MONO, fontsize=10.2, color=MUTED, ha="left", va="center")
    ax.text(15.35, 0.0, "13 days (59 atomic trades) — fell below cutoff", fontfamily=FONT_MONO, fontsize=10.2, fontweight="bold", color=OCHRE, ha="left", va="center")

    ax.set_yticks([0.0, 1.0])
    ax.set_yticklabels(["Atomic trades only\n(after cleanup)", "Initial log scan\n(raw receipts)"], fontsize=10.8, color=INK)
    ax.set_xlim(0, 29)
    ax.set_ylim(-0.45, 1.54)
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.0)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Distinct active days observed", fontsize=10.2, color=MUTED, labelpad=6)
    fig.savefig(FIG_DIR / "s6_2_eth_fluid_active_days.png")
    plt.close(fig)


def make_s7_1_cexdex_screen_outcomes() -> None:
    rep = (DATA_DIR / "tracks/06_cexdex_48h/report.md").read_text(encoding="utf-8")
    rows = [ln for ln in rep.splitlines() if ln.startswith("| ") and ("PASS" in ln or "FAIL" in ln) and "| Pool |" not in ln]
    assert len(rows) == 32

    cats = [
        "Passed on Coinbase (not pursued)",
        "Passed on offshore perp (analytical only)",
        "Inconclusive (ran during low volatility)",
        "Failed in normal volatility (0 trades)",
    ]
    counts = [1, 1, 10, 20]
    cols = [PLUM, OCHRE, BAR_GREY, GREY]

    fig, ax = init_slide(
        "30 of 32 monitored CEX–DEX pairs produced zero capturable trades",
        "48-hour live screen across 16 mid-cap pools priced against US spot exchanges and offshore perps",
        figsize=(11.0, 4.9),
        rect=(0.35, 0.16, 0.59, 0.58),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    y = np.arange(4)
    ax.barh(y, counts, height=0.52, color=cols, zorder=3)

    for i, c in enumerate(counts):
        ax.text(c + 0.45, i, f"{c} / 32 pairs", fontfamily=FONT_MONO, fontsize=10.5, fontweight="bold" if i == 0 else "normal", color=PLUM if i == 0 else INK, va="center", ha="left")

    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=10.6, color=INK)
    ax.set_xlim(0, 25)
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.0)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Number of monitored pool–venue pairs (32 total)", fontsize=10.2, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "s7_1_cexdex_screen_outcomes.png")
    plt.close(fig)


def make_s7_2_cexdex_self_impact() -> None:
    rep = (DATA_DIR / "tracks/06_cexdex_48h/report.md").read_text(encoding="utf-8")
    assert "total $1,028.2" in rep and "retail-35bps ref $362.7" in rep

    dev_path = DATA_DIR / "governance/DEVIATIONS_ARCHIVE_PHASE1-2.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if dev_path.exists():
        dev = dev_path.read_text(encoding="utf-8")
        assert "$10.46–$130.66 / 48h" in dev and "$162.6k" in dev
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        assert notes["test6_self_impact"]["gross_48h_range_usd"] == [10.46, 130.66]
    else:
        raise FileNotFoundError("Missing Test 6 self-impact audit source in data/")

    stages = [
        "Exact self-impact (all pool flow)",
        "Exact self-impact (buy monopoly)",
        "All 570 real sell-AAVE swaps",
        "Retail 35 bps passive screen",
        "Passive peak sum (10 bps)",
    ]
    vals_day = [10.46 / 2.0, 130.66 / 2.0, 263.89 / 2.0, 362.70 / 2.0, 1028.20 / 2.0]
    cols = [PLUM, PLUM, BAR_GREY, BAR_GREY, GREY]

    fig, ax = init_slide(
        "The lone CEX–DEX pass shrinks from $514/day to $5–$65/day",
        "Arbitrum AAVE/USDC vs. Coinbase over 48 hours (30 of 32 monitored pairs showed zero edge)",
        figsize=(11.0, 5.2),
        rect=(0.30, 0.16, 0.64, 0.60),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.axhspan(-0.44, 1.44, xmin=-0.45, xmax=1.02, color=PLUM_BAND, alpha=0.85, zorder=0, clip_on=False)

    y = np.arange(len(stages))
    ax.barh(y, vals_day, height=0.52, color=cols, zorder=3)

    for i, v in enumerate(vals_day):
        is_exact = i < 2
        ax.text(v + 9, i, txt(f"${v:,.0f}/day"), fontfamily=FONT_MONO, fontsize=10.8, fontweight="bold" if is_exact else "normal", color=PLUM if is_exact else INK, va="center", ha="left")

    ax.text(
        405, 0.55,
        txt("Realistic gross bound: $5–$65/day\n($162.6k pool TVL; unhedged $5k AAVE\ninventory swings ±$195/day at 74% vol)"),
        fontfamily=FONT_SANS, fontsize=10.5, color=PLUM, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.45", facecolor=BG, edgecolor=PLUM, lw=1.0),
    )

    ax.set_yticks(y)
    ax.set_yticklabels(stages, fontfamily=FONT_SANS, fontsize=10.8, color=INK)
    ax.set_xlim(0, 595)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v:,.0f}")))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Implied daily gross revenue ($/day)", fontfamily=FONT_SANS, fontsize=10.5, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "s7_2_cexdex_self_impact.png")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"matplotlib {matplotlib.__version__} (text.parse_math={HAS_PARSE_MATH})")
    make_s2_1_cbxrp_dislocation()
    make_s2_2_cbxrp_unwind_capacity()
    make_s3_1_inventory_concentration()
    make_s3_2_inventory_market_share()
    make_s4_1_base_revert_ci()
    make_s4_2_base_sequencer_take()
    make_s6_1_eth_fluid_bribes()
    make_s6_2_eth_fluid_active_days()
    make_s7_1_cexdex_screen_outcomes()
    make_s7_2_cexdex_self_impact()
    print("Generated 10 Article 1 charts in figures/article1/:")
    for p in sorted(FIG_DIR.glob("s*.png")):
        if not p.name.startswith("s1_"):
            print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
