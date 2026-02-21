import streamlit as st
import requests
import pandas as pd
import time
import os

API_URL = "http://127.0.0.1:5000/predict"
threshold = 0.3

st.set_page_config(layout="wide")
st.title("🚀 DB Guardian AI Live Monitoring")

# Initialize session state
if "risk_history" not in st.session_state:
    st.session_state.risk_history = []

# ==============================
# Fetch Data From API
# ==============================

try:
    response = requests.get(API_URL, timeout=5)

    if response.status_code == 200:
        data = response.json()

        cpu = data["cpu"]
        memory = data["memory"]
        disk = data["disk"]
        risk_score = data["risk_score"]
        status = data["status"]

        st.session_state.risk_history.append(risk_score)
        if len(st.session_state.risk_history) > 50:
            st.session_state.risk_history.pop(0)

        # ==============================
        # Metrics Row
        # ==============================

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric("CPU Usage (%)", f"{cpu:.1f}")
        col2.metric("Memory Usage (%)", f"{memory:.1f}")
        col3.metric("Disk Usage (%)", f"{disk:.1f}")
        col4.metric("Risk Score", f"{risk_score:.4f}")

        health_score = max(0, 100 - (risk_score * 100))
        col5.metric("System Health (%)", f"{health_score:.1f}")

        # ==============================
        # Status Indicator
        # ==============================

        if status == "WARMING UP":
            st.warning("⏳ Collecting enough data...")
        elif status == "CRITICAL":
            st.error("⚠ ALERT: Crash Likely Soon!")
        else:
            st.success("✅ System Stable")

        # ==============================
        # Live Risk Chart
        # ==============================

        df_chart = pd.DataFrame({
            "Risk Score": st.session_state.risk_history
        })

        st.line_chart(df_chart, use_container_width=True)

    else:
        st.error(f"API Error: {response.status_code}")

except requests.exceptions.RequestException:
    st.warning("⚠ Backend not responding. Make sure Flask is running.")

# ==============================
# Monitoring Log Analytics
# ==============================

st.markdown("---")
st.subheader("📁 Monitoring History")

log_path = os.path.join("logs", "monitoring_log.csv")

if os.path.exists(log_path):
    df_logs = pd.read_csv(log_path)

    if not df_logs.empty:

        st.dataframe(df_logs.tail(20), use_container_width=True)

        # Alert Stats
        st.subheader("🚨 Alert Statistics")

        total_records = len(df_logs)
        critical_records = len(df_logs[df_logs["status"] == "CRITICAL"])

        col1, col2 = st.columns(2)
        col1.metric("Total Records", total_records)
        col2.metric("Critical Events", critical_records)

        # Daily Summary
        st.markdown("---")
        st.subheader("📊 Daily Summary Analytics")

        avg_cpu = df_logs["cpu"].mean()
        avg_memory = df_logs["memory"].mean()
        avg_disk = df_logs["disk"].mean()
        max_risk = df_logs["risk_score"].max()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Avg CPU", f"{avg_cpu:.2f}%")
        col2.metric("Avg Memory", f"{avg_memory:.2f}%")
        col3.metric("Avg Disk", f"{avg_disk:.2f}%")
        col4.metric("Max Risk", f"{max_risk:.4f}")

        # Trends
        st.markdown("---")
        st.subheader("📊 System Resource Trends")

        df_logs["timestamp"] = pd.to_datetime(df_logs["timestamp"])
        df_logs = df_logs.sort_values("timestamp")

        col1, col2 = st.columns(2)

        with col1:
            st.line_chart(df_logs.set_index("timestamp")["cpu"])
            st.line_chart(df_logs.set_index("timestamp")["memory"])

        with col2:
            st.line_chart(df_logs.set_index("timestamp")["disk"])
            st.line_chart(df_logs.set_index("timestamp")["risk_score"])

        # Critical Events
        st.markdown("---")
        st.subheader("🔥 Recent Critical Events")

        critical_df = df_logs[df_logs["status"] == "CRITICAL"]

        if not critical_df.empty:
            st.dataframe(critical_df.tail(10), use_container_width=True)
        else:
            st.success("No critical incidents detected recently.")

        # Download
        with open(log_path, "rb") as file:
            st.download_button(
                label="📥 Download Monitoring Logs",
                data=file,
                file_name="monitoring_log.csv",
                mime="text/csv"
            )

else:
    st.info("No logs available yet.")

# ==============================
# 1-Second Refresh (Match Task Manager)
# ==============================

time.sleep(1)
st.rerun()