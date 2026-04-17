import numpy as np
from sklearn.ensemble import IsolationForest

# -------------------------
# Global model state
# -------------------------
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

is_trained = False
training_buffer = []  # stores [[amount], [amount], ...]


def detect_anomaly(amount: float) -> bool:
    """
    Detects whether a transaction amount is anomalous.

    - Uses Isolation Forest
    - Trains automatically after collecting enough data
    - NEVER breaks transaction ingestion
    - Always returns a native Python bool (FastAPI-safe)
    """

    global is_trained, training_buffer

    try:
        # ✅ Always store as 2D feature
        training_buffer.append([float(amount)])

        # ✅ Train once we have enough history
        if not is_trained and len(training_buffer) >= 20:
            X = np.array(training_buffer)
            model.fit(X)
            is_trained = True
            print("✅ ML model trained on", len(training_buffer), "transactions")
            return False  # do NOT flag during training phase

        # ❌ Not trained yet → no anomaly
        if not is_trained:
            return False

        # ✅ Predict anomaly
        prediction = model.predict([[float(amount)]])  # returns [-1] or [1]

        # 🔥 CRITICAL FIX: convert numpy.bool_ → Python bool
        return bool(prediction[0] == -1)

    except Exception as e:
        # 🚨 ML must NEVER break the system
        print("⚠️ ML error ignored:", e)
        return False
