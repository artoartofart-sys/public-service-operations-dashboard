import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from io import BytesIO
from pathlib import Path

st.set_page_config(
    page_title="Public Service Operations Command Centre",
    layout="wide"
)

DB_PATH = "data/gov_ops.db"
CSV_PATH = "data/raw/gov_operations.csv"


def ensure_database():
    Path("data").mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    table_check = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='operations';",
        conn
    )

    if table_check.empty:
        df_seed = pd.read_csv(CSV_PATH)
        df_seed.to_sql("operations", conn, if_exists="replace", index=False)

    conn.close()


ensure_database()

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
df = pd.read_sql("SELECT * FROM operations", conn)

# Derived analytics
df["backlog"] = df["days_open"] > 30
df["risk_score"] = (
    df["sla_breach"].astype(int) * 3 +
    df["backlog"].astype(int) * 2 +
    (df["priority"] == "Critical").astype(int) * 3 +
    (df["priority"] == "High").astype(int) * 2
)

# Sidebar filters
st.sidebar.title("Filters")

region_filter = st.sidebar.multiselect(
    "Region",
    sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

service_filter = st.sidebar.multiselect(
    "Service Line",
    sorted(df["service_line"].unique()),
    default=sorted(df["service_line"].unique())
)

status_filter = st.sidebar.multiselect(
    "Status",
    sorted(df["status"].unique()),
    default=sorted(df["status"].unique())
)

filtered = df[
    (df["region"].isin(region_filter)) &
    (df["service_line"].isin(service_filter)) &
    (df["status"].isin(status_filter))
].copy()

st.title("Public Service Operations Command Centre")
st.caption("Operational monitoring, anomaly detection and data quality analytics for public service delivery.")

# KPI calculations
total_cases = len(filtered)
open_cases = len(filtered[filtered["status"] != "Closed"])
sla_breaches = int(filtered["sla_breach"].sum())
backlog_cases = int(filtered["backlog"].sum())
high_risk = int((filtered["risk_score"] >= 5).sum())

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Cases", total_cases)
col2.metric("Open Cases", open_cases)
col3.metric("SLA Breaches", sla_breaches)
col4.metric("Backlog >30 Days", backlog_cases)
col5.metric("High Risk Cases", high_risk)

st.divider()

# Executive Insights
st.subheader("Executive Insights")

if sla_breaches > 100:
    st.warning("High number of SLA breaches detected.")

if backlog_cases > 200:
    st.warning("Operational backlog exceeding recommended threshold.")

if high_risk > 150:
    st.error("High-risk operational load detected.")

if sla_breaches < 100 and backlog_cases < 200:
    st.success("Operational performance within acceptable thresholds.")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Operations Overview", "Anomalies", "Data Quality", "Export"])

with tab1:
    service_counts = filtered["service_line"].value_counts().reset_index()
    service_counts.columns = ["service_line", "count"]

    status_counts = filtered["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]

    region_counts = filtered["region"].value_counts().reset_index()
    region_counts.columns = ["region", "count"]

    priority_counts = filtered["priority"].value_counts().reset_index()
    priority_counts.columns = ["priority", "count"]

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Cases by Service Line")
        fig1 = px.bar(service_counts, x="service_line", y="count", text="count")
        fig1.update_layout(xaxis_title="", yaxis_title="Cases")
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Cases by Status")
        fig2 = px.pie(status_counts, names="status", values="count", hole=0.45)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Cases by Region")
        fig3 = px.bar(region_counts, x="region", y="count", text="count")
        fig3.update_layout(xaxis_title="", yaxis_title="Cases")
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Priority Distribution")
        fig4 = px.bar(priority_counts, x="priority", y="count", text="count")
        fig4.update_layout(xaxis_title="", yaxis_title="Cases")
        st.plotly_chart(fig4, use_container_width=True)

with tab2:
    st.subheader("Anomaly Detection")

    region_anomaly = (
        filtered.groupby("region")
        .agg(
            total_cases=("record_id", "count"),
            sla_breaches=("sla_breach", "sum"),
            backlog_cases=("backlog", "sum")
        )
        .reset_index()
    )
    region_anomaly["sla_breach_rate"] = (
        region_anomaly["sla_breaches"] / region_anomaly["total_cases"] * 100
    ).round(1)
    region_anomaly["backlog_rate"] = (
        region_anomaly["backlog_cases"] / region_anomaly["total_cases"] * 100
    ).round(1)

    service_anomaly = (
        filtered.groupby("service_line")
        .agg(
            total_cases=("record_id", "count"),
            sla_breaches=("sla_breach", "sum"),
            backlog_cases=("backlog", "sum")
        )
        .reset_index()
    )
    service_anomaly["sla_breach_rate"] = (
        service_anomaly["sla_breaches"] / service_anomaly["total_cases"] * 100
    ).round(1)
    service_anomaly["backlog_rate"] = (
        service_anomaly["backlog_cases"] / service_anomaly["total_cases"] * 100
    ).round(1)

    st.markdown("### Regions with highest SLA breach rates")
    st.dataframe(region_anomaly.sort_values("sla_breach_rate", ascending=False), width="stretch")

    st.markdown("### Service lines with highest backlog rates")
    st.dataframe(service_anomaly.sort_values("backlog_rate", ascending=False), width="stretch")

    st.markdown("### High-risk records")
    high_risk_records = filtered[filtered["risk_score"] >= 5].sort_values(
        ["risk_score", "days_open"], ascending=[False, False]
    )
    st.dataframe(high_risk_records.head(100), width="stretch")

with tab3:
    st.subheader("Data Quality Panel")

    dq_summary = pd.DataFrame({
        "Check": [
            "Duplicate record IDs",
            "Missing service line",
            "Missing region",
            "Missing status",
            "Missing priority",
            "Negative days open",
            "Negative SLA days"
        ],
        "Count": [
            int(filtered["record_id"].duplicated().sum()),
            int(filtered["service_line"].isna().sum()),
            int(filtered["region"].isna().sum()),
            int(filtered["status"].isna().sum()),
            int(filtered["priority"].isna().sum()),
            int((filtered["days_open"] < 0).sum()),
            int((filtered["sla_days"] < 0).sum())
        ]
    })

    st.dataframe(dq_summary, width="stretch")

    st.markdown("### Potential duplicate records")
    dupes = filtered[filtered["record_id"].duplicated(keep=False)].sort_values("record_id")
    st.dataframe(dupes, width="stretch")

    st.markdown("### Operational Records")
    st.dataframe(filtered, width="stretch")

with tab4:
    st.subheader("Download Management Outputs")

    summary = pd.DataFrame({
        "Metric": [
            "Total Cases",
            "Open Cases",
            "SLA Breaches",
            "Backlog >30 Days",
            "High Risk Cases"
        ],
        "Value": [
            total_cases,
            open_cases,
            sla_breaches,
            backlog_cases,
            high_risk
        ]
    })

    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        filtered.to_excel(writer, index=False, sheet_name="Filtered_Data")
        summary.to_excel(writer, index=False, sheet_name="Management_Summary")
        region_anomaly.to_excel(writer, index=False, sheet_name="Region_Anomalies")
        service_anomaly.to_excel(writer, index=False, sheet_name="Service_Anomalies")
    output.seek(0)

    st.download_button(
        label="Download Management Report (Excel)",
        data=output,
        file_name="public_service_management_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.download_button(
        label="Download Filtered CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_operations_data.csv",
        mime="text/csv"
    )
