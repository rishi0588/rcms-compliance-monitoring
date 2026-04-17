from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.database import get_db
from backend import models
from backend.ml import detect_anomaly
from fastapi.responses import StreamingResponse
import csv
import io
from sqlalchemy.exc import IntegrityError

app = FastAPI(title="Regulatory Compliance Monitoring System")

@app.get("/")
def root():
    return {"status": "RCMS backend is running"}

@app.post("/transactions")
def ingest_transaction(
    account_id: int,
    counterparty_id: str,
    amount: float,
    transaction_type: str,
    is_cash: bool = False,
    db: Session = Depends(get_db)
):
    print(
        f"Incoming TXN | account={account_id} "
        f"type={transaction_type} amount={amount} cash={is_cash}"
    )

    # ✅ 1. ENSURE ACCOUNT EXISTS
    account = db.query(models.Account).filter(
        models.Account.account_id == account_id
    ).first()

    if not account:
        account = models.Account(account_id=account_id)
        db.add(account)
        db.commit()

    # ✅ 2. SAVE TRANSACTION
    txn = models.Transaction(
        account_id=account_id,
        counterparty_id=counterparty_id,
        amount=amount,
        transaction_type=transaction_type,
        is_cash=is_cash
    )

    db.add(txn)
    db.commit()
    db.refresh(txn)

    # ✅ 3. ML ANOMALY DETECTION
    is_anomaly = detect_anomaly(amount)

    # ✅ 4. INSERT ML ALERT IF NEEDED
    if is_anomaly:
        db.execute(
            text("""
                INSERT INTO alerts (
                    account_id,
                    transaction_id,
                    amount,
                    alert_type,
                    description,
                    explanation
                )
                VALUES (
                    :account_id,
                    :transaction_id,
                    :amount,
                    'ML_ANOMALY',
                    'ML-based anomaly detected',
                    'Transaction amount deviates significantly from historical pattern'
                )
            """),
            {
                "account_id": account_id,
                "transaction_id": txn.transaction_id,
                "amount": amount
            }
        )
        db.commit()

    return {
        "message": "Transaction ingested successfully",
        "transaction_id": txn.transaction_id,
        "ml_anomaly": is_anomaly
    }


@app.post("/run_rules")
def run_compliance_rules(db: Session = Depends(get_db)):
    try:
        # 1. PMLA High Value Cash
        db.execute(text("""
            INSERT INTO alerts (
                account_id,
                transaction_id,
                amount,
                alert_type,
                description,
                explanation
            )
            SELECT
                t.account_id,
                t.transaction_id,
                t.amount,
                'PMLA_HIGH_VALUE_CASH',
                'Cash transaction above ₹10,00,000 detected',
                'Single cash transaction exceeded ₹10,00,000 as per PMLA threshold'
            FROM transactions t
            WHERE t.is_cash = TRUE
              AND t.amount > 1000000
              AND NOT EXISTS (
                  SELECT 1 FROM alerts a
                  WHERE a.transaction_id = t.transaction_id
                    AND a.alert_type = 'PMLA_HIGH_VALUE_CASH'
              );
        """))

        # 2. PMLA Structuring
        db.execute(text("""
            INSERT INTO alerts (
            account_id,
            amount,
            alert_type,
            description,
            explanation
            )
            SELECT
                t.account_id,
                SUM(t.amount),
                'PMLA_STRUCTURING',
                'Structured cash transactions detected',
                'Multiple cash transactions exceeded ₹10,00,000'
            FROM transactions t
            WHERE t.is_cash = TRUE
            GROUP BY t.account_id
            HAVING SUM(t.amount) > 1000000
                AND NOT EXISTS (
                    SELECT 1 FROM alerts a
                    WHERE a.account_id = t.account_id
                        AND a.alert_type = 'PMLA_STRUCTURING'
            );
        """))

        # 3. Mule Account Detection
        db.execute(text("""
            INSERT INTO alerts (
                account_id,
                amount,
                alert_type,
                description,
                explanation
            )
            SELECT
                t.account_id,
                SUM(t.amount),
                'MULE_ACCOUNT',
                'Potential mule account detected',
                'Account received funds from multiple senders followed by rapid fund transfer'
            FROM transactions t
            WHERE t.transaction_type = 'UPI'
            GROUP BY t.account_id
            HAVING
                COUNT(*) >= 5
                AND COUNT(DISTINCT t.counterparty_id) >= 5
                AND NOT EXISTS (
                    SELECT 1 FROM alerts a
                    WHERE a.account_id = t.account_id
                      AND a.alert_type = 'MULE_ACCOUNT'
                );
        """))

        db.commit()
        return {"status": "Compliance rules executed successfully"}

    except Exception as e:
        db.rollback()
        print("Rule engine error:", e)
        return {"status": "Rule engine error"}

@app.get("/alerts")
def get_alerts(db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT
            alert_id,
            account_id,
            amount,
            alert_type,
            explanation,
            created_at
        FROM alerts
        ORDER BY created_at DESC
        LIMIT 100
    """)).fetchall()

    alerts = []
    for row in result:
        alerts.append({
            "alert_id": row[0],
            "account_id": row[1],
            "amount": row[2],
            "alert_type": row[3],
            "explanation": row[4],
            "created_at": row[5]
        })

    return alerts

@app.get("/alerts/summary")
def alert_summary(db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT alert_type, COUNT(*) 
        FROM alerts
        GROUP BY alert_type
    """)).fetchall()

    return {row[0]: row[1] for row in result}

@app.get("/alerts/report")
def download_report(db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT alert_id, account_id, alert_type, explanation, created_at
        FROM alerts
        ORDER BY created_at DESC
    """)).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Alert ID", "Account ID", "Type", "Explanation", "Timestamp"])

    for row in result:
        writer.writerow(row)

    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=compliance_report.csv"}
    )

@app.get("/transactions/all")
def get_all_transactions(db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT
            t.transaction_id,
            t.account_id,
            t.counterparty_id,
            t.amount,
            t.transaction_type,
            t.timestamp,
            CASE
                WHEN a.alert_id IS NULL THEN 'NORMAL'
                ELSE a.alert_type
            END AS status
        FROM transactions t
        LEFT JOIN alerts a
          ON t.transaction_id = a.transaction_id
        ORDER BY t.timestamp DESC
        LIMIT 200;
    """)).fetchall()

    return [
        {
            "transaction_id": r[0],
            "account_id": r[1],
            "counterparty_id": r[2],
            "amount": r[3],
            "transaction_type": r[4],
            "timestamp": r[5],
            "status": r[6]
        }
        for r in result
    ]
