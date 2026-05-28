import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


# ── THEME ───────────────────────────────────────────────────────────────────

DARK_BG = "#0d1117"
CARD_BG = "#161b22"
BORDER  = "#30363d"
TEXT    = "#e6edf3"
MUTED   = "#8b949e"
GREEN   = "#3fb950"
RED     = "#f85149"
BLUE    = "#58a6ff"
PURPLE  = "#bc8cff"
ORANGE  = "#ffa657"
CYAN    = "#39d353"

LAYOUT_BASE = dict(
    paper_bgcolor=DARK_BG,
    plot_bgcolor=DARK_BG,
    font=dict(color=TEXT, family="Inter, sans-serif", size=12),
    xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, showgrid=True),
    yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, showgrid=True),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor=CARD_BG, bordercolor=BORDER, borderwidth=1),
    hoverlabel=dict(bgcolor=CARD_BG, bordercolor=BORDER, font_color=TEXT),
)


def _base_layout(**kwargs) -> dict:
    layout = {**LAYOUT_BASE, **kwargs}
    return layout


# ── CANDLESTICK ─────────────────────────────────────────────────────────────

def candlestick_chart(df: pd.DataFrame, symbol: str, indicators: dict = None) -> go.Figure:
    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name=symbol,
        increasing_line_color=GREEN,
        decreasing_line_color=RED,
        increasing_fillcolor=GREEN,
        decreasing_fillcolor=RED,
    ))

    colors = [BLUE, ORANGE, PURPLE, CYAN]
    if indicators:
        for i, (name, series) in enumerate(indicators.items()):
            if series is None:
                continue
            fig.add_trace(go.Scatter(
                x=series.index, y=series.values,
                name=name, line=dict(color=colors[i % len(colors)], width=1.5),
                opacity=0.8,
            ))

    fig.update_layout(
        **_base_layout(title=f"{symbol} — Price Chart", height=480),
        xaxis_rangeslider_visible=False,
    )
    return fig


# ── EQUITY CURVE ─────────────────────────────────────────────────────────────

def equity_curve_chart(equity_df: pd.DataFrame, title: str = "Equity Curve") -> go.Figure:
    fig = go.Figure()
    vals = equity_df["value"]
    colours = [GREEN if v >= vals.iloc[0] else RED for v in vals]

    fig.add_trace(go.Scatter(
        x=equity_df["date"], y=vals,
        fill="tozeroy",
        fillcolor="rgba(63,185,80,0.08)",
        line=dict(color=GREEN, width=2),
        name="Portfolio Value",
    ))

    if "price" in equity_df.columns:
        # normalise buy-hold to same starting value
        bh = equity_df["price"] / equity_df["price"].iloc[0] * vals.iloc[0]
        fig.add_trace(go.Scatter(
            x=equity_df["date"], y=bh,
            line=dict(color=MUTED, width=1, dash="dash"),
            name="Buy & Hold",
        ))

    fig.update_layout(**_base_layout(title=title, height=350))
    return fig


# ── PORTFOLIO PIE ────────────────────────────────────────────────────────────

def portfolio_pie(positions: list[dict]) -> go.Figure:
    palette = [BLUE, GREEN, PURPLE, ORANGE, CYAN, RED,
               "#f0e68c", "#20b2aa", "#ff69b4", "#daa520"]
    df = pd.DataFrame(positions)
    fig = go.Figure(go.Pie(
        labels=df["Symbol"],
        values=df["Market Value"],
        hole=0.55,
        marker_colors=palette[:len(df)],
        textinfo="label+percent",
        textfont_size=13,
    ))
    fig.update_layout(
        **_base_layout(title="Portfolio Allocation", height=360),
        showlegend=True,
    )
    return fig


# ── P&L BAR ─────────────────────────────────────────────────────────────────

def pnl_bar(positions: list[dict]) -> go.Figure:
    df = pd.DataFrame(positions)
    colors = [GREEN if v >= 0 else RED for v in df["P&L"]]
    fig = go.Figure(go.Bar(
        x=df["Symbol"], y=df["P&L"],
        marker_color=colors,
        text=[f"${v:,.0f}" for v in df["P&L"]],
        textposition="outside",
        name="Unrealised P&L",
    ))
    fig.update_layout(**_base_layout(title="Unrealised P&L by Position", height=320))
    return fig


# ── SIGNAL GAUGE ─────────────────────────────────────────────────────────────

def confidence_gauge(value: float, signal: str) -> go.Figure:
    color = GREEN if signal == "BUY" else RED if signal == "SELL" else ORANGE
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": "%", "font": {"color": color, "size": 30}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": MUTED},
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": CARD_BG,
            "bordercolor": BORDER,
            "steps": [
                {"range": [0, 40], "color": "#1a1a2e"},
                {"range": [40, 70], "color": "#16213e"},
                {"range": [70, 100], "color": "#0f3460"},
            ],
            "threshold": {"line": {"color": color, "width": 3}, "value": value},
        },
        title={"text": f"Signal Confidence ({signal})", "font": {"color": TEXT}},
    ))
    fig.update_layout(paper_bgcolor=DARK_BG, font_color=TEXT, height=240, margin=dict(l=20, r=20, t=40, b=10))
    return fig


# ── STRATEGY COMPARISON BAR ──────────────────────────────────────────────────

def strategy_comparison_chart(results: list[dict]) -> go.Figure:
    names = [r["strategy"] for r in results]
    returns = [r["total_return_pct"] for r in results]
    bh = [r["buy_hold_return_pct"] for r in results]
    sharpes = [r["sharpe_ratio"] for r in results]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Strategy Return %", x=names, y=returns,
                         marker_color=BLUE, text=[f"{v:.1f}%" for v in returns], textposition="outside"))
    fig.add_trace(go.Bar(name="Buy & Hold %", x=names, y=bh,
                         marker_color=MUTED, text=[f"{v:.1f}%" for v in bh], textposition="outside"))
    fig.update_layout(**_base_layout(title="Strategy vs Buy & Hold", barmode="group", height=360))
    return fig


# ── VOLUME BAR ───────────────────────────────────────────────────────────────

def volume_chart(df: pd.DataFrame, symbol: str) -> go.Figure:
    colors = [GREEN if c >= o else RED
              for c, o in zip(df["Close"], df["Open"])]
    fig = go.Figure(go.Bar(
        x=df.index, y=df["Volume"],
        marker_color=colors, name="Volume", opacity=0.7,
    ))
    fig.update_layout(**_base_layout(title=f"{symbol} Volume", height=180))
    return fig


# ── RSI PANEL ────────────────────────────────────────────────────────────────

def rsi_panel(rsi_series: pd.Series) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=rsi_series.index, y=rsi_series.values,
                             line=dict(color=PURPLE, width=2), name="RSI"))
    fig.add_hline(y=70, line_color=RED, line_dash="dash", line_width=1,
                  annotation_text="Overbought", annotation_font_color=RED)
    fig.add_hline(y=30, line_color=GREEN, line_dash="dash", line_width=1,
                  annotation_text="Oversold", annotation_font_color=GREEN)
    fig.add_hrect(y0=30, y1=70, fillcolor="rgba(255,255,255,0.03)", line_width=0)
    fig.update_layout(**_base_layout(title="RSI (14)", height=200),
                      yaxis=dict(range=[0, 100], gridcolor=BORDER))
    return fig


# ── MACD PANEL ───────────────────────────────────────────────────────────────

def macd_panel(macd: pd.Series, signal: pd.Series, histogram: pd.Series) -> go.Figure:
    fig = go.Figure()
    hist_colors = [GREEN if v >= 0 else RED for v in histogram]
    fig.add_trace(go.Bar(x=histogram.index, y=histogram.values,
                         marker_color=hist_colors, name="Histogram", opacity=0.7))
    fig.add_trace(go.Scatter(x=macd.index, y=macd.values,
                             line=dict(color=BLUE, width=1.5), name="MACD"))
    fig.add_trace(go.Scatter(x=signal.index, y=signal.values,
                             line=dict(color=ORANGE, width=1.5), name="Signal"))
    fig.update_layout(**_base_layout(title="MACD", height=200))
    return fig
