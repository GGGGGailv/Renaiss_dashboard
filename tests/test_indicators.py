import pandas as pd
import pytest

from analytics.indicators import (
    add_moving_averages,
    calculate_volatility,
    change_over_period,
    percentage_change,
    summarize_trend,
)


def history(days: int = 40, start: float = 100.0, daily_step: float = 1.0) -> pd.DataFrame:
    timestamps = pd.date_range("2026-05-01", periods=days, freq="D", tz="UTC")
    prices = [start + daily_step * i for i in range(days)]
    return pd.DataFrame({"timestamp": timestamps, "price": prices})


def test_percentage_change() -> None:
    assert percentage_change(100, 125) == 25
    assert percentage_change(0, 100) is None
    assert percentage_change(None, 100) is None


def test_change_over_period() -> None:
    frame = history(10, 100, 2)
    result = change_over_period(frame, 24 * 7)
    assert result == pytest.approx((118 - 104) / 104 * 100)


def test_moving_average_columns() -> None:
    result = add_moving_averages(history())
    assert "ma_7d" in result.columns
    assert "ma_30d" in result.columns
    assert result["ma_7d"].iloc[-1] == pytest.approx(sum(range(133, 140)) / 7)


def test_volatility() -> None:
    steady = history(20, 100, 0)
    assert calculate_volatility(steady) == pytest.approx(0.0)
    variable = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=6, freq="D", tz="UTC"),
        "price": [100, 120, 90, 140, 110, 160],
    })
    assert calculate_volatility(variable) > 0


def test_summary_and_trend() -> None:
    result = summarize_trend(history(50, 100, 2))
    assert result["change_30d"] is not None
    assert result["ma_7d"] is not None
    assert result["trend"] in {"上升趋势", "震荡"}


def test_insufficient_data() -> None:
    result = summarize_trend([{"timestamp": "2026-01-01T00:00:00Z", "price": 10}])
    assert result["trend"] == "数据不足"
    assert result["volatility"] is None
