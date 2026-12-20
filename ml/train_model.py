import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import (
    RandomForestRegressor,
    RandomForestClassifier
)

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    classification_report,
    accuracy_score
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR.parent / "data" / "train_delays.csv"
MODEL_PATH = BASE_DIR / "fogmode_model.pkl"

FEATURES = [
    "month",
    "hour",
    "visibility_km",
    "previous_delay"
]

print("Loading railway dataset...")

df = pd.read_csv(DATA_PATH)

required_columns = FEATURES + ["actual_delay"]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Dataset is missing required columns.")

df = df[required_columns].apply(
    pd.to_numeric, errors="coerce"
).dropna()

df = df[
    (df["month"].between(1, 12)) &
    (df["hour"].between(0, 23)) &
    (df["visibility_km"].between(0.1, 10)) &
    (df["previous_delay"].between(0, 1440)) &
    (df["actual_delay"].between(0, 1440))
]

if len(df) < 30:
    raise ValueError("Not enough valid railway records.")

X = df[FEATURES]
y_delay = df["actual_delay"]

# Automatic risk labels from actual historical dataset values
def classify_risk(delay):
    if delay >= 120:
        return "HIGH"
    elif delay >= 60:
        return "MEDIUM"
    return "LOW"

y_risk = y_delay.apply(classify_risk)

print("\nDATASET SUMMARY")
print("-------------------------")
print("Total records:", len(df))
print("\nRisk distribution:")
print(y_risk.value_counts())

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y_delay,
    test_size=0.20,
    random_state=42,
    stratify=y_risk
)

risk_train = y_risk.loc[X_train.index]
risk_test = y_risk.loc[X_test.index]

# Regression model
print("\nTraining delay prediction model...")

delay_model = RandomForestRegressor(
    n_estimators=250,
    max_depth=14,
    min_samples_split=3,
    min_samples_leaf=1,
    random_state=42,
    n_jobs=-1
)

delay_model.fit(X_train, y_train)

delay_predictions = delay_model.predict(X_test)

# Classification model
print("\nTraining automatic risk classification model...")

risk_model = RandomForestClassifier(
    n_estimators=300,
    max_depth=14,
    min_samples_split=3,
    min_samples_leaf=1,
    class_weight="balanced_subsample",
    random_state=42,
    n_jobs=-1
)

risk_model.fit(X_train, risk_train)

risk_predictions = risk_model.predict(X_test)

# Regression evaluation
mae = mean_absolute_error(y_test, delay_predictions)

rmse = mean_squared_error(
    y_test, delay_predictions
) ** 0.5

r2 = r2_score(y_test, delay_predictions)

print("\nDELAY MODEL EVALUATION")
print("-------------------------")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print(f"MAE: {mae:.2f} minutes")
print(f"RMSE: {rmse:.2f} minutes")
print(f"R2 Score: {r2:.4f}")

# Classification evaluation
print("\nRISK CLASSIFICATION EVALUATION")
print("-------------------------")

print(
    "Accuracy:",
    round(accuracy_score(risk_test, risk_predictions), 4)
)

print(
    classification_report(
        risk_test,
        risk_predictions,
        labels=["LOW", "MEDIUM", "HIGH"],
        zero_division=0
    )
)

# Feature importance
print("\nFEATURE IMPORTANCE")
print("-------------------------")

for feature, importance in zip(
    FEATURES,
    risk_model.feature_importances_
):
    print(f"{feature}: {importance:.4f}")

# Save both models
joblib.dump(
    {
        "model": delay_model,
        "risk_model": risk_model,
        "features": FEATURES,
        "risk_thresholds": {
            "low_max": 59,
            "medium_max": 119,
            "high_min": 120
        }
    },
    MODEL_PATH
)

print("\nSUCCESS!")
print("Both ML models saved successfully.")
print("Location:", MODEL_PATH)