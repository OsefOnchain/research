# Are Newly Regulated US Prediction Markets Actually Inefficient?

*Two locally pre-registered studies and three quick pre-checks on Kalshi and Polymarket US, all read-only, with no accounts, keys, or trades.*

---

My earlier screens found on-chain arbitrage and lending liquidations already saturated, so the obvious next place to look was off-chain. In late 2026, Kalshi and Polymarket US were both CFTC-regulated exchanges (Designated Contract Markets) with live public order books, separate USD collateral, quadratic taker fees, and active retail flow. Polymarket US is run by QCX LLC and isn't the same venue as the offshore Polymarket exchange, which geoblocks US users.

I kept running into two claims about these markets. Academic work, most notably Bürgi, Deng, and Whelan's study of Kalshi, finds that passive makers beat takers overall because retail traders overpay for longshots. On trading forums, people keep pointing to price gaps between Kalshi and Polymarket as easy arbitrage.

I wanted to know whether an independent trader with no exchange privileges, no co-location (servers placed next to the exchange's matching engine), and a $50,000 capital cap could capture either edge. I ran two pre-registered screens (60 days of settled Kalshi history plus a 72-hour live cross-venue log) and three quick pre-checks—5-minute live tests I run before committing to a full pre-registration. None of them turned up an edge I could capture.

> **Short version**
>
> - Across 26,832 settled Kalshi markets over 60 days, I simulated leaving bids at the best price with a $50,000 cap. Of 42 non-sports category-and-price cells, none passed: 14 failed and 28 were inconclusive. In the median cell, a filled bid was worth 4.85¢ less per contract an hour later. The two best-sampled niches with clearly positive results made about $200 a month each, below my $500 floor.
> - I logged **1,069,327 valid paired snapshots** across **258 rule-identical non-sports contracts** while Bitcoin volatility sat at its 96.7th percentile. In **84,514** of them, buying both sides cost less than $1.00 before fees, but **zero** produced a capturable fill that lasted at least 31 seconds. That's $0/month under all nine fee and capital models, including Polymarket US's 70%-off API taker promo. A host network outage cut active runtime to 67.38 hours (out of 70.77 wall-clock hours), so the formal verdict is **invalid run (fail) — not re-powered**, and I treated it as a **practical kill**.
> - Three quick live pre-checks ruled out the next most common ideas before I wrote any pre-registration. **0 of 511** Kalshi daily/weekly crypto strikes cleared a 3¢ net taker edge against Deribit options. A lagged AAA gas model averaged **-11.62¢ per trade** out of sample even though the lag looked strong in the physical data. On the one Saturday I checked, Kalshi had already cut implied volatility by about a third, at least as much as realized volatility usually falls on weekends.

---

## 1. How the two exchanges work, and what I tested

The two exchanges charge fees the same way but clear separately, each with its own USD collateral pool. Kalshi takers pay `0.07 × P × (1 - P)` per contract, which is $1.75 per 100 contracts at 50¢ and $0.63 at 10¢ or 90¢. Non-sports makers pay **$0** on most series (`0.0175 × P × (1 - P)` on sports, Fed decisions, and CPI) and earn 3.50% APY on cash and open positions.

Polymarket US charges makers nothing and API takers `0.0695 × P × (1 - P)`, with a 70%-off API taker promo through Dec 31, 2026 (about $0.52 per 100 contracts at 50¢). Both fee curves are quadratic, so they bite hardest near 50¢ and fade toward the extremes.

I pre-registered both main screens before collecting any study data and hash-locked them locally with SHA-256, backed by synthetic unit tests and independent raw-API spot checks. As with my on-chain work, those local hashes show the files haven't changed, not when they were written. From now on I'll commit hashes publicly before pulling data. The three quick pre-checks weren't pre-registered; they were exploratory live diagnostics meant to rule out dead ideas in minutes.

![](../figures/article2/s1_1_scorecard.png)

*Sports contracts didn't count toward any verdict because of active US state-level litigation; they appear only as a comparison group in the Kalshi study. Nothing here used an exchange account or a live order.*

---

## 2. Passive market making on Kalshi

The first pre-registered study (PM-1) tested static passive market making on Kalshi: post a bid at the best price, leave it resting, and wait to get filled. The window ran 60 days, Sep 21 through Nov 19, 2026, with a 7-day settlement buffer through Nov 26. I used Aug 1–Sep 20 only to decide which series were eligible, so nothing from the test window leaked into that choice.

With daily stratified sampling across nine categories, I pulled **26,832 settled binary markets** from 2,932 sampled events (1,440 in the six non-sports categories that decided the verdict) and **3,628,291 raw prints**. The pull passed 100% volume-completeness checks and a 5-for-5 raw-API spot check.

I ran two versions side by side across seven price buckets, from 1–5¢ up to 95–99¢. The first (H1) is the standard academic view: add up the settlement P&L of every maker fill.

Scaled up from my sample to every eligible event, makers finished $804.4M ahead. I wouldn't lean on that total: sports supplied $694.2M of it, and a single match drove most of the sports result. The pattern was more consistent at 95–99¢, where makers' 95% range was above zero in four of the six non-sports categories.

The second version (H2) asked whether a trader without co-location could actually collect that surplus with $50,000. At scheduled checkpoints before close, the simulator joined the best bid from the candlestick data, but only if at least 200 contracts had already traded. Each order was capped at $250 and each event at $1,000.

It locked the full collateral from placement until cancel or settlement. A fill counted only when a later non-block trade went through my limit by at least 1¢ (capped at 25% of that print), so by design every fill starts with the price at least 1¢ against me.

To pass, a cell had to clear 11.5% annualized ex-interest (15.0% counting Kalshi's 3.50% APY), make at least **$500/month**, stay positive in both 30-day halves, get no more than 50% of its profit from one day, and survive the multiple-testing adjustment.

None of the 42 non-sports gating cells passed. 14 failed outright, 26 were inconclusive because they had too few fills or episodes, and 2 were inconclusive because one day produced over half the profit. None of the 21 descriptive macro, midterm, and sports cells passed either.

![](../figures/article2/s2_1_pm1_adverse_selection.png)

Most of the damage came from informed traders picking off resting bids. Across the 34 measurable cells in multi-hour markets (31,228 fills), **31 of 34** had a negative 1-hour markout, meaning a fill was worth less an hour later than I paid for it. The median cell lost **4.85¢** per contract, and most mid-range cells (35–85¢) lost between 12¢ and 35¢ within an hour of filling.

The chart and table below cover the gating cells whose 95% range stayed above zero, apart from two daily financials cells I explain afterward. Four others showed a profit, but their ranges included zero. The best sampled was weather at 85–95¢: +$2,694 a month on the $50,000 cap across 76 filled markets, with a 95% range of -$6,939 to +$10,665.

![](../figures/article2/s2_2_pm1_tail_capacity.png)

These cells couldn't get enough fills to matter. Each contract ties up 85¢–99¢ of collateral while waiting for a 1¢ trade-through, and those were rare enough that peak deployed capital never went above **$7,520** in daily/weekly crypto favorites (95–99¢, +$193/month, 95% CI $78–$336) or $6,313 in politics & world favorites (95–99¢, +$218/month, 95% CI $94–$367).

Those profits also rested on zero upsets in samples of just 33 to 35 filled markets. With no observed losses, the 95% upper bound on the true upset rate is still around **8–9%**, already above the break-even risk on a 92¢+ contract. When I tried a simple 1¢ bid improvement to win more fills, the daily/weekly crypto favorites (95–99¢) caught one tail upset and went from +31.3% (+$193/month) to **-49.8% annualized (-$300/month)**.

![](../figures/article2/s2_3_pm1_top_cells.png)

I left two profitable-looking cells, daily financials at 85–95¢ and 95–99¢, out of the table and chart above. Only 6 and 4 of their markets filled. Each sampled event stood in for about 256 eligible events, which pushed most orders straight into the $50,000 cap, and a single day made more than half of each cell's profit. Without that scaling, daily financials at 65–95¢ came out flat.

Short-horizon crypto looked good for makers too, but 76% of that surplus came from 15-minute Bitcoin contracts (21 markets), where quotes need constant, fast updates. Simply taking the posted price there lost 0.94¢ per contract after fees. I ran both of these checks afterward, so neither was pre-registered.

PM-1 is **closed — no pass**, and I've retired static passive market making on Kalshi.

---

## 3. Cross-venue taker arbitrage: Kalshi vs. Polymarket US

Resting quotes get picked off without co-location, so for the second study (PM-2) I switched to taking liquidity across venues. If retail flow pushes the combined price of opposite sides on Kalshi and Polymarket US below $1.00 by more than both taker fees plus a 15% annualized hurdle for the locked-up cash, buying both legs locks in a fixed settlement payout across two separate CFTC-regulated exchanges.

Before looking at any prices, I matched 302 non-sports contracts across the two platforms. Of those, 258 had identical rules, in 23 event groups such as December Fed decisions, the Oscars, and US AAA gas prices.

The other 44, in 3 groups, looked alike but had slightly different settlement rules, such as a 20% trimmed mean versus a simple average of Bitcoin prices. I tracked them separately to see whether the market priced in that difference. I threw out obvious mismatches up front, like Bloomberg versus Forbes net worth.

Polymarket US's public order-book endpoint enforces a 30-second CDN cache (`Cache-Control: max-age=30`), while sub-second WebSockets require authenticated accounts. To stay read-only and keyless, I polled the hottest contracts (Tier A) every 31.2 seconds and the rest (Tier B) every 62.4 seconds from a US host between Nov 30 and Dec 3, 2026. I dropped any snapshot where the two venues were more than 250 ms out of sync, the round trip took over 500 ms, or the CDN cache was stale.

At 07:12 UTC on Dec 3—nearly seven hours before the scheduled 14:00 UTC finish—the host's network interface dropped DHCP for 3.40 hours. Logging later stopped at 12:46 UTC (70.77 wall-clock hours), leaving **67.38 active hours**. The logger recorded zero HTTP 429 or 5xx errors across 1,448,541 polls, but the run still failed three of its four pre-registered validity gates:

- active duration: 67.38 hours (needed ≥ 71.50)
- polling coverage: 90.50% on Tier A (needed ≥ 95.0%), though Tier B passed at 90.82% (needed ≥ 90.0%)
- sync/freshness: 84.56% (needed ≥ 85.0%)

The outage and early stop cost the run its first two gates. The third failed mostly because Polymarket US returned stale cached books, which made up 207,514 of the 223,619 rejected polls. Dropping 13,446 polls of markets that had already expired, like Spotify Wrapped, would have lifted sync to 85.36%. My pre-registration doesn't allow post-hoc denominator changes, so the formal verdict stays **invalid run (fail) — not re-powered**, and I treated it as a **practical kill**.

![](../figures/article2/s3_1_pm2_attrition_funnel.png)

I didn't re-run the 72-hour test because the economic signal over those 67.38 active hours was flat, even with Bitcoin volatility at its **96.7th percentile** (86.15% annualized vs. a 36.4% 90-day median). Of 1,069,327 valid paired snapshots, 84,514 had combined asks below $1.00, and not one became a capturable fill lasting 31 seconds. All nine pre-registered fee and capital models came out at $0/month, including the 70%-off API taker promo, pooled $50k, and $100k scaling.

![](../figures/article2/s3_2_pm2_gross_buckets.png)

Of the 84,514 crossings, **79,608 (94.2%)** sat below 3¢, where two legs of quadratic taker fees plus settlement lock-up ate the whole spread. The other **4,906 (5.8%)** were 3¢ or wider, like US AAA gas minimum at 8¢ + 79¢ = 87¢, but the top of the book usually held just **0.01 to 0.02 contracts**, far short of my $1.00 minimum net profit.

Only two snapshots cleared fees, lock-up, and the $1.00 floor, both on US Measles > 7,500: 48 contracts for $1.32 net and 19 contracts for $1.00 net, at best asks of 88¢ + 8¢ and 84¢ + 8¢. Neither lasted to a second valid poll, and in one case Polymarket US's ask had moved 2.44¢ against me.

An independent pull of 5 December Fed contracts from both APIs matched my calculations on all 5. The 44 near-match contracts, which didn't count toward the verdict, cleared my profit hurdle about seven times as often as the identical ones, though that rests on two snapshots in each group. They also produced the study's only fill that lasted to a second poll.

*Scope boundary:* This screen kills keyless ≥ 31s taker arbitrage on non-sports pairs. On the slower tier, gaps of under about a minute could have slipped between polls. Sub-31s authenticated WebSocket execution, sports contracts, dynamic market making, and major scheduled catalysts such as FOMC decision day remain untested.

---

## 4. Three quick pre-checks: options, gas, and weekend vol

That left a few cheaper ideas, each a bet that an outside pricing model or a calendar quirk still left takers some edge on Kalshi and Polymarket US. I gave each a quick live pre-check, and all three were **ruled out** before earning a full pre-registration.

The crypto check compared **585 live Kalshi Bitcoin and Ethereum strikes** (511 of them daily or weekly contracts from 2 hours to 7 days) and **45 Polymarket US Bitcoin markets** against Deribit's live skew-adjusted digital and barrier option surfaces. Of the daily/weekly strikes, **0 of 511** offered at least 3¢ of net taker edge; the median absolute gap between Deribit fair value and Kalshi's mid-price was just **0.5¢** against a **1.0¢** median spread, while Polymarket US's year-end barrier quotes carried only $4–$8 of top-of-book depth.

Kalshi's daily US retail gas market (`KXAAAGASD`) looked better on paper across **121 daily AAA prints** from July through November 2026. Next-day AAA changes tracked the prior 3-day drift (+0.622 correlation) and lagged 10-day RBOB gasoline futures (+0.413), yet trading out of sample against prior-day 18:00 UTC quotes (32 trades across 15 events) averaged **-11.62¢ per trade** (-22.42¢ excluding the top five trades, with only 5 of 15 events profitable). My read is that the books already price in same-day OPIS and GasBuddy station scrapes.

![](../figures/article2/s4_1_weekend_iv_priced.png)

The weekend idea was the simplest. Across 2025–2026, realized volatility on weekends ran 32% below weekday levels for Bitcoin and 23% below for Ethereum. On one live snapshot, Saturday of Thanksgiving weekend (Nov 28, 2026), Kalshi's order books had already cut implied volatility by more than that: 36% for Bitcoin and 33% for Ethereum, compared with Friday, at 1.0¢ spreads. One holiday weekend can't show that this happens every week.

---

## Closing thoughts

Across 26,832 settled Kalshi markets, 1.45 million live cross-venue polls, and three live pricing checks, newly regulated US prediction markets behaved much like mature electronic derivatives venues. Makers do come out ahead on paper in most 95–99¢ categories, yet static passive quotes lose to informed flow in mid-range contracts and run into rare-fill capacity limits and tail-upset risk in deep favorites. Cross-venue spreads between Kalshi and Polymarket US either sit inside two legs of quadratic taker fees or disappear before my next 31-second poll.

I haven't tested sub-31s execution across venues or dynamic quoting around scheduled macro releases, which need live accounts or low-latency infrastructure, and I only looked at sports as a comparison group. Within what I did test (read-only, a $50,000 cap, no co-location), I didn't find a repeatable steady-state edge on either venue.

### Reproducibility

All published verdicts, pre-registrations, JSON outputs, spot checks, and SHA-256 checksums for this article live read-only in [OsefOnchain/research](https://github.com/OsefOnchain/research), alongside `verify_data_integrity.py` and the scripts that regenerate all five charts and two tables directly from the frozen data.

*Correction, Dec 31, 2026: The original said sports were left out everywhere and quoted an $804.4M maker surplus without noting that most of it came from sports. It also blamed a network outage for a validity gate that failed for another reason. No verdict changed.*
