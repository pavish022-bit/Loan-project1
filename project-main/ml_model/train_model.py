
# ==========================================
# FINTECH LOAN RISK & POLICY ADVISOR
# MACHINE LEARNING MODEL
# ==========================================

import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "loan_applicants.csv"

MODEL_DIR = BASE_DIR / "ml_model"

MODEL_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. LOAD DATASET
# ==========================================

print("\nLoading loan dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully!")

print("\nDataset Shape:")
print(df.shape)

print("\nFirst 5 Records:")
print(df.head())


# ==========================================
# 3. DATA CLEANING
# ==========================================

print("\nCleaning dataset...")

# Remove duplicate loan IDs if available
if "Loan_ID" in df.columns:
    df = df.drop_duplicates(subset="Loan_ID")

# Remove unnecessary spaces from column names
df.columns = df.columns.str.strip()

# Clean target values
df["Loan_Status"] = (
    df["Loan_Status"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Remove rows without a target value
df = df.dropna(subset=["Loan_Status"])

# Keep only valid target classes
df = df[df["Loan_Status"].isin(["Y", "N"])]

# Convert Dependents values such as 3+ into 3
if "Dependents" in df.columns:
    df["Dependents"] = (
        df["Dependents"]
        .replace("3+", "3")
    )

print("Data cleaning completed!")


# ==========================================
# 4. DEFINE FEATURES AND TARGET
# ==========================================

target_column = "Loan_Status"

categorical_features = [
    "Gender",
    "Married",
    "Dependents",
    "Education",
    "Self_Employed",
    "Property_Area"
]

numerical_features = [
    "ApplicantIncome",
    "CoapplicantIncome",
    "LoanAmount",
    "Loan_Amount_Term",
    "Credit_History"
]

feature_columns = (
    categorical_features + numerical_features
)

required_columns = feature_columns + [target_column]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

X = df[feature_columns].copy()

y = df[target_column].copy()

print("\nFeatures:")
print(X.columns.tolist())

print("\nTarget:")
print(y.value_counts())


# ==========================================
# 5. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))


# ==========================================
# 6. PREPROCESSING
# ==========================================

# Categorical data preprocessing
categorical_transformer = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        )
    ]
)

# Numerical data preprocessing
numerical_transformer = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        )
    ]
)

# Combine preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        (
            "cat",
            categorical_transformer,
            categorical_features
        ),
        (
            "num",
            numerical_transformer,
            numerical_features
        )
    ]
)


# ==========================================
# 7. CREATE MACHINE LEARNING MODELS
# ==========================================

models = {

    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )
}


# ==========================================
# 8. TRAIN AND EVALUATE MODELS
# ==========================================

results = []

trained_models = {}

best_model = None
best_model_name = None
best_f1 = -1

for model_name, classifier in models.items():

    print("\n================================")
    print("Training:", model_name)
    print("================================")

    # Create complete ML pipeline
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier)
        ]
    )

    # Train model
    pipeline.fit(X_train, y_train)

    # Predict test data
    predictions = pipeline.predict(X_test)

    # Evaluation metrics
    accuracy = accuracy_score(
        y_test, predictions
    )

    precision = precision_score(
        y_test,
        predictions,
        pos_label="Y",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        pos_label="Y",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        pos_label="Y",
        zero_division=0
    )

    # Display results
    print("\nAccuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=["N", "Y"]
    ))

    # Store results
    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1_Score": f1
    })

    trained_models[model_name] = pipeline

    # Select best model using F1 score
    if f1 > best_f1:
        best_f1 = f1
        best_model = pipeline
        best_model_name = model_name


# ==========================================
# 9. SAVE EVALUATION RESULTS
# ==========================================

results_df = pd.DataFrame(results)

results_path = (
    MODEL_DIR / "evaluation_results.csv"
)

results_df.to_csv(
    results_path,
    index=False
)

print("\nModel Comparison:")
print(results_df)


# ==========================================
# 10. SAVE BEST MODEL
# ==========================================

model_path = MODEL_DIR / "loan_model.joblib"

joblib.dump(best_model, model_path)

print("\n================================")
print("MACHINE LEARNING COMPLETED")
print("================================")

print("Best Model:", best_model_name)

print("Best F1 Score:", round(best_f1, 4))

print("Saved Model:", model_path)

print("Saved Evaluation:", results_path)
