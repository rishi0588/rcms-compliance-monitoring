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
The original dataset is not included due to size limitations.
You can download it from:
https://www.kaggle.com/datasets/ealaxi/paysim1
Alternatively, the system includes a built-in simulator for real-time transaction generation.
