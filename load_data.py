import pandas as pd
import psycopg2

conn = psycopg2.connect(
    dbname="rcms_db",
    user="postgres",
    password="postgres123",   # your password
    host="localhost",
    port="5432"
)
cur = conn.cursor()

df = pd.read_csv("C:\capstone\archive\PS_20174392719_1491204439457_log.csv")

# Rename columns to match your schema (adjust names if needed)
df = df.rename(columns={
    "amount": "amount",
    "timestamp": "timestamp",
    "from_account": "account_id",
    "to_account": "counterparty_id"
})

# Insert row by row (safe & simple)
for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO transactions (account_id, counterparty_id, amount, transaction_type, is_cash, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        int(row["account_id"]) if str(row["account_id"]).isdigit() else 1,
        str(row["counterparty_id"]),
        float(row["amount"]),
        "UPI",
        False,
        row["timestamp"]
    ))

conn.commit()
print("AML time-series data loaded successfully.")
