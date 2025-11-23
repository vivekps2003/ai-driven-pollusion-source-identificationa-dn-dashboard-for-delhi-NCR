import streamlit as st
import pandas as pd
import numpy as np
import joblib
import requests
import datetime
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.figure_factory as ff

# ---------------------------------------------------
# PAGE CONFIG (Dark theme look)
# ---------------------------------------------------
st.set_page_config(
    page_title="Delhi Real-Time Pollution Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------
# CUSTOM CSS FOR PREMIUM LOOK (Dark Theme) - Professional Dark Mode
# ---------------------------------------------------
st.markdown("""
<style>
    /* Global font and color for readability - Dark Theme */
    body, .stApp {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #e0e0e0; /* Light gray for body text */
        font-size: 14px;
        line-height: 1.5;
        background-color: #121212; /* Dark background for app */
    }
    h1, h2, h3, h4, h5, h6 {
        color: #f0f0f0; /* Light for headings */
        font-weight: 600;
    }
    .stMarkdown {
        color: #e0e0e0;
    }
    
    .main .block-container {
        padding-top: 2rem;
        padding-right: 1rem;
        padding-left: 1rem;
        padding-bottom: 1rem;
        background-color: #121212; /* Dark main background */
    }
    .stMetric {
        background: #1e1e1e; /* Dark background for metrics */
        border-radius: 12px;
        padding: 0.75rem; /* Reduced padding for compactness */
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border-left: 4px solid #6366f1;
        color: #e0e0e0; /* Light text for metrics */
    }
    .stMetric > label {
        color: #d1d5db !important; /* Lighter gray for metric label */
        font-size: 0.9rem; /* Smaller font */
    }
    .stMetric > div > div:last-child {
        color: #f9fafb !important; /* Near white for metric value */
        font-size: 1.5rem; /* Slightly larger value */
    }
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
        background-color: #1e1e1e; /* Dark for dataframes */
        width: 100%;
        max-width: 100%;
    }
    .stDataFrame thead tr th {
        background: linear-gradient(135deg, #2d2d2d 0%, #3a3a3a 100%);
        color: #e0e0e0;
        font-weight: 600;
        border-bottom: 2px solid #6366f1;
        padding: 8px;
        font-size: 12px;
        white-space: nowrap;
    }
    .stDataFrame tbody tr td {
        color: #e0e0e0;
        background-color: #1e1e1e;
        border-bottom: 1px solid #333;
        padding: 8px;
        font-size: 12px;
        white-space: nowrap;
        transition: background-color 0.2s;
    }
    .stDataFrame tbody tr:hover td {
        background-color: #2d2d2d;
    }
    .stDataFrame tbody tr:nth-child(even) td {
        background-color: #2a2a2a; /* Subtle alternating rows */
    }
    .stDataFrame tbody tr:nth-child(even):hover td {
        background-color: #333;
    }
    /* Responsive table: Horizontal scroll on small screens */
    @media (max-width: 768px) {
        .stDataFrame {
            overflow-x: auto;
            display: block;
            white-space: nowrap;
        }
        .stDataFrame thead tr th,
        .stDataFrame tbody tr td {
            font-size: 10px;
            padding: 6px 4px;
        }
        .premium-card {
            padding: 1rem;
        }
    }
    @media (max-width: 480px) {
        .stDataFrame thead tr th,
        .stDataFrame tbody tr td {
            font-size: 9px;
            padding: 4px 2px;
        }
    }
    /* Conditional coloring for pollution levels */
    .stDataFrame .high-pollution {
        background-color: #ff4444 !important;
        color: #ffffff !important;
    }
    .stDataFrame .medium-pollution {
        background-color: #ffaa00 !important;
        color: #000000 !important;
    }
    .premium-card {
        background: #1e1e1e; /* Dark background for cards */
        border-radius: 12px;
        padding: 1rem; /* Reduced padding for compactness */
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        border: 1px solid #333;
        color: #e0e0e0; /* Light text for cards */
        margin-bottom: 1rem;
        overflow-x: auto;
    }
    .premium-header {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        color: #ffffff;
        padding: 1rem;
        border-radius: 12px;
        text-align: center;
        font-weight: bold;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        width: 100%; /* Full width */
        margin-bottom: 1rem;
    }
    .premium-header h1, .premium-header p {
        color: white !important;
        margin: 0;
        padding: 0 1rem; /* Add horizontal padding for better fit */
    }
    .sidebar .sidebar-content {
        background: #1e1e1e; /* Dark sidebar background */
        color: #e0e0e0;
    }
    .stSidebar > div > div > div {
        color: #e0e0e0;
    }
    .stSelectbox, .stMultiselect, .stSlider, .stCheckbox {
        background-color: #2d2d2d;
        color: #e0e0e0;
        border: 1px solid #444;
        border-radius: 6px;
    }
    .stSelectbox > div > div, .stMultiselect > div > div {
        color: #e0e0e0;
    }
    /* Plotly text readability - Light on Dark */
    .modebar {
        font-family: 'Segoe UI', sans-serif;
        color: #e0e0e0;
        background: rgba(0,0,0,0.3);
    }
    /* Attractive corner timestamp */
    .corner-timestamp {
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4);
        z-index: 1000;
        text-align: center;
        min-width: 180px;
    }
    /* Gauge chart styling */
    .gauge-container {
        text-align: center;
    }
    /* Tab styling for better organization */
    .stTabs [data-baseweb="tab-list"] {
        background: #2d2d2d;
        border-radius: 8px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background: #1e1e1e;
        color: #e0e0e0;
        border: none;
        border-radius: 6px;
        margin: 2px;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: #4f46e5;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: #4f46e5;
        color: white;
    }
    /* Responsive columns for small screens */
    @media (max-width: 768px) {
        [data-testid="column"]:nth-child(1) {
            width: 100% !important;
        }
        [data-testid="column"]:nth-child(2),
        [data-testid="column"]:nth-child(3),
        [data-testid="column"]:nth-child(4),
        [data-testid="column"]:nth-child(5) {
            width: 100% !important;
            margin-top: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# FILE PATHS (YOUR FILES)
# ---------------------------------------------------
SCALER_PATH = "scaler_final.pkl"
PCA_PATH = "pca_final.pkl"
KMEANS_PATH = "kmeans_final.pkl"

HIST_CSV = "delhi_pollution_weather_merged.csv"

# Your WAQI token
WAQI_TOKEN = "fb13edde6f8dfd9427eecafa1c3313ac4559d9ca"

# WAQI OFFICIAL STATION IDs with lat/lon (STABLE)
STATIONS = {
    "Anand Vihar": {"id": 1437, "lat": 28.6507, "lon": 77.3150},
    "Mandir Marg": {"id": 1440, "lat": 28.6330, "lon": 77.2000},
    "Shadipur": {"id": 1452, "lat": 28.6510, "lon": 77.1620},
    "Rohini": {"id": 1442, "lat": 28.7490, "lon": 77.0560},
    "Mundka": {"id": 1455, "lat": 28.6805, "lon": 77.0305},
    "Dwarka": {"id": 1456, "lat": 28.5921, "lon": 77.0460},
    "IHBAS - Dilshad Garden": {"id": 10737, "lat": 28.6726, "lon": 77.3150},
    "Major Dhyan Chand Stadium": {"id": 1445, "lat": 28.6125, "lon": 77.2373}
}

FEATURES = ["co", "no2", "o3", "pm10", "pm25", "so2"]

# ---------------------------------------------------
# LOAD MODEL
# ---------------------------------------------------
@st.cache_resource
def load_models():
    scaler = joblib.load(SCALER_PATH)
    pca = joblib.load(PCA_PATH)
    kmeans = joblib.load(KMEANS_PATH)
    return scaler, pca, kmeans

scaler, pca, kmeans = load_models()

# ---------------------------------------------------
# SAFE PARSING OF WAQI VALUES
# ---------------------------------------------------
def safe_value(iaqi, field):
    try:
        raw = iaqi.get(field)

        # Missing field
        if raw is None:
            return np.nan

        # dict with "v"
        if isinstance(raw, dict):
            raw = raw.get("v", np.nan)

        # still dict → corrupt
        if isinstance(raw, dict):
            return np.nan

        # convert to float
        return float(raw)

    except:
        return np.nan

# ---------------------------------------------------
# FETCH WAQI STATION
# ---------------------------------------------------
def fetch_waqi_by_id(station_id):
    url = f"https://api.waqi.info/feed/@{station_id}/?token={WAQI_TOKEN}"
    try:
        res = requests.get(url, timeout=7).json()
    except:
        return None

    if res.get("status") != "ok":
        return None

    iaqi = res["data"].get("iaqi", {})

    # Convert IAQI → approx raw µg/m³ scale
    return {
        "co": safe_value(iaqi, "co") * 1.15,
        "no2": safe_value(iaqi, "no2") * 1.88,
        "o3": safe_value(iaqi, "o3") * 2.0,
        "pm10": safe_value(iaqi, "pm10") * 1.2,
        "pm25": safe_value(iaqi, "pm25") * 1.1,
        "so2": safe_value(iaqi, "so2") * 2.62,
    }

# ---------------------------------------------------
# CLUSTER -> SOURCE LABEL
# ---------------------------------------------------
def map_source(c):
    mapping = {
        0: "Heavy Mixed Sources (Industrial + Traffic + Dust)",
        1: "Low Pollution / Background Air",
        2: "Photochemical Smog (High O₃ + PM)"
    }
    return mapping.get(int(c), "Unknown")

# ---------------------------------------------------
# FETCH LIVE DATA FOR ALL STATIONS
# ---------------------------------------------------
records = []
errors = []
for name, station in STATIONS.items():
    rec = fetch_waqi_by_id(station["id"])
    if rec:
        rec["location"] = name
        records.append(rec)
    else:
        errors.append(name)

if len(records) == 0:
    st.error("Could not fetch ANY WAQI live data. Check API token or internet.")
    st.stop()

df_live = pd.DataFrame(records)

# ---------------------------------------------------
# HANDLE MISSING VALUES USING HISTORICAL MEDIAN
# ---------------------------------------------------
hist = pd.read_csv(HIST_CSV)
hist_median = hist[FEATURES].median()

df_live[FEATURES] = df_live[FEATURES].fillna(hist_median)

# ---------------------------------------------------
# MODEL INFERENCE (scale → pca → cluster)
# ---------------------------------------------------
scaled = scaler.transform(df_live[FEATURES])
pca_features = pca.transform(scaled)
clusters = kmeans.predict(pca_features)

df_live["cluster"] = clusters
df_live["source"] = df_live["cluster"].apply(map_source)

# Pollution Index
df_live["pollution_index"] = (
    0.5 * df_live["pm25"] +
    0.3 * df_live["pm10"] +
    0.2 * df_live["no2"]
)

# ---------------------------------------------------
# SIDEBAR CONTROLS (Premium Selection Menus)
# ---------------------------------------------------
st.sidebar.title("⚙️ Dashboard Controls")
st.sidebar.markdown("---")

selected_stations = st.sidebar.multiselect(
    "Select Stations",
    options=list(STATIONS.keys()),
    default=list(STATIONS.keys()),
    help="Choose stations to analyze and visualize."
)

selected_pollutants = st.sidebar.multiselect(
    "Focus Pollutants",
    options=FEATURES,
    default=["pm25", "pm10", "no2"],
    help="Select key pollutants for detailed views."
)

show_forecast = st.sidebar.checkbox(
    "Enable 24h Forecast",
    value=True,
    help="Toggle diurnal pattern-based forecast."
)

pollution_threshold = st.sidebar.slider(
    "Hotspot Threshold (PI)",
    min_value=50.0,
    max_value=300.0,
    value=100.0,
    step=10.0,
    help="Define what counts as a hotspot."
)

# New: Theme selector
theme = st.sidebar.selectbox("Theme", ["Dark", "Light"], index=0)

# New: Auto-refresh
auto_refresh = st.sidebar.checkbox("Auto-refresh every 5 min", value=False)

st.sidebar.markdown("---")
st.sidebar.info("👆 Adjust controls to customize your view.")

# Filter data based on selections
df_filtered = df_live[df_live["location"].isin(selected_stations)].copy()

if df_filtered.empty:
    st.warning("No data available for selected stations. Please select different stations.")
    st.stop()

# ---------------------------------------------------
# PREMIUM HEADER - Full Width
# ---------------------------------------------------
header_container = st.container()
with header_container:
    st.markdown(
        '<div class="premium-header"><h1>🌤️ Delhi Pollution Dashboard</h1><p>Live WAQI Insights • AI-Powered Source Classification</p></div>',
        unsafe_allow_html=True
    )

# Attractive Corner Timestamp
now = datetime.datetime.now()
formatted_date = now.strftime("%B %d, %Y")
formatted_time = now.strftime("%H:%M:%S %Z")
st.markdown(f"""
<div class="corner-timestamp">
    <div><strong>📅 {formatted_date}</strong></div>
    <div>🕐 {formatted_time}</div>
</div>
""", unsafe_allow_html=True)

# New: Refresh button
if st.button("🔄 Refresh Data", type="primary"):
    st.rerun()

# ---------------------------------------------------
# MAIN CONTENT ORGANIZATION WITH TABS FOR BETTER LAYOUT
# ---------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🗺️ Maps & Trends", "🔥 Alerts & Hotspots", "⏳ Forecast & Export"])

with tab1:
    # KEY METRICS (Premium Cards) - Now 4 columns for better fit
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)

    avg_pi = df_filtered["pollution_index"].mean()
    max_pi = df_filtered["pollution_index"].max()
    num_stations = len(df_filtered)
    dominant_source = df_filtered["source"].mode().iloc[0] if not df_filtered.empty else "N/A"

    with col1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.metric("Avg Pollution Index", f"{round(avg_pi, 1)}", delta=None)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.metric("Max Pollution Index", f"{round(max_pi, 1)}", delta=None)
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.metric("Active Stations", num_stations, delta=None)
        st.markdown('</div>', unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.metric("Dominant Source", dominant_source, delta=None)
        st.markdown('</div>', unsafe_allow_html=True)

    # Separate Overall AQI Gauge Section
    st.markdown("---")
    st.markdown("## 📊 Overall Air Quality Index")
    overall_aqi = avg_pi  # Simplified AQI as PI
    aqi_categories = {0: "Good", 50: "Moderate", 100: "Unhealthy for Sensitive Groups", 150: "Unhealthy", 200: "Very Unhealthy", 300: "Hazardous"}
    aqi_color = "#00ff00" if overall_aqi < 50 else "#ffff00" if overall_aqi < 100 else "#ff7f00" if overall_aqi < 150 else "#ff0000"

    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = overall_aqi,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Overall AQI"},
        delta = {'reference': 100},
        gauge = {
            'axis': {'range': [None, 300]},
            'bar': {'color': aqi_color},
            'steps': [
                {'range': [0, 50], 'color': "#00ff00"},
                {'range': [50, 100], 'color': "#ffff00"},
                {'range': [100, 150], 'color': "#ff7f00"},
                {'range': [150, 200], 'color': "#ff0000"},
                {'range': [200, 300], 'color': "#800080"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 150
            }
        }
    ))
    fig_gauge.update_layout(font=dict(size=12, color="#e0e0e0"), paper_bgcolor='#1e1e1e', plot_bgcolor='#1e1e1e')

    st.markdown('<div class="premium-card gauge-container">', unsafe_allow_html=True)
    st.plotly_chart(fig_gauge, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # SOURCE DISTRIBUTION - TABLE (Separate Section)
    st.markdown("---")
    st.markdown("## 📊 Pollution Source Intelligence")
    source_percent = (
        df_filtered["source"].value_counts(normalize=True).mul(100).reset_index()
    )
    source_percent.columns = ["source", "percent"]

    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.dataframe(source_percent.style.format({"percent": "{:.1f}%"}), use_container_width=True, height=150, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # SOURCE DISTRIBUTION - PIE CHART (Separate Section)
    st.markdown("---")
    st.markdown("## 🥧 Pollution Source Breakdown")

    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig_pie = px.pie(
        source_percent,
        names="source",
        values="percent",
        title="Source Breakdown (%)",
        color_discrete_sequence=px.colors.qualitative.Set3  # More colorful palette
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label", pull=0.05)
    fig_pie.update_layout(
        showlegend=True, 
        font=dict(size=12, color="#e0e0e0"),
        plot_bgcolor='#1e1e1e',  # Dark plot background
        paper_bgcolor='#1e1e1e',  # Dark paper background
        legend=dict(bgcolor='rgba(0,0,0,0.2)')
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # New: Correlation Heatmap
    st.markdown("---")
    st.markdown("## 🔗 Pollutant Correlations")
    corr = df_filtered[FEATURES].corr()
    fig_heatmap = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="RdBu_r"
    )
    fig_heatmap.update_layout(
        plot_bgcolor='#1e1e1e',
        paper_bgcolor='#1e1e1e',
        font=dict(color="#e0e0e0")
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

with tab2:
    # New: Interactive Map of Stations
    st.markdown("## 🗺️ Station Locations & Pollution Heatmap")

    df_map = df_filtered.copy()
    df_map['lat'] = df_map['location'].map(lambda x: STATIONS[x]['lat'])
    df_map['lon'] = df_map['location'].map(lambda x: STATIONS[x]['lon'])

    fig_map = px.scatter_mapbox(
        df_map,
        lat="lat",
        lon="lon",
        size="pollution_index",
        color="pollution_index",
        hover_name="location",
        hover_data=["pm25", "source"],
        color_continuous_scale=px.colors.sequential.Reds,
        size_max=20,
        zoom=10,
        mapbox_style="open-street-map"
    )
    fig_map.update_layout(
        plot_bgcolor='#1e1e1e',
        paper_bgcolor='#1e1e1e',
        font=dict(color="#e0e0e0")
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # POLLUTANT TRENDS (Selected Pollutants Line Chart)
    st.markdown("---")
    st.markdown("## 📈 Pollutant Trends Across Stations")

    if selected_pollutants:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        fig_line = go.Figure()
        colors = px.colors.qualitative.Set3  # More colorful for lines
        for i, pol in enumerate(selected_pollutants):
            color = colors[i % len(colors)]
            fig_line.add_trace(go.Scatter(
                x=df_filtered["location"],
                y=df_filtered[pol],
                mode='lines+markers',
                name=pol.upper(),
                line=dict(width=2, color=color),
                marker=dict(size=6, color=color)
            ))
        fig_line.update_layout(
            title="Selected Pollutants by Station",
            xaxis_title="Stations",
            yaxis_title="Concentration (µg/m³)",
            hovermode='x unified',
            plot_bgcolor='#1e1e1e',  # Dark plot background
            paper_bgcolor='#1e1e1e',  # Dark paper background
            font=dict(size=12, color="#e0e0e0")
        )
        st.plotly_chart(fig_line, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    # HOTSPOTS & SAFE AREAS (Filtered & Threshold-Based)
    st.markdown("## 🔥 Hotspots & 🟢 Safe Zones")

    hotspots = df_filtered[df_filtered["pollution_index"] > pollution_threshold].sort_values("pollution_index", ascending=False)
    safe = df_filtered[df_filtered["pollution_index"] <= pollution_threshold]

    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("🔥 Hotspots (PI > {:.0f})".format(pollution_threshold))
        if hotspots.empty:
            st.info("No hotspots detected.")
        else:
            display_cols = ["location", "pm25", "pm10", "pollution_index", "source"]
            # Enhance table with conditional styling (row-based)
            def highlight_high_pollution_rows(row):
                pi = row['pollution_index']
                if pi > pollution_threshold:
                    return ['background-color: #ff4444; color: white'] * len(row)
                elif pi > 100:
                    return ['background-color: #ffaa00; color: black'] * len(row)
                else:
                    return [''] * len(row)
            numeric_format = {c: '{:.1f}' for c in ['pm25', 'pm10', 'pollution_index']}
            styled_hotspots = hotspots[display_cols].style.apply(highlight_high_pollution_rows, axis=1).format(numeric_format)
            st.dataframe(styled_hotspots, use_container_width=True, height=250, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("🟢 Safe Zones (PI ≤ {:.0f})".format(pollution_threshold))
        if safe.empty:
            st.warning("No safe zones right now.")
        else:
            display_cols = ["location", "pm25", "pm10", "pollution_index", "source"]
            def highlight_safe_rows(row):
                pi = row['pollution_index']
                if pi < 50:
                    return ['background-color: #00ff00; color: black'] * len(row)
                return [''] * len(row)
            numeric_format = {c: '{:.1f}' for c in ['pm25', 'pm10', 'pollution_index']}
            styled_safe = safe[display_cols].style.apply(highlight_safe_rows, axis=1).format(numeric_format)
            st.dataframe(styled_safe, use_container_width=True, height=250, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # New: Alerts Section
    st.markdown("---")
    st.markdown("## 🚨 Pollution Alerts")
    alerts = []
    for _, row in hotspots.iterrows():
        if row["pollution_index"] > 150:
            alerts.append(f"⚠️ High pollution at {row['location']}: PI = {row['pollution_index']:.1f} ({row['source']})")
    if alerts:
        for alert in alerts[:5]:  # Top 5 alerts
            st.error(alert)
    else:
        st.success("No critical alerts at this time.")

with tab4:
    # FORECAST (Conditional Tabs for Selected Stations)
    if show_forecast:
        st.markdown("## ⏳ 24-Hour Diurnal Forecast")

        # Prepare diurnal profile
        hist["timestamp"] = pd.to_datetime(hist["timestamp"], errors="coerce")
        hist = hist.dropna(subset=["timestamp"])
        hist["hour"] = hist["timestamp"].dt.hour

        diurnal = (
            hist.groupby("hour")[["pm25", "pm10"]].mean() / hist[["pm25", "pm10"]].mean()
        ).fillna(1.0)

        # Use tabs only if <=4 stations selected for premium feel; else single select
        if len(selected_stations) <= 4:
            forecast_tabs = st.tabs(selected_stations)
            for i, loc in enumerate(selected_stations):
                with forecast_tabs[i]:
                    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                    station_data = df_filtered[df_filtered["location"] == loc]

                    if station_data.empty:
                        st.warning(f"No data for {loc}.")
                        continue

                    pm25_now = float(station_data.iloc[0]["pm25"])
                    pm10_now = float(station_data.iloc[0]["pm10"])
                    no2_avg = df_filtered["no2"].mean()

                    forecast = pd.DataFrame({
                        "hour": range(24),
                        "pm25": pm25_now * diurnal["pm25"].values,
                        "pm10": pm10_now * diurnal["pm10"].values
                    })

                    forecast["pollution_index"] = (
                        0.5 * forecast["pm25"] +
                        0.3 * forecast["pm10"] +
                        0.2 * no2_avg
                    )

                    fig_f = px.line(
                        forecast,
                        x="hour",
                        y=["pm25", "pm10", "pollution_index"],
                        title=f"Forecast for {loc}",
                        color_discrete_sequence=px.colors.qualitative.Set3  # More colorful palette
                    )
                    fig_f.update_xaxes(title="Hour of Day")
                    fig_f.update_yaxes(title="Index / µg/m³")
                    fig_f.update_layout(
                        plot_bgcolor='#1e1e1e',  # Dark plot background
                        paper_bgcolor='#1e1e1e',  # Dark paper background
                        font=dict(size=12, color="#e0e0e0")
                    )
                    st.plotly_chart(fig_f, use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            selected_forecast_station = st.selectbox(
                "Select Station for Forecast",
                options=selected_stations,
                index=0
            )
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            station_data = df_filtered[df_filtered["location"] == selected_forecast_station]

            if not station_data.empty:
                pm25_now = float(station_data.iloc[0]["pm25"])
                pm10_now = float(station_data.iloc[0]["pm10"])
                no2_avg = df_filtered["no2"].mean()

                forecast = pd.DataFrame({
                    "hour": range(24),
                    "pm25": pm25_now * diurnal["pm25"].values,
                    "pm10": pm10_now * diurnal["pm10"].values
                })

                forecast["pollution_index"] = (
                    0.5 * forecast["pm25"] +
                    0.3 * forecast["pm10"] +
                    0.2 * no2_avg
                )

                fig_f = px.line(
                    forecast,
                    x="hour",
                    y=["pm25", "pm10", "pollution_index"],
                    title=f"24-Hour Forecast — {selected_forecast_station}",
                    color_discrete_sequence=px.colors.qualitative.Set3  # More colorful palette
                )
                fig_f.update_xaxes(title="Hour of Day")
                fig_f.update_yaxes(title="Index / µg/m³")
                fig_f.update_layout(
                    plot_bgcolor='#1e1e1e',  # Dark plot background
                    paper_bgcolor='#1e1e1e',  # Dark paper background
                    font=dict(size=12, color="#e0e0e0")
                )
                st.plotly_chart(fig_f, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # ---------------------------------------------------
    # DOWNLOAD & FOOTER
    # ---------------------------------------------------
    st.markdown("---")
    st.markdown("## 💾 Export Data")
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Filtered CSV",
        data=csv,
        file_name="delhi_premium_pollution_data.csv",
        mime="text/csv"
    )

    # New: JSON export
    json_data = df_filtered.to_json(orient="records")
    st.download_button(
        label="Download JSON",
        data=json_data,
        file_name="delhi_pollution.json",
        mime="application/json"
    )

    st.markdown("---")
    st.caption("Powered by WAQI API • ML Models: PCA + KMeans | Premium Edition © 2025")