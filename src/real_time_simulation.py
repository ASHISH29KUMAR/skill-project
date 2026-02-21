import pandas as pd
import numpy as np
import joblib
import time

window_size = 10
future_offset = 10
threshold = 0.3

# Load model
model = joblib.load("data/db_guardian_model.pkl")

# Load dataset
data = pd.read_csv("data/db_guardian_dataset.csv")
data = data.drop(columns=["timestamp"])

print("\n🚀 LIVE DB GUARDIAN AI STARTED...\n")

rolling_window = []
index = 0

while True:
    current_row = data.iloc[index].drop("incident").values
    rolling_window.append(current_row)

    if len(rolling_window) > window_size:
        rolling_window.pop(0)

    if len(rolling_window) == window_size:
        input_data = np.array(rolling_window).flatten().reshape(1, -1)
        risk_score = model.predict_proba(input_data)[0][1]

        print(f"Minute {index} | Future Crash Risk: {risk_score:.4f}")

        if risk_score >= threshold:
            print("⚠ ALERT: Crash Likely Within Next 10 Minutes!\n")

    index += 1

    if index >= len(data) - future_offset:
        index = window_size

    time.sleep(1)
