import pandas as pd
import sqlite3

conn = sqlite3.connect("data/gov_ops.db")

query = """
SELECT
    region,
    COUNT(*) AS total_cases,
    SUM(CASE WHEN status != 'Closed' THEN 1 ELSE 0 END) AS open_cases,
    SUM(CASE WHEN sla_breach = 1 THEN 1 ELSE 0 END) AS sla_breaches
FROM operations
GROUP BY region
ORDER BY total_cases DESC
"""

result = pd.read_sql(query, conn)
print(result)

conn.close()