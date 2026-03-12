import streamlit as st
import requests
import pandas as pd
import numpy as np
import time

API_URL = 'https://cyber-ai-api.onrender.com/predict'

# 1. Page Configuration
st.set_page_config(page_title="CogniFlow Command Center", layout="wide")

# Custom CSS for the "Cyber" look
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #00ff00; }
    .stMetric { background-color: #1a1c24; padding: 10px; border-radius: 10px; border: 1px solid #2e313d; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛡️ CogniFlow: Neuro-Adaptive Security")

# 2. State Management for the Graph
if 'history' not in st.session_state:
    st.session_state.history = [0] # Starts with a baseline of 0

# 3. Create Columns for Layout
col_ctrl, col_viz = st.columns([1, 2])

# --- LEFT COLUMN: CONTROLS & STATUS ---
with col_ctrl:
    st.subheader("🕹️ System Controls")
    test_safe = st.button("📡 Scan Normal Traffic", use_container_width=True)
    test_attack = st.button("💀 Simulate DDoS Attack", use_container_width=True)
    
    st.divider()
    st.subheader("📊 System Health")
    status_placeholder = st.empty()
    status_placeholder.metric("THREAT LEVEL", "NOMINAL", delta="0%", delta_color="normal")

# --- RIGHT COLUMN: THE GRAPH ---
with col_viz:
    st.subheader("📈 Live Risk Analysis")
    chart_placeholder = st.empty()
    chart_placeholder.line_chart(st.session_state.history)

# 4. Global Analysis Logic
def process_data(feature_list, label):
    try:
        res = requests.post(API_URL, json={"features": feature_list})
        is_threat = res.json().get('Threat_Detected', False)
        
        # Update the Graph History
        risk_score = 100 if is_threat else np.random.randint(5, 25)
        st.session_state.history.append(risk_score)
        if len(st.session_state.history) > 30: st.session_state.history.pop(0)
        
        # Refresh the UI
        chart_placeholder.line_chart(st.session_state.history)
        
        if is_threat:
            status_placeholder.metric("THREAT LEVEL", "CRITICAL", delta="100%", delta_color="inverse")
            st.error(f"🛑 ALERT: {label} blocked!")
        else:
            status_placeholder.metric("THREAT LEVEL", "STABLE", delta="Low Risk")
            st.success(f"✅ {label} is clean.")
            
    except Exception as e:
        st.error(f"📡 API Connection Error: {e}")

# Trigger logic for buttons
if test_safe:
    process_data([0]*41, "Standard Packet")

if test_attack:
    attack_data = [0, 1, 24, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 123, 123, 1.0, 1.0, 0.0, 0.0, 0.05, 0.06, 0.0, 255, 10, 0.04, 0.06, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0]
    process_data(attack_data, "DDoS Attack")

# --- BOTTOM SECTION: FILE UPLOADER ---
st.divider()
st.subheader("📁 Batch Audit (Manual CSV Input)")
uploaded_file = st.file_uploader("Upload Network Logs for forensic analysis", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.write("Preview of forensic data:", df.head(3))
    if st.button("🔍 Analyze Batch File"):
        for index, row in df.iterrows():
            process_data(row.values.tolist(), f"Log Row {index}")
            time.sleep(0.1) # Smooth update