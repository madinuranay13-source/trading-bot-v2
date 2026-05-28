INITIAL_CASH = 100_000

SYMBOLS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA",
    "META", "NVDA", "NFLX", "AMD", "INTC",
    "JPM", "BAC", "GS", "V", "MA",
    "DIS", "KO", "PEP", "WMT", "COST",
    "NKE", "MCD", "SBUX", "UBER", "ABNB",
    "SHOP", "CRM", "ADBE", "PYPL", "SQ",
    "XOM", "CVX", "BA", "GE", "CAT",
    "ORCL", "IBM", "CSCO", "QCOM", "TXN",
    "PFE", "JNJ", "MRK", "UNH", "LLY",
    "SPY", "QQQ", "DIA", "IWM",
    "PLTR", "SNOW", "RIVN", "COIN", "SOFI",
    "BABA", "TSM", "SONY", "SAP", "ASML",
]

STRATEGIES = [
    "Moving Average Crossover",
    "RSI Mean Reversion",
    "MACD Momentum",
    "Bollinger Band Breakout",
    "VWAP Trend Following",
]

SECTOR_MAP = {
    "AAPL": "Tech", "MSFT": "Tech", "GOOGL": "Tech", "AMZN": "Tech",
    "META": "Tech", "NVDA": "Tech", "NFLX": "Tech", "AMD": "Tech",
    "INTC": "Tech", "ORCL": "Tech", "IBM": "Tech", "CSCO": "Tech",
    "QCOM": "Tech", "TXN": "Tech", "SHOP": "Tech", "CRM": "Tech",
    "ADBE": "Tech", "SNOW": "Tech", "PLTR": "Tech", "TSM": "Tech",
    "SAP": "Tech", "ASML": "Tech", "SONY": "Tech",
    "TSLA": "EV/Auto", "RIVN": "EV/Auto",
    "JPM": "Finance", "BAC": "Finance", "GS": "Finance",
    "V": "Finance", "MA": "Finance", "PYPL": "Finance",
    "SQ": "Finance", "COIN": "Finance", "SOFI": "Finance",
    "DIS": "Consumer", "KO": "Consumer", "PEP": "Consumer",
    "WMT": "Consumer", "COST": "Consumer", "NKE": "Consumer",
    "MCD": "Consumer", "SBUX": "Consumer",
    "UBER": "Transport", "ABNB": "Travel",
    "XOM": "Energy", "CVX": "Energy",
    "BA": "Industrial", "GE": "Industrial", "CAT": "Industrial",
    "PFE": "Health", "JNJ": "Health", "MRK": "Health",
    "UNH": "Health", "LLY": "Health",
    "SPY": "ETF", "QQQ": "ETF", "DIA": "ETF", "IWM": "ETF",
    "BABA": "Global",
}
