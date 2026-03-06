import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

n = 2000

service_lines = [
    "Case Management",
    "Citizen Feedback",
    "Grant Administration",
    "Inspections",
    "Licensing",
    "Programme Support"
]

regions = ["North", "South", "East", "West", "Central"]
status = ["Open", "Closed", "In Progress", "Pending"]
priority = ["Low", "Medium", "High", "Critical"]

df = pd.DataFrame({
    "record_id": [f"REC{i:05}" for i in range(n)],
    "service_line": np.random.choice(service_lines, n),
    "region": np.random.choice(regions, n),
    "status": np.random.choice(status, n),
    "priority": np.random.choice(priority, n),
    "days_open": np.random.randint(1, 60, n),
    "sla_days": np.random.randint(3, 14, n)
})

df["sla_breach"] = df["days_open"] > df["sla_days"]

Path("data/raw").mkdir(parents=True, exist_ok=True)
df.to_csv("data/raw/gov_operations.csv", index=False)

print("Dataset created")
print(df.head())