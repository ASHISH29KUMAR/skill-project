import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Load dataset
data = pd.read_csv("data/db_guardian_dataset.csv")
data = data.drop(columns=["timestamp"])

window_size = 10
future_offset = 10
threshold = 0.3

X = []
y = []

for i in range(window_size, len(data) - future_offset):
    window = data.iloc[i-window_size:i].drop(columns=["incident"]).values.flatten()
    X.append(window)
    y.append(data.iloc[i + future_offset]["incident"])

X = np.array(X)
y = np.array(y)

print("Feature Shape:", X.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

y_proba = model.predict_proba(X_test)[:, 1]
y_pred = (y_proba >= threshold).astype(int)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model correctly
joblib.dump(model, "data/db_guardian_model.pkl")
print("\nModel saved successfully!")
