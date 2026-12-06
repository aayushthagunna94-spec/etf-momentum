import pandas as pd


def run_backtest(monthly_prices, lookback=12, skip=1, top_n=5, cost_bps=2,
                 rebalance_every=1, start="2011-01-31", reverse=False):
    """Long/short momentum on month-end prices. Returns net monthly returns."""
    returns = monthly_prices.pct_change().fillna(0)

    # signal and target weights
    signal = monthly_prices.shift(skip) / monthly_prices.shift(lookback) - 1
    if reverse:
        signal = -signal
    ranks = signal.rank(axis=1, ascending=False)
    n_assets = monthly_prices.shape[1]
    w = 0.5 / top_n
    targets = (ranks <= top_n) * w + (ranks > n_assets - top_n) * -w

    dates = monthly_prices.index
    start_i = dates.get_loc(pd.Timestamp(start))
    cost_rate = cost_bps / 10000

    holdings = pd.Series(0.0, index=monthly_prices.columns)
    pending_cost = 0.0
    net = []
    for i, date in enumerate(dates):
        r = returns.loc[date]
        gross = (holdings * r).sum()          # earn this month's return
        net.append(gross - pending_cost)      # pay last month-end's trading cost
        holdings = holdings * (1 + r) / (1 + gross)   # positions drift
        pending_cost = 0.0
        if i >= start_i and (i - start_i) % rebalance_every == 0:
            target = targets.loc[date]
            pending_cost = (target - holdings).abs().sum() * cost_rate
            holdings = target.copy()          # rebalance to the new targets
    net = pd.Series(net, index=dates)
    return net.iloc[start_i + 1:]


def ann_return(r, periods=12):
    return (1 + r).prod() ** (periods / len(r)) - 1


def ann_vol(r, periods=12):
    return r.std() * periods ** 0.5


def sharpe(r, periods=12):
    return r.mean() / r.std() * periods ** 0.5


def drawdown(r):
    equity = (1 + r).cumprod()
    peak = equity.cummax().clip(lower=1)
    return equity / peak - 1


def longest_underwater(r):
    under = drawdown(r) < 0
    stretch_id = (~under).cumsum()
    return under.groupby(stretch_id).sum().max()