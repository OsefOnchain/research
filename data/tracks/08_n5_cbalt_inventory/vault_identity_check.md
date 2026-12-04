# Phase 1: Vault Identity (`0x3af37c57…`) & Coinbase `XRP-USD` Dislocation Check

- **Date:** 2026-11-25 UTC
- **Classification:** Exploratory forensic check (run strictly read-only prior to Test N5 data collection; zero wallets, zero keys, zero txs, zero edits to frozen files).
- **Target Tx:** `0xf20af8991b7bbbcf31aebef13d6a8eebfeb1d7ae72f906c3e0775f1392dc56b1` (Tx #1 from `postdenim_base/unwind_check_results.md`, `cbXRP/USDC`, block `54,922,942`, `txIdx = 85`, `B_first = 54,922,939`, `delay = 3` blocks, `30,530.30 cbXRP` seized, `$29,755.83` USDC repaid, `$3,576.86` net).

---

## 1. Executive Conclusions

1. **Vault `0x3af37c57…` (`"OraclePool"` v2) Is 100% a Private In-House Inventory Vault — NOT an Open Public RFQ:**
   - **Both the vault (`0x3af37c57…`, block `51,724,563`) AND the liquidator contract (`0x87a67c80…`, block `51,725,562`) were deployed via direct `CREATE` by the exact same EOA (`0xd42e77f66b864024c6d83292a62a579cfdebba68`) just `999` blocks (~33 minutes) apart.**
   - Across its entire 90-day lifetime (`51,724,563..61,008,121`, `$9.23M` USDC volume, `886.8k` `cbXRP` volume, `11,190` distinct txs), **`99.6%` (`1,419 / 1,427`)** of all fetched txs — and **`99.8%` (`421 / 422`)** of all `cbXRP+USDC` swaps — routed exclusively through **4 contracts all owned by `0xd42e77f6…`** (`0x87a67c80…`, `0xff3fc76f…`, `0xf30e2a13…`, `0xc1582327…`). All `583` `cbXRP` outflows went exclusively to just `2` contracts (`0x87a67c80…` = 490, `0xff3fc76f…` = 93).
   - Yes, the calldata **does** contain an **EIP-712 off-chain signed quote** (`OraclePool` v2, `signer = 0x36251b00…`, 14-second deadline `ts_win + 14s`, compact 64-byte EIP-2098 signature) — used as an **internal off-chain pricing & risk-authorization rail** for their own CEX–DEX arb + liquidation fleet (`253` rotating sending EOAs led by manager EOA `0x7216d083…`), NOT an open third-party RFQ!
2. **Exact Operator Reconciliation (`0x87a67c80` vs. `0x08ac8991`):**
   - `unwind_check_results.md` refers to **`0x87a67c8054b7a867e1d89ce3e189f171c8b1f658`** (the liquidator contract `tx.to` / DB `liquidator` column).
   - `verdict_postdenim.md` refers to **`0x08ac8991b3ff01d8540109a8e314e7e6abc777fc`** (the canonical Union-Find operator ID = lexicographically smallest address among the `38`-address connected component comprising `3` contracts including `0x87a67c80…` + `35` EOAs including deployer `0xd42e77f6…` and `tx1.from = 0xd3cd1cde…`).
   - Vault `owner()` (`0x7680dd0d…`, EOA nonce 77, `isManager == 1`) and `signer()` (`0x36251b00…`, EOA nonce 0) were passed directly as constructor arguments by deployer `0xd42e77f6…` in creation tx `0x9288ef1a…` (alongside manager EOA `0x7216d083…`, `isManager == 1`, nonce 2,033, which is also the #1 `tx.from` sender to `0x87a67c80…`). They did not directly send Morpho liquidations, so they did not appear in N2's 38-address liquidation cluster, but on-chain deployment provenance proves 100% common ownership.
3. **Exact Coinbase `XRP-USD` vs. Perp vs. Base DEX Dislocation at `B_first = 54,922,939` (`2026-11-08 21:56:03 UTC`):**
   - At `21:56:03 UTC`, **Coinbase Spot `XRP-USD` opened at `$1.1049`** (`L=$1.1026, H=$1.1172, C=$1.1091`), **OKX `XRP-USDT-SWAP` 1m perp opened at `$1.1029`** (`-18 bps` basis vs. Coinbase), and **Kraken Futures `PF_XRPUSD` 1m opened at `$1.1020`** (`-26 bps`).
   - **Morpho's oracle was `$1.0982`** (`-0.61%` below Coinbase open) and **OraclePool settled at `$1.0918`** (`-1.19%` below Coinbase open), meaning the operator captured **both** the `$3,577` liquidation surplus **and** `~$400` of vault-to-Coinbase spread (`~$3,977` combined).
   - Meanwhile, **Base public DEXs (`AeroD 0xb90fe999` and `UniV3 1% 0x3733cb`) were smashed to `$0.973–$0.978` (`-11.5%` to `-11.9%` below Coinbase Spot)** and **stayed `-11%` to `-12%` below Coinbase Spot for >70 full seconds** (`+0s` to `+70s`), `-5%` to `-6%` below at `+2m`, `-3.3%` to `-3.9%` below at `+5m`, and `-2.1%` to `-2.8%` below at `+10m`!

---

## 2. Forensic Inspection of `0xf20af899…` & Vault `0x3af37c57…`

### 2.1 Contract Provenance & Ownership Graph
| Entity | Address | Role / On-Chain Proof |
|---|---|---|
| **Common Deployer EOA** | `0xd42e77f66b864024c6d83292a62a579cfdebba68` | Direct `CREATE` deployer (nonce 1,128) of **both** Vault `0x3af37c57…` (blk `51,724,563`, tx `0x9288ef1a…`) and Liquidator `0x87a67c80…` (blk `51,725,562`, 999 blocks later); `owner()` of all 4 execution contracts touching the vault. |
| **Inventory Vault (`"OraclePool"` v2)** | `0x3af37c5783808a7c9412e7e5c84c5e4580257fb4` | `eip712Domain()` = `name="OraclePool", version="2", chainId=8453`; `DOMAIN_SEPARATOR = 0xdccdbd6a…`; `6,627` bytes bytecode; emits `0` custom events (`Transfer`-only). |
| **Vault Owner / Treasury** | `0x7680dd0d9556b24972c8f17585faa9884c61cc5a` | `vault.owner()` (slot 0), `isManager == 1`, constructor arg 1; EOA nonce 77; received `87` USDC withdrawals from vault. |
| **Vault Manager EOA** | `0x7216d083a95355bb9fb307493153af8f66c84260` | Constructor arg 2, `isManager == 1`, EOA nonce 2,033; #1 `tx.from` sender to `0x87a67c80…` in vault swap logs (`26` txs in sample). |
| **Vault Quote Signer** | `0x36251b00f077e81ca6339a2cef8ac796b5cb2bc3` | `vault.signer()` (slot 4), constructor arg 3; EOA nonce 0 (dedicated off-chain EIP-712 signing key). |
| **Primary Liquidator Contract** | `0x87a67c8054b7a867e1d89ce3e189f171c8b1f658` | `tx1.to` (`18,413` bytes), `owner() = 0xd42e77f6…`; N2 canonical cluster ID = `0x08ac8991b3ff01d8540109a8e314e7e6abc777fc` (38 addresses: 3 contracts + 35 EOAs). |
| **Sibling Execution Contracts** | `0xff3fc76f…`, `0xf30e2a13…`, `0xc1582327…` | All 3 report `owner() = 0xd42e77f6…`. |

### 2.2 Calldata & EIP-712 Quote Verification (`0xf20af899…`)
- `tx1.input` (`557` bytes, selector `0x00000001`): packs the swap parameters (`cbXRP = 0xcb58…`, `USDC = 0x8335…`, `seized = 30,530.298132`, `vaultOut = 33,332.999768`), a **14-second deadline** (`0x6af0f002 = 1794174978 = ts_win (1794174964) + 14s`), a quote nonce (`0x1057ab50fd`), and a **64-byte EIP-2098 compact ECDSA signature** (`r = 0x14791546…bf36`, `vs = 0xa66c3d54…f50d`, high bit set) verified against `OraclePool` v2's `DOMAIN_SEPARATOR` and `signer = 0x36251b00…`.
- `OraclePool` exposes `19` selectors including `setSigner(address)`, `setManager(address,bool)`, `isManager(address)`, `withdrawTokens(address[],uint256[])`, `withdrawNative(uint256)`, `pause()/unpause()`, and `Ownable2Step` (`owner`, `pendingOwner`, `acceptOwnership`, `transferOwnership`).

### 2.3 Full 90-Day Lifetime Vault Activity (`51,724,563..61,008,121`)
| Flow | Transfers | Total Volume | Block Span | Distinct Counterparties | Top Destinations / Sources |
|---|---:|---:|---|---:|---|
| `cbXRP` IN | `472` | `886,824.58 cbXRP` | `51,899,326..60,990,403` | `16` | PCSv3 `0x170b…` (153), `0xf084…` (170), AeroD `0xb90f…` (47), CLD2 `0x63e2…` (38), `0x87a6…` (19), Morpho callback `0xaa9e…` (4) |
| `cbXRP` OUT | `583` | `880,273.92 cbXRP` | `51,927,875..60,896,608` | **`2`** | **`0x87a67c80…` (`490`)**, **`0xff3fc76f…` (`93`)** — 100% deployer `0xd42e77f6…`! |
| `USDC` IN | `5,355` | `$9,225,496.81` | `51,899,302..61,003,981` | `122` | Base DEX pools (PCSv3 `0x72ab…`, UniV3 `0xb4cb…`, `0xd0b5…`, etc.) |
| `USDC` OUT | `5,202` | `$9,200,289.66` | `51,900,170..60,996,774` | `10` | **`0x87a67c80…` (`4,244`, 81.6%)**, **`0xff3fc76f…` (`830`, 16.0%)**, `owner 0x7680…` (`87`) |

- **Distinct `tx.to` takers across `1,427` fetched txs (`100%` of all `1,055` `cbXRP` txs + sampled `USDC` txs out of `11,190` total):** `995` (`0x87a67c80…`) + `216` (`0xff3fc76f…`) + `207` (`0xf30e2a13…`) + `1` (`0xc1582327…`) = **`1,419 / 1,427` (`99.4%`)** owned by `0xd42e77f6…`, plus `3` direct admin withdrawals to `0x3af37c57…`, `2` direct `cbXRP` transfers, and `3` to `0x583dcfef…`. Across `253` rotating `tx.from` EOAs (`214` on `cbXRP`, `165` on `cbXRP+USDC` swaps), **zero external third-party liquidators or aggregators use this vault**.

---

## 3. Exact Price Comparison at `cbXRP` Wave (`B_first = 54,922,939`, `2026-11-08 21:56:03 UTC`)

### 3.1 Five-Venue Price Snapshot at `B_first` (`21:56:03 UTC`) & `B_win` (`21:56:04 UTC`)
| Venue / Source | Price (`$/XRP`) | Basis vs. Coinbase Open (`$1.1049`) | Notes |
|---|---:|---:|---|
| **Coinbase Spot `XRP-USD` (1m `21:56`)** | **`$1.1049`** *(L `$1.1026`, H `$1.1172`, C `$1.1091`)* | `0.00%` (ref) | Prior minute `21:55`: `O=$1.1238, L=$1.1000, C=$1.1063`, Vol `4.87M XRP` |
| **OKX Perp `XRP-USDT-SWAP` (1m `21:56`)** | **`$1.1029`** *(L `$1.1006`, H `$1.1172`, C `$1.1091`)* | **`-0.18%` (`-18 bps`)** | Prior minute `21:55` wick low `$1.0912` |
| **Kraken Futures `PF_XRPUSD` (1m `21:56`)** | **`$1.1020`** *(L `$1.0981`, H `$1.1151`, C `$1.1075`)* | **`-0.26%` (`-26 bps`)** | Prior minute `21:55` wick low `$1.0564` |
| **Hyperliquid Perp `XRP` (5m `21:55–22:00`)** | **`$1.1242 → $1.1087`** *(5m L `$1.0926`, Vol `20.7M`)* | n/a *(1m pruned >5k bars)* | Confirms tight perp tracking with OKX (`21:55` low `$1.0926` vs OKX `$1.0912`) |
| **Morpho Blue Oracle** | **`$1.0982`** | **`-0.61%` (`-61 bps`)** | Breakeven w/ `LLTV=0.625` (`LIF=1.1268`): **`$0.9746/cbXRP`** |
| **OraclePool Vault (`0x3af37c57…`)** | **`$1.0918`** | **`-1.19%` (`-119 bps`)** | `33,333.00 USDC / 30,530.30 cbXRP`; vault still nets `+$400` vs CB open |
| **Base Public DEX (`AeroD 0xb90f` / `UniV3 1% 0x3733`)** | **`$0.9779` / `$0.9732`** | **`-11.5%` / `-11.9%`** | Smashed to Morpho breakeven inside `B_first` by `delay=0` liquidators |

### 3.2 Base DEX vs. Coinbase Spot Dislocation Duration (`B_first - 1` through `B_first + 3,000`)
| Offset (Blocks / Time) | UTC Time | `AeroD 0xb90fe9` (`WETH/cbXRP`) | `UniV3 1% 0x3733cb` (`USDC/cbXRP`) | Coinbase 1m Open | `AeroD` Gap vs. CB |
|---|---|---:|---:|---:|---:|
| `B_first - 1` (`54,922,938`, `+0s`) | `21:56:03` | `$1.0990` | `$1.0893` | `$1.1049` | `-0.53%` |
| `B_first + 0` (`54,922,939`, `+0s`) | `21:56:03` | **`$0.9779`** | **`$0.9732`** | `$1.1049` | **`-11.49%`** |
| `B_first + 1` (`54,922,940`, `+0s`) | `21:56:03` | `$1.0220` | `$1.0050` | `$1.1049` | `-7.50%` |
| `B_first + 10` (`54,922,949`, `+2s`) | `21:56:05` | **`$0.9707`** | `$0.9792` | `$1.1049` | **`-12.15%`** |
| `B_first + 25` (`54,922,964`, `+5s`) | `21:56:08` | **`$0.9702`** | `$0.9821` | `$1.1049` | **`-12.19%`** |
| `B_first + 100` (`54,923,039`, `+20s`) | `21:56:23` | `$0.9757` | `$0.9818` | `$1.1049` | **`-11.69%`** |
| `B_first + 236` (`54,923,175`, `+47s`) | `21:56:50` | `$0.9814` | **`$0.9722`** | `$1.1049` | **`-11.18%`** |
| `B_first + 300` (`54,923,239`, `+60s`) | `21:57:03` | `$0.9802` | `$0.9842` | `$1.1092` | **`-11.63%`** |
| `B_first + 350` (`54,923,289`, `+70s`) | `21:57:13` | `$0.9844` | `$0.9941` | `$1.1092` | **`-11.25%`** |
| `B_first + 600` (`54,923,539`, `+120s`) | `21:58:03` | `$1.0510` | `$1.0396` | `$1.1051` | **`-4.90%`** |
| `B_first + 1,500` (`54,924,439`, `+300s`) | `22:01:03` | `$1.0765` | `$1.0695` | `$1.1129` | **`-3.27%`** |
| `B_first + 3,000` (`54,925,939`, `+600s`) | `22:06:03` | `$1.0911` | `$1.0836` | `$1.1145` | **`-2.10%`** |

**Key Strategic Takeaway:** During the `cbXRP` liquidation cascade, Base public DEX pools traded **`-11%` to `-12%` below Coinbase Spot for over 70 consecutive seconds**, **`-4.9%` to `-5.9%` below at +2 minutes**, and **`-3.3%` to `-3.9%` below at +5 minutes** — directly motivating Test N5 (`N5-A` inventory-backed liquidations + `N5-B` resting CLMM range bids).
