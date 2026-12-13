import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Food Delivery Analytics",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# PREMIUM UI THEME
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1220;
    --panel: #121d2e;
    --panel-2: #17263a;
    --text: #edf4ff;
    --muted: #91a4bd;
    --teal: #2dd4bf;
    --blue: #60a5fa;
    --line: rgba(148, 163, 184, .16);
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(circle at 10% 0%, rgba(45,212,191,.10), transparent 28%),
      radial-gradient(circle at 95% 5%, rgba(96,165,250,.10), transparent 25%),
      var(--bg);
    color: var(--text);
}
[data-testid="stHeader"] { background: rgba(11,18,32,0.88); }
[data-testid="stSidebar"] {
    background: #0e1929;
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] * { color: var(--text); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
.hero {
    background: linear-gradient(120deg, rgba(23,38,58,.98), rgba(18,29,46,.96));
    border: 1px solid rgba(45,212,191,.24);
    border-radius: 22px;
    padding: 27px 30px;
    margin-bottom: 22px;
    box-shadow: 0 18px 50px rgba(0,0,0,.18);
}
.hero-kicker {
    color: var(--teal);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.2px;
    text-transform: uppercase;
}
.hero h1 {
    color: #f4f8ff;
    font-size: clamp(27px, 3vw, 39px);
    line-height: 1.15;
    margin: 9px 0 7px 0;
    font-weight: 800;
}
.hero p { color: #a8bad0; margin: 0; font-size: 14px; }
.section-title {
    color: #f1f6ff;
    font-size: 19px;
    font-weight: 700;
    margin: 24px 0 13px 0;
}
.metric-card {
    background: linear-gradient(145deg, #17263a, #111d2d);
    border: 1px solid rgba(148,163,184,.15);
    border-radius: 17px;
    padding: 18px 19px;
    min-height: 116px;
    box-shadow: 0 10px 28px rgba(0,0,0,.12);
}
.metric-label {
    color: #9db0c8;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .5px;
    text-transform: uppercase;
}
.metric-value {
    color: #f4f8ff;
    font-size: 28px;
    font-weight: 800;
    margin-top: 8px;
    line-height: 1.15;
}
.metric-note { color: #7f96b2; font-size: 11px; margin-top: 7px; }
.panel {
    background: rgba(18,29,46,.82);
    border: 1px solid var(--line);
    border-radius: 17px;
    padding: 15px 17px 8px 17px;
}
div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label,
div[data-testid="stDateInput"] label,
div[data-testid="stFileUploader"] label {
    color: #b9c9dc !important;
    font-weight: 600;
}
.stButton button, .stDownloadButton button {
    background: linear-gradient(90deg, #0f9f91, #1688b8);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 700;
}
.stButton button:hover, .stDownloadButton button:hover {
    background: linear-gradient(90deg, #0d887d, #13749d);
    color: white;
    border: 0;
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 12px;
}
div[data-baseweb="select"] > div {
    background-color: #17263a;
    border-color: rgba(148,163,184,.25);
}
hr { border-color: var(--line); }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# CHART STYLE
# ---------------------------------------------------------
CHART_TEMPLATE = "plotly_dark"
CHART_COLORS = ["#2dd4bf", "#60a5fa", "#a78bfa", "#fbbf24", "#fb7185", "#34d399"]

def style_chart(fig, height=350):
    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        margin=dict(l=15, r=15, t=45, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#dce8f7", size=12),
        title=dict(font=dict(size=15, color="#edf4ff"), x=0.02),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.2),
        xaxis=dict(gridcolor="rgba(148,163,184,.10)", zerolinecolor="rgba(148,163,184,.10)"),
        yaxis=dict(gridcolor="rgba(148,163,184,.10)", zerolinecolor="rgba(148,163,184,.10)")
    )
    return fig

def metric_card(label, value, note):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------
def load_data(uploaded_file):
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    else:
        default_path = Path(__file__).resolve().parent / "clean_data.csv"
        if not default_path.exists():
            st.warning("Please upload your CSV file from the sidebar to start the dashboard.")
            st.stop()
        data = pd.read_csv(default_path)

    # Normalize column names and remove accidental duplicate city column
    data.columns = [str(c).strip() for c in data.columns]
    if "City" not in data.columns and "city" in data.columns:
        data.rename(columns={"city": "City"}, inplace=True)
    elif "City" in data.columns and "city" in data.columns:
        data.drop(columns=["city"], inplace=True)

    required = ["Order_ID", "City", "Time_Slot", "Delivery_Min", "Order_Amount", "Status"]
    missing = [col for col in required if col not in data.columns]
    if missing:
        st.error("CSV file is missing required columns: " + ", ".join(missing))
        st.stop()

    data["Delivery_Min"] = pd.to_numeric(data["Delivery_Min"], errors="coerce")
    data["Order_Amount"] = pd.to_numeric(data["Order_Amount"], errors="coerce")
    data["Order_ID"] = data["Order_ID"].astype(str)
    for col in ["City", "Time_Slot", "Status"]:
        data[col] = data[col].fillna("Unknown").astype(str).str.strip()
    return data

# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
st.sidebar.markdown("## FOOD DELIVERY")
st.sidebar.caption("ANALYTICS WORKSPACE")
uploaded_file = st.sidebar.file_uploader("Upload your CSV dataset", type=["csv"])
st.sidebar.markdown("---")
st.sidebar.markdown("### Dashboard controls")

df = load_data(uploaded_file)

cities = sorted(df["City"].dropna().unique().tolist())
slots = sorted(df["Time_Slot"].dropna().unique().tolist())
statuses = sorted(df["Status"].dropna().unique().tolist())

selected_cities = st.sidebar.multiselect("Select cities", cities, default=cities)
selected_slots = st.sidebar.multiselect("Select time slots", slots, default=slots)
selected_statuses = st.sidebar.multiselect("Select order statuses", statuses, default=statuses)

filtered = df[
    df["City"].isin(selected_cities)
    & df["Time_Slot"].isin(selected_slots)
    & df["Status"].isin(selected_statuses)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Please change your filters.")
    st.stop()

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.markdown("""
<div class="hero">
  <div class="hero-kicker">Business intelligence dashboard</div>
  <h1>Food Delivery Analytics</h1>
  <p>Monitor order performance, revenue patterns, delivery efficiency and customer demand.</p>
</div>
""", unsafe_allow_html=True)

st.caption(f"Showing {len(filtered):,} of {len(df):,} records")

# ---------------------------------------------------------
# KPI METRICS
# ---------------------------------------------------------
total_orders = len(filtered)
total_revenue = filtered["Order_Amount"].sum()
avg_delivery = filtered["Delivery_Min"].mean()
delivered_count = (filtered["Status"].str.lower() == "delivered").sum()
delivery_rate = (delivered_count / total_orders * 100) if total_orders else 0
avg_order_value = filtered["Order_Amount"].mean()

st.markdown('<div class="section-title">Performance overview</div>', unsafe_allow_html=True)
k1, k2, k3, k4 = st.columns(4)
with k1:
    metric_card("Total Orders", f"{total_orders:,}", "Orders in current selection")
with k2:
    metric_card("Total Revenue", f"Rs. {total_revenue:,.0f}", "Sum of order amounts")
with k3:
    metric_card("Avg. Delivery Time", f"{avg_delivery:.1f} min" if pd.notna(avg_delivery) else "N/A", "Average delivery duration")
with k4:
    metric_card("Delivery Rate", f"{delivery_rate:.1f}%", f"{delivered_count:,} delivered orders")

# ---------------------------------------------------------
# CHARTS: CITY + TIME SLOT
# ---------------------------------------------------------
st.markdown('<div class="section-title">Order and revenue insights</div>', unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    city_orders = filtered.groupby("City", as_index=False).agg(Orders=("Order_ID", "count"))
    fig = px.bar(
        city_orders.sort_values("Orders", ascending=False),
        x="City", y="Orders", title="Orders by city",
        color="Orders", color_continuous_scale=["#164e63", "#2dd4bf"],
        text="Orders"
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_coloraxes(showscale=False)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    slot_revenue = filtered.groupby("Time_Slot", as_index=False).agg(Revenue=("Order_Amount", "sum"))
    fig = px.pie(
        slot_revenue, names="Time_Slot", values="Revenue",
        title="Revenue share by time slot", hole=.62,
        color_discrete_sequence=CHART_COLORS
    )
    fig.update_traces(textposition="outside", textinfo="label+percent")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# DELIVERY ANALYSIS
# ---------------------------------------------------------
st.markdown('<div class="section-title">Delivery performance</div>', unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    delivery_city = filtered.groupby("City", as_index=False).agg(
        Avg_Delivery=("Delivery_Min", "mean")
    ).dropna()
    fig = px.bar(
        delivery_city.sort_values("Avg_Delivery", ascending=False),
        x="City", y="Avg_Delivery", title="Average delivery time by city",
        color="Avg_Delivery", color_continuous_scale=["#0f766e", "#60a5fa"],
        text_auto=".1f"
    )
    fig.update_traces(textposition="outside")
    fig.update_coloraxes(showscale=False)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    fig = px.histogram(
        filtered.dropna(subset=["Delivery_Min"]),
        x="Delivery_Min", nbins=16, title="Delivery time distribution",
        color_discrete_sequence=["#2dd4bf"]
    )
    fig.update_traces(marker_line_width=0, opacity=.88)
    fig.update_xaxes(title="Delivery time (minutes)")
    fig.update_yaxes(title="Number of orders")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# STATUS + ORDER VALUE
# ---------------------------------------------------------
st.markdown('<div class="section-title">Order status and value</div>', unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    status_data = filtered.groupby("Status", as_index=False).agg(Orders=("Order_ID", "count"))
    fig = px.pie(
        status_data, names="Status", values="Orders",
        title="Order status distribution", hole=.58,
        color_discrete_sequence=CHART_COLORS
    )
    fig.update_traces(textposition="outside", textinfo="label+value")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    slot_value = filtered.groupby("Time_Slot", as_index=False).agg(
        Average_Order_Value=("Order_Amount", "mean")
    )
    fig = px.bar(
        slot_value, x="Time_Slot", y="Average_Order_Value",
        title="Average order value by time slot",
        color="Time_Slot", color_discrete_sequence=["#2dd4bf", "#60a5fa", "#a78bfa"],
        text_auto=".0f"
    )
    fig.update_traces(textposition="outside", showlegend=False)
    fig.update_yaxes(title="Average amount (Rs.)")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# DATA TABLE + DOWNLOAD
# ---------------------------------------------------------
st.markdown('<div class="section-title">Filtered order records</div>', unsafe_allow_html=True)
search = st.text_input("Search by Order ID, city, time slot or status", placeholder="Type to search...")
table_data = filtered.copy()
if search.strip():
    mask = table_data.astype(str).apply(
        lambda col: col.str.contains(search.strip(), case=False, na=False)
    ).any(axis=1)
    table_data = table_data[mask]

st.dataframe(table_data, use_container_width=True, hide_index=True, height=350)

csv_data = table_data.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_data,
    file_name="filtered_food_delivery_data.csv",
    mime="text/csv"
)

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#7187a2;font-size:11px;'>"
    "FOOD DELIVERY ANALYTICS · STREAMLIT DASHBOARD"
    "</div>",
    unsafe_allow_html=True
)
