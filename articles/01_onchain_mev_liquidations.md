# Chasing "Uncontested" On-Chain Edge in Late 2026: Base After Denim, Private Vaults, Sui, and Live CEX–DEX

*Ten pre-registered, SHA-256 hash-locked tracks and six exploratory audits across 18 EVM chains and Sui Mainnet. Every study was read-only, with zero wallets, zero private keys, and zero live transactions.*

---

Most public MEV research in 2026 rehashes the same basic concepts: Ethereum block building is vertically integrated into a handful of builders, blue-chip atomic arbitrage is compressed to pennies, and fast rollups turn latency races into revert spam. I take that baseline as a given and don't waste time re-proving it. Instead, I wanted to look into something more specific. Suppose you operate independently, without private orderflow (direct deals with wallets or apps to see transactions before the public mempool), without a block-builder relationship, and without co-location (renting servers physically adjacent to an exchange or sequencer). Are there any corners of the current DeFi ecosystem that still look open, and do they hold up once they're measured more carefully?

I focused on four candidate ideas:

1. **Base after the 11/5/2026 Denim upgrade.** Base retired Flashblocks and moved to native 200 ms blocks, forcing established bots to adjust. If low-gas Morpho liquidations were going to leave a latency gap, the weeks immediately after Denim were the best time to look.
2. **Inventory-backed altcoin liquidations.** When public DEX pools break during a crash, holding $100,000 of USDC on Base to grab Coinbase-wrapped altcoins directly off Morpho and hedge on Coinbase spot might sidestep AMM slippage.
3. **Sui Mainnet lending.** Move's object-centric execution model and relative lack of attention compared to EVM might mean more chances to catch liquidations across Suilend, NAVI, and Scallop.
4. **Live mid-cap CEX–DEX spreads.** Even if ETH and BTC pools are picked clean, mid-cap L2 and alt-L1 pools (AAVE, LINK, PENDLE, AERO, VIRTUAL, HYPE) might leave viable spreads open for a few seconds.

Every core screen was pre-registered and SHA-256 hash-locked before I saw any data, backed by unit tests and independent RPC spot checks. Later tracks also had to clear a read-only code audit before freezing. Several forensic follow-ups ran after I had seen screen results: the Base QuoterV2 unwind audit, the OraclePool vault identity check, the Ethereum Fluid internal-trace audit, the 20-block revert probe, the Sui 30-day GraphQL census, and the Test 6 CLMM self-impact replay. Those are all labelled exploratory, and were never used to rescue a failed screen.

> **Short version**
>
> - After Denim, 57.6% of <$5-gas Base Morpho liquidations landed 2+ blocks (400 ms+) after the borrower became liquidatable. An exact multi-tick QuoterV2 replay (exact zero-bps error) showed that 57.5% of N1's delay >= 2 liquidation profits went through private inventory vaults or off-chain RFQs, where unwinding on public DEXs would have lost $8.9k to $10.7k. None of the top 10 liquidations delayed by 10+ blocks were profitable on public pools at the first block where the borrower's health factor dropped below 1.0 (`B_first`). Those positions sat in a refill queue waiting for arbitrageurs to replenish depleted pools.
> - Bringing $100,000 of working inventory didn't rescue the strategy (`N5-A′`). Across 90 days of Base Morpho `cbXRP`, leftover-queue net profit totaled $6,698 under US spot ($6,356 on an analytical offshore perp benchmark), with 93.6% coming from one Nov 8 crash episode and only $430 across the remaining 89 days. Formal verdict: `INCONCLUSIVE (R6)`, practical KILL.
> - An exploratory 20-block probe suggested Base's $5–$25 PGA tier burned 121%–139% of winning net profit in rival reverts. My pre-registered 140-block census (`base_revert_ci`) put known-liquidator revert burn at 97.4% (95% CI [41.1%, 240.7%]). Because that interval straddles 100%, the verdict is `INCONCLUSIVE`, not `NEGATIVE-SUM`. What clearly rose after Denim was winner sequencer take, jumping from 3.8% to 35.0% in that tier.
> - Leaving the EVM didn't escape gas auctions. In a 30-day Sui census across Suilend, NAVI, and Scallop, 87% of the $44.5k in net liquidation profit sat inside >=$5 shared-object gas auctions, leaving roughly $1,750/month in <$1-gas flow across all three protocols combined.
> - Live mid-cap CEX–DEX collapsed once self-impact was priced (`Test 6`). 30 of 32 monitored pairs produced zero capturable episodes over 48 hours. The lone US-spot nominal pass (`arb_AAVE_uv3 / cex_spot`, which added up to $1,028 across passive episode peaks assuming your trade doesn't move the pool) drops to $5–$65/day gross on a $162.6k pool under exact QuoterV2 self-impact replay. Recorded as `PASS, not pursued (R2)`.

---

## 1. What I ran

The scorecard below lists every track with its pre-registration status, scope, headline measurement, and frozen verdict. Informational audits were run after the fact and never altered a recorded screen verdict.

![Table 1: Summary of All Screens and Audits Across 18 EVM Chains and Sui](../figures/article1/s1_1_scorecard.png)

The baseline atomic DEX screens (Tests 1–3 and Test 5) landed where you might expect. Across 18 EVM chains in Test 3's 90-day sampled screen, the highest median gross profit per transaction before gas was $0.23 on Ethereum, while most chains sat between $0.00 and $0.05. Test 5's long-tail screen failed seven chains outright, while Base finished `INCONCLUSIVE (R1/R3)` for an obvious reason: sampling a fixed 60 blocks per day shrank to just 12 seconds of chain time per day once Base moved to 200 ms blocks. That mistake led directly to rule `R4`, which requires equal chain time rather than equal block counts.

The sections below walk through the late-2026 findings that are less documented: Base post-Denim liquidations, the $100k inventory test, the confirmatory revert-burn census, Sui lending, the Ethereum Fluid accounting trap, and the 48-hour live CEX–DEX screen.

---

## 2. Base after Denim

Base's Denim upgrade went live at block 53,556,127 (Nov 5, 2026, 18:00:01 UTC). Since every 200 ms block now carries its own state root and receipts, I could measure liquidation delay in exact blocks straight from archive state instead of guessing inside 2-second Flashblock wrappers.

My pre-registered post-Denim scan (`N1`, covering 17.25 days after Nov 5) found that 80 of 139 `<$5`-gas Morpho liquidations (57.6%) landed at least two blocks (`>= 400 ms`) after `B_first`, the first block where the borrower's health factor dropped below 1.0. Even at a glance, those 80 transactions only make up 21 independent episodes, and three crash clusters hold 96.6% of the $7,109 in `delay >= 2` net profit, so `N1` is formally `INCONCLUSIVE (R6)` and I don't extrapolate that burst into a steady-state run-rate.

Before spending time or money on live infrastructure (which would've been `N4`), I ran an exploratory replay of the top 25 `delay >= 2` events against historical pool state. The script runs exact V3 swap math across all five Base concentrated-liquidity factories plus Uniswap v4, made 3,048 archive RPC calls, and matched on-chain `QuoterV2` with exact zero-bps error across 102 cross-checks.

![Slide 2.1: Nov 8 Base cbXRP Dislocation vs. Coinbase and Private Vault](../figures/article1/s2_1_cbxrp_dislocation.png)

![Slide 2.2: Public DEX Unwind Capacity Collapse vs. Private Vault Fill](../figures/article1/s2_2_cbxrp_unwind_capacity.png)

The single biggest trade shows why the headline delay number is misleading. Transaction `0xf20af899…` (`cbXRP/USDC`, 3-block delay, $3,577 net) made up 50.3% of all `N1` `delay >= 2` net profit on its own, yet its receipt has zero DEX `Swap` events. Instead, liquidator contract `0x87a67c80…` sold 30,530 `cbXRP` straight into a vault called `OraclePool` (`0x3af37c57…`) at $1.0918, just 1.19% below Coinbase's $1.1049 spot price.

In a separate exploratory check, I traced who deployed the vault and where its funds went. The same EOA (`0xd42e77f6…`) deployed both `OraclePool` and the liquidator contract 999 blocks (about 33 minutes) apart. Over 90 days the vault moved $9.23M in USDC, and all 583 of its `cbXRP` outflows went exclusively to two contracts owned by that same deployer. It's private in-house inventory, not an open RFQ venue.

Running that same 30,530 `cbXRP` unwind across every live public Base pool combined loses $10,723 at `B_first` and $8,899 one block later. During the Nov 8 cascade (`B_first` = 54,922,939), same-block liquidators pushed `AeroD WETH/cbXRP` and `UniV3 1% USDC/cbXRP` down to $0.973–$0.978, 11.5% to 11.9% below Coinbase spot. Apart from a single-block 200 ms bounce to -7.5% and -9.0% when arbitrageurs refilled at `B_first + 1`, public Base pools stayed 11% to 12% under Coinbase through the 70-second mark, and `AeroD` was still 4.9% under Coinbase at two minutes, 3.3% at five minutes, and 2.1% at ten minutes.

Two more fills went through an off-chain KyberSwap RFQ wallet (`0x7c4c7ac3…`, $510 net, where public-pool unwinds lost $153 to $740). Put together, the private vault and off-chain RFQ trades made up $4,087 of the $7,109 in `N1`'s `delay >= 2` net profit (57.5%).

The `>= 10`-block tail ran into the same wall. None of the top ten liquidations delayed by 10+ blocks would've been profitable on public DEXs at `B_first` (0/10), because same-block bots had already drained pool depth. Adding up all public `cbXRP` pools together, even the refilled market at `B_first + 1` could only take about 5,000 `cbXRP` (peaking at +$65 cumulative profit at 2,500 `cbXRP`) before cumulative wave profit fell to -$117 at 7,500 `cbXRP`. With over 70,000 `cbXRP` liquidatable at once, the rest sat open for 27 to 62 seconds in a refill queue, waiting for CEX–DEX arbitrageurs to top the pools back up block by block.

Some of the post-Denim flow was genuinely unwindable on public pools. The `cbBTC/USDC` wave at block 60217546 had enough public depth for 3 `cbBTC` (+$3,854 gross), though blocks 0 through 5 of that episode were a gas war costing $29 to $990 per transaction. Outside those two big cascades, all eight small `cbDOGE`, `cbETH`, `WETH`, and `cbBTC` liquidations I checked were cleanly profitable at `B_first` under $5 gas (and under $1 on `cbDOGE`). Those non-cascade segments added up to $534.57 over the 17.25-day window ($291.87 on `cbDOGE` plus $242.70 across the other 18 small episodes), which scales by `30 / 17.25` to roughly $930/month as a short-window ceiling. That wasn't nearly enough to justify building live infrastructure, so I killed `N4`.

---

## 3. What about $100k of inventory? (`N5-A′`)

If public DEX pools break during a cascade, the obvious workaround is to hold USDC on Base, grab `cb`-wrapped collateral straight off Morpho, and hedge on Coinbase spot.

I pre-registered that test as `N5-A′` (`PREREG_N5A_PRIME.md`, SHA-256 `e09dfdc230df…`, independently code-audited before freezing). It walked 90 days of Base Morpho history across 7,409 receipts and 3,912 historical health-factor reconstructions, with zero interest-rate-model fallbacks and 3/3 raw-RPC spot checks matching. To stick to flow a newcomer could actually reach, I excluded the `OraclePool` family and kept only leftover-queue events where at least 1 second of slack existed and the actual winner captured 30% or less of the Coinbase-mid edge. Hedges were priced strictly without lookahead using Coinbase minute-low at 1 second, +10-minute and +30-minute closes, plus an analytical 4.5 bps offshore perp benchmark (not actionable for a US operator).

![Slide 3.1: N5-A′ 90-Day Inventory Capture vs. Viability Cutoff](../figures/article1/s3_1_inventory_concentration.png)

![Slide 3.2: Steady-State Base Morpho cbXRP Market Share](../figures/article1/s3_2_inventory_market_share.png)

In the primary cell (US spot at 50 bps, 10-minute hedge, $100k capital cap, 17 episodes), `cbXRP` made $6,698 over 90 days ($2,233/month), less than half the pre-registered $15,000 kill bar. The 1-second minute-low variant made $6,169, and the analytical perp benchmark made $6,356.

Almost all of that profit came from a single afternoon. Episode `ep208` (the Nov 8 crash) accounted for 93.6% of 90-day net profit, leaving just $430 across the other 16 episodes spread over the remaining 89 days. The five other `cb`-altcoin markets (`cbDOGE`, `cbADA`, `cbZEC`, `cbHYPE`, and `stkWELL`) made $51 combined over the full 90 days.

The leftover queue is empty on normal days because ordinary public-DEX bots already clear steady-state liquidations, winning 96.7% of `cbXRP` events (4,025 of 4,164) and 86.5% of realized profit ($76,633 of $88,574). `OraclePool`'s family won only 139 events ($11,941, or 13.5%). As a sanity check, I also computed a 90-day on-chain P&L ceiling for the vault itself (-$13,645), though that number only sees the on-chain leg while XRP dropped roughly 37% over the window and can't see whatever off-chain hedge the operator ran, so it's not evidence that the incumbent lost money.

Because one episode made up more than half of net profit, rule `R6` gates the formal verdict at `INCONCLUSIVE (R6)`. With $430 left across 89 non-crash days, I recorded it as a practical KILL. My deferred range-bid fallback (`N5-B′`) was only going to run if `OraclePool` turned out to absorb the residual queue; since it didn't, `N5-B′` never ran.

---

## 4. Walking back a headline: Base revert burn (`base_revert_ci`)

Over Base Morpho's 83-day steady state (Sep 1 to Nov 22), an early exploratory probe of 20 receipt blocks (five per gas tier) suggested that competing reverted transactions in the `$5–$25` gas tier burned 121%–139% of winning net profit. If that held up, mid-tier liquidators on Base were collectively losing money while the sequencer kept the difference.

Five blocks per tier can't carry a claim like that, so I pre-registered a confirmatory census (`base_revert_ci`, SHA-256 `cacc3b115c83…`). It sampled 100 post-Denim blocks (25 per gas tier) and 40 pre-Denim blocks (10 per tier) deterministically using `SEED = 20261125`. Blocks were tiered by peak gas (`max(gas_usd)`), reverts were summed over `B..B+2` windows stopping strictly at any subsequent winning block (sampled or unsampled), and revert attribution matched against 687 known liquidator contracts (`eoa_direct = 0`, public protocol routers excluded). Confidence intervals came from 2,000 episode-cluster bootstrap resamples. Plumbing checked out cleanly, with zero winner-gas mismatches across 330 winning transactions and 3/3 raw-RPC spot checks matching.

![Slide 4.1: Base Morpho Rival Revert Gas as % of Winning Profit (95% Confidence Ranges)](../figures/article1/s4_1_base_revert_ci.png)

![Slide 4.2: Winner Sequencer Take Before vs. After Base Denim Upgrade](../figures/article1/s4_2_base_sequencer_take.png)

For the headline `$5–$25` tier (`H1`), known-liquidator revert burn landed at 97.4% of winning net profit, with a 95% CI of [41.1%, 240.7%]. The earlier 121%–139% exploratory estimate sits inside that range, and the point estimate is right around break-even, but the interval straddles 100%. Under the frozen rules the verdict is `INCONCLUSIVE`, neither confirming nor refuting negative-sum competition. A broader definition that adds any revert paying at least $0.25 in L2 gas gives 194.8% [76.9%, 517.9%], which doesn't settle it either. Resolving the mid-tier would take a larger sample (`R1`).

Only the `>$25` tier cleared the other way, at 39.5% [2.4%, 96.4%], pointing to a tier that's probably not negative-sum under known-liquidator attribution. Even there, the broad measure's upper bound touches 100.1%, and a single episode drives 77.4% of the tier's reverts.

What clearly did shift after Denim was the sequencer's share of winning surplus. Winner gas as a share of gross profit jumped from 3.8% pre-Denim to 35.0% [28.6%, 49.8%] post-Denim in the `$5–$25` tier, and from 5.2% to 36.9% [30.8%, 47.1%] in `>$25`. Even though the 10-block pre-Denim strata are descriptive only, the post-minus-pre sequencer-take 95% CIs stay strictly positive ([+22.4%, +44.5%] and [+20.1%, +41.9%]). Wherever revert burn lands, winning liquidators in Base's contested tiers now hand over roughly a third of their gross margin to the sequencer.

---

## 5. Sui wasn't quieter

A common instinct is to leave crowded EVM rollups for Move-based chains like Sui, figuring object-centric execution and less EVM tooling attention might leave quieter liquidation markets. Since there isn't much published data on Sui liquidations, I ran a 30-day exploratory GraphQL census (Oct 26 to Nov 25) across Suilend, NAVI, and Scallop, which closed as `EXPLORATORY NO`.

Grouping liquidations by `tx.sender` alone made competition look fragmented, because several operators rotate worker wallets. Following coin outflows from winning addresses to downstream profit treasuries exposed multi-worker setups (including one where four worker wallets swept proceeds into a single treasury). Depending on the protocol and whether indirect treasury hops are merged, Top-3 operator concentration reached 73.0%–82.5%.

Because Sui lending markets mutate shared objects, competing liquidation attempts have to be ordered through consensus by priority gas price. Out of $44.5k in combined 30-day net profit, 87% sat inside `>=$5` gas auctions with 4 to 34 reverted rival transactions per finalized Sui checkpoint (transaction batch) and median oracle-update-plus-liquidate bundles via Pyth Hermes (the off-chain price feed pushed into Sui liquidation calls) landing in 752–906 ms. Liquidations paying under $1 in gas added up to roughly $1,750/month across Suilend, NAVI, and Scallop combined, and even long-tail collaterals (DEEP, WAL, CETUS) were 77% contested.

---

## 6. How backtests fool you: Ethereum Fluid

If public liquidation margins are this tight, it's fair to ask why DeFi backtests keep turning up apparent six-figure opportunities. My mid-tier liquidation screen (`Test 4b`, 90 days across six EVM chains) gave a clean example of how receipt-log accounting invents phantom profit.

On receipt logs alone, `ethereum/fluid` cleared every pre-registered gate, with 99 qualifying liquidations across 15 active UTC days, $451,167 net profit after dropping the top two transactions, 61% Top-3 share, and $0 in logged builder bribes.

![Slide 6.1: Ethereum Fluid Direct Builder Bribes vs. Searcher Retention](../figures/article1/s6_1_eth_fluid_bribes.png)

![Slide 6.2: Ethereum Fluid Active Days Before vs. After Trace Cleanup](../figures/article1/s6_2_eth_fluid_active_days.png)

An exploratory internal-trace audit broke that pass on two independent fronts, so I recorded it under `R2` as `PASS, not pursued`.

First, searchers were paying Beaverbuild directly through native ETH `coinbase.transfer` calls that never emit ERC-20 `Transfer` logs. Across the three largest traced transactions, builder bribes were 8.48 ETH ($26.4k), 2.74 ETH ($8.5k), and 7.39 ETH ($23.0k). On the top trade, the winning searcher EOA kept just 0.025 ETH (about $78, or roughly 0.3%).

Second, Fluid's liquidity layer and Uniswap v4's `PoolManager` settle in raw native ETH, and `WETH` `Deposit` and `Withdrawal` events don't emit ERC-20 `Transfer` logs either, so log-only parsers misread raw ETH outflows as profit. Subtracting `weth_withdraw_usd` cut qualifying events from 99 to 59, and keeping only strictly atomic rows dropped active UTC days from 15 to 13 (below the 15-day gate), with 84.8% of the remaining profit concentrated in a single November sell-off.

All five other chains in Test 4b (Arbitrum, Base, Polygon, Avalanche, and Sonic) failed cleanly without any trace audit; `base/fluid`, for instance, had only 13 active days and $812 over 90 days in `<$1`-gas liquidations.

---

## 7. Live mid-cap CEX–DEX (`Test 6`)

With atomic DEX arbitrage and lending liquidations closed, the main remaining on-chain idea was inventory CEX–DEX arbitrage on mid-cap pools. Rather than working backward from Ethereum top-of-block trades, I ran a live 48-hour screen to see whether mid-cap L2 and alt-L1 pools actually hold executable spreads open for at least 4 seconds and 2 blocks.

`Test 6` (`PREREG_CEXDEX_48H.md`, SHA-256 `f17d98e5…2ded`) ran continuously for 48 hours (2026-11-24 06:28 UTC to 2026-11-26 06:28 UTC). Every 2 seconds, a `Multicall3` poller checked 16 verified CLMM `TOKEN/USDC` pools across Arbitrum, Base, Optimism, Avalanche, Sonic, and HyperEVM, reading `ArbSys.arbBlockNumber()` on Arbitrum so L2 blocks were tracked accurately. Each pool was priced simultaneously against Coinbase or Kraken spot (gated at a deliberately generous 10 bps fee) and against Hyperliquid at 4.5 bps as an analytical benchmark. Valid-tick coverage hit 99.7%–99.8% across all 32 `(pool, venue)` pairs.

![Slide 7.1: 48-Hour Live CEX–DEX Screen Outcomes Across 32 Pairs](../figures/article1/s7_1_cexdex_screen_outcomes.png)

![Slide 7.2: Arbitrum AAVE/USDC Self-Impact Collapse Under Exact Replay](../figures/article1/s7_2_cexdex_self_impact.png)

30 of the 32 pairs produced zero capturable episodes. 20 of those pairs (PENDLE, UNI, LINK on three chains, AVAX on UniV3 and Pharaoh, VIRTUAL, S, and HYPE) are clean `FAIL`s in normal 26.7%–80.7% realized volatility. The other ten pairs (ARB, GMX, AERO, MORPHO, and OP) ran during bottom-quartile volatility for those tokens (17.6th–21.0th percentile of the prior 90 days), so rule `R5` labels them `INCONCLUSIVE (R5)`. I didn't prioritize re-testing them because `p99 |mid div|` on AERO, ARB, and OP sat at 17.0–40.9 bps, below round-trip execution costs.

`arb_AAVE_uv3` against Coinbase passed all five frozen rules, logging 269 capturable episodes (268 after a gap check) across 8 of 12 four-hour buckets, 48.5 bps median divergence, $1,028 total ($1,013 drop-top-2) in summed passive episode peaks at 10 bps, and 8-second (31-block) median persistence during normal 44.3rd-percentile AAVE volatility. A 20-episode historical `QuoterV2` audit confirmed -0.13 bps median quote error and zero telemetry glitches. The Hyperliquid leg also passed (115 episodes, $391 drop-top-2), strictly as an analytical benchmark.

Even so, I recorded `arb_AAVE_uv3 / cex_spot` under `R2` as `PASS, not pursued`, based on an exploratory multi-tick `QuoterV2` self-impact replay verified to zero bps error on 14 real pool swaps. The passive screen treated each of the 269 episodes as an independent $1,000 fill ($269,000 of notional sold into a pool holding only $162.6k TVL, or $56.7k USDC and 1,115 AAVE; even the $5k reference size already scored $0). Over the full 48 hours, `arb_AAVE_uv3` traded just $136,076 in two-way volume across 1,469 swaps, and all 570 real profitable trader-sell-AAVE swaps priced against Coinbase 1m at 10 bps made $263.89 combined. Once your own swap moves the pool's tick, the rest of the episode vanishes, capping realistic gross profit at $10.46–$130.66 for the 48 hours ($5–$65/day).

Operational friction closed the gap even further. All 269 episodes ran in one direction (`BUY_CEX_SELL_DEX`) while Coinbase AAVE dropped from $96.75 to $91.20, and they stopped completely during the final 12 hours when AAVE bounced from $91.50 to $96.40. At a 35 bps retail taker fee the pair hit only 5 of 12 buckets (below Rule 2's 6/12 gate). Coinbase supports AAVE only on Ethereum L1, so restocking Arbitrum inventory eats L1 gas and bridging costs, while holding $5k of unhedged spot AAVE at 74% annualized volatility swings roughly ±$195/day against $5–$65/day of gross revenue.

---

## 8. Eight forensic traps I now check every time

Every positive backtest I ended up tossing out failed because of one or more recurring measurement traps:

1. **Wrapped-native and raw-ETH leaks.** `WETH`/`WAVAX`/`WPOL` `Deposit` and `Withdrawal` logs and raw-ETH pools (Fluid, Uniswap v4) don't emit ERC-20 `Transfer` events.
2. **Hidden builder bribes.** Direct `coinbase.transfer()` payments never show up in receipts; you need internal traces on Ethereum.
3. **Daily-open valuation bias.** Pricing seized collateral at 00:00 UTC daily open inflates inventory liquidation P&L on crash days.
4. **Operator attribution errors.** Multi-contract bot farms disguise concentration as competition, shared routers (`Bundler3`, `EVC.batch`, aggregators) disguise competition as monopoly, and Move worker wallets hide shared treasuries.
5. **L2 block-timing artifacts.** Arbitrum's EVM `block.number` returns the L1 block (use `ArbSys.arbBlockNumber()`), and pre-Denim Base `tx_index >= 3` reflected 200 ms Flashblock sub-windows rather than latency.
6. **Revert accounting and cross-block contamination.** Winning-tx gas understates total industry spend; revert windows have to stop at any subsequent winning block, and blocks should be tiered by peak `max(gas_usd)`.
7. **Partial-period denominators and passive fills.** Partial crash months fake decay trends, and summing passive CEX–DEX snapshots ignores how your own trade drains thin CLMM ticks.
8. **Episode pseudo-replication (`R6`).** A hundred transactions inside one 20-minute cascade are one independent event, not a hundred; cluster by episode and cap single-episode share at 50%.

### What the pre-freeze audit gate did and didn't catch

Partway through this work I added a mandatory fresh-session, read-only code audit and synthetic unit-test gate before SHA-256 freezing any new study. Two bugs slipped through before that gate existed and are the reason I added it: a self-referential minute-open hedge in `N5-B` that made hedged P&L non-negative by construction (relabelled `NON-INFORMATIVE`), and a hardcoded 8-vs-18 decimals error on `cbHYPE` (quarantined verbatim as `INVALID_RUN2`). Once the gate was in place, it caught pre-freeze blockers in `N5-A′` as well as two contamination bugs in `base_revert_ci` before touching real data (`max(net_usd)` vs. `max(gas_usd)` tier assignment, which moved five `>$25` PGA blocks out of the `$5–$25` stratum, and unsampled adjacent-block revert leakage).

---

## Closing synthesis

Put together, these ten pre-registered tracks and six exploratory audits close the main public, non-colocated on-chain arbitrage and lending-liquidation paths I tested across late-2026 EVM rollups and Sui. Even where headline numbers looked promising (57.6% delayed Base liquidations after Denim, $451k raw receipt profit on Ethereum Fluid, or 269 live CEX–DEX episodes on `arb_AAVE_uv3`), exact pool-state replays, internal traces, and episode clustering showed the remaining public-access edge was either absorbed by private inventory vaults, eaten by builder and sequencer fees, or packed into a single crash day. Two questions stay formally open (`INCONCLUSIVE`): whether Base's `$5–$25` PGA tier is net negative-sum across a larger block sample (`base_revert_ci` `H1`), and whether a full contiguous post-Denim census of Base long-tail DEX arbitrage (`Test 5`) would turn up sustained non-cascade flow. Neither justified spending more on infrastructure under my constraints, so I moved my research off-chain.

### Reproducibility

All published verdicts, reports, raw JSON outputs, spot checks, and SHA-256 checksums for this article live read-only in [`OsefOnchain/research`](https://github.com/OsefOnchain/research) (`python scripts/verify_data_integrity.py` verifies all 14 published data files against `data/DATA_MANIFEST.sha256`). All ten charts and the summary table in this post are regenerated directly from `data/` by `scripts/generate_article1_charts.py` and `scripts/generate_article1_tables.py`.

*Next: Article 2 moves off-chain to US-regulated prediction markets (`PM-1`, `PM-2`, `PM-3`, `F1`, `F2`), covering Kalshi passive market making across 26,832 settled markets and a 72-hour keyless cross-venue screen against Polymarket US.*
