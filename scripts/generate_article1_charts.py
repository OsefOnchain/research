"""Generate reproducible publication figures for Article 1 strictly from data/.

Reads strictly from frozen files inside data/ (never modifies data/).
Outputs 5 high-DPI Substack-ready PNG charts into figures/.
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

# Editorial Substack palette (colorblind-safe, high contrast)
NAVY = "#1B365D"
TEAL = "#2A7B88"
CRIMSON = "#C83E3B"
AMBER = "#D97706"
SLATE = "#64748B"
LIGHT_GRAY = "#E2E8F0"
BG_TINT = "#F8FAFC"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"

HAS_PARSE_MATH = "text.parse_math" in plt.rcParams
rc_updates = {
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 12.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.2,
    "axes.labelcolor": TEXT_DARK,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "xtick.color": TEXT_MUTED,
    "ytick.color": TEXT_MUTED,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
    "savefig.facecolor": "#FFFFFF",
    "savefig.dpi": 220,
}
if HAS_PARSE_MATH:
    rc_updates["text.parse_math"] = False
plt.rcParams.update(rc_updates)


def txt(s: str) -> str:
    """Prevent matplotlib mathtext from consuming literal '$' signs on older versions."""
    return s if HAS_PARSE_MATH else s.replace("$", r"\$")


def style_axes(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, axis=grid_axis, color=LIGHT_GRAY, linewidth=0.75, zorder=0)
    ax.set_axisbelow(True)


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(
        0.02, 0.014, txt(text),
        fontsize=8.2, color=TEXT_MUTED, ha="left", va="bottom",
    )


def parse_cbxrp_dislocation() -> tuple[list[float], list[float], list[float]]:
    """Parse exact Nov 8 cbXRP DEX vs Coinbase dislocation table from vault_identity_check.md."""
    content = (DATA_DIR / "tracks/08_n5_cbalt_inventory/vault_identity_check.md").read_text(encoding="utf-8")
    sec = content.split("### 3.2 Base DEX vs. Coinbase Spot Dislocation Duration")[1]
    times_s: list[float] = []
    aerod_gap: list[float] = []
    univ3_gap: list[float] = []
    for line in sec.splitlines():
        if not line.startswith("| `B_first"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        m_blk = re.search(r"B_first\s*([+-])\s*([\d,]+)", cols[0])
        if not m_blk:
            continue
        sign = 1 if m_blk.group(1) == "+" else -1
        blk_off = sign * int(m_blk.group(2).replace(",", ""))
        t_sec = blk_off * 0.2
        aerod = float(cols[2].replace("*", "").replace("`", "").replace("$", ""))
        univ3 = float(cols[3].replace("*", "").replace("`", "").replace("$", ""))
        cb = float(cols[4].replace("*", "").replace("`", "").replace("$", ""))
        times_s.append(t_sec)
        aerod_gap.append((aerod / cb - 1.0) * 100.0)
        univ3_gap.append((univ3 / cb - 1.0) * 100.0)
    assert len(times_s) == 12, f"Expected 12 rows, got {len(times_s)}"
    return times_s, aerod_gap, univ3_gap


def parse_cbxrp_capacity() -> tuple[list[int], list[float], list[float]]:
    """Parse exact cbXRP single-wave public DEX capacity curve from unwind_check_results.md."""
    content = (DATA_DIR / "tracks/07_postdenim_base/unwind_check_results.md").read_text(encoding="utf-8")
    sec = content.split("### `cbXRP/USDC` Wave")[1].split("### `cbBTC/USDC` Wave")[0]
    sizes: list[int] = []
    b_first: list[float] = []
    b_first_p1: list[float] = []
    for line in sec.splitlines():
        if not line.startswith("| `"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        sz = int(cols[0].replace("`", "").replace("cbXRP", "").replace(",", "").strip())
        v0 = float(cols[2].replace("$", "").replace(",", ""))
        v1 = float(cols[3].replace("$", "").replace(",", ""))
        sizes.append(sz)
        b_first.append(v0)
        b_first_p1.append(v1)
    assert len(sizes) == 7, f"Expected 7 rows, got {len(sizes)}"
    return sizes, b_first, b_first_p1


def make_fig1_cbxrp_dislocation_and_capacity() -> None:
    """Figure 1: Nov 8 cbXRP DEX dislocation vs Coinbase & public DEX capacity collapse."""
    times_s, aerod_gap, univ3_gap = parse_cbxrp_dislocation()
    sizes, pnl_b0, pnl_b1 = parse_cbxrp_capacity()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.8))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.77, bottom=0.17, wspace=0.25)

    # --- Panel A: Dislocation over time ---
    style_axes(ax1, grid_axis="both")
    x_pos = np.arange(len(times_s))
    x_labels = [
        "-0.2s", "0s", "+0.2s", "+2s", "+5s", "+20s",
        "+47s", "+60s", "+70s", "+2m", "+5m", "+10m"
    ]
    ax1.axhline(0.0, color=TEXT_DARK, linewidth=0.9, zorder=1)
    ax1.axhline(-1.19, color=TEAL, linestyle="--", linewidth=1.4, zorder=2, label="OraclePool private vault (-1.19%)")
    ax1.axhline(-0.61, color=AMBER, linestyle=":", linewidth=1.6, zorder=2, label="Morpho oracle (-0.61%)")

    ax1.axvspan(1, 8, color=CRIMSON, alpha=0.07, zorder=0)
    ax1.text(
        4.6, -4.4, "Public DEXs stay -11% to -12%\nbelow Coinbase for >70 seconds",
        fontsize=8.6, fontweight="bold", color=CRIMSON, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF5F5", edgecolor=CRIMSON, alpha=0.95, lw=0.8),
    )

    ax1.plot(x_pos, aerod_gap, marker="o", markersize=5.2, linewidth=2.2, color=NAVY, label="AeroD WETH/cbXRP (public DEX)", zorder=4)
    ax1.plot(x_pos, univ3_gap, marker="s", markersize=4.8, linewidth=2.0, color=CRIMSON, linestyle="-.", label="UniV3 1% USDC/cbXRP (public DEX)", zorder=3)

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(x_labels, fontsize=8.5, rotation=30, ha="right")
    ax1.set_ylabel("Price Dislocation vs. Coinbase Spot (%)")
    ax1.set_xlabel("Time Since Health Factor Crossed < 1.0 (B_first = 54,922,939)")
    ax1.set_ylim(-14.0, 4.8)
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.set_title("A. Nov 8 cbXRP Cascade: Public DEXs vs. Private Vault", loc="left", pad=10)
    ax1.legend(loc="upper center", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=7.8, columnspacing=1.0)

    # --- Panel B: Cumulative Single-Wave Public DEX Unwind Capacity ---
    style_axes(ax2, grid_axis="both")
    sizes_k = [s / 1000.0 for s in sizes]
    pnl_b0_k = [v / 1000.0 for v in pnl_b0]
    pnl_b1_k = [v / 1000.0 for v in pnl_b1]

    ax2.axhline(0.0, color=TEXT_DARK, linewidth=1.0, zorder=2)
    ax2.plot(sizes_k, pnl_b0_k, marker="o", markersize=5.2, linewidth=2.2, color=CRIMSON, label="Public DEX unwind at B_first", zorder=3)
    ax2.plot(sizes_k, pnl_b1_k, marker="s", markersize=5.2, linewidth=2.2, color=NAVY, label="Public DEX unwind at B_first + 1 (refilled)", zorder=4)

    ax2.scatter([30.53], [3.577], s=110, color=TEAL, marker="*", zorder=6, label=txt("Tx #1 actual via OraclePool (+$3,577)"))
    ax2.annotate(
        txt("Tx #1 (30.5k cbXRP)\nOraclePool: +$3,577"),
        xy=(30.53, 3.577), xytext=(19.0, 2.3),
        fontsize=8.6, fontweight="bold", color=TEAL,
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F0FDFA", edgecolor=TEAL, lw=0.8),
    )
    ax2.annotate(
        txt("Same trade on ALL public Base DEXs:\n-$8,899 (B_first+1) to -$10,723 (B_first)"),
        xy=(30.53, -10.723), xytext=(2.5, -10.4),
        fontsize=8.5, fontweight="bold", color=CRIMSON,
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FFF5F5", edgecolor=CRIMSON, lw=0.8),
    )
    ax2.annotate(
        txt("Public DEX wave cap:\n~5k cbXRP (+$65 peak)"),
        xy=(2.5, 0.065), xytext=(4.2, -3.7),
        fontsize=8.3, color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    )

    ax2.set_xlabel("Cumulative Seized Collateral Unwound (Thousands of cbXRP)")
    ax2.set_ylabel(txt("Unwind Net Profit / Loss ($ Thousands)"))
    ax2.set_xlim(0, 33.2)
    ax2.set_ylim(-12.2, 6.4)
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: txt(f"${x:+.0f}k") if x != 0 else txt("$0")))
    ax2.set_title("B. Exact QuoterV2 Public-DEX Capacity Collapse", loc="left", pad=10)
    ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=8.0)

    fig.suptitle(
        'Why "Slow" Base Liquidations Aren\'t Free Money: Private Vaults vs. Exhausted Public DEXs',
        fontsize=13.8, fontweight="bold", color=TEXT_DARK, x=0.02, y=0.955, ha="left",
    )
    fig.text(
        0.02, 0.902,
        "Exploratory forensic audit (3,048 archive RPC calls, 0.000000 bps QuoterV2 calibration error) on Base post-Denim Morpho cbXRP/USDC cascade (Nov 8, 2026).",
        fontsize=9.3, color=TEXT_MUTED, ha="left",
    )
    add_footer(
        fig,
        "Sources: data/tracks/08_n5_cbalt_inventory/vault_identity_check.md (§3.1–§3.2) and data/tracks/07_postdenim_base/unwind_check_results.md (§5). Strictly read-only.",
    )
    fig.savefig(FIG_DIR / "fig1_cbxrp_dislocation_and_capacity.png")
    plt.close(fig)


def make_fig2_n5a_prime_concentration() -> None:
    """Figure 2: N5-A' $100k inventory capture — Nov 8 crash (93.6%) vs remaining 89 days ($430)."""
    data = json.loads((DATA_DIR / "tracks/09_n5a_prime/n5a_prime_results.json").read_text(encoding="utf-8"))
    cell = data["results"]["cbXRP|all|ts|1.0|100000"]["regimes"]
    diag_xrp = data["diagnostics"]["cbXRP"]

    alt_total = data["results"]["ALT_ex_cbXRP|all|ts|1.0|100000"]["regimes"]["US50_10m"]["total"]
    regimes = [
        ("US Spot\n(50 bps, 10m)", cell["US50_10m"]),
        ("US Spot\n(50 bps, 1s low)", cell["US50_1sLOW"]),
        ("Offshore Perp*\n(4.5 bps, 1s low)", cell["Perp4.5_1sLOW"]),
    ]
    labels = [r[0] for r in regimes] + ["Other 5 cb-Alts\nCombined (US50 10m)"]
    nov8_vals = [r[1]["best"] for r in regimes]
    other89_vals = [r[1]["total"] - r[1]["best"] for r in regimes]
    totals = [n + o for n, o in zip(nov8_vals, other89_vals)] + [alt_total]
    top_shares = [r[1]["top_share"] * 100.0 for r in regimes] + [0.0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.5), gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.subplots_adjust(left=0.075, right=0.965, top=0.79, bottom=0.19, wspace=0.28)

    # --- Panel A: Stacked bar (Nov 8 single crash vs other 89 days) vs $15k kill bar ---
    style_axes(ax1, grid_axis="y")
    x = np.arange(len(labels))
    width = 0.56
    ax1.bar(x[:3], other89_vals, width, color=TEAL, label="cbXRP: remaining 89 days (16 episodes)", zorder=3)
    ax1.bar(x[:3], nov8_vals, width, bottom=other89_vals, color=CRIMSON, alpha=0.88, label="cbXRP: single Nov 8 crash (ep208)", zorder=3)
    ax1.bar([3], [alt_total], width, color=SLATE, label="Other 5 cb-Alts (14 episodes, full 90d)", zorder=3)

    ax1.axhline(15000, color=NAVY, linestyle="--", linewidth=1.6, zorder=4)
    ax1.text(
        3.42, 15350, txt("Pre-registered 90-day KILL bar: $15,000 ($5k/mo)"),
        fontsize=8.6, fontweight="bold", color=NAVY, ha="right", va="bottom",
    )

    for i, (tot, sh) in enumerate(zip(totals, top_shares)):
        if i < 3:
            o89 = other89_vals[i]
            ax1.text(
                i, tot + 350,
                txt(f"${tot:,.0f}\n({sh:.1f}% Nov 8)\n[${o89:,.0f} other 89d]"),
                ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=TEXT_DARK,
            )
        else:
            ax1.text(
                i, tot + 350,
                txt(f"${tot:,.0f} / 90d\n(cbDOGE, cbADA,\ncbZEC, cbHYPE,\nstkWELL)"),
                ha="center", va="bottom", fontsize=8.1, color=TEXT_MUTED,
            )

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.6)
    ax1.set_ylabel(txt("90-Day Net Profit ($ USD, K = $100k Cap)"))
    ax1.set_ylim(0, 17400)
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v:,.0f}")))
    ax1.set_title("A. N5-A′ Leftover-Queue Net Profit (90 Days)", loc="left", pad=10)
    ax1.legend(loc="upper right", bbox_to_anchor=(0.99, 0.87), frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=8.4)

    # --- Panel B: Who Actually Cleared the 90-Day cbXRP Market ---
    style_axes(ax2, grid_axis="x")
    ev_nonfam = diag_xrp["n_events"] - diag_xrp["n_family"]
    ev_fam = diag_xrp["n_family"]
    ev_tot = diag_xrp["n_events"]
    prof_nonfam = diag_xrp["sum_realized_nonfamily"]
    prof_fam = diag_xrp["sum_realized_family"]
    prof_tot = diag_xrp["sum_realized_all"]

    cats = [txt("Realized Profit\n($88,574 total)"), "Liquidation Events\n(4,164 total)"]
    y_pos = np.arange(len(cats))
    nonfam_pct = [prof_nonfam / prof_tot * 100.0, ev_nonfam / ev_tot * 100.0]
    fam_pct = [prof_fam / prof_tot * 100.0, ev_fam / ev_tot * 100.0]

    h = 0.44
    ax2.barh(y_pos, nonfam_pct, height=h, color=NAVY, label="Public-DEX / Non-Family Bots", zorder=3)
    ax2.barh(y_pos, fam_pct, left=nonfam_pct, height=h, color=AMBER, label="OraclePool Vault Family", zorder=3)

    ax2.text(nonfam_pct[0] / 2, 0, txt(f"{nonfam_pct[0]:.1f}%\n(${prof_nonfam:,.0f})"), ha="center", va="center", color="white", fontweight="bold", fontsize=9.1, zorder=5)
    ax2.text(nonfam_pct[0] + fam_pct[0] / 2, 0, f"{fam_pct[0]:.1f}%", ha="center", va="center", color=TEXT_DARK, fontweight="bold", fontsize=8.6, zorder=5)
    ax2.annotate(
        txt(f"${prof_fam:,.0f}\n(OraclePool)"),
        xy=(nonfam_pct[0] + fam_pct[0] / 2, 0.24), xytext=(86, 0.50),
        ha="center", fontsize=8.2, color=AMBER, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.0),
    )

    ax2.text(nonfam_pct[1] / 2, 1, f"{nonfam_pct[1]:.1f}%\n({ev_nonfam:,} events)", ha="center", va="center", color="white", fontweight="bold", fontsize=9.1, zorder=5)
    ax2.annotate(
        f"{fam_pct[1]:.1f}% ({ev_fam} events)",
        xy=(nonfam_pct[1] + fam_pct[1] / 2, 1.24), xytext=(78, 1.50),
        ha="center", fontsize=8.2, color=AMBER, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.0),
    )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(cats, fontsize=9.0)
    ax2.set_xlim(0, 102)
    ax2.set_ylim(-0.55, 1.78)
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax2.set_xlabel("Share of 90-Day Base Morpho cbXRP Liquidations")
    ax2.set_title("B. Incumbent DEX Bots Clear Steady State", loc="left", pad=10)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=8.0)

    fig.suptitle(
        txt("Even $100k of Working Inventory Fails Steady State: 93.6% of Edge Was One Crash Day"),
        fontsize=13.8, fontweight="bold", color=TEXT_DARK, x=0.02, y=0.955, ha="left",
    )
    fig.text(
        0.02, 0.902,
        "Pre-registered N5-A′ study (7,409 receipts, 3,912 historical HF walks; SHA-256 e09dfdc230df…). Formal verdict: INCONCLUSIVE (R6) — owner practical KILL.",
        fontsize=9.2, color=TEXT_MUTED, ha="left",
    )
    add_footer(
        fig,
        "Source: data/tracks/09_n5a_prime/n5a_prime_results.json & verdict_n5a_prime.md. *Perp4.5_1sLOW is an analytical non-US benchmark only.",
    )
    fig.savefig(FIG_DIR / "fig2_n5a_prime_concentration.png")
    plt.close(fig)


def make_fig3_base_revert_ci_forest() -> None:
    """Figure 3: Base PGA revert-burn confirmatory 95% cluster-bootstrap CIs vs exploratory probe."""
    data = json.loads((DATA_DIR / "tracks/10_base_revert_ci/revert_ci_results.json").read_text(encoding="utf-8"))
    res = data["results"]

    tiers = [
        ("post|gt25", txt(">$25 Gas Tier\n(16 clusters)"), 6.0, "NOT NEGATIVE-SUM\n(r_broad hi 100.1%; 77.4% 1-ep rev)"),
        ("post|5to25", txt("$5–$25 Gas Tier\n[H1 Headline, 18 clusters]"), 130.0, "INCONCLUSIVE (H1)\nCI straddles 100%"),
        ("post|1to5", txt("$1–$5 Gas Tier\n(12 clusters)"), 8.9, "INCONCLUSIVE\nCI straddles 100%"),
        ("post|lt1", txt("<$1 Gas Tier\n(5 clusters)"), 2.7, "INCONCLUSIVE (R1/R6)\n5 clusters < 8; 99.1% 1-ep net"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.8), gridspec_kw={"width_ratios": [1.6, 1.0]})
    fig.subplots_adjust(left=0.16, right=0.97, top=0.77, bottom=0.19, wspace=0.24)

    # --- Panel A: Forest Plot of r_known (w2: B..B+2) ---
    style_axes(ax1, grid_axis="x")
    y_pos = np.arange(len(tiers))

    ax1.axvline(100.0, color=CRIMSON, linestyle="--", linewidth=1.6, zorder=2)
    ax1.axvspan(100.0, 265.0, color=CRIMSON, alpha=0.05, zorder=0)
    ax1.text(
        104.0, 3.82, "Negative-Sum Threshold (>100%)\n(Reverts exceed winning net)",
        fontsize=8.2, color=CRIMSON, fontweight="bold", va="top",
    )

    for i, (key, label, exp_pt, verdict_txt) in enumerate(tiers):
        rk = res[key]["w2"]["r_known"]
        pt = rk["point"] * 100.0
        lo = rk["lo"] * 100.0
        hi = rk["hi"] * 100.0
        is_h1 = (key == "post|5to25")
        is_not_neg = (key == "post|gt25")
        color = CRIMSON if is_h1 else (TEAL if is_not_neg else NAVY)
        lw = 3.0 if is_h1 else 2.2
        ms = 8.5 if is_h1 else 7.0

        ax1.errorbar(
            pt, i, xerr=[[pt - lo], [hi - pt]],
            fmt="o", color=color, ecolor=color, elinewidth=lw, capsize=5, capthick=lw * 0.7,
            markersize=ms, zorder=4,
            label="Confirmatory point & 95% CI (w2: B..B+2)" if i == 1 else None,
        )

        if key == "post|5to25":
            ax1.plot([121.0, 139.0], [i - 0.22, i - 0.22], color=AMBER, linewidth=3.5, solid_capstyle="round", zorder=5)
            ax1.scatter([130.0], [i - 0.22], marker="D", s=45, color=AMBER, zorder=6, label="Exploratory 20-blk probe (un-gated)")
            ax1.text(143.0, i - 0.23, "Exploratory probe: 121%–139%", fontsize=8.0, color=AMBER, fontweight="bold", va="center")
        else:
            ax1.scatter([exp_pt], [i - 0.20], marker="D", s=38, color=AMBER, zorder=6)

        ax1.text(
            pt if pt > 35 else 8.0, i + 0.19,
            f"{pt:.1f}%  [{lo:.1f}%, {hi:.1f}%]",
            ha="center" if pt > 35 else "left", va="bottom",
            fontsize=8.6, fontweight="bold", color=color,
        )
        if key == "post|5to25":
            ax1.text(245.0, i + 0.19, verdict_txt, fontsize=8.0, color=CRIMSON, fontweight="bold", ha="right", va="bottom")
        elif key == "post|gt25":
            ax1.text(105.0, i, verdict_txt, fontsize=8.0, color=TEAL, fontweight="bold", ha="left", va="center")
        elif key == "post|lt1":
            ax1.text(105.0, i, verdict_txt, fontsize=7.9, color=TEXT_MUTED, ha="left", va="center")
        else:
            ax1.text(107.0, i, verdict_txt, fontsize=7.9, color=TEXT_MUTED, ha="left", va="center")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([t[1] for t in tiers], fontsize=8.9)
    ax1.set_xlim(-5, 258)
    ax1.set_ylim(-0.58, 3.92)
    ax1.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.set_xlabel("Known-Liquidator Revert Gas / Winning Net Profit (%)")
    ax1.set_title("A. Confirmatory Revert Burn (Post-Denim, B..B+2)", loc="left", pad=10)
    # Place legend cleanly in open space below the panel title / above x-axis without colliding
    ax1.legend(
        loc="upper center", bbox_to_anchor=(0.50, -0.155), ncol=2,
        frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=8.1,
    )

    # --- Panel B: Pre-Denim vs Post-Denim Winner Sequencer Take ---
    style_axes(ax2, grid_axis="y")
    tier_codes = ["lt1", "1to5", "5to25", "gt25"]
    tier_names = [txt("<$1"), txt("$1–$5"), txt("$5–$25"), txt(">$25")]
    pre_seq = [res[f"pre|{c}"]["w0"]["seq_take"]["point"] * 100.0 for c in tier_codes]
    post_seq = [res[f"post|{c}"]["w2"]["seq_take"]["point"] * 100.0 for c in tier_codes]

    x2 = np.arange(len(tier_codes))
    w2 = 0.36
    ax2.bar(x2 - w2 / 2, pre_seq, w2, color=SLATE, alpha=0.75, label="Pre-Denim (2s Flashblocks, 10 blks/tier)", zorder=3)
    ax2.bar(x2 + w2 / 2, post_seq, w2, color=NAVY, label="Post-Denim (200ms blocks, 25 blks/tier)", zorder=3)

    for j, (pr, po) in enumerate(zip(pre_seq, post_seq)):
        ax2.text(j - w2 / 2, pr + 0.9, f"{pr:.1f}%", ha="center", va="bottom", fontsize=8.1, color=TEXT_MUTED)
        ax2.text(j + w2 / 2, po + 0.9, f"{po:.1f}%", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=NAVY)

    ax2.set_xticks(x2)
    ax2.set_xticklabels(tier_names, fontsize=9.2)
    ax2.set_ylim(0, 46)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax2.set_ylabel("Winner Sequencer Take (Win Gas / Gross, %)")
    ax2.set_xlabel("Block Peak Gas Tier")
    ax2.set_title("B. Sequencer Take Jumped Post-Denim", loc="left", pad=10)
    ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=7.9)

    fig.suptitle(
        'Base PGA Revert Burn: Confirmatory 95% CIs Walk Back an Exploratory "Negative-Sum" Headline',
        fontsize=13.4, fontweight="bold", color=TEXT_DARK, x=0.02, y=0.955, ha="left",
    )
    fig.text(
        0.02, 0.902,
        "Pre-registered base_revert_ci census (100 post-Denim + 40 pre-Denim blocks, 2,000 episode-cluster bootstraps; SHA-256 cacc3b115c83…).",
        fontsize=9.2, color=TEXT_MUTED, ha="left",
    )
    add_footer(
        fig,
        "Source: data/tracks/10_base_revert_ci/revert_ci_results.json & verdict_revert_ci.md; exploratory 20-block probe from PUBLIC_RESEARCH_DRAFT_2026-11-25.md.",
    )
    fig.savefig(FIG_DIR / "fig3_base_revert_ci_forest.png")
    plt.close(fig)


def make_fig4_eth_fluid_bribe_retention() -> None:
    """Figure 4: Ethereum Fluid forensic audit — direct Beaverbuild bribes & receipt-log attrition."""
    rep = (DATA_DIR / "tracks/04b_liq_midtier/report.md").read_text(encoding="utf-8")
    m = re.search(r"\|\s*ethereum\s*\|\s*fluid\s*\|\s*100\.0%\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*\$(\d[\d,]*)", rep)
    assert m is not None, "Could not parse ethereum/fluid row from 04b_liq_midtier/report.md"
    raw_qual = int(m.group(1))
    raw_days = int(m.group(2))
    raw_drop2 = int(m.group(3).replace(",", ""))
    assert (raw_qual, raw_days, raw_drop2) == (99, 15, 451167)

    pub_path = DATA_DIR / "governance/PUBLIC_RESEARCH_DRAFT_2026-11-25.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if pub_path.exists():
        pub = pub_path.read_text(encoding="utf-8")
        assert "8.48 ETH" in pub and "2.74 ETH" in pub and "7.39 ETH" in pub and "0.025 ETH" in pub
        assert "from `99` to `59`" in pub and "to `13`" in pub
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        assert notes["eth_fluid_traces"]["bribes_eth"] == [8.48, 2.74, 7.39]
        assert notes["eth_fluid_traces"]["top_retention_eth"] == 0.025
    else:
        raise FileNotFoundError("Missing ETH Fluid trace audit source in data/")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.4))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.79, bottom=0.17, wspace=0.30)

    # --- Panel A: Direct coinbase.transfer Builder Bribes (Top 3 Traced ETH Fluid Txs) ---
    style_axes(ax1, grid_axis="y")
    tx_labels = [txt("Traced Tx #1\n($26.4k bribe)"), txt("Traced Tx #2\n($8.5k bribe)"), txt("Traced Tx #3\n($23.0k bribe)")]
    bribes_eth = [8.48, 2.74, 7.39]
    x = np.arange(len(tx_labels))
    ax1.bar(x, bribes_eth, width=0.52, color=CRIMSON, alpha=0.88, label="Direct coinbase.transfer bribe to Beaverbuild", zorder=3)
    ax1.bar([0], [0.025], width=0.52, bottom=[8.48], color=TEAL, label="Winning searcher EOA retention (Tx #1: 0.025 ETH)", zorder=4)

    for i, b in enumerate(bribes_eth):
        ax1.text(i, b / 2, f"{b:.2f} ETH\nto builder", ha="center", va="center", color="white", fontweight="bold", fontsize=9.3)

    # Place callout cleanly in open whitespace above Bar 2 (which is only 2.74 ETH tall)
    ax1.annotate(
        txt("Tx #1 searcher kept just\n0.025 ETH (~$78, ~0.3%)\n(invisible in ERC-20 logs)"),
        xy=(0.12, 8.50), xytext=(1.0, 6.2),
        ha="center", va="center",
        fontsize=8.4, fontweight="bold", color=TEAL,
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.3, connectionstyle="arc3,rad=-0.12"),
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDFA", edgecolor=TEAL, lw=0.9),
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(tx_labels, fontsize=9.0)
    ax1.set_ylabel("Native ETH Transferred (Internal Call Traces)")
    ax1.set_ylim(0, 11.4)
    ax1.set_title("A. Hidden Beaverbuild Bribes on Top 3 Traced Txs", loc="left", pad=10)
    ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=LIGHT_GRAY, fontsize=8.0)

    # --- Panel B: Receipt-Log Illusion vs. Native-ETH Accounting Cleanup ---
    style_axes(ax2, grid_axis="x")
    metrics = [
        "Active UTC Days\n(Strictly Atomic)",
        "Active UTC Days\n(Raw Receipt Scan)",
        "Qualifying Events\n(After WETH Deduct)",
        "Qualifying Events\n(Raw Receipt Scan)",
    ]
    vals = [13, raw_days, 59, raw_qual]
    colors = [CRIMSON, NAVY, AMBER, NAVY]
    y2 = np.arange(len(metrics))
    ax2.barh(y2, vals, height=0.50, color=colors, alpha=0.9, zorder=3)

    ax2.plot([15, 15], [-0.45, 1.45], color=TEXT_DARK, linestyle="--", linewidth=1.4, zorder=5)
    ax2.annotate(
        "15-day PASS gate\n(Atomic = 13 < 15 -> FAIL;\n84.8% in 1 Nov sell-off)",
        xy=(15, 0.5), xytext=(46, 0.45),
        fontsize=8.4, fontweight="bold", color=CRIMSON, va="center", ha="left",
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FFF5F5", edgecolor=CRIMSON, lw=0.8),
    )

    for idx, v in enumerate(vals):
        suffix = " days" if idx < 2 else " events"
        offset = 2.8 if idx < 2 else 2.0
        ax2.text(v + offset, idx, f"{v}{suffix}", va="center", ha="left", fontsize=8.9, fontweight="bold", color=TEXT_DARK)

    ax2.set_yticks(y2)
    ax2.set_yticklabels(metrics, fontsize=8.8)
    ax2.set_xlim(0, 118)
    ax2.set_xlabel("Count (Events or Distinct Active UTC Days)")
    ax2.set_title("B. Accounting Leaks Inflated ethereum/fluid Pass", loc="left", pad=10)

    fig.suptitle(
        "The Ethereum Receipt-Log Mirage: 99.7% Paid to Beaverbuild on Top Trade & Native-ETH Leaks",
        fontsize=13.2, fontweight="bold", color=TEXT_DARK, x=0.02, y=0.955, ha="left",
    )
    fig.text(
        0.02, 0.902,
        txt("Test 4b mid-tier screen (pre-registered PASS on raw receipts: 99 events, 15 days, $451k drop-top-2) falsified by exploratory internal trace audit (R2: not pursued)."),
        fontsize=9.1, color=TEXT_MUTED, ha="left",
    )
    add_footer(
        fig,
        "Sources: data/tracks/04b_liq_midtier/report.md and exploratory internal-trace audit in data/governance/PUBLIC_RESEARCH_DRAFT_2026-11-25.md.",
    )
    fig.savefig(FIG_DIR / "fig4_eth_fluid_bribe_retention.png")
    plt.close(fig)


def make_fig5_test6_cexdex_self_impact() -> None:
    """Figure 5: Test 6 live 48h CEX-DEX screen (32 pairs) & arb_AAVE_uv3 CLMM self-impact collapse."""
    rep = (DATA_DIR / "tracks/06_cexdex_48h/report.md").read_text(encoding="utf-8")
    rows = []
    for line in rep.splitlines():
        if line.startswith("| ") and ("PASS" in line or "FAIL" in line) and "| Pool |" not in line:
            cols = [c.strip() for c in line.strip("|").split("|")]
            rows.append(cols)
    assert len(rows) == 32, f"Expected 32 pairs in Test 6 report, got {len(rows)}"

    dev_path = DATA_DIR / "governance/DEVIATIONS_ARCHIVE_PHASE1-2.md"
    notes_path = DATA_DIR / "exploratory_audit_notes.json"
    if dev_path.exists():
        dev = dev_path.read_text(encoding="utf-8")
        assert "$10.46–$130.66 / 48h" in dev
        assert "$162.6k" in dev and "$263.89/48h" in dev
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        assert notes["test6_self_impact"]["gross_48h_range_usd"] == [10.46, 130.66]
        assert notes["test6_self_impact"]["pool_tvl_k_usd"] == 162.6
    else:
        raise FileNotFoundError("Missing Test 6 self-impact audit source in data/")
    assert "total $1,028.2" in rep and "drop-top-2 $1,013.3" in rep and "retail-35bps ref $362.7" in rep

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), gridspec_kw={"width_ratios": [1.0, 1.42]})
    fig.subplots_adjust(left=0.07, right=0.97, top=0.79, bottom=0.18, wspace=0.30)

    # --- Panel A: Outcome across all 32 live (pool, venue) pairs ---
    style_axes(ax1, grid_axis="y")
    cats = [
        "Clean FAIL\n(Normal Vol,\n0 Capt. Eps)",
        "INCONCLUSIVE\n(R5 Low Vol,\n0 Capt. Eps)",
        "PASS\n(HL Perp:\nAnalytical Only)",
        "PASS, Not Pursued\n(cex_spot:\narb_AAVE_uv3)",
    ]
    counts = [20, 10, 1, 1]
    colors = [SLATE, AMBER, TEAL, CRIMSON]
    x1 = np.arange(len(cats))
    ax1.bar(x1, counts, width=0.56, color=colors, alpha=0.9, zorder=3)
    for i, c in enumerate(counts):
        ax1.text(i, c + 0.5, f"{c} / 32", ha="center", va="bottom", fontsize=9.3, fontweight="bold", color=TEXT_DARK)

    ax1.set_xticks(x1)
    ax1.set_xticklabels(cats, fontsize=8.3)
    ax1.set_ylim(0, 24)
    ax1.set_ylabel("Number of Monitored (Pool, Venue) Pairs")
    ax1.set_title("A. 48-Hour Live Screen Outcomes (32 Pairs)", loc="left", pad=10)
    ax1.text(
        2.35, 16.5, txt("30 of 32 pairs had\nZERO capturable\nepisodes (>=4s, >=$2)"),
        fontsize=8.8, fontweight="bold", color=TEXT_DARK, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.38", facecolor=BG_TINT, edgecolor=SLATE, lw=0.8),
    )

    # --- Panel B: How arb_AAVE_uv3 / cex_spot Collapses Under Exact Self-Impact ---
    style_axes(ax2, grid_axis="x")
    stages = [
        "Exact Self-Impact\n(All-Flow Lower Bound)",
        "Exact Self-Impact\n(Buy-Flow Monopoly)",
        "All 570 Real Pool\nSell-AAVE Swaps",
        "Retail 35 bps Ref\n(Passive Screen)",
        txt("Passive Peak Sum\n(10 bps, 269×$1k)"),
    ]
    vals_48h = [10.46, 130.66, 263.89, 362.70, 1028.20]
    bar_colors = [CRIMSON, CRIMSON, AMBER, TEAL, NAVY]
    y2 = np.arange(len(stages))
    ax2.barh(y2, vals_48h, height=0.54, color=bar_colors, alpha=0.9, zorder=3)

    for idx, v in enumerate(vals_48h):
        if idx == 0:
            lbl = txt(f"${v:,.1f}/48h ($5/day)")
        elif idx == 1:
            lbl = txt(f"${v:,.1f}/48h ($65/day)")
        else:
            lbl = txt(f"${v:,.1f}/48h (${v/2.0:,.0f}/day)")
        ax2.text(v + 20, idx, lbl, va="center", ha="left", fontsize=8.5, fontweight="bold", color=TEXT_DARK)

    ax2.axhspan(-0.42, 1.42, color=CRIMSON, alpha=0.06, zorder=0)
    ax2.text(
        980, 0.55,
        txt("Realistic gross bound: $5–$65/day\n($162.6k TVL, 100% one-sided downtrend,\nL1-only Coinbase refills & ±$195/day\ninventory vol on $5k AAVE)"),
        fontsize=8.2, color=CRIMSON, fontweight="bold", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.36", facecolor="#FFF5F5", edgecolor=CRIMSON, lw=0.8),
    )

    ax2.set_yticks(y2)
    ax2.set_yticklabels(stages, fontsize=8.5)
    ax2.set_xlim(0, 1460)
    ax2.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: txt(f"${v:,.0f}")))
    ax2.set_xlabel(txt("48-Hour Gross / Reference Profit ($ USD)"))
    ax2.set_title("B. arb_AAVE_uv3 / cex_spot Self-Impact Collapse", loc="left", pad=10)

    fig.suptitle(
        txt("Test 6 Live CEX–DEX Screen: 30/32 Pairs Show Zero Edge; The Lone Pass Collapses to $5–$65/Day"),
        fontsize=13.0, fontweight="bold", color=TEXT_DARK, x=0.02, y=0.955, ha="left",
    )
    fig.text(
        0.02, 0.902,
        "Pre-registered 48.00h live screen (99.7%–99.8% coverage, SHA-256 f17d98e5…2ded) + exploratory exact QuoterV2 self-impact replay (0.00 bps calibration error).",
        fontsize=9.1, color=TEXT_MUTED, ha="left",
    )
    add_footer(
        fig,
        "Sources: data/tracks/06_cexdex_48h/report.md and data/governance/DEVIATIONS_ARCHIVE_PHASE1-2.md (2026-11-26 Test 6 closeout).",
    )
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
