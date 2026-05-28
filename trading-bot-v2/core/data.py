import yfinance as yf
import pandas as pd
import streamlit as st


@st.cache_data(ttl=300, show_spinner=False)
def get_data(symbol: str, period: str = "6mo") -> pd.DataFrame:
    df = yf.download(symbol, period=period, progress=False, auto_adjust=True)
    df = df.dropna()
    # Flatten multi-level columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df


@st.cache_data(ttl=60, show_spinner=False)
def get_quote(symbol: str) -> dict:
    try:
        t = yf.Ticker(symbol)
        info = t.info
        return {
            "name": info.get("longName", symbol),
            "price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "change": info.get("regularMarketChangePercent", 0),
            "market_cap": info.get("marketCap", 0),
            "pe": info.get("trailingPE", 0),
            "volume": info.get("regularMarketVolume", 0),
            "52w_high": info.get("fiftyTwoWeekHigh", 0),
            "52w_low": info.get("fiftyTwoWeekLow", 0),
        }
    except Exception:
        return {"name": symbol, "price": 0, "change": 0}
