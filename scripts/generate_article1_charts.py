"""Generate reproducible publication figures for Article 1 strictly from data/.

Reads strictly from frozen files inside data/ (never modifies data/).
Outputs 5 high-DPI Substack-ready PNG charts into figures/ using the Print Essay house style.
"""
from __future__ import annotations

import json
import os
import pathlib
import re

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures"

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


def init_style2(
    title: str,
    subtitle: str,
    figsize: tuple[float, float] = (11.0, 5.4),
    rect: tuple[float, float, float, float] = (0.10, 0.16, 0.85, 0.60),
    source: str = "Source: OsefOnchain/research",
) -> tuple[plt.Figure, plt.Axes]:
    fig = plt.figure(figsize=figsize, facecolor=BG)
    ax = fig.add_axes(rect, facecolor=BG)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_axisbelow(True)
    fig.text(0.04, 0.942, txt(title), fontfamily=FONT_SERIF, fontsize=16.8, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.875, txt(subtitle), fontfamily=FONT_SANS, fontsize=11.0, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.028, txt(source), fontfamily=FONT_SANS, fontsize=9.4, color=MUTED, ha="left", va="bottom")
    return fig, ax


def parse_cbxrp_dislocation() -> tuple[list[float], list[float], list[float]]:
    """Parse exact Nov 8 cbXRP DEX vs Coinbase dislocation table from vault_identity_check.md."""
    content = (DATA_DIR / "tracks/08_n5_cbalt_inventory/vault_identity_check.md").read_text(encoding="utf-8")
    sec = content.split("### 3.2 Base DEX vs. Coinbase Spot Dislocation Duration")[1]
    times_s, aerod_gap, univ3_gap = [], [], []
    for line in sec.splitlines():
        if not line.startswith("| `B_first"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        m_blk = re.search(r"B_first\s*([+-])\s*([\d,]+)", cols[0])
        if not m_blk:
            continue
        sign = 1 if m_blk.group(1) == "+" else -1
        t_sec = sign * int(m_blk.group(2).replace(",", "")) * 0.2
        aerod = float(cols[2].replace("*", "").replace("`", "").replace("$", ""))
        univ3 = float(cols[3].replace("*", "").replace("`", "").replace("$", ""))
        cb = float(cols[4].replace("*", "").replace("`", "").replace("$", ""))
        times_s.append(t_sec)
        aerod_gap.append((aerod / cb - 1.0) * 100.0)
        univ3_gap.append((univ3 / cb - 1.0) * 100.0)
    assert len(times_s) == 12, f"Expected 12 rows, got {len(times_s)}"
    return times_s, aerod_gap, univ3_gap


def make_fig1_cbxrp_dislocation_and_capacity() -> None:
    """Figure 1: Nov 8 cbXRP public DEX dislocation vs. private vault fill."""
    times_s, aerod_gap, univ3_gap = parse_cbxrp_dislocation()
    idx_70 = [i for i, t in enumerate(times_s) if t <= 70.0]
    t_core = [times_s[i] for i in idx_70]
    a_core = [aerod_gap[i] for i in idx_70]
    u_core = [univ3_gap[i] for i in idx_70]

    fig, ax = init_style2(
        "Public DEX prices stayed 11–12% below Coinbase for over 70 seconds",
        "Nov 8 Base cbXRP cascade vs. private vault fill (gradual recovery: -4.9% at 2m, -3.3% at 5m, -2.1% at 10m)",
        figsize=(11.0, 5.4),
        rect=(0.08, 0.16, 0.56, 0.60),
    )
    ax.grid(True, axis="y", color=GRID, linewidth=0.9)
    ax.axhline(0.0, color=INK, linewidth=1.2, zorder=2)
    ax.axhline(-1.19, color=OCHRE, linestyle="--", linewidth=2.0, zorder=2)

    ax.plot(t_core, a_core, color=PLUM, linewidth=2.8, marker="o", markersize=5.2, zorder=4)
    ax.plot(t_core, u_core, color=PLUM_SOFT, linewidth=2.3, linestyle="--", marker="s", markersize=4.6, zorder=3)

    ax.text(72.0, 0.0, "Coinbase spot (0%)", fontfamily=FONT_SANS, fontsize=11.0, color=INK, va="center", ha="left")
    ax.text(72.0, -1.25, txt("Private vault fill (-1.19%)\n+$3,577 realized profit"), fontfamily=FONT_SANS, fontsize=10.8, color=OCHRE, va="center", ha="left")
    ax.text(72.0, a_core[-1] - 0.55, f"Aerodrome DEX ({a_core[-1]:.1f}%)", fontfamily=FONT_SANS, fontsize=10.8, color=PLUM, va="center", ha="left")
    ax.text(72.0, u_core[-1] + 0.45, f"Uniswap v3 DEX ({u_core[-1]:.1f}%)", fontfamily=FONT_SANS, fontsize=10.6, color=PLUM_SOFT, va="center", ha="left")

    ax.text(
        35.0, -5.8,
        txt("Unwinding the same 30.5k cbXRP on public DEXs\nwould have lost $8.9k to $10.7k"),
        fontfamily=FONT_SANS, fontsize=10.8, color=PLUM, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.45", facecolor=PLUM_BAND, edgecolor=PLUM, lw=1.0),
    )

    ax.set_xlim(-2.0, 70.5)
    ax.set_ylim(-13.8, 2.2)
    ax.set_xticks([0, 10, 20, 30, 40, 50, 60, 70])
    ax.set_xticklabels(["0s", "10s", "20s", "30s", "40s", "50s", "60s", "70s"], fontfamily=FONT_MONO, fontsize=10.4)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    for lab in ax.get_yticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.4)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Seconds after borrower became liquidatable", fontfamily=FONT_SANS, fontsize=10.5, color=MUTED, labelpad=8)
    fig.savefig(FIG_DIR / "fig1_cbxrp_dislocation_and_capacity.png")
    plt.close(fig)


def make_fig2_n5a_prime_concentration() -> None:
    """Figure 2: N5-A' $100k inventory capture — Nov 8 crash (93.6%) vs remaining 89 days ($430)."""
    data = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))
    us = data["results"]["cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]
    alt_total = data["results"]["ALT_ex_cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]["total"]

    nov8 = us["best"]
    other89 = us["total"] - nov8
    tot_xrp = us["total"]

    fig, ax = init_style2(
        "93.6% of the $100k inventory profit came from one day",
        "90-day net profit on leftover Base liquidations (US spot) vs. $15,000 viability cutoff — ruled inconclusive",
        figsize=(11.0, 4.9),
        rect=(0.21, 0.17, 0.72, 0.58),
    )
    ax.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax.axvspan(15000, 16500, color=WASH, zorder=0)

    h = 0.44
    ax.barh([1.0], [nov8], height=h, color=PLUM, zorder=3)
    ax.barh([1.0], [other89], left=[nov8], height=h, color=INK, zorder=3)
    ax.barh([0.0], [alt_total], height=h, color=BAR_GREY, zorder=3)

    ax.axvline(15000, color=INK, linestyle="-", linewidth=1.6, zorder=4)
    ax.text(14750, 1.38, txt("90-day viability cutoff: $15,000"), fontfamily=FONT_SANS, fontsize=10.5, fontweight="bold", color=INK, ha="right", va="bottom")

    ax.text(nov8 / 2, 1.0, txt(f"Nov 8 crash: ${nov8:,.0f} (93.6%)"), fontfamily=FONT_SANS, fontsize=10.8, color="white", ha="center", va="center", zorder=5)
    ax.text(tot_xrp + 260, 1.0, txt(f"${tot_xrp:,.0f} total  (${other89:,.0f} across other 89 days)"), fontfamily=FONT_MONO, fontsize=10.4, color=INK, ha="left", va="center")
    ax.text(alt_total + 260, 0.0, txt(f"${alt_total:,.0f} across 14 episodes"), fontfamily=FONT_MONO, fontsize=10.4, color=MUTED, ha="left", va="center")

    ax.set_yticks([0.0, 1.0])
    ax.set_yticklabels(["Other 5 cb-alts\ncombined (90d)", "cbXRP\n(US spot, 90d)"], fontfamily=FONT_SANS, fontsize=11.0, color=INK)
    ax.set_xlim(0, 16500)
    ax.set_ylim(-0.45, 1.54)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v/1000:.0f}k") if v > 0 else txt("$0")))
    for lab in ax.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.2)
    ax.tick_params(axis="both", length=0, pad=6)
    fig.savefig(FIG_DIR / "fig2_n5a_prime_concentration.png")
    plt.close(fig)


def make_fig3_base_revert_ci_forest() -> None:
    """Figure 3: Base PGA revert-burn confirmatory 95% confidence ranges."""
    res = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))["results"]
    specs = [
        ("post|lt1", "Gas under $1", 5, "Too few episodes to say", MUTED, True),
        ("post|1to5", "Gas $1–$5", 12, "Range spans 100%, inconclusive", MUTED, False),
        ("post|5to25", "Gas $5–$25 (headline test)", 18, "Range spans 100%, inconclusive", PLUM, False),
        ("post|gt25", "Gas above $25", 16, "Clearly profitable overall", OCHRE, False),
    ]

    fig, ax = init_style2(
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
    fig.savefig(FIG_DIR / "fig3_base_revert_ci_forest.png")
    plt.close(fig)


def make_fig4_eth_fluid_bribe_retention() -> None:
    """Figure 4: Ethereum Fluid forensic audit — 99.7% builder bribe & 15->13 active days."""
    rep = (DATA_DIR / "tracks/04b_liq_midtier/report.md").read_text(encoding="utf-8")
    m = re.search(r"\|\s*ethereum\s*\|\s*fluid\s*\|\s*100\.0%\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*\$(\d[\d,]*)", rep)
    assert m is not None, "Could not parse ethereum/fluid row from 04b_liq_midtier/report.md"
    raw_qual, raw_days, raw_drop2 = int(m.group(1)), int(m.group(2)), int(m.group(3).replace(",", ""))
    assert (raw_qual, raw_days, raw_drop2) == (99, 15, 451167)

    pub_path = DATA_DIR / "governance/PUBLIC_RESEARCH_DRAFT_2026-11-25.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if pub_path.exists():
        pub = pub_path.read_text(encoding="utf-8")
        assert "8.48 ETH" in pub and "0.025 ETH" in pub
        assert "from `99` to `59`" in pub and "to `13`" in pub
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        assert notes["eth_fluid_traces"]["bribes_eth"][0] == 8.48
        assert notes["eth_fluid_traces"]["top_retention_eth"] == 0.025
    else:
        raise FileNotFoundError("Missing ETH Fluid trace audit source in data/")

    fig = plt.figure(figsize=(11.0, 5.2), facecolor=BG)
    fig.text(0.04, 0.942, "Builders took 99.7% of the top trade, and true atomic trades fell short",
             fontfamily=FONT_SERIF, fontsize=16.5, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.875, "Ethereum Fluid liquidations: why an initial pass was discarded after auditing internal ETH transfers",
             fontfamily=FONT_SANS, fontsize=11.0, color=MUTED, ha="left", va="top")

    ax1 = fig.add_axes([0.04, 0.57, 0.91, 0.21], facecolor=BG)
    for sp in ("top", "right", "left", "bottom"):
        ax1.spines[sp].set_visible(False)
    ax1.barh([0], [99.7], height=0.52, color=PLUM, zorder=3)
    ax1.barh([0], [0.3], left=[99.7], height=0.52, color=OCHRE, zorder=4)
    ax1.text(0.0, 0.42, "Top traced liquidation: where the 8.505 ETH profit actually went", fontfamily=FONT_SANS, fontsize=11.0, color=INK, ha="left", va="bottom")
    ax1.text(48.0, 0.0, txt("99.7% paid directly to block builder  (8.48 ETH / ~$26.4k)"), fontfamily=FONT_SANS, fontsize=11.2, color="white", ha="center", va="center", zorder=5)
    ax1.annotate(
        txt("Bot kept 0.3%  (0.025 ETH / ~$78)"),
        xy=(99.85, -0.26), xytext=(99.8, -0.58),
        fontfamily=FONT_SANS, fontsize=10.6, color=OCHRE, fontweight="bold", ha="right", va="center",
        arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.4),
    )
    ax1.set_xlim(0, 100.5)
    ax1.set_ylim(-0.75, 0.65)
    ax1.set_xticks([])
    ax1.set_yticks([])

    ax2 = fig.add_axes([0.23, 0.14, 0.70, 0.32], facecolor=BG)
    for sp in ("top", "right", "left"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["bottom"].set_color(GRID)
    ax2.grid(True, axis="x", color=GRID, linewidth=0.9)
    ax2.set_axisbelow(True)

    ax2.barh([1.0], [raw_days], height=0.50, color=BAR_GREY, zorder=3)
    ax2.barh([0.0], [13], height=0.50, color=OCHRE, zorder=3)
    ax2.axvline(15.0, color=INK, linestyle="-", linewidth=1.6, zorder=4)
    ax2.text(15.25, 1.38, "Minimum cutoff: 15 active days", fontfamily=FONT_SANS, fontsize=10.2, fontweight="bold", color=INK, ha="left", va="bottom")

    ax2.text(15.35, 1.0, f"{raw_days} days ({raw_qual} raw trades) — met cutoff", fontfamily=FONT_MONO, fontsize=10.2, color=MUTED, ha="left", va="center")
    ax2.text(15.35, 0.0, "13 days (59 atomic trades) — fell below cutoff", fontfamily=FONT_MONO, fontsize=10.2, fontweight="bold", color=OCHRE, ha="left", va="center")

    ax2.set_yticks([0.0, 1.0])
    ax2.set_yticklabels(["Atomic trades only\n(after cleanup)", "Initial log scan\n(raw receipts)"], fontfamily=FONT_SANS, fontsize=10.8, color=INK)
    ax2.set_xlim(0, 29)
    ax2.set_ylim(-0.45, 1.55)
    ax2.set_xticks([0, 5, 10, 15, 20, 25])
    for lab in ax2.get_xticklabels():
        lab.set_fontfamily(FONT_MONO)
        lab.set_fontsize(10.0)
    ax2.tick_params(axis="both", length=0, pad=5)
    ax2.set_xlabel("Distinct active days observed", fontfamily=FONT_SANS, fontsize=10.2, color=MUTED, labelpad=6)

    fig.text(0.04, 0.025, "Source: OsefOnchain/research · Ethereum Fluid lending liquidations", fontfamily=FONT_SANS, fontsize=9.4, color=MUTED)
    fig.savefig(FIG_DIR / "fig4_eth_fluid_bribe_retention.png")
    plt.close(fig)


def make_fig5_test6_cexdex_self_impact() -> None:
    """Figure 5: Test 6 live 48h CEX-DEX screen & arb_AAVE_uv3 self-impact collapse."""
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

    fig, ax = init_style2(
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
    fig.savefig(FIG_DIR / "fig5_test6_cexdex_self_impact.png")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"matplotlib {matplotlib.__version__} (text.parse_math={HAS_PARSE_MATH})")
    make_fig1_cbxrp_dislocation_and_capacity()
    make_fig2_n5a_prime_concentration()
    make_fig3_base_revert_ci_forest()
    make_fig4_eth_fluid_bribe_retention()
    make_fig5_test6_cexdex_self_impact()
    print("Generated 5 Article 1 figures in figures/:")
    for name in [
        "fig1_cbxrp_dislocation_and_capacity.png",
        "fig2_n5a_prime_concentration.png",
        "fig3_base_revert_ci_forest.png",
        "fig4_eth_fluid_bribe_retention.png",
        "fig5_test6_cexdex_self_impact.png",
    ]:
        p = FIG_DIR / name
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
