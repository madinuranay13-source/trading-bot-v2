# ⚡ QUANT-X Pro — Professional Trading Dashboard

A professional-grade algorithmic trading simulator built with Python & Streamlit.
Dark mode · 5 strategies · Backtesting · Portfolio analytics · Strategy comparison.

---

## 🚀 Features

| Feature | Details |
|---|---|
| **Dark Mode** | Full GitHub-dark theme via custom CSS |
| **5 Strategies** | Moving Average Crossover, RSI, MACD, Bollinger Bands, VWAP |
| **Strategy Lab** | Simulate, backtest, and compare all strategies side-by-side |
| **Backtesting Engine** | Equity curve, Sharpe ratio, max drawdown, alpha vs buy-and-hold |
| **Portfolio Dashboard** | Positions, unrealised P&L, sector breakdown, equity curve |
| **Market Scanner** | Full 60-symbol scan with confidence scoring |
| **Auto Trader** | Automated signal execution with risk-weighted sizing |
| **Activity Feed** | Filterable trade log, P&L distribution, export to CSV |
| **Modern Charts** | Candlestick, MACD, RSI, volume, gauge charts via Plotly |

---

## 📦 Setup (VS Code)

### 1. Open in VS Code
```bash
# Open the project folder
code trading-bot-v2
```

### 2. Create a virtual environment (recommended)
Open the VS Code terminal (`Ctrl+`` `) and run:

```bash
# Create venv
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

### VS Code Tips
- Install the **Python** extension (Microsoft)
- Install the **Pylance** extension for autocomplete
- Set your interpreter: `Ctrl+Shift+P` → "Python: Select Interpreter" → pick the venv

---

## 🌐 Deploy to Streamlit Cloud (GitHub)

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: QUANT-X Pro v2"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/trading-bot-v2.git
git push -u origin main
```

### Step 2 — Deploy on Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **"New app"**
4. Select your repo → branch: `main` → main file: `app.py`
5. Click **"Deploy"** — live in ~2 minutes ✅

---

## 📁 Project Structure

```
trading-bot-v2/
├── app.py                  # Main entry point + sidebar
├── requirements.txt
├── .streamlit/
│   └── config.toml         # Dark theme config
├── assets/
│   └── styles.css          # Custom dark CSS
├── core/
│   ├── state.py            # Symbols, constants
│   ├── data.py             # yfinance data fetching (cached)
│   ├── strategy.py         # 5 trading strategies
│   ├── portfolio.py        # Portfolio class with P&L tracking
│   ├── auto_trader.py      # Automated trading engine
│   ├── backtest.py         # Backtesting engine
│   └── charts.py           # Plotly chart helpers
└── pages/
    ├── dashboard.py        # Market scanner + asset inspector
    ├── strategy_lab.py     # Simulator + backtest + compare
    ├── portfolio_page.py   # Positions + P&L + allocation
    └── activity.py         # Trade history + analytics
```

---

## ⚠️ Disclaimer
This is an educational simulator using real market data but **paper money only**.
Not financial advice. Do not use for real trading decisions.
