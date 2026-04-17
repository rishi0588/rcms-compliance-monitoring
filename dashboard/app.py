import streamlit as st
import requests
import pandas as pd
from streamlit_autorefresh import st_autorefresh

# =============================
# PAGE CONFIG (MUST BE FIRST)
# =============================
st.set_page_config(
    page_title="RCMS Dashboard",
    layout="wide"
)

BACKEND_URL = "http://127.0.0.1:8000"

# Auto-refresh every 5 seconds (near real-time simulation)
st_autorefresh(interval=5000, key="rcms_refresh")

# =============================
# HEADER
# =============================
st.markdown("## 🛡️ Regulatory Compliance Monitoring System")
st.caption("Near Real-Time Compliance & Risk Monitoring (Simulated Environment)")

# =============================
# BACKEND HEALTH CHECK
# =============================
try:
    alerts_response = requests.get(f"{BACKEND_URL}/alerts", timeout=5)
    alerts_response.raise_for_status()
    alerts = alerts_response.json()
except Exception:
    st.error("🔴 Backend not reachable. Please start FastAPI server.")
    st.stop()

# =============================
# ALERT SUMMARY (TOP KPI ROW)
# =============================
summary_response = requests.get(f"{BACKEND_URL}/alerts/summary")
summary = summary_response.json()

status_col, kpi1, kpi2, kpi3, kpi4 = st.columns([2, 1, 1, 1, 1])

with status_col:
    st.success("🟢 Backend Connected")

kpi1.metric("High Value Cash", summary.get("PMLA_HIGH_VALUE_CASH", 0))
kpi2.metric("Structuring", summary.get("PMLA_STRUCTURING", 0))
kpi3.metric("Mule Accounts", summary.get("MULE_ACCOUNT", 0))
kpi4.metric("ML Anomalies", summary.get("ML_ANOMALY", 0))

st.divider()

# =============================
# LOAD TRANSACTIONS
# =============================
tx_response = requests.get(f"{BACKEND_URL}/transactions/all")
transactions = tx_response.json()

df_alerts = pd.DataFrame(alerts)
df_tx = pd.DataFrame(transactions)

# =============================
# DATA CLEANUP
# =============================
if not df_alerts.empty:
    df_alerts["created_at"] = pd.to_datetime(df_alerts["created_at"])
    df_alerts["amount"] = df_alerts["amount"].fillna(0).astype(float)
    df_alerts["amount_display"] = df_alerts["amount"].apply(
        lambda x: f"₹{x:,.0f}"
    )

if not df_tx.empty:
    df_tx["timestamp"] = pd.to_datetime(df_tx["timestamp"])
    df_tx["amount_display"] = df_tx["amount"].apply(
        lambda x: f"₹{x:,.0f}"
    )

# =============================
# SEVERITY MAPPING
# =============================
def severity(alert_type):
    if alert_type in ["PMLA_HIGH_VALUE_CASH", "MULE_ACCOUNT"]:
        return "🔴 High"
    elif alert_type == "ML_ANOMALY":
        return "🟡 Medium"
    return "🟠 Medium"

if not df_alerts.empty:
    df_alerts["severity"] = df_alerts["alert_type"].apply(severity)

# =============================
# ROW HIGHLIGHTING (BLACK TEXT)
# =============================
def highlight_status(row):
    if row["status"] == "NORMAL":
        return ["background-color: #e6fffa; color: black"] * len(row)
    elif row["status"] == "ML_ANOMALY":
        return ["background-color: #fff3cd; color: black"] * len(row)
    else:
        return ["background-color: #f8d7da; color: black"] * len(row)

# =============================
# ALERTS + TRANSACTIONS (SIDE-BY-SIDE)
# =============================
left, right = st.columns([1.15, 1])

with left:
    st.subheader("🚨 Compliance Alerts")

    if df_alerts.empty:
        st.info("No alerts generated yet.")
    else:
        st.dataframe(
            df_alerts[
                [
                    "alert_id",
                    "account_id",
                    "amount_display",
                    "alert_type",
                    "severity",
                    "created_at"
                ]
            ].rename(columns={"amount_display": "amount"}),
            height=420,
            use_container_width=True
        )

with right:
    st.subheader("💳 Live Transactions")

    if df_tx.empty:
        st.info("No transactions available.")
    else:
        # 1️⃣ Select columns FIRST
        display_tx = df_tx[
            [
                "transaction_id",
                "account_id",
                "counterparty_id",
                "amount_display",
                "transaction_type",
                "status",
                "timestamp"
            ]
        ].rename(columns={"amount_display": "amount"})

        # 2️⃣ Apply styling AFTER
        styled_tx = display_tx.style.apply(highlight_status, axis=1)

        # 3️⃣ Display
        st.dataframe(
            styled_tx,
            height=420,
            use_container_width=True
        )

st.divider()

# =============================
# RISK INSIGHTS (CHARTS)
# =============================
st.subheader("📈 Risk Insights")

if summary:
    chart_df = pd.DataFrame(
        list(summary.items()),
        columns=["Alert Type", "Count"]
    )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.markdown("**Alert Volume by Type**")
        st.bar_chart(chart_df.set_index("Alert Type"))

    with chart_right:
        st.markdown("**Alert Distribution (%)**")
        fig = chart_df.set_index("Alert Type").plot.pie(
            y="Count",
            autopct="%1.1f%%",
            legend=False,
            figsize=(4, 4)
        ).get_figure()
        st.pyplot(fig)
else:
    st.info("No alert data available for visualization.")

st.divider()

# =============================
# COMPLIANCE REPORT DOWNLOAD
# =============================
st.subheader("📄 Compliance Reporting")

try:
    report_data = requests.get(f"{BACKEND_URL}/alerts/report").content
    st.download_button(
        label="⬇️ Download Compliance Report (CSV)",
        data=report_data,
        file_name="compliance_report.csv",
        mime="text/csv"
    )
except Exception:
    st.warning("Unable to generate compliance report at this time.")

st.caption(
    "This system simulates real-time regulatory monitoring aligned with RBI PMLA guidelines. "
    "Alerts are traceable to transaction amounts, ensuring audit transparency."
)
