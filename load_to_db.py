import pandas as pd
import sqlite3
from pathlib import Path

# Ensure database folder exists
Path("data").mkdir(exist_ok=True)

# Read CSV
df = pd.read_csv("data/raw/gov_operations.csv")

# Connect to SQLite database
conn = sqlite3.connect("data/gov_ops.db")

# Load to table
df.to_sql("operations", conn, if_exists="replace", index=False)

# Quick check
count = pd.read_sql("SELECT COUNT(*) as total_rows FROM operations", conn)
print(count)

conn.close()
print("Database created at data/gov_ops.db")