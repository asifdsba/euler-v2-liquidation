# Euler V2 Liquidation Execution Efficiency

Code for the paper *“Auction Discounts and Execution Delay in Euler V2: A Cross-Chain and Cross-Protocol Comparison with Aave V3.”*

## Process

```mermaid
flowchart TD
    A["Euler Data API<br/>Ethereum, Arbitrum, Base"] --> C["Clean and remove duplicates"]
    B["Public Ethereum RPC<br/>Aave V3 liquidation events"] --> S["Random sample of 1,000 episodes"]
    C --> E["Build borrower-level episodes"]

    E --> R["Ethereum: rebuild auction discount<br/>from on-chain account health"]
    E --> X["Arbitrum and Base:<br/>realized bonus ratio"]
    R --> D["Execution delay<br/>health at earlier blocks"]
    S --> P["Aave bonus ratio and delay<br/>oracle prices and health checks"]

    G["Gas from transaction receipts"] --> T["Gas breakeven test"]
    V["Coinbase daily ETH price"] --> M["Regressions<br/>OLS and ordered logit"]

    R --> M
    R --> T
    X --> T
    D --> M
    R --> K["Euler vs Aave comparison"]
    D --> K
    P --> K

    M --> O["Tables and figures in the paper"]
    T --> O
    K --> O
```

## Files

| File | Content |
|---|---|
| `euler_liquidation_analysis.ipynb` | Data collection and analysis, with saved outputs |
| `revision_checks.py` | Matched Euler-Aave delay comparison and repaid-value cutoff checks |
| `*.csv` | Derived datasets used in the paper |
| `requirements.txt` | Python packages |

## Data sources (public, no API key)

- Euler Data API: `https://v3.euler.finance/v3/`
- Public Ethereum, Arbitrum and Base JSON-RPC endpoints
- Coinbase Exchange daily candles
- GeckoTerminal and Dexscreener (liquidity checks)

## Running

```bash
pip install -r requirements.txt
```

The notebook was written in Google Colab as a research log. It does **not** run unattended from top to bottom: some cells ask you to upload CSV files or mount Google Drive, one contains a placeholder RPC URL, and some are earlier attempts. RPC cells can take a long time and may hit rate limits.

The CSV files in this repository are the saved outputs. Re-running against live APIs may give different numbers from the paper.
