import sys
from pathlib import Path

import streamlit as st

# ── PATH SETUP ───────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# ── PAGE CONFIG (MUST be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="QUANT-X Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── INJECT DARK THEME CSS ─────────────────────────────────────────────────────
css_path = BASE_DIR / "assets" / "styles.css"
if css_path.exists():
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── IMPORTS (after path setup) ────────────────────────────────────────────────
from core.state import INITIAL_CASH
from core.portfolio import Portfolio
from core.auto_trader import AutoTrader

# ── SESSION STATE INIT ────────────────────────────────────────────────────────
if "portfolio" not in st.session_state:
    st.session_state.portfolio = Portfolio(INITIAL_CASH)
if "trader" not in st.session_state:
    st.session_state.trader = AutoTrader(st.session_state.portfolio)
if "market" not in st.session_state:
    st.session_state.market = []

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo / title
    st.markdown(
        """
        <div style="padding: 12px 0 24px 0; text-align: center;">
          <div style="font-size: 2.2rem; font-weight: 800; letter-spacing: -0.03em;
                      background: linear-gradient(135deg, #58a6ff, #bc8cff);
                      -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            ⚡ QUANT-X
          </div>
          <div style="color: #8b949e; font-size: 0.78rem; margin-top: 2px; letter-spacing: 0.08em;">
            PROFESSIONAL TRADING PLATFORM
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Navigation
    page = st.radio(
        "Navigation",
        [
            "📡 Dashboard",
            "🧠 Strategy Lab",
            "💼 Portfolio",
            "📜 Activity Feed",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    # Portfolio summary card in sidebar
    portfolio = st.session_state.portfolio
    market = st.session_state.market
    prices = {s["symbol"]: s["price"] for s in market}
    port_value = portfolio.value(prices)
    pnl, pnl_pct = portfolio.pnl(prices)

    pnl_col = "#3fb950" if pnl >= 0 else "#f85149"
    pnl_arrow = "▲" if pnl >= 0 else "▼"

    st.markdown(
        f"""
        <div style="background:#161b22;border:1px solid #30363d;border-radius:10px;padding:16px;">
          <div style="color:#8b949e;font-size:0.75rem;letter-spacing:0.06em;text-transform:uppercase">
            Portfolio Value
          </div>
          <div style="font-size:1.6rem;font-weight:700;font-family:'JetBrains Mono',monospace;
                      color:#e6edf3;margin:4px 0">
            ${port_value:,.2f}
          </div>
          <div style="color:{pnl_col};font-size:0.9rem;font-weight:600">
            {pnl_arrow} ${abs(pnl):,.2f} ({pnl_pct:+.2f}%)
          </div>
          <div style="margin-top:10px;display:flex;justify-content:space-between;
                      color:#8b949e;font-size:0.78rem">
            <span>Cash: <b style='color:#e6edf3'>${portfolio.cash:,.0f}</b></span>
            <span>Pos: <b style='color:#e6edf3'>{len(portfolio.positions)}</b></span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Auto-trade section
    st.markdown(
        "<div style='color:#8b949e;font-size:0.78rem;text-transform:uppercase;"
        "letter-spacing:0.06em;margin-bottom:8px'>Auto Trader</div>",
        unsafe_allow_html=True,
    )
    from core.state import SYMBOLS, STRATEGIES
    at_strategy = st.selectbox("Strategy", STRATEGIES, key="at_strategy", label_visibility="collapsed")
    if st.button("🤖 Auto Trade Now", use_container_width=True):
        with st.spinner("Executing auto trades…"):
            results = st.session_state.trader.auto_trade(SYMBOLS, at_strategy)
            buys  = sum(1 for r in results if r["signal"] == "BUY")
            sells = sum(1 for r in results if r["signal"] == "SELL")
            # Take a portfolio snapshot for equity curve
            new_prices = {r["symbol"]: r["price"] for r in results}
            st.session_state.portfolio.snapshot(new_prices)
            st.session_state.market = results
        st.success(f"Done! {buys} BUY · {sells} SELL signals processed.")

    # Reset button
    st.divider()
    if st.button("🔄 Reset Portfolio", use_container_width=True):
        st.session_state.portfolio = Portfolio(INITIAL_CASH)
        st.session_state.trader = AutoTrader(st.session_state.portfolio)
        st.session_state.market = []
        st.success("Portfolio reset to $100,000 cash.")
        st.rerun()

    st.markdown(
        "<div style='color:#30363d;font-size:0.7rem;text-align:center;margin-top:16px'>"
        "QUANT-X Pro v2.0 · For educational use only</div>",
        unsafe_allow_html=True,
    )

# ── PAGE ROUTING ──────────────────────────────────────────────────────────────
if "Dashboard" in page:
    from pages.dashboard import render
    render()

elif "Strategy Lab" in page:
    from pages.strategy_lab import render
    render()

elif "Portfolio" in page:
    from pages.portfolio_page import render
    render()

elif "Activity" in page:
    from pages.activity import render
    render()
