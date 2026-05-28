import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.state import SYMBOLS, SECTOR_MAP
from core.data import get_data
from core.charts import portfolio_pie, pnl_bar, equity_curve_chart, DARK_BG, GREEN, RED, BLUE, BORDER, TEXT


def render():
    portfolio = st.session_state.portfolio

    st.markdown("## 💼 Portfolio Analytics")
    st.markdown(
        "<p style='color:#8b949e;margin-top:-12px;font-size:0.9rem'>"
        "Position tracking · Unrealised P&L · Risk exposure · Equity curve</p>",
        unsafe_allow_html=True,
    )

    # ── CURRENT PRICES ────────────────────────────────────────────────────────
    market_data = st.session_state.get("market", [])
    prices = {s["symbol"]: s["price"] for s in market_data}

    # Fill in prices for positions not in market scan
    for sym in list(portfolio.positions.keys()):
        if sym not in prices:
            try:
                df = get_data(sym, "5d")
                prices[sym] = float(df["Close"].iloc[-1]) if df is not None and len(df) > 0 else 0
            except Exception:
                prices[sym] = 0

    port_value = portfolio.value(prices)
    pnl, pnl_pct = portfolio.pnl(prices)
    stats = portfolio.trade_stats()

    # ── KPIs ─────────────────────────────────────────────────────────────────
    k = st.columns(6)
    k[0].metric("Portfolio Value",  f"${port_value:,.2f}")
    k[1].metric("Available Cash",   f"${portfolio.cash:,.2f}")
    k[2].metric("Total P&L",        f"${pnl:+,.2f}", f"{pnl_pct:+.2f}%",
                delta_color="normal" if pnl >= 0 else "inverse")
    k[3].metric("Total Trades",     stats.get("total_trades", 0))
    k[4].metric("Win Rate",         f"{stats.get('win_rate', 0):.1f}%")
    k[5].metric("Realised P&L",     f"${stats.get('total_realised', 0):+,.2f}")

    st.divider()

    # ── POSITIONS TABLE ───────────────────────────────────────────────────────
    st.markdown("### 📌 Open Positions")

    if not portfolio.positions:
        st.info("No open positions. Run a market scan and execute some trades.")
        return

    rows = []
    for sym, pos in portfolio.positions.items():
        p = prices.get(sym, pos["avg_cost"])
        pnl_data = portfolio.position_pnl(sym, p)
        rows.append({
            "Symbol": sym,
            "Qty": pnl_data["qty"],
            "Avg Cost": pnl_data["avg_cost"],
            "Price": pnl_data["current_price"],
            "Market Value": pnl_data["market_value"],
            "P&L": pnl_data["unrealised_pnl"],
            "P&L %": pnl_data["pnl_pct"],
            "Sector": SECTOR_MAP.get(sym, "Other"),
        })

    pos_df = pd.DataFrame(rows)

    def colour_pnl(val):
        return "color: #3fb950; font-weight:600" if val >= 0 else "color: #f85149; font-weight:600"

    styled = (
        pos_df.style
        .applymap(colour_pnl, subset=["P&L", "P&L %"])
        .format({
            "Avg Cost": "${:.2f}",
            "Price": "${:.2f}",
            "Market Value": "${:,.2f}",
            "P&L": "${:+,.2f}",
            "P&L %": "{:+.2f}%",
        })
    )
    st.dataframe(styled, use_container_width=True, hide_index=True, height=280)

    st.divider()

    # ── CHARTS ────────────────────────────────────────────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        fig_pie = portfolio_pie(rows)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_r:
        fig_bar = pnl_bar(rows)
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── SECTOR BREAKDOWN ─────────────────────────────────────────────────────
    st.markdown("### 🗂️ Sector Exposure")
    sector_df = pos_df.groupby("Sector").agg(
        Total_Value=("Market Value", "sum"),
        Positions=("Symbol", "count"),
        Total_PnL=("P&L", "sum"),
    ).reset_index()
    sector_df["Weight %"] = (sector_df["Total_Value"] / sector_df["Total_Value"].sum() * 100).round(1)

    s1, s2 = st.columns([1, 2])
    with s1:
        st.dataframe(
            sector_df.style.format({
                "Total_Value": "${:,.0f}",
                "Total_PnL": "${:+,.0f}",
                "Weight %": "{:.1f}%",
            }),
            use_container_width=True, hide_index=True,
        )
    with s2:
        palette = ["#58a6ff", "#3fb950", "#bc8cff", "#ffa657", "#39d353",
                   "#f85149", "#f0e68c", "#20b2aa", "#ff69b4", "#daa520"]
        fig_sec = go.Figure(go.Bar(
            x=sector_df["Sector"],
            y=sector_df["Weight %"],
            marker_color=palette[:len(sector_df)],
            text=[f"{v:.1f}%" for v in sector_df["Weight %"]],
            textposition="outside",
        ))
        fig_sec.update_layout(
            paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
            font=dict(color=TEXT), height=280,
            title="Sector Weight %",
            xaxis=dict(gridcolor=BORDER),
            yaxis=dict(gridcolor=BORDER),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_sec, use_container_width=True)

    # ── EQUITY CURVE (from snapshots) ────────────────────────────────────────
    if portfolio.equity_curve:
        st.markdown("### 📈 Equity Curve")
        eq_df = pd.DataFrame(portfolio.equity_curve)
        eq_df.columns = ["date", "value"]
        fig_eq = equity_curve_chart(eq_df, "Portfolio Equity Curve")
        st.plotly_chart(fig_eq, use_container_width=True)
    else:
        st.markdown(
            "<div style='background:#161b22;border:1px solid #30363d;border-radius:8px;"
            "padding:16px;color:#8b949e;font-size:0.85rem;text-align:center'>"
            "💡 Equity curve will appear once you've executed trades and the portfolio has been tracked.</div>",
            unsafe_allow_html=True,
        )

    # ── RISK METRICS ─────────────────────────────────────────────────────────
    st.markdown("### 🛡️ Risk Metrics")
    total_invested = sum(r["Market Value"] for r in rows)
    cash_pct = portfolio.cash / port_value * 100
    invest_pct = 100 - cash_pct

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Invested Capital",  f"${total_invested:,.2f}")
    r2.metric("Cash Buffer",       f"{cash_pct:.1f}%")
    r3.metric("Portfolio Exposure",f"{invest_pct:.1f}%")
    r4.metric("Best Position P&L", f"${max(r['P&L'] for r in rows):+,.2f}" if rows else "—")
