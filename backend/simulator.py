import time
import requests
import random
from datetime import datetime

BACKEND_URL = "http://127.0.0.1:8000"

ACCOUNT_IDS = list(range(1000, 1200))
UPI_SENDERS = [f"user{i}@upi" for i in range(1, 500)]

print("🚀 Transaction simulator started...\n")

while True:
    account_id = random.choice(ACCOUNT_IDS)
    is_cash = random.random() < 0.15

    if is_cash:
        txn_type = random.choice(["DEPOSIT", "WITHDRAWAL"])
        amount = random.randint(50_000, 1_500_000)
        counterparty = "CASH_COUNTER"
    else:
        txn_type = random.choice(["UPI", "UPI", "UPI", "IMPS"])
        amount = random.randint(5_000, 300_000)
        counterparty = random.choice(UPI_SENDERS)

    txn = {
        "account_id": account_id,
        "counterparty_id": counterparty,
        "amount": amount,
        "transaction_type": txn_type,
        "is_cash": is_cash
    }

    r = requests.post(f"{BACKEND_URL}/transactions", params=txn)

    if r.status_code == 200:
        mode = "💵 CASH" if is_cash else "💳 DIGITAL"
        print(
            f"[{datetime.now().strftime('%H:%M:%S')}] "
            f"{mode} | acct={account_id} "
            f"type={txn_type} amount=₹{amount}"
        )
    else:
        print("❌ 500 ERROR")

    if random.random() < 0.2:
        requests.post(f"{BACKEND_URL}/run_rules")
        print("⚙️  Rules executed")

    time.sleep(random.uniform(0.5, 2))
