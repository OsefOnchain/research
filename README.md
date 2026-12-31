# Empirical Market Microstructure Research (`research`)

Strictly read-only empirical studies across on-chain DeFi/MEV, prediction markets, and market microstructure (`2026`). Zero wallets, zero private keys, and zero live transactions were used; every claim, chart, and table traces to SHA-256 verified outputs in [`data/`](./data/) and reproducible scripts in [`scripts/`](./scripts/).

## Research Index

| # | Topic | Read | Reproducibility |
|---|---|---|---|
| 01 | On-chain MEV, lending liquidations & live CEX–DEX | [Substack](https://osef3.substack.com/p/chasing-uncontested-on-chain-edge) · [Markdown](./articles/01_onchain_mev_liquidations.md) | [Data (`04a`–`10`)](./data/tracks/) · [Charts](./scripts/generate_article1_charts.py) · [Tables](./scripts/generate_article1_tables.py) · [Figures](./figures/) |
| 02 | US-regulated prediction markets (Kalshi & Polymarket US) | [Substack](https://osef3.substack.com/p/are-newly-regulated-us-prediction) · [Markdown](./articles/02_us_prediction_markets.md) | [Data (`11`, `13`)](./data/tracks/) · [Charts](./scripts/generate_article2_charts.py) · [Tables](./scripts/generate_article2_tables.py) · [Figures](./figures/article2/) |

*Additional studies (forensic measurement methodology and event-driven equities) will be added here as they are published.*

## Repository Layout
- [`articles/`](./articles/) — Published research articles in Markdown.
- [`data/`](./data/) — Read-only empirical outputs, verdicts, JSON result dumps, and exploratory audit notes verified by [`data/DATA_MANIFEST.sha256`](./data/DATA_MANIFEST.sha256).
- [`figures/`](./figures/) — High-DPI charts and PNG tables generated directly from `data/`.
- [`scripts/`](./scripts/) — Integrity verification, figure/table generation, and local HTML preview scripts.

## Reproducibility Quickstart

### 1. Verify Evidence Integrity (Zero Dependencies)
```bash
python scripts/verify_data_integrity.py
```

### 2. Regenerate All Charts & Tables
```bash
pip install -r requirements.txt
python scripts/generate_article1_charts.py
python scripts/generate_article1_tables.py
python scripts/generate_article2_charts.py
python scripts/generate_article2_tables.py
```

### 3. Build Local Substack-Style HTML Preview (Zero Dependencies)
```bash
python scripts/build_preview.py
```
Outputs a standalone HTML reader into `out/` (gitignored).

## License
- `scripts/`: [MIT License](./LICENSE)
- `articles/`, `figures/`, `data/`: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
