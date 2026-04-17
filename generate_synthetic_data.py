import random
from datetime import datetime, timedelta
import psycopg2

# DB connection
conn = psycopg2.connect(
    dbname="rcms_db",
    user="postgres",
    password="postgres123",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# Helper functions
def random_date(days_back=30):
    return datetime.now() - timedelta(days=random.randint(0, days_back))

# Create customers
for i in range(10):
    cur.execute("""
        INSERT INTO customers (full_name, kyc_status, risk_category)
        VALUES (%s, %s, %s)
    """, (
        f"Customer_{i}",
        random.choice(["VERIFIED", "PENDING"]),
        random.choice(["LOW", "MEDIUM", "HIGH"])
    ))

conn.commit()

# Create accounts
cur.execute("SELECT customer_id FROM customers")
customers = cur.fetchall()

for c in customers:
    cur.execute("""
        INSERT INTO accounts (customer_id, account_type, account_age_days, avg_monthly_balance)
        VALUES (%s, %s, %s, %s)
    """, (
        c[0],
        random.choice(["SAVINGS", "CURRENT"]),
        random.randint(100, 2000),
        random.randint(10000, 500000)
    ))

conn.commit()

print("Customers and accounts created.")
