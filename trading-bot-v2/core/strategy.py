import pandas as pd
import numpy as np


# ─────────────────────────────────────────────
#  INDICATOR HELPERS
# ─────────────────────────────────────────────

def _sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window).mean()


def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _macd(series: pd.Series):
    fast = _ema(series, 12)
    slow = _ema(series, 26)
    macd_line = fast - slow
    signal_line = _ema(macd_line, 9)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def _bollinger(series: pd.Series, window: int = 20, std_dev: float = 2.0):
    mid = _sma(series, window)
    std = series.rolling(window).std()
    upper = mid + std_dev * std
    lower = mid - std_dev * std
    return upper, mid, lower


def _vwap(df: pd.DataFrame) -> pd.Series:
    typical_price = (df["High"] + df["Low"] + df["Close"]) / 3
    volume = df["Volume"].replace(0, np.nan)
    cum_tp_vol = (typical_price * volume).cumsum()
    cum_vol = volume.cumsum()
    return cum_tp_vol / cum_vol


def _volatility(close: pd.Series) -> float:
    return float(abs(close.pct_change().std() * 100))


def _risk_label(vol: float) -> str:
    if vol < 1.5:
        return "LOW"
    elif vol < 3.0:
        return "MEDIUM"
    return "HIGH"


# ─────────────────────────────────────────────
#  STRATEGY IMPLEMENTATIONS
# ─────────────────────────────────────────────

def moving_average_crossover(df: pd.DataFrame) -> dict:
    close = df["Close"]
    sma5 = _sma(close, 5)
    sma20 = _sma(close, 20)
    sma50 = _sma(close, 50)
    momentum = float((close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100)
    vol = _volatility(close)

    if sma5.iloc[-1] > sma20.iloc[-1] and sma20.iloc[-1] > sma50.iloc[-1]:
        signal, confidence = "BUY", min(abs(momentum) * 12, 95)
    elif sma5.iloc[-1] < sma20.iloc[-1] and sma20.iloc[-1] < sma50.iloc[-1]:
        signal, confidence = "SELL", min(abs(momentum) * 12, 95)
    else:
        signal, confidence = "HOLD", 40

    return {
        "signal": signal,
        "confidence": round(confidence, 1),
        "momentum": round(momentum, 2),
        "volatility": round(vol, 2),
        "risk": _risk_label(vol),
        "indicators": {
            "SMA 5": round(float(sma5.iloc[-1]), 2),
            "SMA 20": round(float(sma20.iloc[-1]), 2),
            "SMA 50": round(float(sma50.iloc[-1]), 2),
        },
        "indicator_series": {
            "SMA 5": sma5,
            "SMA 20": sma20,
            "SMA 50": sma50,
        },
    }


def rsi_mean_reversion(df: pd.DataFrame) -> dict:
    close = df["Close"]
    rsi = _rsi(close)
    latest_rsi = float(rsi.iloc[-1])
    vol = _volatility(close)
    momentum = float((close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100)

    if latest_rsi < 30:
        signal, confidence = "BUY", round(min((30 - latest_rsi) * 3, 95), 1)
    elif latest_rsi > 70:
        signal, confidence = "SELL", round(min((latest_rsi - 70) * 3, 95), 1)
    else:
        signal, confidence = "HOLD", round(50 - abs(latest_rsi - 50), 1)

    return {
        "signal": signal,
        "confidence": confidence,
        "momentum": round(momentum, 2),
        "volatility": round(vol, 2),
        "risk": _risk_label(vol),
        "indicators": {
            "RSI (14)": round(latest_rsi, 2),
        },
        "indicator_series": {
            "RSI": rsi,
        },
    }


def macd_momentum(df: pd.DataFrame) -> dict:
    close = df["Close"]
    macd_line, signal_line, histogram = _macd(close)
    vol = _volatility(close)
    momentum = float((close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100)

    hist_val = float(histogram.iloc[-1])
    prev_hist = float(histogram.iloc[-2])

    if hist_val > 0 and hist_val > prev_hist:
        signal, confidence = "BUY", min(abs(hist_val) * 500, 90)
    elif hist_val < 0 and hist_val < prev_hist:
        signal, confidence = "SELL", min(abs(hist_val) * 500, 90)
    else:
        signal, confidence = "HOLD", 35

    return {
        "signal": signal,
        "confidence": round(confidence, 1),
        "momentum": round(momentum, 2),
        "volatility": round(vol, 2),
        "risk": _risk_label(vol),
        "indicators": {
            "MACD": round(float(macd_line.iloc[-1]), 4),
            "Signal": round(float(signal_line.iloc[-1]), 4),
            "Histogram": round(hist_val, 4),
        },
        "indicator_series": {
            "MACD": macd_line,
            "Signal": signal_line,
            "Histogram": histogram,
        },
    }


def bollinger_band_breakout(df: pd.DataFrame) -> dict:
    close = df["Close"]
    upper, mid, lower = _bollinger(close)
    price = float(close.iloc[-1])
    vol = _volatility(close)
    momentum = float((close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100)

    upper_val = float(upper.iloc[-1])
    lower_val = float(lower.iloc[-1])
    band_width = (upper_val - lower_val) / float(mid.iloc[-1]) * 100

    if price < lower_val:
        signal, confidence = "BUY", min(((lower_val - price) / lower_val) * 2000, 90)
    elif price > upper_val:
        signal, confidence = "SELL", min(((price - upper_val) / upper_val) * 2000, 90)
    else:
        signal, confidence = "HOLD", 40

    return {
        "signal": signal,
        "confidence": round(confidence, 1),
        "momentum": round(momentum, 2),
        "volatility": round(vol, 2),
        "risk": _risk_label(vol),
        "indicators": {
            "Upper Band": round(upper_val, 2),
            "Mid Band": round(float(mid.iloc[-1]), 2),
            "Lower Band": round(lower_val, 2),
            "Band Width %": round(band_width, 2),
        },
        "indicator_series": {
            "Upper": upper,
            "Mid": mid,
            "Lower": lower,
        },
    }


def vwap_trend_following(df: pd.DataFrame) -> dict:
    close = df["Close"]
    vwap = _vwap(df)
    price = float(close.iloc[-1])
    vwap_val = float(vwap.iloc[-1])
    vol = _volatility(close)
    momentum = float((close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100)

    deviation = (price - vwap_val) / vwap_val * 100

    if price > vwap_val and deviation > 0.3:
        signal, confidence = "BUY", min(deviation * 20, 85)
    elif price < vwap_val and deviation < -0.3:
        signal, confidence = "SELL", min(abs(deviation) * 20, 85)
    else:
        signal, confidence = "HOLD", 45

    return {
        "signal": signal,
        "confidence": round(confidence, 1),
        "momentum": round(momentum, 2),
        "volatility": round(vol, 2),
        "risk": _risk_label(vol),
        "indicators": {
            "VWAP": round(vwap_val, 2),
            "Price": round(price, 2),
            "Deviation %": round(deviation, 3),
        },
        "indicator_series": {
            "VWAP": vwap,
        },
    }


# ─────────────────────────────────────────────
#  DISPATCHER
# ─────────────────────────────────────────────

STRATEGY_FUNCS = {
    "Moving Average Crossover": moving_average_crossover,
    "RSI Mean Reversion": rsi_mean_reversion,
    "MACD Momentum": macd_momentum,
    "Bollinger Band Breakout": bollinger_band_breakout,
    "VWAP Trend Following": vwap_trend_following,
}


def generate_signal(df: pd.DataFrame, strategy_name: str = "Moving Average Crossover") -> dict:
    func = STRATEGY_FUNCS.get(strategy_name, moving_average_crossover)
    return func(df)
