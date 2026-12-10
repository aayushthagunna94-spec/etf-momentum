# ETF Momentum vs Reversal

A research project on whether simple systematic strategies earn money on a mix of 23 liquid ETFs after trading costs: **cross-sectional momentum** (monthly) and **short-term reversal** (weekly).

**Short answer: no clear evidence of a reliable edge.** Momentum earned a small positive return (3.2% a year, Sharpe 0.39 after costs) that was uncorrelated with the stock market, but statistically indistinguishable from zero and far below buy-and-hold SPY on a risk-adjusted basis. Weekly reversal had no edge before costs and lost money after them. The value of the project is the method: honest data checks, a backtest with realistic timing and costs, unit tests, and robustness testing.

## Question

Do the classic momentum and reversal effects, mostly documented on individual stocks, show up in a small universe of ETFs once costs are included, and would the results survive robustness checks?

## Data

- **23 ETFs**, daily adjusted close (corrected for dividends and splits) from Yahoo Finance via `yfinance`, from 2010-01-04 to November 2026. The analysis uses complete months through 2026-10-31; the partial last month is dropped.
- Universe: SPY, QQQ, IWM (US broad), EFA, EEM (international), XLE, XLF, XLK, XLV, XLY, XLP, XLI, XLU, XLB (US sectors), VNQ (real estate), TLT, IEF, LQD, HYG (bonds), GLD, SLV, DBC, USO (commodities).
- **Validation** before use (log in `notebooks/explore1.ipynb`): no missing or impossible values; the 15 largest daily moves (scaled by each ETF's normal size) all matched real events (March-April 2020, the January 2026 silver crash); dates unique and in order. One stale-price stretch was found (HYG, 2026-01-12 to 2026-01-15, four identical closes). It does not touch a month-end and was left as is.
- **Not done:** a cross-check against a second data source.
- The data is saved unmodified in `data/prices_raw.csv`.

## Method

**Momentum (12-1)**
- At each month-end, each ETF's return from 12 months ago to 1 month ago (the latest month is skipped, to avoid short-term reversal).
- Rank the 23 ETFs; **long the top 5 (+10% each), short the bottom 5 (-10% each)**. Dollar-neutral, gross exposure 100% of capital.
- Positions chosen at month-end *t* are held through month *t+1*, so each month's return uses only information available beforehand.
- Rebalanced monthly. Costs: **2 basis points per unit of turnover**, computed from drifted holdings to the new targets.

**Reversal (weekly)**
- Signal: the past one-week return. Long the 5 biggest losers, short the 5 biggest winners, rebalanced weekly, with the same engine and costs.

All design choices (12-1, top 5, monthly, 2 bps) were fixed before looking at results. The full-period equity curve was viewed before the robustness work; nothing was tuned afterwards, and all variants were judged on 2011-2019 only.

**Simplifications:** no borrow fees on shorts, no financing or margin costs, no taxes, trades assumed at month-end prices, and a flat cost rate regardless of trade size.

## Results: momentum (2011-02 to 2026-10, 189 months, after 2 bps costs)

| Metric | Momentum | SPY buy-and-hold |
|---|---|---|
| Annualized return | 3.21% | 13.87% |
| Annualized volatility | 9.04% | 14.05% |
| Sharpe ratio (risk-free = 0) | 0.39 | 1.00 |
| Max drawdown | -18.47% | -23.93% |
| Hit rate (positive months) | 56.6% | 68.3% |
| Worst month | -7.24% | -12.49% |
| Longest time below a previous peak | 74 months | 23 months |

Annual turnover is about 5.9 (a break-even cost of about 56 bps, so costs are not what limits it). The strategy is market-neutral, so SPY is not a like-for-like comparison, but even on a risk-adjusted basis it trails. The max drawdown is shallower than SPY's, yet the strategy spent about six years below a previous peak.

![Drawdowns](results/drawdown.png)

| Period | Momentum return | Momentum Sharpe | SPY Sharpe |
|---|---|---|---|
| 2011-02 to 2019-12 | 2.34% | 0.32 | 1.12 |
| 2020-01 to 2026-10 | 4.36% | 0.49 | 0.92 |

Sub-period Sharpe ratios were 0.81 (2011-14), -0.11 (2015-19) and 0.49 (2020-26): unstable across regimes.

**Beta to SPY: -0.01** (correlation -0.02), so market-neutral on average. Annualized alpha 3.76%, about 1.6 standard errors from zero by a rough estimate. A Sharpe of 0.39 over about 15.75 years is only about 1.5 standard errors above zero, so there is no clear evidence of an edge.

## Robustness (judged on 2011-2019, 107 months; differences under about 0.3 Sharpe are inside the noise)

| Variation | Result |
|---|---|
| Lookback 3 / 6 / 9 / 12 months | Sharpe 0.36 / 0.20 / 0.33 / 0.32, no pattern |
| Names per side 3 / 5 / 7 | Sharpe 0.26 / 0.32 / 0.39; return flat (2.3-2.4%), volatility falls from 10.8% to 6.7% (diversification, not a better signal) |
| Cost 0 / 1 / 2 / 5 / 10 bps | Annual return 2.47% / 2.41% / 2.34% / 2.16% / 1.85% |
| Rebalance monthly vs quarterly | Sharpe 0.32 vs 0.38 |

Every variant is weak and inside the noise, so the weakness is not a matter of picking the wrong lookback. The gross edge itself is only about 3% a year. **Variants run:** the baseline plus 10 momentum variants, all reported, and none chosen over the baseline.

## Results: reversal vs momentum

| | Momentum (monthly) | Reversal (weekly) |
|---|---|---|
| Gross return (before costs) | 3.33% | -0.55% |
| Gross Sharpe | 0.41 | -0.02 |
| Net return (2 bps) | 3.21% | -2.10% |
| Net Sharpe | 0.39 | -0.19 |
| Annual turnover | 5.9 | 78.4 |
| Max drawdown | -18.47% | -32.97% |
| Break-even cost | 56.5 bps | -0.7 bps |

Reversal has no gross edge on these ETFs, and trades about 13 times as much, so costs turn a flat result into a loss. The negative break-even means no cost level makes it profitable. A plausible (untested) reason is that ETFs are diversified baskets that are heavily arbitraged, leaving little short-term overshoot.

## Limitations

- **Universe chosen with hindsight:** ETFs that are liquid today, picked with today's knowledge. Small universe, and many ETFs are highly correlated (equities 0.7-0.9), so a ranking partly ranks asset classes (stocks vs bonds), not independent bets.
- **Short sample:** about 15.75 years; Sharpe ratios carry an uncertainty of roughly 0.25 or more, and sub-period results are noisier.
- **Cost model is simple:** a flat 2 bps with no borrow fees, financing, taxes, or price impact. Month-end data hides intra-month drawdowns.
- **Free data, one source:** no second-source cross-check; one stale price stretch found.
- **Equal weights:** volatile ETFs (SLV, USO) dominate risk. One month of SLV (+20.9%) drove about two-thirds of the 2011-02 return.
- **Not stocks:** the momentum research cited is mostly on individual stocks; these results say little about stocks.
- **Early look:** the full-period equity curve was seen before robustness testing.

## What I would do next

- Rank within asset-class groups instead of across all ETFs, to separate asset-class rotation from picking winners.
- Volatility-scaled weights, and a rolling beta to check how stable the market-neutrality is month by month.
- A larger universe (individual stocks) and a second data source.
- Reversion between closely related ETFs, which has an economic reason to work, as the more sensible form of mean reversion.
- A market-making simulation as a separate project.

## How this was built

I worked through this project with Claude (an AI assistant) as a tutor and coding partner. **Claude wrote most of the code and drafted this README.** I chose the project, directed each step, ran and checked every cell, verified key numbers by hand against the code's output, questioned the methodology (for example, the weight-drift treatment of turnover led to a design change), and learned the underlying ideas: returns, volatility, correlation, Sharpe, drawdown, beta and alpha, overfitting, and transaction costs. The goal was to learn how quantitative research is done end to end, so the emphasis is on the method and honest evaluation, not on the code.

## Reproduce

```
python -m pip install -r requirements.txt
python -m pytest tests -v
```

Then run the notebooks in order from VS Code or Jupyter, opened on the project folder (they use relative paths): `explore1`, `momentum2`, `robustness3`, `reversal4`. The data is already saved in `data/prices_raw.csv`, so nothing needs to be downloaded. It was fetched once with `yfinance` (`auto_adjust=True`, start 2010-01-01); the download code is in the early commit history.

## Repository

| Path | Contents |
|---|---|
| `data/prices_raw.csv` | Daily adjusted prices for the 23 ETFs, saved unmodified |
| `src/backtest.py` | Backtest engine and performance metrics |
| `notebooks/` | `explore1` (data checks, returns), `momentum2` (signal, backtest, scoreboard), `robustness3` (sensitivity tests), `reversal4` (reversal comparison) |
| `tests/test_backtest.py` | 17 unit tests: metric formulas, a hand-computed toy backtest, and a pure-noise test that guards against lookahead bias |
| `results/` | Metrics tables and the drawdown chart |