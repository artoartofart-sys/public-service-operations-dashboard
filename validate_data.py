import pandas as pd
import sys

df = pd.read_csv("data/raw/gov_operations.csv")

errors = []

if df["record_id"].duplicated().sum() > 0:
    errors.append("Duplicate record IDs found.")

if df["days_open"].lt(0).sum() > 0:
    errors.append("Negative days_open values found.")

if df["sla_days"].lt(0).sum() > 0:
    errors.append("Negative sla_days values found.")

required_cols = ["record_id", "service_line", "region", "status", "priority", "days_open", "sla_days"]
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    errors.append(f"Missing required columns: {missing_cols}")

if errors:
    print("VALIDATION FAILED")
    for err in errors:
        print("-", err)
    sys.exit(1)

print("VALIDATION PASSED")
print(f"Rows checked: {len(df)}")