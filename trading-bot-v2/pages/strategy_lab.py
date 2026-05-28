import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.state import SYMBOLS, STRATEGIES
from core.data import get_data
from core.strategy import generate_signal, STRATEGY_FUNCS
from core.backtest import run_backtest
from core.charts import (
    equity_curve_chart, strategy_comparison_chart,
    candlestick_chart, confidence_gauge,
    DARK_BG, TEXT, GREEN, RED, BLUE, PURPLE, ORANGE, MUTED, BORDER,
)


def render():
    st.markdown("## 🧠 Strategy Lab")
    st.markdown(
        "<p style='color:#8b949e;margin-top:-12px;font-size:0.9rem'>"
        "Simulate, backtest, and compare trading strategies with professional-grade analytics.</p>",
        unsafe_allow_html=True,
    )

    tabs = st.tabs(["⚗️ Strategy Simulator", "📊 Backtester", "🏆 Compare Strategies"])

    # ── TAB 1: SIMULATOR ─────────────────────────────────────────────────────
    with tabs[0]:
        st.markdown("### Signal Simulator")
        c1, c2, c3 = st.columns(3)
        with c1:
            sym = st.selectbox("Asset", SYMBOLS, key="sim_sym")
        with c2:
            strategy = st.selectbox("Strategy", STRATEGIES, key="sim_strat")
        with c3:
            period = st.select_slider("Period", ["1mo", "3mo", "6mo", "1y"], value="6mo", key="sim_period")

        with st.spinner(f"Analysing {sym} with {strategy}…"):
            df = get_data(sym, period)

        if df is None or len(df) < 30:
            st.warning("Insufficient data.")
            return

        result = generate_signal(df, strategy)
        sig = result["signal"]
        ind_series = result.get("indicator_series", {})

        # Gauge + key metrics row
        gc, m1, m2, m3, m4 = st.columns([2, 1, 1, 1, 1])
        with gc:
            fig_gauge = confidence_gauge(result["confidence"], sig)
            st.plotly_chart(fig_gauge, use_container_width=True)
        with m1:
            st.metric("Signal", sig)
        with m2:
            st.metric("Confidence", f"{result['confidence']:.1f}%")
        with m3:
            st.metric("Momentum", f"{result['momentum']:+.2f}%")
        with m4:
            st.metric("Volatility", f"{result['volatility']:.2f}%")
            st.metric("Risk", result["risk"])

        st.divider()

        # Price chart
        price_inds = {}
        if strategy == "Moving Average Crossover":
            price_inds = {k: v for k, v in ind_series.items() if "SMA" in k}
        elif strategy == "Bollinger Band Breakout":
            price_inds = {k: v for k, v in ind_series.items() if k in ("Upper", "Mid", "Lower")}
        elif strategy == "VWAP Trend Following":
            price_inds = {k: v for k, v in ind_series.items()}

        fig = candlestick_chart(df, sym, price_inds or None)
        st.plotly_chart(fig, use_container_width=True)

        # Sub-indicators
        if strategy == "RSI Mean Reversion" and "RSI" in ind_series:
            from core.charts import rsi_panel
            st.plotly_chart(rsi_panel(ind_series["RSI"]), use_container_width=True)
        elif strategy == "MACD Momentum" and "MACD" in ind_series:
            from core.charts import macd_panel
            st.plotly_chart(
                macd_panel(ind_series["MACD"], ind_series["Signal"], ind_series["Histogram"]),
                use_container_width=True,
            )

        # Raw indicator values
        st.markdown("#### 📐 Indicator Snapshot")
        ind_table = result.get("indicators", {})
        if ind_table:
            cols = st.columns(min(len(ind_table), 4))
            for i, (k, v) in enumerate(ind_table.items()):
                cols[i % len(cols)].metric(k, str(v))

        # OHLCV table
        with st.expander("📋 Raw OHLCV Data (last 30 bars)", expanded=False):
            st.dataframe(df.tail(30).round(2), use_container_width=True)

    # ── TAB 2: BACKTESTER ─────────────────────────────────────────────────────
    with tabs[1]:
        st.markdown("### Backtest Engine")
        st.markdown(
            "<p style='color:#8b949e;font-size:0.85rem'>Simulate a strategy over historical data "
            "and measure its statistical performance vs buy-and-hold.</p>",
            unsafe_allow_html=True,
        )

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            bt_sym = st.selectbox("Asset", SYMBOLS, key="bt_sym")
        with b2:
            bt_strat = st.selectbox("Strategy", STRATEGIES, key="bt_strat")
        with b3:
            bt_period = st.selectbox("Lookback Period", ["6mo", "1y", "2y", "5y"], key="bt_period", index=1)
        with b4:
            bt_cash = st.number_input("Initial Capital ($)", value=100_000, step=10_000, key="bt_cash")

        pos_size = st.slider("Position Size (% of portfolio per trade)", 5, 25, 10, key="bt_pos")

        if st.button("▶ Run Backtest", use_container_width=False, key="run_bt"):
            with st.spinner(f"Backtesting {bt_strat} on {bt_sym}…"):
                df_bt = get_data(bt_sym, bt_period)
                result_bt = run_backtest(df_bt, bt_strat, bt_cash, pos_size / 100)
                st.session_state.bt_result = result_bt
                st.session_state.bt_symbol = bt_sym
                st.session_state.bt_strategy = bt_strat

        bt_result = st.session_state.get("bt_result")
        if bt_result:
            if "error" in bt_result:
                st.error(bt_result["error"])
            else:
                m = bt_result["metrics"]
                st.markdown("#### 📈 Performance Metrics")
                mc = st.columns(8)
                mc[0].metric("Final Value", f"${m['final_value']:,.0f}")
                mc[1].metric("Total Return", f"{m['total_return_pct']:+.1f}%",
                             delta=f"vs B&H {m['buy_hold_return_pct']:+.1f}%")
                mc[2].metric("Alpha", f"{m['alpha']:+.2f}%")
                mc[3].metric("Sharpe Ratio", f"{m['sharpe_ratio']:.3f}")
                mc[4].metric("Max Drawdown", f"{m['max_drawdown_pct']:.1f}%")
                mc[5].metric("Total Trades", m["total_trades"])
                mc[6].metric("Win Rate", f"{m['win_rate_pct']:.0f}%")
                mc[7].metric("Alpha Generated", f"{m['alpha']:+.1f}%")

                st.plotly_chart(
                    equity_curve_chart(bt_result["equity_curve"],
                                       title=f"{st.session_state.bt_strategy} — {st.session_state.bt_symbol} Equity Curve"),
                    use_container_width=True,
                )

                # Trade log
                if bt_result["trades"]:
                    with st.expander(f"📋 Trade Log ({len(bt_result['trades'])} trades)", expanded=False):
                        trade_df = pd.DataFrame(bt_result["trades"])
                        def colour_type(val):
                            return "color: #3fb950; font-weight:700" if val == "BUY" else "color: #f85149; font-weight:700"
                        st.dataframe(
                            trade_df.style.applymap(colour_type, subset=["type"]),
                            use_container_width=True,
                        )

    # ── TAB 3: COMPARE ────────────────────────────────────────────────────────
    with tabs[2]:
        st.markdown("### Strategy Comparison")
        st.markdown(
            "<p style='color:#8b949e;font-size:0.85rem'>"
            "Run all strategies on the same asset and compare performance head-to-head.</p>",
            unsafe_allow_html=True,
        )

        cmp_col1, cmp_col2, cmp_col3 = st.columns(3)
        with cmp_col1:
            cmp_sym = st.selectbox("Asset", SYMBOLS, key="cmp_sym")
        with cmp_col2:
            cmp_period = st.selectbox("Period", ["6mo", "1y", "2y"], key="cmp_period", index=1)
        with cmp_col3:
            cmp_cash = st.number_input("Capital ($)", value=100_000, step=10_000, key="cmp_cash")

        if st.button("🏁 Compare All Strategies", use_container_width=False, key="run_cmp"):
            results = []
            df_cmp = get_data(cmp_sym, cmp_period)
            prog = st.progress(0)
            for i, sname in enumerate(STRATEGIES):
                with st.spinner(f"Running {sname}…"):
                    r = run_backtest(df_cmp, sname, cmp_cash)
                    if "metrics" in r:
                        row = {"strategy": sname, **r["metrics"]}
                        results.append(row)
                prog.progress((i + 1) / len(STRATEGIES))
            st.session_state.cmp_results = results

        cmp_results = st.session_state.get("cmp_results", [])
        if cmp_results:
            fig_cmp = strategy_comparison_chart(cmp_results)
            st.plotly_chart(fig_cmp, use_container_width=True)

            st.markdown("#### 📋 Full Comparison Table")
            cmp_df = pd.DataFrame(cmp_results)[[
                "strategy", "total_return_pct", "buy_hold_return_pct",
                "alpha", "sharpe_ratio", "max_drawdown_pct",
                "total_trades", "win_rate_pct",
            ]]
            cmp_df.columns = [
                "Strategy", "Return %", "B&H Return %", "Alpha %",
                "Sharpe", "Max DD %", "Trades", "Win Rate %",
            ]

            def highlight_best(s):
                is_max = s == s.max()
                return ["background-color: rgba(63,185,80,0.15); color: #3fb950" if v else "" for v in is_max]

            styled_cmp = cmp_df.style.apply(highlight_best, subset=["Return %", "Sharpe", "Win Rate %"])
            st.dataframe(styled_cmp, use_container_width=True, hide_index=True)

            # Best strategy callout
            best = max(cmp_results, key=lambda x: x["total_return_pct"])
            st.success(
                f"🏆 Best performer: **{best['strategy']}** "
                f"with **{best['total_return_pct']:.1f}%** return "
                f"(Sharpe: {best['sharpe_ratio']:.3f})"
            )
