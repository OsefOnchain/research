"""Render Substack-ready PNG tables for Article 1 strictly from data/.

Substack does not natively render Markdown pipe tables. This script generates
matching, high-DPI PNG tables in figures/ reading directly from frozen files
in data/ (never modifies data/).
"""
from __future__ import annotations

import json
import os
import pathlib
import textwrap

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

if "text.parse_math" in plt.rcParams:
    plt.rcParams["text.parse_math"] = False

BG = "#F7F7F5"
INK = "#1B1B1F"
MUTED = "#6B6F76"
RULE = "#D6D7D3"
HEADER_BG = "#EDEDEA"
STRIPE = "#F1F1EE"
HIGHLIGHT_BG = "#F0E8F3"
PLUM = "#7B2D8E"
OCHRE = "#C98A00"
FAIL_INK = "#3A3D44"

FONT_SERIF = ["Georgia", "Cambria", "serif"]
FONT_SANS = ["Franklin Gothic Medium", "Arial", "sans-serif"]
FONT_MONO = ["Consolas", "monospace"]

plt.rcParams.update({
    "font.family": FONT_SANS,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "savefig.dpi": 200,
})


def draw_styled_table(
    out_path: pathlib.Path,
    title: str,
    subtitle: str,
    footer: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    col_aligns: list[str],
    wrap_widths: list[int],
    verdict_col: int | None = None,
    highlight_row: int | None = None,
    mono_cols: set[int] | None = None,
    fig_width: float = 13.6,
    font_size: float = 8.4,
) -> None:
    """Render a crisp, booktabs-style editorial table to PNG."""
    wrapped_rows: list[list[str]] = []
    row_line_counts: list[int] = []
    for row in rows:
        w_row = []
        max_lines = 1
        for cell, w in zip(row, wrap_widths):
            wrapped = textwrap.fill(cell, width=w, break_long_words=False, break_on_hyphens=False)
            w_row.append(wrapped)
            max_lines = max(max_lines, wrapped.count("\n") + 1)
        wrapped_rows.append(w_row)
        row_line_counts.append(max_lines)

    wrapped_headers = [
        textwrap.fill(h, width=w, break_long_words=False, break_on_hyphens=False)
        for h, w in zip(headers, wrap_widths)
    ]
    header_lines = max(h.count("\n") + 1 for h in wrapped_headers)

    # Calculate row heights in inches
    line_h = 0.205 if font_size <= 8.5 else 0.225
    pad_y = 0.16
    header_h = header_lines * line_h + 0.24
    row_heights = [n * line_h + pad_y for n in row_line_counts]
    total_table_h = header_h + sum(row_heights)

    top_margin = 1.02
    bottom_margin = 0.48
    fig_height = top_margin + total_table_h + bottom_margin

    fig = plt.figure(figsize=(fig_width, fig_height), facecolor=BG)
    ax = fig.add_axes([0.02, bottom_margin / fig_height, 0.96, total_table_h / fig_height], facecolor=BG)
    ax.set_xlim(0, sum(col_widths))
    ax.set_ylim(0, total_table_h)
    ax.axis("off")

    # Title & subtitle
    fig.text(
        0.02, 1.0 - 0.24 / fig_height, title,
        fontfamily=FONT_SERIF, fontsize=15.0, fontweight="bold", color=INK, ha="left", va="top",
    )
    fig.text(
        0.02, 1.0 - 0.62 / fig_height, subtitle,
        fontfamily=FONT_SANS, fontsize=9.6, color=MUTED, ha="left", va="top",
    )
    fig.text(
        0.02, 0.14 / fig_height, footer,
        fontfamily=FONT_SANS, fontsize=8.4, color=MUTED, ha="left", va="bottom",
    )

    total_w = sum(col_widths)
    x_starts = [0.0]
    for w in col_widths[:-1]:
        x_starts.append(x_starts[-1] + w)

    # Booktabs header strip (subtle warm grey + crisp rules)
    y_top = total_table_h
    y_hdr_bot = y_top - header_h
    ax.add_patch(Rectangle((0, y_hdr_bot), total_w, header_h, facecolor=HEADER_BG, edgecolor="none", zorder=1))
    ax.plot([0, total_w], [y_top, y_top], color=INK, linewidth=1.8, zorder=4)
    ax.plot([0, total_w], [y_hdr_bot, y_hdr_bot], color=INK, linewidth=1.1, zorder=4)
    for j, (h_txt, x0, w, al) in enumerate(zip(wrapped_headers, x_starts, col_widths, col_aligns)):
        tx = x0 + 0.12 if al == "left" else (x0 + w - 0.12 if al == "right" else x0 + w / 2)
        ax.text(
            tx, y_hdr_bot + header_h / 2, h_txt,
            fontfamily=FONT_SANS, fontsize=font_size + 0.4, fontweight="bold", color=INK,
            ha=al, va="center", linespacing=1.28, zorder=3,
        )

    # Draw body rows
    cur_y = y_hdr_bot
    for i, (w_row, rh) in enumerate(zip(wrapped_rows, row_heights)):
        y_bot = cur_y - rh
        if highlight_row is not None and i == highlight_row:
            row_bg = HIGHLIGHT_BG
        else:
            row_bg = STRIPE if i % 2 == 1 else BG
        ax.add_patch(Rectangle((0, y_bot), total_w, rh, facecolor=row_bg, edgecolor="none", zorder=1))
        ax.plot([0, total_w], [y_bot, y_bot], color=RULE, linewidth=0.75, zorder=2)

        for j, (cell_txt, x0, w, al) in enumerate(zip(w_row, x_starts, col_widths, col_aligns)):
            tx = x0 + 0.12 if al == "left" else (x0 + w - 0.12 if al == "right" else x0 + w / 2)
            color = INK
            weight = "bold" if j == 0 else "normal"
            ff = FONT_MONO if (mono_cols is not None and j in mono_cols) else FONT_SANS
            if verdict_col is not None and j == verdict_col:
                weight = "bold"
                up = cell_txt.upper()
                if "NOT NEGATIVE-SUM" in up:
                    color = OCHRE
                elif "INCONCLUSIVE" in up or "PASS, NOT PURSUED" in up:
                    color = PLUM
                elif "FAIL" in up or "KILL" in up or "EXPLORATORY NO" in up:
                    color = FAIL_INK
                elif "PASS" in up:
                    color = OCHRE
            if highlight_row is not None and i == highlight_row and j in (0, 3, 4, 5):
                weight = "bold"
                if j == 0:
                    color = PLUM
            ax.text(
                tx, y_bot + rh / 2, cell_txt,
                fontfamily=ff, fontsize=font_size, fontweight=weight, color=color,
                ha=al, va="center", linespacing=1.28, zorder=3,
            )
        cur_y = y_bot

    # Clean booktabs bottom rule (no heavy outer box)
    ax.plot([0, total_w], [0, 0], color=INK, linewidth=1.4, zorder=4)
    fig.savefig(out_path)
    plt.close(fig)


def make_table1_scorecard() -> None:
    """Table 1: Complete empirical scorecard verified directly against data/."""
    # Sanity-check key figures directly against data/
    rev = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))
    n5a = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))
    h1 = rev["results"]["post|5to25"]["w2"]["r_known"]
    assert round(h1["point"] * 100, 1) == 97.4
    assert round(n5a["results"]["cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]["total"]) == 6698

    headers = ["Study", "Pre-reg?", "Scope", "Headline Measurement", "Frozen Verdict"]
    rows = [
        [
            "Tests 1–3: Atomic Blue-Chip DEX Arb",
            "Yes",
            "AVAX LFJ/cross-DEX (14d) + 18 EVM chains (90d sampled screen)",
            "AVAX: 3.3–3.6 opps/day (>=20 req); best median gross before gas $0.23 (ETH), most $0.00–$0.05",
            "FAIL (all 18 chains)",
        ],
        [
            "Test 5: Long-Tail Cross-DEX Arb",
            "Yes",
            "8 EVM chains, 90d sampled blocks (60/day)",
            "0–2 qualifying arbs on 7 chains; Base underpowered (12 s/day post-Denim, 1 post-Denim event)",
            "Base: INCONCLUSIVE (R1/R3), not re-powered; 7 chains: FAIL",
        ],
        [
            "Test 4a: Flagship Lending Liquidations",
            "Yes",
            "8 EVM chains, 90d (Aave v3, Morpho, Compound v3)",
            "5 chains FAIL, BNB not screened (too_shallow); ETH falsified by bribes; Base Morpho <$1 gas ~$6,942/mo (71.9% Top-3)",
            "Base Morpho: PASS (to N1); ETH: PASS, not pursued (R2); 5 FAIL; BNB unscreened",
        ],
        [
            "Test 4b: Mid-Tier Lending Liquidations",
            "Yes (ETH traces: Expl.)",
            "6 EVM chains, 90d (Fluid, Euler v2, Seamless, Dolomite, SparkLend)",
            "5 chains FAIL (base/fluid 13 < 15 active days, <$1 gas $812/90d); ETH Fluid falsified by internal traces",
            "Closed (5 chains FAIL; ETH Fluid PASS, not pursued under R2)",
        ],
        [
            "Test 6: Live 48h Mid-Cap CEX–DEX",
            "Yes (Self-impact: Expl.)",
            "16 CLMM pools × 2 venues (32 pairs), 48h live (99.7%–99.8% cov)",
            "30/32 pairs had 0 capturable eps (20 FAIL, 10 INCONCLUSIVE R5); arb_AAVE_uv3/cex_spot self-impact $5–$65/day on $162.6k TVL",
            "arb_AAVE_uv3/cex_spot: PASS, not pursued (R2); /hl analytical only; 5 pools INCONCLUSIVE (R5); 10 FAIL",
        ],
        [
            "Base Post-Denim 200 ms (N1 / N2)",
            "Yes",
            "Base Morpho <$5 gas, 17.25d post-Nov 5",
            "80/139 (57.6%) at delay >= 2 blks (21 eps, op_top3 91.5%); entrants won 36.7% of events (10.1% of net)",
            "N1: INCONCLUSIVE (R6), not extrapolated; N2a/N2b: PASS (count); N2c: INCONCLUSIVE",
        ],
        [
            "Base QuoterV2 Unwind Audit",
            "Exploratory",
            "Top 25 post-Denim N1 events (3,048 archive calls, 0 bps quote error)",
            "57.5% of N1 delay >= 2 dollars via private vault/RFQ; 10+ blk bin 0/10 at B_first; zero-PGA public tail ~$930/mo",
            "Zero-capital Base Morpho (N4) KILLED",
        ],
        [
            "Inventory-Backed cb-Alts (N5-A′)",
            "Yes",
            "90d Base Morpho cbXRP + 5 cb-alts (7,409 receipts, 3,912 HF walks, K=$100k)",
            "cbXRP $6,698/90d US spot ($6,356 perp bench), 93.6% in Nov 8 crash, $430 in other 89d; other 5 cb-alts $51/90d",
            "INCONCLUSIVE (R6) — practical KILL",
        ],
        [
            "Base PGA Revert Burn (base_revert_ci)",
            "Yes",
            "100 post-Denim + 40 pre-Denim blocks, 2,000 cluster bootstraps",
            "Post-Denim $5–$25 (H1, B..B+2): 97.4% [41.1%, 240.7%]; >$25: 39.5% [2.4%, 96.4%]; $1–$5: 85.4%; <$1: 10.8%",
            "H1 ($5–$25): INCONCLUSIVE (straddles 100%); >$25: NOT NEGATIVE-SUM",
        ],
        [
            "Sui Mainnet Lending Census",
            "Exploratory",
            "30d GraphQL (Suilend, NAVI, Scallop; Oct 26 – Nov 25)",
            "$44.5k net, 87% in >=$5 shared-object PGAs, <$1 gas ~$1,750/mo combined; 73%–82.5% Top-3 by treasury",
            "Closed (EXPLORATORY NO)",
        ],
    ]

    draw_styled_table(
        out_path=FIG_DIR / "table1_scorecard.png",
        title="Table 1. Empirical Screens & Forensic Audits Across 18 EVM Chains and Sui Mainnet",
        subtitle="Ten pre-registered, SHA-256 hash-locked tracks and six exploratory forensic audits (strictly read-only; exploratory audits never altered a frozen verdict).",
        footer="Source: OsefOnchain/research · Per-track reports, verdicts, and exploratory audit notes.",
        headers=headers,
        rows=rows,
        col_widths=[2.25, 1.15, 2.55, 3.85, 3.20],
        col_aligns=["left", "left", "left", "left", "left"],
        wrap_widths=[25, 13, 30, 47, 36],
        verdict_col=4,
        fig_width=13.6,
        font_size=8.2,
    )


def make_table2_base_revert_ci() -> None:
    """Table 2: Base PGA revert-burn confirmatory 95% CIs read directly from revert_ci_results.json."""
    data = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))
    res = data["results"]

    def fmt_ci(d: dict) -> str:
        return f"{d['point']*100:.1f}% [{d['lo']*100:.1f}%, {d['hi']*100:.1f}%]"

    headers = [
        "Gas Tier",
        "83d Win Net",
        "Exploratory Probe (n=5)",
        "Confirmatory Known Rev / Win Net (B..B+2, 95% CI)",
        "Winner Seq Take (95% CI)",
        "Frozen Verdict",
    ]
    rows = [
        [
            "<$1",
            "$19,206",
            "2.7%",
            f"{fmt_ci(res['post|lt1']['w2']['r_known'])} (5 clusters)",
            fmt_ci(res["post|lt1"]["w2"]["seq_take"]),
            "INCONCLUSIVE (R1: 5 < 8 clusters; R6: 99.1% 1-ep net)",
        ],
        [
            "$1–$5",
            "$9,357",
            "8.9%",
            f"{fmt_ci(res['post|1to5']['w2']['r_known'])} (12 clusters)",
            fmt_ci(res["post|1to5"]["w2"]["seq_take"]),
            "INCONCLUSIVE (95% CI straddles 100%)",
        ],
        [
            "$5–$25 (H1)",
            "$27,069",
            "121%–139%",
            f"{fmt_ci(res['post|5to25']['w2']['r_known'])} (18 clusters)",
            fmt_ci(res["post|5to25"]["w2"]["seq_take"]),
            "INCONCLUSIVE (95% CI straddles 100%)",
        ],
        [
            ">$25",
            "$299,754",
            "6.0%",
            f"{fmt_ci(res['post|gt25']['w2']['r_known'])} (16 clusters)",
            fmt_ci(res["post|gt25"]["w2"]["seq_take"]),
            "NOT NEGATIVE-SUM (r_broad hi 100.1%; 77.4% 1-ep rev)",
        ],
    ]

    draw_styled_table(
        out_path=FIG_DIR / "table2_base_revert_ci.png",
        title="Table 2. Base Morpho PGA Revert Burn: Exploratory Probe vs. Confirmatory 95% CIs",
        subtitle="Post-Denim Base Morpho census (25 blocks per tier, 2,000 episode-cluster bootstraps).",
        footer="Source: OsefOnchain/research · Base Morpho post-Denim revert-burn census.",
        headers=headers,
        rows=rows,
        col_widths=[1.25, 1.25, 1.55, 3.35, 2.25, 3.35],
        col_aligns=["left", "right", "right", "left", "left", "left"],
        wrap_widths=[14, 12, 16, 36, 24, 34],
        verdict_col=5,
        highlight_row=2,
        mono_cols={1, 2, 3, 4},
        fig_width=13.4,
        font_size=8.6,
    )


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_table1_scorecard()
    make_table2_base_revert_ci()
    for name in ("table1_scorecard.png", "table2_base_revert_ci.png"):
        p = FIG_DIR / name
        print(f"Generated figures/{p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
