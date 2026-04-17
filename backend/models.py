from sqlalchemy import Column, Integer, String, Boolean, Numeric, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100))
    kyc_status = Column(String(20))
    risk_category = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class Account(Base):
    __tablename__ = "accounts"

    account_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    account_type = Column(String(20))
    account_age_days = Column(Integer)
    avg_monthly_balance = Column(Numeric)


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.account_id"))
    counterparty_id = Column(String(100))
    amount = Column(Numeric)
    transaction_type = Column(String(20))
    is_cash = Column(Boolean, default=False)
    timestamp = Column(DateTime, server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer)
    alert_type = Column(String(50))
    description = Column(Text)
    explanation = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
