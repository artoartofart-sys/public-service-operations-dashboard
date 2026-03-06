import pandas as pd
import sqlite3
from pathlib import Path

conn = sqlite3.connect("data/gov_ops.db")

df = pd.read_sql("SELECT * FROM operations", conn)
conn.close()

df["backlog"] = df["days_open"] > 30
df["risk_score"] = (
    df["sla_breach"].astype(int) * 3 +
    df["backlog"].astype(int) * 2 +
    (df["priority"] == "Critical").astype(int) * 3 +
    (df["priority"] == "High").astype(int) * 2
)

anomalies = df[df["risk_score"] >= 5].sort_values(
    ["risk_score", "days_open"], ascending=[False, False]
)

Path("data/exports").mkdir(parents=True, exist_ok=True)
output_path = "data/exports/high_risk_anomalies.csv"
anomalies.to_csv(output_path, index=False)

print(f"Anomaly export created: {output_path}")
print(f"Rows exported: {len(anomalies)}")