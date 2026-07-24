
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GridSense AI", layout="wide", page_icon="⚡")

st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .metric-card {
        background-color: #1a1f2b; border-radius: 12px; padding: 20px;
        border: 1px solid #262b38;
    }
    .metric-label { color: #9aa4b2; font-size: 14px; }
    .metric-value { font-size: 32px; font-weight: 700; margin-top: 4px; }
    .app-title { text-align: center; }
</style>
""", unsafe_allow_html=True)

output = pd.read_csv("data/gridsense_model_output_streamlit.csv")

# --- Header (centered) ---
st.markdown("""
<div class="app-title">
    <h2>⚡ GridSense AI</h2>
    <p style="color:#9aa4b2;">Intelligent Power Plant Monitoring in Nigeria</p>
</div>
""", unsafe_allow_html=True)

# --- Month selector (chronological, month + year, no extra caption line) ---
month_lookup = (
    output[["year", "month_num", "month"]]
    .drop_duplicates()
    .sort_values(["year", "month_num"], ascending=[False, False])
)
month_lookup["label"] = month_lookup["month"] + " " + month_lookup["year"].astype(str)

selected_label = st.selectbox("Month", month_lookup["label"].tolist(), index=0)

selected_row = month_lookup[month_lookup["label"] == selected_label].iloc[0]
current = output[(output["year"] == selected_row["year"]) &
                  (output["month_num"] == selected_row["month_num"])]

# --- Summary cards ---
counts = current["health_status"].value_counts()
total = len(current)
healthy = int(counts.get("Healthy", 0))
warning = int(counts.get("Warning", 0))
critical = int(counts.get("Critical", 0))
avg_util = current["capacity_utilisation"].mean() * 100  # remove *100 if already a %

c1, c2, c3, c4, c5 = st.columns(5)
for col, label, value, color in [
    (c1, "Total plants", total, "#e6e6e6"),
    (c2, "Healthy", healthy, "#4ade80"),
    (c3, "Warning", warning, "#facc15"),
    (c4, "Critical", critical, "#f87171"),
    (c5, "Avg capacity utilisation", f"{avg_util:.0f}%", "#e6e6e6"),
]:
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color:{color}">{value}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

left, right = st.columns([2, 1])

# --- Plant health map (properly centered on actual plant coordinates) ---
with left:
    st.subheader("Power Plant health map")
    color_map = {"Healthy": "#4ade80", "Warning": "#facc15", "Critical": "#f87171"}
    fig = px.scatter_mapbox(
        current, lat="latitude", lon="longitude",
        color="health_status", color_discrete_map=color_map,
        hover_name="plant", hover_data={"anomaly_score": True, "top_driver": True,
                                          "latitude": False, "longitude": False},
        width=1000, height=600,
    )
    fig.update_traces(marker=dict(size=13))
    fig.update_layout(
        mapbox=dict(
            style="carto-positron",
            center=dict(lat=9.0820, lon=8.6753),
            zoom=5.3,
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#0e1117",
        legend=dict(
            orientation="v",
            yanchor="middle", y=0.5,
            xanchor="left", x=1.02,
            font=dict(color="#e6e6e6"),
        ),
    )
    st.plotly_chart(fig, config={"scrollZoom": True})

# --- Needs attention panel ---
with right:
    st.subheader("Needs attention")
    attention = current[current["health_status"].isin(["Warning", "Critical"])] \
        .sort_values("anomaly_score", ascending=False).head(6)
    if attention.empty:
        st.markdown("No plants flagged this month.")
    for _, row in attention.iterrows():
        badge_color = "#f87171" if row["health_status"] == "Critical" else "#facc15"
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <b>{row['plant']}</b>
                <span style="background:{badge_color}22; color:{badge_color};
                             padding:2px 10px; border-radius:8px; font-size:12px;">
                    {row['health_status']}
                </span>
            </div>
            <div style="color:#9aa4b2; font-size:13px; margin-top:4px;">
                {row['top_driver']}
            </div>
        </div>
        """, unsafe_allow_html=True)
