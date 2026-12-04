"""Render Substack-ready PNG table for Article 1 strictly from data/.

Substack does not natively render Markdown pipe tables. This script generates
figures/article1/s1_1_scorecard.png using the C2 Print Essay + Outcome Badges style
reading directly from frozen files in data/ (never modifies data/).
"""
from __future__ import annotations

import json
import os
import pathlib
import textwrap

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures" / "article1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

if "text.parse_math" in plt.rcParams:
    plt.rcParams["text.parse_math"] = False

BG = "#F7F7F5"
INK = "#0B0B0E"
MUTED = "#474A52"
HDR_BG = "#2A1F31"
HDR_FG = "#FFFFFF"
ROW_EVEN = "#FFFFFF"
ROW_ODD = "#E7E7E2"
RULE = "#94969B"
OCHRE = "#9E6200"

FONT_SERIF = ["Georgia", "Cambria", "serif"]
FONT_SANS = ["Franklin Gothic Medium", "Arial", "sans-serif"]

plt.rcParams.update({
    "font.family": FONT_SANS,
    "figure.facecolor": BG,
    "savefig.facecolor": BG,
    "savefig.dpi": 200,
})


def classify_outcome(txt_lower: str) -> str:
    if "not negative-sum" in txt_lower or "passed (moves" in txt_lower:
        return "positive"
    if "inconclusive" in txt_lower or "not pursued" in txt_lower:
        return "inconclusive"
    return "negative"


def make_s1_1_scorecard() -> None:
    """Table 1 (s1_1_scorecard.png): Complete plain-English scorecard in C2 Badges style."""
    rev = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))
    n5a = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))
    h1 = rev["results"]["post|5to25"]["w2"]["r_known"]
    assert round(h1["point"] * 100, 1) == 97.4
    assert round(n5a["results"]["cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]["total"]) == 6698

    headers = ["Study", "Type", "What Was Tested", "Main Finding", "Outcome"]
    rows = [
        [
            "Atomic DEX Arbitrage",
            "Pre-registered",
            "Avalanche DEXs (14 days) + 18 EVM chains (90-day screen)",
            "Avalanche: 3.3–3.6 trades/day (needed 20+); best median gross before gas $0.23 (ETH), most $0.00–$0.05",
            "Failed on all 18 chains",
        ],
        [
            "Long-Tail Cross-DEX Arbitrage",
            "Pre-registered",
            "8 EVM chains, 90 days (60 sampled blocks/day)",
            "0–2 qualifying trades on 7 chains; Base undersampled after moving to 200 ms blocks (12 sec/day, 1 event)",
            "Base: Inconclusive (not re-run); 7 chains: Failed",
        ],
        [
            "Flagship Lending Liquidations",
            "Pre-registered",
            "8 EVM chains, 90 days (Aave v3, Morpho, Compound v3)",
            "5 chains failed, BNB too shallow; ETH wiped out by builder bribes; Base Morpho <$1 gas ~$6,942/mo (71.9% top-3)",
            "Base Morpho: Passed (moves to next test); ETH: Passed, not pursued; 5 failed",
        ],
        [
            "Mid-Tier Lending Liquidations",
            "Pre-registered + audit",
            "6 EVM chains, 90 days (Fluid, Euler v2, Seamless, Dolomite, SparkLend)",
            "5 chains failed (Base Fluid 13 < 15 active days, <$1 gas $812/90 days); ETH Fluid disproved by internal ETH traces",
            "Closed (5 failed; ETH Fluid passed on raw logs, not pursued)",
        ],
        [
            "Live 48-Hour Mid-Cap CEX–DEX",
            "Pre-registered + audit",
            "16 pools × 2 venues (32 pairs), 48 hours live (99.7%–99.8% uptime)",
            "30 of 32 pairs had zero trades; Arbitrum AAVE/USDC shrinks to $5–$65/day gross on $162.6k pool TVL after self-impact",
            "Arbitrum AAVE/Coinbase: Passed, not pursued; perp analytical only; 20 failed, 10 inconclusive",
        ],
        [
            "Base Post-Denim 200 ms Liquidations",
            "Pre-registered",
            "Base Morpho <$5 gas, 17.25 days after Nov 5 upgrade",
            "80 of 139 trades (57.6%) landed 2+ blocks late (21 episodes, 91.5% top-3); newer bots won 36.7% of events (10.1% profit)",
            "Inconclusive (crash-clustered, not extrapolated)",
        ],
        [
            "Base Pool-Depth Unwind Audit",
            "Exploratory",
            "Top 25 delayed Base events (3,048 archive calls, 0 bps error)",
            "57.5% of delayed profit went via private vaults; 10+ block delays all lost on public DEXs; non-crash tail ~$930/mo",
            "Zero-capital Base Morpho killed",
        ],
        [
            "Inventory-Backed Wrapped Alts ($100k)",
            "Pre-registered",
            "90 days Base Morpho cbXRP + 5 wrapped alts (7,409 receipts, 3,912 replays)",
            "cbXRP netted $6,698 US spot ($6,356 offshore perp), 93.6% on Nov 8 crash, $430 across other 89 days; 5 other alts $51",
            "Inconclusive (practical kill)",
        ],
        [
            "Base Gas-War Revert Burn",
            "Pre-registered",
            "100 post-Denim + 40 pre-Denim blocks, 2,000 episode bootstraps",
            "Rival revert gas / winner net: $5–$25 tier 97.4% (41.1%–240.7%); >$25 tier 39.5% (2.4%–96.4%); $1–$5 85.4%; <$1 10.8%",
            "$5–$25: Inconclusive (spans 100%); >$25: Not negative-sum",
        ],
        [
            "Sui Mainnet Lending Census",
            "Exploratory",
            "30-day census across Suilend, NAVI, and Scallop (Oct 26 – Nov 25)",
            "$44.5k net profit, 87% in >=$5 gas wars, <$1 gas ~$1,750/mo combined; 73%–82.5% top-3 share by treasury",
            "Closed (not viable)",
        ],
    ]

    col_widths = [2.25, 1.35, 2.55, 4.15, 3.30]
    col_aligns = ["left", "left", "left", "left", "left"]
    wrap_widths = [24, 15, 29, 49, 34]
    font_size = 9.0

    wrapped_rows, row_lines = [], []
    for r in rows:
        wr, ml = [], 1
        for c, w in zip(r, wrap_widths):
            wc = textwrap.fill(c, width=w, break_long_words=False, break_on_hyphens=False)
            wr.append(wc)
            ml = max(ml, wc.count("\n") + 1)
        wrapped_rows.append(wr)
        row_lines.append(ml)

    wrapped_headers = [
        textwrap.fill(h, width=w, break_long_words=False, break_on_hyphens=False)
        for h, w in zip(headers, wrap_widths)
    ]
    header_lines = max(h.count("\n") + 1 for h in wrapped_headers)
    line_h = 0.23
    header_h = header_lines * line_h + 0.28
    row_heights = [n * line_h + 0.22 for n in row_lines]
    total_table_h = header_h + sum(row_heights)
    top_margin, bottom_margin = 1.05, 0.50
    fig_w, fig_h = 13.8, top_margin + total_table_h + bottom_margin

    fig = plt.figure(figsize=(fig_w, fig_h), facecolor=BG)
    ax = fig.add_axes([0.02, bottom_margin / fig_h, 0.96, total_table_h / fig_h], facecolor=BG)
    total_w = sum(col_widths)
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_table_h)
    ax.axis("off")

    fig.text(0.02, 1.0 - 0.24 / fig_h, "Table 1. Summary of All Screens and Audits Across 18 EVM Chains and Sui", fontfamily=FONT_SERIF, fontsize=15.5, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.02, 1.0 - 0.64 / fig_h, "Ten pre-registered screens and six exploratory forensic audits across 18 EVM chains and Sui (strictly read-only).", fontfamily=FONT_SANS, fontsize=9.8, color=MUTED, ha="left", va="top")
    fig.text(0.02, 0.14 / fig_h, "Source: OsefOnchain/research · Per-track reports, verdicts, and exploratory audit notes.", fontfamily=FONT_SANS, fontsize=8.8, color=MUTED, ha="left", va="bottom")

    x_starts = [0.0]
    for w in col_widths[:-1]:
        x_starts.append(x_starts[-1] + w)

    y_top = total_table_h
    y_hdr_bot = y_top - header_h
    ax.add_patch(Rectangle((0, y_hdr_bot), total_w, header_h, facecolor=HDR_BG, edgecolor="none", zorder=1))
    for h_txt, x0, w, al in zip(wrapped_headers, x_starts, col_widths, col_aligns):
        ax.text(x0 + 0.13, y_hdr_bot + header_h / 2, h_txt, fontfamily=FONT_SANS, fontsize=font_size + 0.3, fontweight="bold", color=HDR_FG, ha=al, va="center", linespacing=1.28, zorder=3)

    cur_y = y_hdr_bot
    for i, (wr, rh) in enumerate(zip(wrapped_rows, row_heights)):
        y_bot = cur_y - rh
        rbg = ROW_ODD if i % 2 == 1 else ROW_EVEN
        ax.add_patch(Rectangle((0, y_bot), total_w, rh, facecolor=rbg, edgecolor="none", zorder=1))
        ax.plot([0, total_w], [y_bot, y_bot], color=RULE, linewidth=1.0, zorder=2)

        for j, (ct, x0, w, al) in enumerate(zip(wr, x_starts, col_widths, col_aligns)):
            if j == 4:
                kind = classify_outcome(ct.lower())
                if kind == "positive":
                    bg_b, fg_b, ec_b = OCHRE, "#FFFFFF", OCHRE
                elif kind == "inconclusive":
                    bg_b, fg_b, ec_b = "#EFE5F4", "#541864", "#AE81BD"
                else:
                    bg_b, fg_b, ec_b = "#E5E6E3", "#1E2025", "#AAACA8"
                pad_x, pad_y = 0.08, 0.08
                pill = FancyBboxPatch(
                    (x0 + pad_x, y_bot + pad_y),
                    w - 2 * pad_x,
                    rh - 2 * pad_y,
                    boxstyle="round,pad=0.0,rounding_size=0.10",
                    facecolor=bg_b, edgecolor=ec_b, linewidth=1.1, zorder=3,
                )
                ax.add_patch(pill)
                ax.text(x0 + 0.16, y_bot + rh / 2, ct, fontfamily=FONT_SANS, fontsize=font_size - 0.3, fontweight="bold", color=fg_b, ha="left", va="center", linespacing=1.22, zorder=4)
                continue

            wt = "bold" if j == 0 else "normal"
            ax.text(x0 + 0.13, y_bot + rh / 2, ct, fontfamily=FONT_SANS, fontsize=font_size, fontweight=wt, color=INK, ha=al, va="center", linespacing=1.25, zorder=3)
        cur_y = y_bot

    ax.add_patch(Rectangle((0, 0), total_w, total_table_h, facecolor="none", edgecolor=HDR_BG, linewidth=1.8, zorder=5))
    fig.savefig(FIG_DIR / "s1_1_scorecard.png")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_s1_1_scorecard()
    p = FIG_DIR / "s1_1_scorecard.png"
    print(f"Generated figures/article1/{p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
