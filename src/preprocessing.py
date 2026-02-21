import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Load dataset
data = pd.read_csv("../data/db_guardian_dataset.csv")

print("Dataset Loaded Successfully")
print("Shape:", data.shape)

# Drop timestamp (we'll handle time-series later)
data = data.drop(columns=["timestamp"])

# Separate features and target
X = data.drop("incident", axis=1)
y = data["incident"]

print("Features shape:", X.shape)
print("Target shape:", y.shape)

# Train-Test Split (70% train, 30% test)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

print("Training samples:", X_train.shape[0])
print("Testing samples:", X_test.shape[0])

# Feature Scaling
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("Preprocessing completed successfully!")

# Save scaled data (optional for later use)
