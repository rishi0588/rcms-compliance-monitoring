# rcms-compliance-monitoring

# Regulatory Compliance Monitoring System (RCMS)

## Overview
A real-time system for detecting suspicious financial transactions using:
- Rule-based compliance (PMLA)
- ML anomaly detection (Isolation Forest)

## Tech Stack
- FastAPI (Backend)
- PostgreSQL (Database)
- Streamlit (Dashboard)
- Scikit-learn (ML)

## Features
- Real-time transaction monitoring
- Fraud detection alerts
- ML + rule-based hybrid system
- Interactive dashboard

## How to Run

### Backend
uvicorn backend.main:app --reload

### Simulator
python backend/simulator.py

### Dashboard
streamlit run dashboard/app.py

## Dataset
Due to GitHub size limits, the dataset is not included.
Synthetic transactions are generated using the simulator.
