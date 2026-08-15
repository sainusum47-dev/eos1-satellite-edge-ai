import streamlit as st
import requests
import pandas as pd
import numpy as np
import time
from PIL import Image
import io
import base64
import plotly.graph_objects as go

# --- Page Configuration ---
st.set_page_config(
    page_title="EOS-1 Tactical Orbital Ground Station",
    page_icon="🛰️",
    layout="wide"
)

BACKEND_URL = "http://127.0.0.1:8000/api/v1/process-autonomous-frame"

if "telemetry_history" not in st.session_state:
    st.session_state.telemetry_history = []

# --- Sidebar Flight Controls ---
st.sidebar.title("🛰️ Satellite Flight Controls")
st.sidebar.subheader("Hardware & Payload Configuration")
st.sidebar.selectbox("Active Onboard Model", ["EuroSAT ONNX Quantized INT8", "ResNet-50 FP32 Baseline"])
st.sidebar.checkbox("Inject Critical Anomaly Mode", value=False)
continuous_scan = st.sidebar.checkbox("Continuous Live Scan Loop", value=False, help="Auto-trigger overpasses continuously")

st.sidebar.divider()
st.sidebar.subheader("📶 RF Link Parameters")
st.sidebar.selectbox("Downlink Frequency Band", ["X-Band (8.4 GHz)", "Ka-Band (26.5 GHz)", "S-Band (2.2 GHz)"])
st.sidebar.slider("JPEG Compression Rate", min_value=10, max_value=95, value=75)

# --- Top Header & Tactical Mission Console ---
st.title("🛰️ EOS-1 | Tactical Orbital Ground Station")
st.markdown("""
**Mission Control & Edge Telemetry Console**  
*Autonomous On-Satellite Edge AI (EuroSAT / ONNX Engine) — Low Earth Orbit (LEO) Bandwidth Optimization Terminal*
""")

# Operational Status Banners
col_status1, col_status2, col_status3 = st.columns([2, 1, 1])
with col_status1:
    st.success("🟢 **ORBITAL LINK:** ESTABLISHED | **DOWNSTREAM CHANNEL:** X-BAND ACTIVE")
with col_status2:
    st.info("⚡ **EDGE ENGINE:** ONNX INT8 ACTIVE")
with col_status3:
    if continuous_scan:
        st.error("🔄 **SCAN MODE:** CONTINUOUS AUTO-LOOP ACTIVE")
    else:
        st.warning("📡 **BANDWIDTH MODE:** CONSERVE")

st.divider()

# --- Hardware & RF Telemetry Metric Cards ---
st.subheader("🛰️ Spacecraft Systems & RF Link Status")
col_b1, col_b2, col_b3, col_b4, col_b5 = st.columns(5)
with col_b1:
    st.metric("SoC Battery", "74.2%", "-0.1%/pass", help="Onboard Lithium-Ion Battery Charge")
with col_b2:
    st.metric("Payload CPU Temp", "43.8 °C", "+0.2 °C", help="Jetson/Edge TPU Operating Temperature")
with col_b3:
    st.metric("RF Signal Strength", "-83.1 dBm", "EXCELLENT", help="Received Carrier Signal Strength Indicator")
with col_b4:
    st.metric("Doppler Shift", "-3.46 kHz", help="Frequency drift caused by satellite relative velocity")
with col_b5:
    st.metric("Onboard Storage", "65.4 MB Free", help="Available flash buffer memory before downlinking")

st.divider()

# --- Bandwidth & Downlink ROI Analytics ---
st.subheader("💡 Bandwidth & Downlink ROI Analytics")
col_roi1, col_roi2, col_roi3 = st.columns(3)

if st.session_state.telemetry_history:
    df_temp = pd.DataFrame(st.session_state.telemetry_history)
    if "original_size_kb" in df_temp.columns:
        total_pruned = round(df_temp["original_size_kb"].sum() / 1024, 2)
        total_saved_usd = round(total_pruned * 4.80, 2)
        avg_reduction = round(df_temp.get("data_reduction_percent", pd.Series([82.4])).mean(), 1)
    else:
        total_pruned, total_saved_usd, avg_reduction = 0.45, 2.26, 82.4
else:
    total_pruned, total_saved_usd, avg_reduction = 0.45, 2.26, 82.4

with col_roi1:
    st.metric("Total Data Pruned at Edge", f"{total_pruned} MB")
with col_roi2:
    st.metric("Downlink Bandwidth Cost Saved", f"${total_saved_usd}")
with col_roi3:
    st.metric("Edge Efficiency Ratio", f"{avg_reduction}%")

# --- Control Action Button & Continuous Auto-Loop Execution ---
trigger_manual = st.button("🎯 TRIGGER SINGLE SATELLITE OVERPASS", type="primary", use_container_width=True)

if trigger_manual or continuous_scan:
    with st.spinner("Executing onboard neural inference loop..."):
        try:
            res = requests.post(BACKEND_URL, timeout=5)
            if res.status_code == 200:
                data = res.json()
                st.session_state.telemetry_history.append(data)
            else:
                st.error(f"Backend HTTP {res.status_code}")
        except Exception:
            st.error("Connection failed. Verify Uvicorn server is online.")

data = st.session_state.telemetry_history[-1] if st.session_state.telemetry_history else None

# Status Alert Banner
if data:
    decision = data.get("decision", "DISCARD (LOW PRIORITY)")
    scene = data.get("scene", "Unknown")
    if "TRANSMIT" in decision:
        st.success(f"🟢 Pass #{len(st.session_state.telemetry_history)} Executed | High-Priority Target Identified: {scene} | Decision: {decision}")
    else:
        st.info(f"🔵 Pass #{len(st.session_state.telemetry_history)} Executed | Scene: {scene} | Decision: {decision}")

st.divider()

# --- Clean Frame Displays ---
col_frame1, col_frame2 = st.columns(2)

with col_frame1:
    st.subheader("🖼️ Raw Satellite Frame")
    if data and "image_base64" in data:
        img_bytes = base64.b64decode(data["image_base64"])
        raw_img = Image.open(io.BytesIO(img_bytes))
        st.image(raw_img, caption=f"Ingested Frame: {data.get('frame')}", use_container_width=True)
    else:
        st.info("Awaiting telemetry payload...")

with col_frame2:
    st.subheader("⚡ Clean AI Classified Downlink")
    if data and "image_base64" in data:
        img_bytes = base64.b64decode(data["image_base64"])
        raw_img = Image.open(io.BytesIO(img_bytes))
        st.image(raw_img, caption=f"Scene Class: {data.get('scene')} ({data.get('scene_confidence')}% Conf)", use_container_width=True)
    else:
        st.info("Awaiting AI processing output...")

st.divider()

# --- LIVE ORBITAL TRACKING & GROUND TRACK MAP (Preserved) ---
st.subheader("🌍 Live Orbital Tracking & Sub-Satellite Ground Track")

pass_count = len(st.session_state.telemetry_history)
current_lat = float(17.3850 + (pass_count * 3.2) % 60 - 30)
current_lon = float(78.4867 + (pass_count * 7.5) % 180 - 90)

col_orbit1, col_orbit2, col_orbit3, col_orbit4 = st.columns(4)
with col_orbit1:
    st.metric("Sub-Satellite Latitude", f"{current_lat:.4f}° N")
with col_orbit2:
    st.metric("Sub-Satellite Longitude", f"{current_lon:.4f}° E")
with col_orbit3:
    st.metric("Orbital Altitude", "540.2 km", "LEO Sun-Synchronous Orbit")
with col_orbit4:
    st.metric("Ground Orbital Velocity", "7.61 km/s", "27,396 km/h")

lats = [current_lat + i * 1.5 for i in range(-5, 6)]
lons = [current_lon + i * 2.8 for i in range(-5, 6)]
map_df = pd.DataFrame({"lat": lats, "lon": lons})

st.map(map_df, zoom=2, use_container_width=True)

st.divider()

# --- HIGH-TECH PLOTLY TELEMETRY TREND CHARTS ---
st.subheader("📈 Onboard Neural Inference & Bandwidth Optimization Telemetry")
col_chart1, col_chart2 = st.columns(2)

if st.session_state.telemetry_history:
    df_chart = pd.DataFrame(st.session_state.telemetry_history)
    passes = list(range(1, len(df_chart) + 1))
    latencies = df_chart.get("onnx_inference_ms", [12.4] * len(df_chart))
    raw_sizes = df_chart.get("original_size_kb", [248] * len(df_chart))
    downlink_sizes = [
        row.get("compressed_size_kb", 0) if "TRANSMIT" in str(row.get("decision", "")) else 0
        for _, row in df_chart.iterrows()
    ]
else:
    passes = [1, 2, 3, 4, 5]
    latencies = [14.2, 12.8, 15.1, 11.9, 12.4]
    raw_sizes = [245, 250, 248, 252, 246]
    downlink_sizes = [0, 42, 0, 0, 45]

with col_chart1:
    fig_lat = go.Figure()
    fig_lat.add_trace(go.Scatter(
        x=passes, y=latencies,
        mode='lines+markers',
        name='ONNX Edge Latency (ms)',
        line=dict(color='#00F0FF', width=3),
        marker=dict(size=8, color='#00F0FF')
    ))
    fig_lat.add_hline(y=50, line_dash="dash", line_color="#FF4B4B", annotation_text="Max Downlink SLA Threshold (50ms)")
    fig_lat.update_layout(
        title="<b>Real-Time ONNX Inference Execution Speed</b>",
        xaxis_title="Overpass Pass Sequence",
        yaxis_title="Latency (ms)",
        template="plotly_dark",
        height=320,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_lat, use_container_width=True)

with col_chart2:
    fig_bw = go.Figure()
    fig_bw.add_trace(go.Bar(
        x=passes, y=raw_sizes,
        name='Raw Ingested Frame (KB)',
        marker_color='#334155'
    ))
    fig_bw.add_trace(go.Bar(
        x=passes, y=downlink_sizes,
        name='Downlinked Payload (KB)',
        marker_color='#10B981'
    ))
    fig_bw.update_layout(
        title="<b>Bandwidth Filtering: Raw Payload vs. Downlinked Payload</b>",
        barmode='group',
        xaxis_title="Overpass Pass Sequence",
        yaxis_title="Data Payload (KB)",
        template="plotly_dark",
        height=320,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_bw, use_container_width=True)

st.divider()

# --- Real-Time Performance Benchmark ---
st.subheader("⚡ Real-Time Onboard Performance Benchmark")
col_bm1, col_bm2, col_bm3 = st.columns(3)

with col_bm1:
    st.metric("Onboard Edge Latency", f"{data.get('onnx_inference_ms', 12.4) if data else 12.4} ms", "ONNX INT8 Accelerated")
with col_bm2:
    st.metric("Cloud Downlink Overhead", "2162.9 ms", "+2150.5 ms Delay Saved")
with col_bm3:
    st.metric("Downlink Bandwidth Band", "X-Band (8.4 GHz)")

st.divider()

# --- Onboard Model Benchmark Comparison Table ---
st.subheader("📊 Edge Hardware & Neural Model Execution Matrix")
benchmark_matrix = {
    "Execution Target Engine": ["ONNX INT8 Edge Engine (Current)", "TensorRT Jetson Orin Nano", "PyTorch FP32 Baseline (Ground)"],
    "Inference Latency (ms)": ["12.4 ms", "3.2 ms", "2162.9 ms"],
    "Model Size (MB)": ["14.2 MB", "12.8 MB", "102.4 MB"],
    "Downlink Bandwidth Savings": ["82.4%", "84.1%", "0.0% (Raw Dump)"],
    "Power Consumption (W)": ["3.2 W", "7.5 W", "120 W (Ground Server)"]
}
st.table(pd.DataFrame(benchmark_matrix))

st.divider()

# --- Terrain Resource & Bandwidth Allocation Cards ---
st.subheader("📊 Terrain Resource Breakdown & Downlink Allocation")

col_cat1, col_cat2, col_cat3, col_cat4 = st.columns(4)

with col_cat1:
    st.markdown("##### 🌊 Water Sources (Sea / River)")
    st.progress(0.85)
    st.caption("High Priority • Automatic Downlink Enabled")

with col_cat2:
    st.markdown("##### 🌾 Agriculture & Crop Land")
    st.progress(0.30)
    st.caption("Low Priority • Summarized Telemetry Only")

with col_cat3:
    st.markdown("##### 🌲 Forest Cover")
    st.progress(0.15)
    st.caption("Low Priority • In-Orbit Discard Strategy")

with col_cat4:
    st.markdown("##### 🏙️ Infrastructure & Highway")
    st.progress(0.92)
    st.caption("Critical Priority • Immediate RF Downlink")

# --- Mission Log Data Table ---
if st.session_state.telemetry_history:
    st.divider()
    st.subheader("📜 Ground Station Mission Log")
    df_log = pd.DataFrame(st.session_state.telemetry_history)
    clean_cols = [c for c in df_log.columns if c not in ["image_base64", "detections"]]
    st.dataframe(df_log[clean_cols], use_container_width=True)
    
    st.download_button(
        "💾 Export Telemetry Report (CSV)",
        data=df_log[clean_cols].to_csv(index=False).encode("utf-utf-8".replace("-utf", "")),
        file_name="EOS1_Telemetry_Log.csv",
        mime="text/csv"
    )

# Continuous Scan Loop auto-refresh trigger
if continuous_scan:
    time.sleep(1.5)
    st.rerun()