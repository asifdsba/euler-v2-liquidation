# Euler V2 Liquidation Execution Efficiency

Code and data pipeline for the paper *"Auction Discounts and Execution Delay in
Euler V2: A Cross-Chain and Cross-Protocol Comparison with Aave V3."*

## What this notebook does

1. **Data collection** — pulls liquidation events for Euler V2 (Ethereum,
   Arbitrum, Base) from the public Euler Data API (`v3.euler.finance`), and
   liquidation events for Aave V3 (Ethereum) via public JSON-RPC endpoints.
2. **Data cleaning** — removes duplicate records, filters invalid valuations,
   and aggregates individual liquidation transactions into borrower-level
   episodes (by owner, vault, collateral asset, and day).
3. **Discount reconstruction** — recovers the Euler V2 auction discount from
   on-chain account health and oracle prices, and validates it against the
   realized bonus ratio.
4. **Execution delay** — checks account health at fixed block offsets before
   each liquidation to measure how long positions sat liquidatable before
   execution, for both Euler V2 and Aave V3.
5. **Market data** — pulls daily ETH/USD prices from the public Coinbase
   Exchange API to construct a 7-day rolling volatility measure.
6. **Analysis** — regression models (OLS, ordered logit) relating discount,
   execution delay, and liquidator returns to liquidation size, volatility,
   and collateral type.

## Data sources (all public, no API key required)

- Euler Data API — `https://v3.euler.finance/v3/*`
- Aave V3 on-chain events — via public Ethereum JSON-RPC
  (e.g. `ethereum-rpc.publicnode.com`, `eth.llamarpc.com`, `eth.drpc.org`)
- Coinbase Exchange public candles API
- GeckoTerminal / Dexscreener (token metadata)

No credentials, API keys, or private keys are used anywhere in this
repository.

## Setup

```bash
pip install -r requirements.txt
```

If `web3` fails to install in your environment, the RPC-dependent cells also
work with raw `requests`-based JSON-RPC calls (see the `rpc()` / `sig()`
helper functions), so `web3` is not strictly required to reproduce the
results.

## Running

Open `euler_liquidation_analysis.ipynb` in Jupyter or Google Colab and run
cells top to bottom. Some cells (RPC-based delay reconstruction) make
thousands of calls to public RPC endpoints and can take tens of minutes;
intermediate results are cached to CSV so a run can be resumed rather than
restarted.

## Output files

The notebook writes intermediate and final CSV files (e.g.
`euler_liquidations.csv`, `full_discount.csv`, `aave_delay.csv`) used to
build the tables and figures in the paper. These are not included in this
repository; re-running the notebook regenerates them from public on-chain
and API data.

## Citation

If you use this code, please cite the accompanying paper (see repository
root for the manuscript).
