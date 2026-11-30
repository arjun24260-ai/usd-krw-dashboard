
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px

st.set_page_config(
    page_title="USD/KRW | Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Bloomberg-inspired theme
st.markdown("""
<style>
.stApp {
    background-color: #101214;
    color: #E5E7EB;
}
[data-testid="stSidebar"] {
    background-color: #191C20;
}
h1, h2, h3 {
    color: #F5A623 !important;
}
p, label, span {
    color: #D1D5DB;
}
[data-testid="stMetric"] {
    background-color: #202429;
    border: 1px solid #383D43;
    padding: 15px;
    border-radius: 4px;
}
[data-testid="stMetricLabel"] {
    color: #A6A6A6 !important;
}
[data-testid="stMetricValue"] {
    color: #F5A623 !important;
}
.stTabs [data-baseweb="tab"] {
    color: #D1D5DB;
    background-color: #191C20;
}
.stTabs [aria-selected="true"] {
    color: #F5A623 !important;
    border-bottom: 3px solid #F5A623;
}
hr {
    border-color: #383D43;
}
</style>
""", unsafe_allow_html=True)

FILE_PATH = "USD_KRW_ANALYSIS_DATASET.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(FILE_PATH)
    data["DATE"] = pd.to_datetime(data["DATE"])
    return data.sort_values("DATE")

try:
    df = load_data()
except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# Header
st.markdown(
    "<h1 style='color:#F5A623;'>MARKET INTELLIGENCE TERMINAL</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='color:#A6A6A6;'>INTERNATIONAL FINANCIAL MARKETS | SOUTH KOREA / UNITED STATES</p>",
    unsafe_allow_html=True
)

st.markdown("---")

# Market ticker
latest = df.iloc[-1]

ticker1, ticker2, ticker3, ticker4 = st.columns(4)

ticker1.metric("USD/KRW SPOT", f"{latest['USD_KRW']:,.2f}")
ticker2.metric("PPP RATE", f"{latest['PPP_USD_KRW']:,.2f}")
ticker3.metric(
    "PPP DEVIATION",
    f"{latest['PPP_MISALIGNMENT']:.2f}%"
)
ticker4.metric(
    "INTEREST SPREAD",
    f"{latest['INTEREST_DIFFERENTIAL']:.2f} pp"
)

st.markdown("---")

# Sidebar controls
st.sidebar.markdown(
    "<h2 style='color:#F5A623;'>TERMINAL CONTROLS</h2>",
    unsafe_allow_html=True
)

min_date = df["DATE"].min().date()
max_date = df["DATE"].max().date()

date_range = st.sidebar.date_input(
    "ANALYSIS PERIOD",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    data = df[
        (df["DATE"].dt.date >= start_date) &
        (df["DATE"].dt.date <= end_date)
    ].copy()
else:
    data = df.copy()

if data.empty:
    st.warning("No data available for this date range.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.caption("DATA SOURCE: FRED")
st.sidebar.caption("FREQUENCY: MONTHLY")
st.sidebar.caption("PAIR: USD/KRW")
st.sidebar.caption("CURRENCY: KRW PER USD")

# Navigation
tab1, tab2, tab3 = st.tabs([
    "01 | PPP VALUATION",
    "02 | INTEREST RATE & CARRY",
    "03 | INTERNATIONAL FISHER EFFECT"
])

# Bloomberg-style chart configuration
CHART_BG = "#101214"
PANEL_BG = "#191C20"
ORANGE = "#F5A623"
GREEN = "#00D084"
RED = "#FF4B4B"
WHITE = "#E5E7EB"
GREY = "#A6A6A6"

def style_chart(fig, height=450):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CHART_BG,
        plot_bgcolor=PANEL_BG,
        font=dict(color=WHITE, family="Arial"),
        height=height,
        margin=dict(l=45, r=35, t=65, b=45),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),
        hovermode="x unified"
    )
    fig.update_xaxes(
        gridcolor="#30353B",
        zerolinecolor="#444444"
    )
    fig.update_yaxes(
        gridcolor="#30353B",
        zerolinecolor="#444444"
    )
    return fig


# =====================================================
# SCREEN 01: PPP VALUATION
# =====================================================

with tab1:

    st.markdown("## PURCHASING POWER PARITY ANALYSIS")
    st.caption("FX VALUATION | ACTUAL SPOT RATE VS RELATIVE PPP")

    latest_ppp = data.iloc[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "SPOT EXCHANGE RATE",
        f"{latest_ppp['USD_KRW']:,.2f}"
    )

    col2.metric(
        "PPP-IMPLIED RATE",
        f"{latest_ppp['PPP_USD_KRW']:,.2f}"
    )

    col3.metric(
        "CURRENCY MISALIGNMENT",
        f"{latest_ppp['PPP_MISALIGNMENT']:.2f}%"
    )

    st.markdown("---")

    st.markdown("### EXCHANGE RATE: SPOT VS PPP")

    fig1 = go.Figure()

    fig1.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["USD_KRW"],
        name="Actual USD/KRW",
        line=dict(color=ORANGE, width=2.5)
    ))

    fig1.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["PPP_USD_KRW"],
        name="PPP-implied rate",
        line=dict(color=GREEN, width=2, dash="dot")
    ))

    fig1.update_layout(
        title="KRW per USD | Monthly observations",
        yaxis_title="Exchange rate",
        xaxis_title="Date"
    )

    st.plotly_chart(
        style_chart(fig1),
        use_container_width=True
    )

    st.markdown("### PPP MISALIGNMENT HISTORY")

    fig2 = go.Figure()

    fig2.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["PPP_MISALIGNMENT"],
        name="PPP Misalignment",
        line=dict(color=ORANGE, width=2),
        fill="tozeroy",
        fillcolor="rgba(245,166,35,0.10)"
    ))

    fig2.add_hline(
        y=0,
        line_color=WHITE,
        line_dash="dash"
    )

    fig2.add_hline(
        y=1,
        line_color=GREEN,
        line_dash="dot"
    )

    fig2.add_hline(
        y=-1,
        line_color=RED,
        line_dash="dot"
    )

    fig2.update_layout(
        title="Actual exchange rate deviation from PPP (%)",
        yaxis_title="Misalignment (%)"
    )

    st.plotly_chart(
        style_chart(fig2),
        use_container_width=True
    )

    status = latest_ppp["PPP_STATUS"]

    st.markdown("### MARKET VALUATION SIGNAL")

    st.info(
        f"Latest PPP assessment: {status}"
    )

    st.caption(
        "Positive misalignment indicates KRW undervaluation. "
        "Negative misalignment indicates KRW overvaluation. "
        "The valuation is relative to the selected base month."
    )


# =====================================================
# SCREEN 02: INTEREST RATE & CARRY TRADE
# =====================================================

with tab2:

    st.markdown("## INTEREST RATE PARITY & CARRY TRADE")
    st.caption("MONETARY POLICY DIFFERENTIAL | FX MOVEMENT | HISTORICAL RETURNS")

    latest_ir = data.iloc[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "KOREA INTEREST RATE",
        f"{latest_ir['KOREA_INTEREST_RATE']:.2f}%"
    )

    col2.metric(
        "US INTEREST RATE",
        f"{latest_ir['US_INTEREST_RATE']:.2f}%"
    )

    col3.metric(
        "INTEREST RATE SPREAD",
        f"{latest_ir['INTEREST_DIFFERENTIAL']:.2f} pp"
    )

    st.markdown("---")

    st.markdown("### INTEREST RATE DIFFERENTIAL VS FX CHANGE")

    fig3 = make_subplots(
        specs=[[{"secondary_y": True}]]
    )

    fig3.add_trace(
        go.Scatter(
            x=data["DATE"],
            y=data["INTEREST_DIFFERENTIAL"],
            name="Interest rate differential",
            line=dict(color=ORANGE, width=2)
        ),
        secondary_y=False
    )

    fig3.add_trace(
        go.Scatter(
            x=data["DATE"],
            y=data["USD_KRW_YOY_CHANGE"],
            name="USD/KRW YoY change",
            line=dict(color=GREEN, width=2)
        ),
        secondary_y=True
    )

    fig3.update_layout(
        title="Interest differential vs annual exchange rate change"
    )

    fig3.update_yaxes(
        title_text="Interest differential (percentage points)",
        secondary_y=False
    )

    fig3.update_yaxes(
        title_text="USD/KRW annual change (%)",
        secondary_y=True
    )

    st.plotly_chart(
        style_chart(fig3),
        use_container_width=True
    )

    st.markdown("### THREE-MONTH CARRY TRADE PERFORMANCE")

    fig4 = go.Figure()

    fig4.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["CARRY_RETURN_3M"],
        name="3-month carry return",
        line=dict(color=GREEN, width=2),
        fill="tozeroy",
        fillcolor="rgba(0,208,132,0.10)"
    ))

    fig4.add_hline(
        y=0,
        line_color=WHITE,
        line_dash="dash"
    )

    fig4.update_layout(
        title="Estimated historical carry trade return (%)",
        yaxis_title="Return (%)"
    )

    st.plotly_chart(
        style_chart(fig4),
        use_container_width=True
    )

    valid_carry = data["CARRY_RETURN_3M"].dropna()

    if not valid_carry.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "AVERAGE RETURN",
            f"{valid_carry.mean():.2f}%"
        )

        col2.metric(
            "POSITIVE RETURN PERIODS",
            f"{(valid_carry > 0).mean()*100:.1f}%"
        )

        col3.metric(
            "NEGATIVE RETURN PERIODS",
            f"{(valid_carry < 0).mean()*100:.1f}%"
        )

    st.caption(
        "Carry trade illustration: borrowing USD and investing in KRW. "
        "Historical returns exclude transaction costs, taxes and market frictions. "
        "This is a simplified UIP-style diagnostic, not a CIP test. "
        "A formal CIP test requires forward exchange rates."
    )


# =====================================================
# SCREEN 03: INTERNATIONAL FISHER EFFECT
# =====================================================

with tab3:

    st.markdown("## INTERNATIONAL FISHER EFFECT")
    st.caption("NOMINAL INTEREST DIFFERENTIAL | INFLATION DIFFERENTIAL")

    latest_ife = data.iloc[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "KOREA INFLATION",
        f"{latest_ife['KOREA_INFLATION']:.2f}%"
        if pd.notna(latest_ife["KOREA_INFLATION"]) else "N/A"
    )

    col2.metric(
        "US INFLATION",
        f"{latest_ife['US_INFLATION']:.2f}%"
        if pd.notna(latest_ife["US_INFLATION"]) else "N/A"
    )

    col3.metric(
        "INFLATION DIFFERENTIAL",
        f"{latest_ife['INFLATION_DIFFERENTIAL']:.2f} pp"
        if pd.notna(latest_ife["INFLATION_DIFFERENTIAL"]) else "N/A"
    )

    st.markdown("---")

    st.markdown("### INTEREST RATE VS INFLATION DIFFERENTIAL")

    fig5 = go.Figure()

    fig5.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["INTEREST_DIFFERENTIAL"],
        name="Nominal interest differential",
        line=dict(color=ORANGE, width=2)
    ))

    fig5.add_trace(go.Scatter(
        x=data["DATE"],
        y=data["INFLATION_DIFFERENTIAL"],
        name="Inflation differential",
        line=dict(color=GREEN, width=2)
    ))

    fig5.update_layout(
        title="Nominal interest and inflation differential over time",
        yaxis_title="Percentage points"
    )

    st.plotly_chart(
        style_chart(fig5),
        use_container_width=True
    )

    st.markdown("### RELATIONSHIP BETWEEN THE TWO DIFFERENTIALS")

    scatter_data = data.dropna(
        subset=[
            "INFLATION_DIFFERENTIAL",
            "INTEREST_DIFFERENTIAL"
        ]
    )

    if len(scatter_data) >= 2:

        fig6 = px.scatter(
            scatter_data,
            x="INFLATION_DIFFERENTIAL",
            y="INTEREST_DIFFERENTIAL",
            trendline="ols",
            labels={
                "INFLATION_DIFFERENTIAL": "Inflation differential (%)",
                "INTEREST_DIFFERENTIAL": "Interest differential (pp)"
            }
        )

        fig6.update_traces(
            marker=dict(
                color=ORANGE,
                size=6,
                opacity=0.65
            )
        )

        fig6.update_layout(
            title="Inflation differential vs nominal interest differential"
        )

        st.plotly_chart(
            style_chart(fig6),
            use_container_width=True
        )

        correlation = scatter_data[
            [
                "INFLATION_DIFFERENTIAL",
                "INTEREST_DIFFERENTIAL"
            ]
        ].corr().iloc[0, 1]

        st.metric(
            "CORRELATION COEFFICIENT",
            f"{correlation:.3f}"
        )

    st.info(
        "Interpretation limitation: Historical year-on-year inflation "
        "is used as a proxy for expected inflation. It does not directly "
        "measure market inflation expectations. Therefore, this is an "
        "IFE diagnostic rather than a formal expectations-based test."
    )


# =====================================================
# DATA TERMINAL & DOWNLOAD
# =====================================================

st.markdown("---")

with st.expander("OPEN HISTORICAL DATA TERMINAL"):

    st.dataframe(
        data,
        use_container_width=True,
        height=400
    )

    csv_data = data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "EXPORT DATASET",
        csv_data,
        "USD_KRW_Analysis_Export.csv",
        "text/csv"
    )

st.markdown("---")

st.markdown(
    "<p style='text-align:center;color:#777777;'>"
    "USD/KRW MARKET INTELLIGENCE | ACADEMIC RESEARCH TERMINAL | "
    "SOURCE: FEDERAL RESERVE ECONOMIC DATA (FRED)"
    "</p>",
    unsafe_allow_html=True
)

# =====================================================
# ADDITIONAL PPP MARKET STATISTICS
# =====================================================

with tab1:

    st.markdown("---")
    st.markdown("### HISTORICAL MARKET STATISTICS")

    ppp_stats = data.dropna(
        subset=["USD_KRW", "PPP_MISALIGNMENT"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "HIGHEST USD/KRW",
        f"{ppp_stats['USD_KRW'].max():,.2f}"
    )

    col2.metric(
        "LOWEST USD/KRW",
        f"{ppp_stats['USD_KRW'].min():,.2f}"
    )

    col3.metric(
        "AVERAGE USD/KRW",
        f"{ppp_stats['USD_KRW'].mean():,.2f}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "MAXIMUM PPP MISALIGNMENT",
        f"{ppp_stats['PPP_MISALIGNMENT'].max():.2f}%"
    )

    col2.metric(
        "MINIMUM PPP MISALIGNMENT",
        f"{ppp_stats['PPP_MISALIGNMENT'].min():.2f}%"
    )

    col3.metric(
        "AVERAGE PPP MISALIGNMENT",
        f"{ppp_stats['PPP_MISALIGNMENT'].mean():.2f}%"
    )

    undervalued = (
        ppp_stats["PPP_MISALIGNMENT"] > 1
    ).mean() * 100

    overvalued = (
        ppp_stats["PPP_MISALIGNMENT"] < -1
    ).mean() * 100

    fair = (
        ppp_stats["PPP_MISALIGNMENT"].between(-1, 1)
    ).mean() * 100

    st.markdown("### CURRENCY VALUATION DISTRIBUTION")

    fig7 = go.Figure(go.Bar(
        x=["KRW Undervalued", "Approximately Fair", "KRW Overvalued"],
        y=[undervalued, fair, overvalued],
        marker_color=[GREEN, ORANGE, RED],
        text=[
            f"{undervalued:.1f}%",
            f"{fair:.1f}%",
            f"{overvalued:.1f}%"
        ],
        textposition="outside"
    ))

    fig7.update_layout(
        title="Share of observations by PPP valuation status",
        yaxis_title="Share of observations (%)",
        showlegend=False
    )

    st.plotly_chart(
        style_chart(fig7),
        use_container_width=True
    )

# =====================================================
# ADDITIONAL INTEREST RATE & CARRY TRADE STATISTICS
# =====================================================

with tab2:

    st.markdown("---")
    st.markdown("### HISTORICAL INTEREST RATE STATISTICS")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "HIGHEST INTEREST SPREAD",
        f"{data['INTEREST_DIFFERENTIAL'].max():.2f} pp"
    )

    col2.metric(
        "LOWEST INTEREST SPREAD",
        f"{data['INTEREST_DIFFERENTIAL'].min():.2f} pp"
    )

    col3.metric(
        "AVERAGE INTEREST SPREAD",
        f"{data['INTEREST_DIFFERENTIAL'].mean():.2f} pp"
    )

    carry_stats = data["CARRY_RETURN_3M"].dropna()

    if not carry_stats.empty:

        st.markdown("### CARRY TRADE PERFORMANCE STATISTICS")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "AVERAGE CARRY RETURN",
            f"{carry_stats.mean():.2f}%"
        )

        col2.metric(
            "BEST CARRY RETURN",
            f"{carry_stats.max():.2f}%"
        )

        col3.metric(
            "WORST CARRY RETURN",
            f"{carry_stats.min():.2f}%"
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "PROFITABLE PERIODS",
            f"{(carry_stats > 0).mean()*100:.1f}%"
        )

        col2.metric(
            "UNPROFITABLE PERIODS",
            f"{(carry_stats < 0).mean()*100:.1f}%"
        )

    st.caption(
        "Statistics are calculated over the selected analysis period. "
        "Carry returns are historical estimates, not guaranteed future returns."
    )
