import streamlit as st
import requests
import base64
import pandas as pd
import numpy as np
import time
from PIL import Image
import io

st.set_page_config(
    page_title="EOS-1 — Earth Observation Ground Station",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

SATELLITE_API_URL = "http://127.0.0.1:8000"

# --- SESSION STATE INITIALIZATION ---
if "mission_history" not in st.session_state:
    st.session_state.mission_history = []
if "battery_pct" not in st.session_state:
    st.session_state.battery_pct = 94.0
if "cpu_temp" not in st.session_state:
    st.session_state.cpu_temp = 38.5
if "storage_used_mb" not in st.session_state:
    st.session_state.storage_used_mb = 120.5

# --- SIDEBAR: FLIGHT COMMAND PANEL ---
st.sidebar.title("🎛️ Flight Command Panel")
st.sidebar.markdown("---")

st.sidebar.subheader("🔄 Live Scanning Mode")
live_mode = st.sidebar.toggle("Enable Live Orbit Scan (3s Loop)", value=False)

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Downlink Parameters")
jpeg_quality = st.sidebar.slider("JPEG Compression Quality", 10, 95, 65, step=5)
force_downlink = st.sidebar.checkbox("🚨 Emergency Manual Downlink Override", value=False)

st.sidebar.markdown("---")
if st.sidebar.button("🗑️ Clear Session Telemetry"):
    st.session_state.mission_history = []
    st.session_state.battery_pct = 94.0
    st.session_state.cpu_temp = 38.5
    st.session_state.storage_used_mb = 120.5
    st.rerun()

# --- MAIN HEADER ---
st.title("🛰️ EOS-1 — Earth Observation Ground Station")
st.caption("Real-Time Onboard Edge AI Payload Processing & Satellite Subsystem Control Center")

if live_mode:
    st.markdown("### 🔴 **LIVE SATELLITE OVERPASS SCANNING ACTIVE**")

st.divider()

# --- SATELLITE LINK & SUBSYSTEM GAUGES ---
st.subheader("📡 Satellite Link & Subsystem Hardware Status")

try:
    health_resp = requests.get(f"{SATELLITE_API_URL}/health", timeout=3)
    if health_resp.status_code == 200:
        health_data = health_resp.json()
        st.success("🟢 SATELLITE LINK : CONNECTED (Low Earth Orbit — 520 km Altitude)")
        
        # Subsystem Metrics Row
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("🔋 Solar Battery", f"{round(st.session_state.battery_pct, 1)}%", delta="-0.3% / pass")
        b2.metric("🌡️ Onboard CPU Temp", f"{round(st.session_state.cpu_temp, 1)} °C", delta="+0.4 °C" if st.session_state.cpu_temp > 40 else "NORMAL")
        b3.metric("💾 Orbital Storage", f"{round(st.session_state.storage_used_mb, 1)} MB", delta="32 GB Max")
        b4.metric("🛰️ Total Orbit Passes", len(st.session_state.mission_history))
    else:
        st.error("🔴 SATELLITE LINK : DEGRADED (Server error)")
except Exception:
    st.error("🔴 SATELLITE LINK : DISCONNECTED (Ensure satellite/server.py is running in Terminal 1)")

st.divider()

# --- HELPER FUNCTIONS ---
def sharpen_eurosat_image(image_bytes, target_size=(320, 320)):
    """Upscales small 64x64 EuroSAT images using Nearest Neighbor resampling for pixel-crisp display."""
    img = Image.open(io.BytesIO(image_bytes))
    return img.resize(target_size, Image.Resampling.NEAREST)

def generate_random_gps():
    """Generates realistic latitude/longitude coordinates for target plotting."""
    lat = np.random.uniform(10.0, 50.0)
    lon = np.random.uniform(-100.0, 40.0)
    return lat, lon

def execute_mission_pass():
    """Triggers flight computer execution and updates subsystem state."""
    try:
        response = requests.post(f"{SATELLITE_API_URL}/api/v1/autonomous-mission", timeout=15)
        if response.status_code == 200:
            data = response.json()
            
            # Apply override if manual downlink toggle active
            if force_downlink:
                data["decision"] = "TRANSMIT (OVERRIDE)"
                data["transmission_status"] = "MANUAL_OVERRIDE_DOWNLINK"
            
            # Simulated Hardware Subsystem Dynamics
            st.session_state.battery_pct = max(15.0, st.session_state.battery_pct - 0.3)
            st.session_state.cpu_temp = min(65.0, st.session_state.cpu_temp + 0.4)
            st.session_state.storage_used_mb += (data.get("original_size_kb", 0) / 1024.0)
            
            lat, lon = generate_random_gps()
            
            log_entry = {
                "Pass #": len(st.session_state.mission_history) + 1,
                "Timestamp": data.get("timestamp", "N/A"),
                "Frame": data.get("selected_frame", "N/A"),
                "Scene": data.get("scene", "N/A"),
                "Confidence": f"{data.get('scene_confidence', 0)}%",
                "Priority": data.get("priority", "N/A"),
                "Decision": data.get("decision", "N/A"),
                "Orig KB": data.get("original_size_kb", 0.0),
                "Downlink KB": data.get("compressed_size_kb", 0.0),
                "Saved %": data.get("data_reduction_percent", 0.0),
                "Latency ms": data.get("latency_ms", 0.0),
                "lat": lat,
                "lon": lon
            }
            st.session_state.mission_history.insert(0, log_entry)
            return data, lat, lon
    except Exception as e:
        st.error(f"Mission execution failed: {e}")
    return None, None, None

# --- MISSION CONTROL EXECUTION ---
st.subheader("🚀 Mission Control Center")

data = None
lat, lon = None, None

trigger_pass = st.button("🚀 TRIGGER SINGLE SATELLITE OVERPASS", use_container_width=True, type="primary")

if trigger_pass or live_mode:
    with st.spinner("Executing onboard AI pipeline..."):
        data, lat, lon = execute_mission_pass()

# DISPLAY DATA IF AVAILABLE
if data:
    # 🚨 EMERGENCY HAZARD WARNING BANNER
    if data.get("priority") == "HIGH" or data.get("decision") == "TRANSMIT":
        st.error(f"🚨 **HIGH PRIORITY TARGET DETECTED**: Category `{data['scene']}` — Downlink Approved by Flight Computer!")

    st.success(f"✅ Mission Execution Complete — Captured Frame: `{data['selected_frame']}`")
    
    # VISUAL PAYLOAD DISPLAY
    col_img1, col_img2, col_map = st.columns([1, 1, 1])
    
    with col_img1:
        st.markdown("##### 📸 Raw Orbit Frame (EuroSAT)")
        if data.get("original_image_b64"):
            orig_bytes = base64.b64decode(data["original_image_b64"])
            crisp_orig = sharpen_eurosat_image(orig_bytes)
            st.image(crisp_orig, caption=f"Frame: {data['selected_frame']}", width=280)
    
    with col_img2:
        st.markdown("##### 📡 Downlinked Frame / Annotations")
        if data.get("processed_payload_b64") and data["decision"] != "DISCARDED":
            proc_bytes = base64.b64decode(data["processed_payload_b64"])
            crisp_proc = sharpen_eurosat_image(proc_bytes)
            st.image(crisp_proc, caption=f"Status: {data['transmission_status']}", width=280)
        else:
            st.info("🚫 **DATA TRANSMISSION SUPPRESSED BY ONBOARD AI**\n\n"
                    "• **Decision:** `DISCARDED_IN_ORBIT`\n"
                    "• **Downlinked:** `0.00 KB` (100% Bandwidth Saved)\n"
                    "• **Reason:** Low Priority Surface Frame")
    
    with col_map:
        st.markdown("##### 🗺️ Orbital Target GPS Location")
        map_df = pd.DataFrame([{"lat": lat, "lon": lon}])
        st.map(map_df, zoom=3, use_container_width=True)

    st.divider()

    # METRICS & AI ANALYSIS
    st.subheader("🧠 Onboard Edge AI Metrics")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("EuroSAT Scene Class", data["scene"])
    m2.metric("Scene Confidence", f"{data['scene_confidence']}%")
    
    detections_str = ", ".join(data["detections"]) if data["detections"] else "None (Clear Surface)"
    m3.metric("YOLO Object Detections", detections_str)
    m4.metric("Onboard AI Latency", f"{data['latency_ms']} ms")

# --- ANALYTICS DASHBOARD & LOGS ---
if st.session_state.mission_history:
    st.divider()
    st.subheader("📊 Bandwidth Efficiency Summary & Analytics")
    
    df_history = pd.DataFrame(st.session_state.mission_history)
    
    # HIGHLIGHT KPI BANNER
    total_passes = len(df_history)
    total_orig = df_history["Orig KB"].sum()
    total_downlinked = df_history["Downlink KB"].sum()
    saved_kb = total_orig - total_downlinked
    efficiency_pct = round((saved_kb / total_orig) * 100, 1) if total_orig > 0 else 0
    discarded_count = len(df_history[df_history['Decision'] == 'DISCARDED'])
    
    k1, k2, k3 = st.columns(3)
    k1.metric("⚡ Total Bandwidth Efficiency", f"{efficiency_pct}% Saved")
    k2.metric("💾 Total Downlink Suppressed", f"{round(saved_kb, 2)} KB Saved")
    k3.metric("🎯 Orbital Frames Filtered", f"{discarded_count} / {total_passes} Discarded in Orbit")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.markdown("**Downlink Data Transmitted vs Raw Data Size (KB)**")
        chart_data = df_history[["Pass #", "Orig KB", "Downlink KB"]].set_index("Pass #")
        st.bar_chart(chart_data)
        
    with col_chart2:
        st.markdown("**Onboard AI Processing Latency Trend (ms)**")
        latency_data = df_history[["Pass #", "Latency ms"]].set_index("Pass #")
        st.line_chart(latency_data)

    st.divider()
    st.subheader("📋 Ground Station Orbital Telemetry Log")
    st.dataframe(df_history[["Pass #", "Timestamp", "Frame", "Scene", "Confidence", "Priority", "Decision", "Orig KB", "Downlink KB", "Saved %"]], use_container_width=True)

# LIVE MODE RERUN LOOP
if live_mode:
    time.sleep(3)
    st.rerun()