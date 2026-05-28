import pandas as pd
import numpy as np
from core.strategy import generate_signal


def run_backtest(
    df: pd.DataFrame,
    strategy_name: str,
    initial_cash: float = 100_000,
    position_size: float = 0.1,   # fraction of portfolio per trade
    lookback: int = 30,
) -> dict:
    """
    Vectorised single-asset backtest.
    Returns equity curve, trade log, and performance metrics.
    """
    if len(df) < lookback + 5:
        return {"error": "Insufficient data for backtest."}

    cash = initial_cash
    shares = 0
    trades = []
    equity = []

    for i in range(lookback, len(df)):
        window = df.iloc[:i]
        price = float(df["Close"].iloc[i])

        try:
            result = generate_signal(window, strategy_name)
            signal = result["signal"]
            confidence = result.get("confidence", 50)
        except Exception:
            signal, confidence = "HOLD", 0

        portfolio_val = cash + shares * price

        if signal == "BUY" and cash > 0 and confidence > 45:
            budget = portfolio_val * position_size
            qty = int(budget / price)
            if qty > 0:
                cost = qty * price
                cash -= cost
                shares += qty
                trades.append({
                    "date": str(df.index[i].date()),
                    "type": "BUY",
                    "price": round(price, 2),
                    "qty": qty,
                    "confidence": confidence,
                })
        elif signal == "SELL" and shares > 0 and confidence > 45:
            sell_qty = max(1, int(shares * 0.5))
            proceeds = sell_qty * price
            cash += proceeds
            shares -= sell_qty
            trades.append({
                "date": str(df.index[i].date()),
                "type": "SELL",
                "price": round(price, 2),
                "qty": sell_qty,
                "confidence": confidence,
            })

        equity.append({
            "date": str(df.index[i].date()),
            "value": round(cash + shares * price, 2),
            "price": round(price, 2),
        })

    equity_df = pd.DataFrame(equity)
    if equity_df.empty:
        return {"error": "No data generated."}

    final_value = equity_df["value"].iloc[-1]
    total_return = (final_value - initial_cash) / initial_cash * 100

    returns = equity_df["value"].pct_change().dropna()
    sharpe = (
        float(returns.mean() / returns.std() * np.sqrt(252))
        if returns.std() > 0 else 0
    )

    rolling_max = equity_df["value"].cummax()
    drawdown = (equity_df["value"] - rolling_max) / rolling_max * 100
    max_drawdown = float(drawdown.min())

    buy_hold_return = (
        (float(df["Close"].iloc[-1]) - float(df["Close"].iloc[lookback]))
        / float(df["Close"].iloc[lookback]) * 100
    )

    sell_trades = [t for t in trades if t["type"] == "SELL"]
    wins = len([t for t in sell_trades if t.get("confidence", 0) > 60])
    win_rate = (wins / len(sell_trades) * 100) if sell_trades else 0

    return {
        "equity_curve": equity_df,
        "trades": trades,
        "metrics": {
            "initial_capital": round(initial_cash, 2),
            "final_value": round(final_value, 2),
            "total_return_pct": round(total_return, 2),
            "buy_hold_return_pct": round(buy_hold_return, 2),
            "alpha": round(total_return - buy_hold_return, 2),
            "sharpe_ratio": round(sharpe, 3),
            "max_drawdown_pct": round(max_drawdown, 2),
            "total_trades": len(trades),
            "win_rate_pct": round(win_rate, 1),
        },
    }
