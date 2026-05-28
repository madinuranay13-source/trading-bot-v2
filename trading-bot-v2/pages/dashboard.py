import streamlit as st
import pandas as pd

from core.state import SYMBOLS, STRATEGIES
from core.data import get_data
from core.charts import (
    candlestick_chart, volume_chart, rsi_panel, macd_panel,
    confidence_gauge,
)
from core.strategy import generate_signal, STRATEGY_FUNCS, _rsi, _macd


def render():
    portfolio = st.session_state.portfolio
    trader = st.session_state.trader

    # ── HEADER ───────────────────────────────────────────────────────────────
    c_title, c_btn = st.columns([4, 1])
    with c_title:
        st.markdown("## 📡 Market Dashboard")
        st.markdown(
            "<p style='color:#8b949e;margin-top:-12px;font-size:0.9rem'>"
            "Real-time market scanner · Live signals · Technical analysis</p>",
            unsafe_allow_html=True,
        )
    with c_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        run_scan = st.button("⚡ Run Market Scan", use_container_width=True)

    strategy = st.selectbox(
        "Active Strategy",
        STRATEGIES,
        key="dash_strategy",
        help="Strategy used for all signals on this page",
    )

    if run_scan:
        with st.spinner("Scanning all markets…"):
            market = trader.scan_market(SYMBOLS, strategy)
            st.session_state.market = market

    market = st.session_state.get("market", [])

    # ── KPI STRIP ────────────────────────────────────────────────────────────
    if market:
        prices = {s["symbol"]: s["price"] for s in market}
        port_value = portfolio.value(prices)
        pnl, pnl_pct = portfolio.pnl(prices)
        buys  = sum(1 for s in market if s["signal"] == "BUY")
        sells = sum(1 for s in market if s["signal"] == "SELL")
        top   = max(market, key=lambda x: x["confidence"])
    else:
        port_value = portfolio.cash
        pnl, pnl_pct = 0.0, 0.0
        buys = sells = 0
        top = None

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        st.metric("Portfolio Value", f"${port_value:,.2f}")
    with k2:
        st.metric("Cash", f"${portfolio.cash:,.2f}")
    with k3:
        delta_col = "normal" if pnl >= 0 else "inverse"
        st.metric("Total P&L", f"${pnl:+,.2f}", f"{pnl_pct:+.2f}%", delta_color=delta_col)
    with k4:
        st.metric("Open Positions", len(portfolio.positions))
    with k5:
        st.metric("🟢 BUY Signals", buys)
    with k6:
        st.metric("🔴 SELL Signals", sells)

    st.divider()

    # ── MARKET SCANNER TABLE ──────────────────────────────────────────────────
    if market:
        st.markdown("### ⚡ Market Scanner")

        df_m = pd.DataFrame(market)

        def colour_signal(val):
            if val == "BUY":
                return "color: #3fb950; font-weight:700"
            elif val == "SELL":
                return "color: #f85149; font-weight:700"
            return "color: #ffa657; font-weight:700"

        def colour_risk(val):
            if val == "LOW":
                return "color: #3fb950"
            elif val == "HIGH":
                return "color: #f85149"
            return "color: #ffa657"

        styled = (
            df_m.style
            .applymap(colour_signal, subset=["signal"])
            .applymap(colour_risk, subset=["risk"])
            .format({
                "price": "${:.2f}",
                "confidence": "{:.1f}%",
                "momentum": "{:+.2f}%",
                "volatility": "{:.2f}%",
            })
            .background_gradient(subset=["confidence"], cmap="Blues")
        )
        st.dataframe(styled, use_container_width=True, height=320)

        # Quick trade buttons
        st.markdown("#### 🎯 Quick Trade")
        qt_sym = st.selectbox("Asset", SYMBOLS, key="qt_sym")
        q_col1, q_col2, q_col3 = st.columns([1, 1, 4])
        with q_col1:
            if st.button("🟢 BUY 1 Share", use_container_width=True):
                p = prices.get(qt_sym, 0)
                if p:
                    ok = portfolio.buy(qt_sym, p, 1, strategy=strategy)
                    st.success(f"Bought 1 × {qt_sym} @ ${p:.2f}") if ok else st.error("Insufficient funds")
        with q_col2:
            if st.button("🔴 SELL 1 Share", use_container_width=True):
                p = prices.get(qt_sym, 0)
                if p:
                    ok = portfolio.sell(qt_sym, p, 1, strategy=strategy)
                    st.success(f"Sold 1 × {qt_sym} @ ${p:.2f}") if ok else st.error("No position to sell")

    st.divider()

    # ── ASSET INSPECTOR ────────────────────────────────────────────────────────
    st.markdown("### 🔬 Asset Inspector")
    col_l, col_r = st.columns([2, 1])

    with col_l:
        sym = st.selectbox("Select Asset", SYMBOLS, key="inspect_sym")
        period = st.select_slider("Period", ["1mo", "3mo", "6mo", "1y", "2y"], value="6mo")

    with col_r:
        strat_inspect = st.selectbox("Analysis Strategy", STRATEGIES, key="inspect_strat")

    with st.spinner(f"Loading {sym}…"):
        df = get_data(sym, period)

    if df is None or len(df) < 30:
        st.warning("Not enough data for this symbol.")
        return

    result = generate_signal(df, strat_inspect)
    ind_series = result.get("indicator_series", {})

    # Candlestick + indicators
    # Only pass price-scale indicators (not RSI / MACD / Histogram separately)
    price_indicators = {}
    if strat_inspect == "Moving Average Crossover":
        price_indicators = {k: v for k, v in ind_series.items()}
    elif strat_inspect == "Bollinger Band Breakout":
        price_indicators = {k: v for k, v in ind_series.items()}
    elif strat_inspect == "VWAP Trend Following":
        price_indicators = {k: v for k, v in ind_series.items()}

    fig_candle = candlestick_chart(df, sym, price_indicators or None)
    st.plotly_chart(fig_candle, use_container_width=True)

    # Volume
    fig_vol = volume_chart(df, sym)
    st.plotly_chart(fig_vol, use_container_width=True)

    # Strategy-specific sub-panels
    if strat_inspect == "RSI Mean Reversion" and "RSI" in ind_series:
        st.plotly_chart(rsi_panel(ind_series["RSI"]), use_container_width=True)
    elif strat_inspect == "MACD Momentum" and "MACD" in ind_series:
        st.plotly_chart(
            macd_panel(ind_series["MACD"], ind_series["Signal"], ind_series["Histogram"]),
            use_container_width=True,
        )

    # Signal summary row
    s1, s2, s3, s4 = st.columns(4)
    sig = result["signal"]
    sig_colour = "#3fb950" if sig == "BUY" else "#f85149" if sig == "SELL" else "#ffa657"
    with s1:
        st.markdown(
            f"<div style='background:#161b22;border:1px solid {sig_colour};"
            f"border-radius:10px;padding:16px;text-align:center'>"
            f"<div style='font-size:2rem;font-weight:800;color:{sig_colour}'>{sig}</div>"
            f"<div style='color:#8b949e;font-size:0.8rem;margin-top:4px'>Signal</div></div>",
            unsafe_allow_html=True,
        )
    with s2:
        st.metric("Confidence", f"{result['confidence']:.1f}%")
    with s3:
        st.metric("Momentum", f"{result['momentum']:+.2f}%")
    with s4:
        risk = result["risk"]
        risk_c = "#3fb950" if risk == "LOW" else "#ffa657" if risk == "MEDIUM" else "#f85149"
        st.markdown(
            f"<div style='background:#161b22;border:1px solid {risk_c};"
            f"border-radius:10px;padding:16px;text-align:center'>"
            f"<div style='font-size:2rem;font-weight:800;color:{risk_c}'>{risk}</div>"
            f"<div style='color:#8b949e;font-size:0.8rem;margin-top:4px'>Risk Level</div></div>",
            unsafe_allow_html=True,
        )

    # Indicator table
    with st.expander("📐 Indicator Values", expanded=False):
        ind_vals = result.get("indicators", {})
        if ind_vals:
            st.dataframe(
                pd.DataFrame(ind_vals.items(), columns=["Indicator", "Value"]),
                use_container_width=True,
                hide_index=True,
            )
