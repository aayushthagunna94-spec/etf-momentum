import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import numpy as np
import pandas as pd
import pytest
from backtest import (run_backtest, ann_return, ann_vol, sharpe,
                      drawdown, longest_underwater)


# ---------- metric functions (tiny series with answers worked out by hand) ----------

def test_drawdown_after_a_peak():
    # equity 1.10 -> 0.99, so the fall from the peak is 0.99 / 1.10 - 1 = -10%
    assert drawdown(pd.Series([0.10, -0.10])).min() == pytest.approx(-0.10)


def test_drawdown_when_first_month_is_a_loss():
    # equity 0.80 -> 0.88; the starting $1 counts as the peak, so the worst is -20%
    assert drawdown(pd.Series([-0.20, 0.10])).min() == pytest.approx(-0.20)


def test_drawdown_is_zero_when_always_rising():
    assert drawdown(pd.Series([0.01, 0.02, 0.03])).min() == 0


def test_ann_return_monthly():
    # 6 months of +1%, annualized = 1.01 ** 12 - 1
    assert ann_return(pd.Series([0.01] * 6)) == pytest.approx(1.01 ** 12 - 1)


def test_ann_return_weekly():
    # 26 weeks of +1%, annualized with 52 periods = 1.01 ** 52 - 1
    assert ann_return(pd.Series([0.01] * 26), periods=52) == pytest.approx(1.01 ** 52 - 1)


def test_ann_vol():
    # std of [0, 0.02] is sqrt(0.0002); times sqrt(12) = sqrt(0.0024)
    assert ann_vol(pd.Series([0.0, 0.02])) == pytest.approx(0.0024 ** 0.5)


def test_sharpe_monthly():
    # mean 0.01, std sqrt(0.0002), ratio 1/sqrt(2); times sqrt(12) = sqrt(6)
    assert sharpe(pd.Series([0.0, 0.02])) == pytest.approx(6 ** 0.5)


def test_sharpe_weekly():
    assert sharpe(pd.Series([0.0, 0.02]), periods=52) == pytest.approx(26 ** 0.5)


def test_longest_underwater_never_underwater():
    assert longest_underwater(pd.Series([0.01, 0.01, 0.01])) == 0


def test_longest_underwater_starts_in_a_hole():
    # equity 0.90, 0.81 (underwater 2 months), then a new high
    assert longest_underwater(pd.Series([-0.1, -0.1, 0.5, 0.01])) == 2


def test_longest_underwater_after_a_peak():
    # peak at month 1, then 3 months below it, then a new high
    assert longest_underwater(pd.Series([0.1, -0.05, -0.05, -0.05, 0.3])) == 3


# ---------- the backtest engine (a toy table with answers worked out by hand) ----------
# A rises 10% every month, C falls 10% every month, B is flat, D moves once.
# With lookback=2, skip=1, top_n=1 the first targets (set at month 3) are:
# long A at +50%, short C at -50%. Each earns +10% in the next month, so +10% gross.

DATES = pd.date_range("2020-01-31", periods=5, freq="ME")
PRICES = pd.DataFrame(
    {"A": [100, 110, 121, 133.1, 146.41],
     "B": [100, 100, 100, 100, 100],
     "C": [100, 90, 81, 72.9, 65.61],
     "D": [100, 105, 105, 105, 105]},
    index=DATES,
)
TOY = dict(lookback=2, skip=1, top_n=1, start=DATES[2])


def test_engine_hand_computed_returns():
    net = run_backtest(PRICES, cost_bps=0, **TOY)
    assert len(net) == 2                      # the two months after the first rebalance
    assert net.tolist() == pytest.approx([0.10, 0.10])


def test_engine_entry_cost_is_exact():
    # going from nothing to +50% / -50% is turnover 1.0, so 2 bps costs 0.0002
    net = run_backtest(PRICES, cost_bps=2, **TOY)
    assert net.iloc[0] == pytest.approx(0.10 - 0.0002)


def test_engine_reverse_is_the_mirror_image():
    forward = run_backtest(PRICES, cost_bps=0, **TOY)
    flipped = run_backtest(PRICES, cost_bps=0, reverse=True, **TOY)
    assert flipped.tolist() == pytest.approx((-forward).tolist())


def test_engine_makes_nothing_on_pure_noise():
    # prices are random with no pattern, so a clean backtest cannot profit from them.
    # With skip=0 the signal is the same month's return: if the engine ever lets
    # positions earn the month they were chosen from (lookahead), it would show a big profit.
    rng = np.random.default_rng(0)
    dates = pd.date_range("1990-01-31", periods=400, freq="ME")
    noise = pd.DataFrame(rng.normal(0, 0.05, size=(400, 12)), index=dates)
    prices = 100 * (1 + noise).cumprod()
    net = run_backtest(prices, lookback=1, skip=0, top_n=2, cost_bps=0, start=dates[1])
    assert abs(net.mean()) < 0.005


def test_engine_with_too_little_history_holds_nothing():
    # start before any signal exists: no positions, so zero returns until the first signal
    net = run_backtest(PRICES, cost_bps=0, lookback=2, skip=1, top_n=1, start=DATES[0])
    assert net.tolist() == pytest.approx([0, 0, 0.10, 0.10])


def test_engine_rejects_a_start_date_not_in_the_data():
    with pytest.raises(KeyError):
        run_backtest(PRICES, cost_bps=0, lookback=2, skip=1, top_n=1, start="2019-12-31")