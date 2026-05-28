import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.charts import DARK_BG, GREEN, RED, BLUE, BORDER, TEXT, ORANGE, MUTED


def render():
    portfolio = st.session_state.portfolio
    history = portfolio.history

    st.markdown("## 📜 Activity Feed")
    st.markdown(
        "<p style='color:#8b949e;margin-top:-12px;font-size:0.9rem'>"
        "Complete trade log · Performance analytics · Strategy breakdown</p>",
        unsafe_allow_html=True,
    )

    if not history:
        st.info("No trades yet. Head to the Dashboard, run a market scan, and execute some trades.")
        return

    # ── SUMMARY KPIs ──────────────────────────────────────────────────────────
    stats = portfolio.trade_stats()
    k = st.columns(6)
    k[0].metric("Total Trades",    stats["total_trades"])
    k[1].metric("Completed Sells", stats.get("completed_sells", 0))
    k[2].metric("Win Rate",        f"{stats.get('win_rate', 0):.1f}%")
    k[3].metric("Avg Trade P&L",   f"${stats.get('avg_pnl', 0):+,.2f}")
    k[4].metric("Best Trade",      f"${stats.get('best_trade', 0):+,.2f}")
    k[5].metric("Realised P&L",    f"${stats.get('total_realised', 0):+,.2f}")

    st.divider()

    # ── FILTERS ───────────────────────────────────────────────────────────────
    df = pd.DataFrame(history)

    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        filter_type = st.multiselect("Trade Type", ["BUY", "SELL"], default=["BUY", "SELL"])
    with fc2:
        symbols_in_hist = sorted(df["symbol"].unique().tolist())
        filter_sym = st.multiselect("Symbol", symbols_in_hist, default=symbols_in_hist)
    with fc3:
        strategies_in_hist = sorted(df["strategy"].unique().tolist()) if "strategy" in df.columns else ["All"]
        filter_strat = st.multiselect("Strategy", strategies_in_hist, default=strategies_in_hist)

    mask = df["type"].isin(filter_type) & df["symbol"].isin(filter_sym)
    if "strategy" in df.columns:
        mask &= df["strategy"].isin(filter_strat)
    df_filtered = df[mask].copy()

    # ── TRADE TABLE ───────────────────────────────────────────────────────────
    st.markdown(f"### 🗒️ Trade Log  <span style='color:#8b949e;font-size:0.85rem'>({len(df_filtered)} trades)</span>", unsafe_allow_html=True)

    if df_filtered.empty:
        st.warning("No trades match the selected filters.")
    else:
        def colour_type(val):
            return "color: #3fb950; font-weight:700" if val == "BUY" else "color: #f85149; font-weight:700"

        def colour_pnl(val):
            if pd.isna(val):
                return ""
            return "color: #3fb950" if val >= 0 else "color: #f85149"

        fmt = {
            "price": "${:.2f}",
            "total": "${:,.2f}",
        }
        if "pnl" in df_filtered.columns:
            fmt["pnl"] = "${:+,.2f}"

        styled = df_filtered.style.applymap(colour_type, subset=["type"])
        if "pnl" in df_filtered.columns:
            styled = styled.applymap(colour_pnl, subset=["pnl"])
        styled = styled.format(fmt, na_rep="—")

        st.dataframe(styled, use_container_width=True, hide_index=True, height=360)

    st.divider()

    # ── CHARTS ────────────────────────────────────────────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### Trade Volume by Symbol")
        sym_counts = df_filtered.groupby(["symbol", "type"]).size().reset_index(name="count")
        buys_df  = sym_counts[sym_counts["type"] == "BUY"]
        sells_df = sym_counts[sym_counts["type"] == "SELL"]
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(name="BUY",  x=buys_df["symbol"],  y=buys_df["count"],  marker_color=GREEN))
        fig_bar.add_trace(go.Bar(name="SELL", x=sells_df["symbol"], y=sells_df["count"], marker_color=RED))
        fig_bar.update_layout(
            paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
            font=dict(color=TEXT), barmode="group", height=300,
            xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER),
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(bgcolor=DARK_BG),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_r:
        st.markdown("#### P&L Distribution")
        sells_with_pnl = df_filtered[df_filtered["type"] == "SELL"].dropna(subset=["pnl"]) if "pnl" in df_filtered.columns else pd.DataFrame()
        if not sells_with_pnl.empty:
            colors = [GREEN if v >= 0 else RED for v in sells_with_pnl["pnl"]]
            fig_pnl = go.Figure(go.Bar(
                x=sells_with_pnl["symbol"],
                y=sells_with_pnl["pnl"],
                marker_color=colors,
                text=[f"${v:+,.0f}" for v in sells_with_pnl["pnl"]],
                textposition="outside",
                name="Realised P&L",
            ))
            fig_pnl.update_layout(
                paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
                font=dict(color=TEXT), height=300,
                xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER),
                margin=dict(l=10, r=10, t=10, b=10),
            )
            st.plotly_chart(fig_pnl, use_container_width=True)
        else:
            st.info("No completed sell trades to show P&L distribution.")

    # ── STRATEGY BREAKDOWN ────────────────────────────────────────────────────
    if "strategy" in df_filtered.columns and len(df_filtered["strategy"].unique()) > 1:
        st.markdown("#### Strategy Breakdown")
        strat_counts = df_filtered.groupby("strategy").size().reset_index(name="trades")
        palette = [BLUE, GREEN, ORANGE, "#bc8cff", "#39d353"]
        fig_strat = go.Figure(go.Pie(
            labels=strat_counts["strategy"],
            values=strat_counts["trades"],
            hole=0.5,
            marker_colors=palette,
            textinfo="label+percent",
        ))
        fig_strat.update_layout(
            paper_bgcolor=DARK_BG, font=dict(color=TEXT), height=300,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_strat, use_container_width=True)

    # ── EXPORT ────────────────────────────────────────────────────────────────
    st.divider()
    st.markdown("#### 📥 Export Trade Log")
    csv = df_filtered.to_csv(index=False)
    st.download_button(
        "⬇ Download CSV",
        data=csv,
        file_name="quantx_trade_history.csv",
        mime="text/csv",
    )
