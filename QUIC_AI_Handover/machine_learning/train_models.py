
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)

# Project paths
PROJECT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT / "data" / "network_dataset.csv"
MODEL_DIR = PROJECT / "machine_learning" / "saved_models"
RESULTS_DIR = PROJECT / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

X = df[["latency", "packet_loss", "jitter", "throughput"]]
y = df["network_status"]

# Split dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Define models
models = {
    "Decision Tree": DecisionTreeClassifier(
        max_depth=5,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
}

results = []

# Train and evaluate
for name, model in models.items():

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, average="weighted"
    )
    recall = recall_score(
        y_test, predictions, average="weighted"
    )
    f1 = f1_score(
        y_test, predictions, average="weighted"
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

    # Save trained model
    model_path = MODEL_DIR / (
        name.lower().replace(" ", "_") + ".pkl"
    )

    joblib.dump(model, model_path)

    print(f"\n{name}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")

    print("\nClassification report:")
    print(classification_report(y_test, predictions))

# Save comparison results
results_df = pd.DataFrame(results)

results_df.to_csv(
    RESULTS_DIR / "model_comparison.csv",
    index=False
)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))
print("\nResults saved successfully!")
