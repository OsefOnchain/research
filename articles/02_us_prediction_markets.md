# Are Newly Regulated US Prediction Markets Actually Inefficient?

*Two locally pre-registered studies and three quick pre-checks on Kalshi and Polymarket US, all read-only, with no accounts, keys, or trades.*

---

My earlier screens found on-chain arbitrage and lending liquidations already saturated, so the obvious next place to look was off-chain. In late 2026, Kalshi and Polymarket US were both CFTC-regulated exchanges (Designated Contract Markets) with live public order books, separate USD collateral, quadratic taker fees, and active retail flow. Polymarket US is run by QCX LLC and isn't the same venue as the offshore Polymarket exchange, which geoblocks US users.

I kept running into two claims about these markets. Academic work, most notably Bürgi, Deng, and Whelan's study of Kalshi, finds that passive makers beat takers overall because retail traders overpay for longshots. On trading forums, people keep pointing to price gaps between Kalshi and Polymarket as easy arbitrage.

I wanted to know whether an independent trader with no exchange privileges, no co-location (servers placed next to the exchange's matching engine), and a $50,000 capital cap could capture either edge. I ran two pre-registered screens (60 days of settled Kalshi history plus a 72-hour live cross-venue log) and three quick pre-checks—5-minute live tests I run before committing to a full pre-registration. None of them turned up an edge I could capture.

> **Short version**
>
> - Across **26,832 matched settled Kalshi markets** over 60 days, makers as a group did finish ahead of takers, which reproduces the familiar favorite–longshot surplus. Once I modeled realistic static resting quotes with full collateral lock-up, though, **0 of 42** non-sports cells (one category × one price bucket) passed: 14 failed, 26 were thin-sample inconclusive, and 2 were single-day concentrated. Resting bids lost a median **4.85¢** within an hour of being filled (31 of 34 measurable cells were negative). The two best-sampled favorite niches (35 and 33 filled markets) had 95% CIs of $78–$336 and $94–$367/month, and one flipped to **-$300/month** (-49.8% annualized) when a 1¢ bid improvement caught a single tail upset.
> - I logged **1,069,327 valid paired snapshots** across **258 rule-identical non-sports contracts** while Bitcoin volatility sat at its 96.7th percentile. In **84,514** of them, buying both sides cost less than $1.00 before fees, but **zero** produced a capturable fill that lasted at least 31 seconds. That's $0/month under all nine fee and capital models, including Polymarket US's 70%-off API taker promo. A host network outage cut active runtime to 67.38 hours (out of 70.77 wall-clock hours), so the formal verdict is **invalid run (fail) — not re-powered**, and I treated it as a **practical kill**.
> - Three quick live pre-checks ruled out the next most common ideas before I wrote any pre-registration. **0 of 511** Kalshi daily/weekly crypto strikes cleared a 3¢ net taker edge against Deribit options. A lagged AAA gas model averaged **-11.62¢ per trade** out of sample even though the lag looked strong in the physical data. Kalshi's Saturday strike books already cut implied volatility by roughly a third, matching or slightly exceeding the drop in weekend realized moves.

---

## 1. How the two exchanges work, and what I tested

The two exchanges charge fees the same way but clear separately, each with its own USD collateral pool. Kalshi takers pay `0.07 × P × (1 - P)` per contract, which is $1.75 per 100 contracts at 50¢ and $0.63 at 10¢ or 90¢. Non-sports makers pay **$0** on most series (`0.0175 × P × (1 - P)` on sports, Fed decisions, and CPI) and earn 3.50% APY on cash and open positions.

Polymarket US charges makers nothing and API takers `0.0695 × P × (1 - P)`, with a 70%-off API taker promo through Dec 31, 2026 (about $0.52 per 100 contracts at 50¢). Both fee curves are quadratic, so they bite hardest near 50¢ and fade toward the extremes.

I pre-registered both main screens before collecting any study data and hash-locked them locally with SHA-256, backed by synthetic unit tests and independent raw-API spot checks. As with my on-chain work, those local hashes show the files haven't changed, not when they were written. From now on I'll commit hashes publicly before pulling data. The three quick pre-checks weren't pre-registered; they were exploratory live diagnostics meant to rule out dead ideas in minutes.

![Table 1. Summary of US prediction-market screens and pre-checks](../figures/article2/s1_1_scorecard.png)

*I left out sports contracts everywhere because of active US state-level litigation, and nothing here used an exchange account or a live order.*

---

## 2. Passive market making on Kalshi

The first pre-registered study (PM-1) tested static passive market making on Kalshi: post a bid at the best price, leave it resting, and wait to get filled. The window ran 60 days, Sep 21 through Nov 19, 2026, with a 7-day settlement buffer through Nov 26. I used Aug 1–Sep 20 only to decide which series were eligible, so nothing from the test window leaked into that choice.

With daily stratified sampling across nine categories, I pulled **26,832 settled binary markets** from 2,932 sampled events (1,440 in the six non-sports categories that decided the verdict) and **3,628,291 raw prints**. The pull passed 100% volume-completeness checks and a 5-for-5 raw-API spot check.

I ran two versions side by side across seven price buckets, from 1–5¢ up to 95–99¢. The first (H1) is the standard academic view: add up the settlement P&L of every maker fill. Across all nine categories, makers came out **$804.4M** ahead in weighted net P&L while takers were down $1,210.9M, and the strongest maker calibration gaps sat in the 85–99¢ favorite buckets.

The second version (H2) asked whether a trader without co-location could actually collect that surplus with $50,000. At scheduled checkpoints before close, the simulator joined the best bid from the candlestick data, but only if more than 200 contracts had already traded. It locked the full collateral from placement until cancel or settlement, and it only counted a fill when a later non-block trade went through my limit by at least 1¢ (capped at 25% of that print).

To pass, a cell had to clear 11.5% annualized ex-interest (15.0% counting Kalshi's 3.50% APY), make at least **$500/month**, stay positive in both 30-day halves, get no more than 50% of its profit from one day, and survive the multiple-testing adjustment.

None of the 42 non-sports gating cells passed. 14 failed outright, 26 were inconclusive because they had too few fills or episodes, and 2 were inconclusive because one day produced over half the profit. None of the 21 descriptive macro, midterm, and sports cells passed either.

![Static resting bids lost a median 4.85¢ within an hour of filling](../figures/article2/s2_1_pm1_adverse_selection.png)

Most of the damage came from informed traders picking off resting bids. Across the 34 measurable cells in multi-hour markets (31,228 fills), **31 of 34** had a negative 1-hour markout, meaning a fill was worth less an hour later than I paid for it. The median was **-4.85¢** per contract, and most mid-range cells (35–85¢) lost between 12¢ and 35¢ within an hour of filling.

![All four leading favorite niches stayed below $500/mo](../figures/article2/s2_2_pm1_tail_capacity.png)

The few cells that still made money couldn't get enough fills to matter. Each contract ties up 85¢–99¢ of collateral while waiting for a 1¢ trade-through, and those were rare enough that peak deployed capital never went above **$7,520** in daily/weekly crypto favorites (95–99¢, +$193/month, 95% CI $78–$336) or $6,313 in politics & world favorites (95–99¢, +$218/month, 95% CI $94–$367).

Those profits also rested on zero upsets in samples of just 33 to 35 filled markets. With no observed losses, the 95% upper bound on the true upset rate is still around **8–9%**, already above the break-even risk on a 92¢+ contract. When I tried a simple 1¢ bid improvement to win more fills, the daily/weekly crypto favorites (95–99¢) caught one tail upset and went from +31.3% (+$193/month) to **-49.8% annualized (-$300/month)**.

![Table 2. Why the strongest Kalshi passive maker niches still didn't pass](../figures/article2/s2_3_pm1_top_cells.png)

A follow-up check on the raw database, which wasn't pre-registered, explained the remaining bright spots. I left two daily financials cells (85–95¢ and 95–99¢) out of Table 2 and the chart above because they are sampling-weight artifacts: only 6 and 4 markets filled out of 240 sampled events (61,485 eligible, a 256× inverse sampling weight that clipped 11 of 13 and 7 of 8 orders straight into the $50,000 cap), single days accounted for 53.4% and 72.0% of their weighted profit, and an unweighted check on the raw database came out flat (+0.13¢ YES, -0.30¢ NO). Most of short-horizon crypto's headline maker surplus (76%) came from 15-minute Bitcoin binaries that need dynamic, latency-sensitive quoting; static taker execution there came out at -0.94¢ net.

PM-1 is **closed — no pass**, and I've retired static passive market making on Kalshi.

---

## 3. Cross-venue taker arbitrage: Kalshi vs. Polymarket US

Resting quotes get picked off without co-location, so for the second study (PM-2) I switched to taking liquidity across venues. If retail flow pushes the opposite-side asks on Kalshi and Polymarket US below $1.00 by more than both taker fees plus a 15% annualized hurdle for the locked-up cash, buying both legs locks in a fixed settlement payout across two separate CFTC-regulated exchanges.

Before looking at any prices, I matched **302 non-sports contracts** across the two platforms. Of those, 258 were rule-identical, spread across 23 event groups such as December Fed decisions, Spotify Wrapped, TIME Person of the Year, Bitcoin's 2026 highs and lows, US AAA gas, the Oscars, and the French presidential election. The other 44, in 3 groups, had subtle rule differences (a 20% trimmed mean vs. a simple average for BTC prices, for example), and I kept them to measure priced basis risk. I threw out the usual false positives up front, like Bloomberg vs. Forbes net worth or announced vs. actual departures.

Polymarket US's public order-book endpoint enforces a 30-second CDN cache (`Cache-Control: max-age=30`), while sub-second WebSockets require authenticated accounts. To stay read-only and keyless, I polled the hottest contracts (Tier A) every 31.2 seconds and the rest (Tier B) every 62.4 seconds from a US host between Nov 30 and Dec 3, 2026. I dropped any snapshot where the two venues were more than 250 ms out of sync, the round trip took over 500 ms, or the CDN cache was stale.

At 07:12 UTC on Dec 3—nearly seven hours before the scheduled 14:00 UTC finish—the host's network interface dropped DHCP for 3.40 hours. Logging later stopped at 12:46 UTC (70.77 wall-clock hours), leaving **67.38 active hours**. The logger had recorded **zero HTTP 429 or 5xx errors** across **1,448,541** polls, but the outage still broke three of the four pre-registered validity gates:

- active duration: **67.38 hours** (needed ≥ 71.50h)
- Tier-A coverage: **90.50%** (needed ≥ 95.0%)
- sync/freshness: **84.56%** (needed ≥ 85.0%; Tier B passed at **90.82%** vs. ≥ 90.0%)

Taking 13,446 markets that expired mid-window, like Spotify Wrapped, out of the denominator would have lifted sync to 85.36%. My pre-registration doesn't allow post-hoc denominator changes, so the formal verdict stays **invalid run (fail) — not re-powered**, and I treated it as a **practical kill**.

![84,514 gross cross-venue crossings collapsed to zero capturable fills](../figures/article2/s3_1_pm2_attrition_funnel.png)

I didn't re-run the 72-hour test because the economic signal over those 67.38 active hours was flat, even with Bitcoin volatility at its **96.7th percentile** (86.15% annualized vs. a 36.4% 90-day median). Of 1,069,327 valid paired snapshots, 84,514 had combined asks below $1.00, and not one became a capturable fill lasting 31 seconds. All nine pre-registered fee and capital models came out at $0/month, including the 70%-off API taker promo, pooled $50k, and $100k scaling.

![94.2% of cross-venue crossings were under 3¢—too small to clear taker fees and lock-up](../figures/article2/s3_2_pm2_gross_buckets.png)

Of the 84,514 crossings, **79,608 (94.2%)** sat below 3¢, where two legs of quadratic taker fees plus settlement lock-up ate the whole spread. The other **4,906 (5.8%)** were 3¢ or wider, like US AAA gas minimum at 8¢ + 79¢ = 87¢, but the top of the book usually held just **0.01 to 0.02 contracts**, far short of my $1.00 minimum net profit.

Only two snapshots cleared fees, lock-up, and the $1.00 floor, both on US Measles > 7,500: 48 contracts for $1.32 net at 88¢ + 8¢, and 19 contracts for $1.00 net ($1.0018 exactly) at 84¢ + 8¢. Both were gone by the next 31-second poll, and on the first one Polymarket US's ask had moved **+2.44¢** against me.

The pipeline passed its positive controls. A 5-contract raw-API spot check on December Fed markets matched 5/5. The 44 ambiguous contracts, which didn't count toward the verdict, logged two hurdle-positive snapshots (0.0013% vs. 0.0002% on identical pairs) and produced one real 31-second flow fill compared with zero on identical pairs. An intra-Kalshi basket check logged 28 small sum violations on the 28-leg Bitcoin year-end set, peaking at $0.98 net on $99.02 cost, which isn't something you can act on with 28 legs to fill. A follow-up check found the 37.5% empty-leg rate came roughly evenly from empty YES-bid ladders on longshot candidates (34.0% on Polymarket US NO vs. 39.6% on Kalshi NO, ruling out a one-sided parsing gap).

*Scope boundary:* This screen kills keyless ≥ 31s taker arbitrage on non-sports pairs. Sub-31s authenticated WebSocket execution, sports contracts, dynamic market making, and major scheduled catalysts such as FOMC decision day remain untested.

---

## 4. Three quick pre-checks: options, gas, and weekend vol

That left a few cheaper ideas, each a bet that an outside pricing model or a calendar quirk still left takers some edge on Kalshi and Polymarket US. I gave each a quick live pre-check, and all three were **ruled out** before earning a full pre-registration.

The crypto check compared **585 live Kalshi Bitcoin and Ethereum strikes** (511 daily/weekly expirations from 2 hours to 7 days) and **45 Polymarket US Bitcoin markets** against Deribit's live skew-adjusted digital and barrier option surfaces. Of the daily/weekly strikes, **0 of 511** offered at least 3¢ of net taker edge; the median absolute gap between Deribit fair value and Kalshi's mid-price was just **0.5¢** against a **1.0¢** median spread, while Polymarket US's year-end barrier quotes carried only $4–$8 of top-of-book depth.

Kalshi's daily US retail gas market (`KXAAAGASD`) looked better on paper across **121 daily AAA prints** from July through November 2026. Next-day AAA changes tracked the prior 3-day drift (+0.622 correlation) and lagged 10-day RBOB gasoline futures (+0.413), yet trading out of sample against prior-day 18:00 UTC quotes (32 trades across 15 events) averaged **-11.62¢ per trade** (-22.42¢ excluding the top five trades, with only 5 of 15 events profitable). My read is that the books already price in same-day OPIS and GasBuddy station scrapes.

![Kalshi Saturday books already slash implied volatility by a third](../figures/article2/s4_1_weekend_iv_priced.png)

The weekend idea was the simplest. Realized Bitcoin volatility across 2025–2026 drops to **0.68×** weekday levels on weekends (32.1% vs. 47.3%, and 0.77× for Ethereum), but a single live Saturday snapshot on Nov 28, 2026 showed Kalshi's order books already slash implied volatility by roughly a third (34.7% vs. 54.4% on Friday for Bitcoin; 41.9% vs. 62.5% for Ethereum, with 1.0¢ spreads—slightly more than Ethereum realized vol fell).

---

## Closing thoughts

Across 26,832 settled Kalshi markets, 1.45 million live cross-venue polls, and three live pricing checks, newly regulated US prediction markets behaved much like mature electronic derivatives venues. Aggregate maker surplus on Kalshi is real on paper, yet static passive quotes lose to informed flow in mid-range contracts and run into rare-fill capacity limits and tail-upset risk in deep favorites. Cross-venue spreads between Kalshi and Polymarket US either sit inside two legs of quadratic taker fees or disappear before my next 31-second poll.

I haven't tested anything that needs live authenticated accounts or low-latency infrastructure: sub-31s WebSocket execution across venues, dynamic quoting around scheduled macro releases, and sports markets. Within what I did test (read-only, a $50,000 cap, no co-location), I didn't find a repeatable steady-state edge on either venue.

### Reproducibility

All published verdicts, pre-registrations, JSON outputs, spot checks, and SHA-256 checksums for this article live read-only in [OsefOnchain/research](https://github.com/OsefOnchain/research), alongside `verify_data_integrity.py` and the scripts that regenerate all five charts and two tables directly from the frozen data.

*Next: Article 3 steps back from individual markets to look at the eight measurement traps that broke my earliest backtests—and the pre-freeze audits and 5-minute pre-checks I now use to catch false positives early.*
