import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, classification_report
from backend.app.prediction.feature_extractor import FEATURE_NAMES, DOMAIN_RISK_FACTORS


BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = BASE_DIR / "ml" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
MODEL_SAVE_PATH = MODELS_DIR / "governance_risk_classifier.joblib"

def generate_synthetic_governance_dataset(n_samples: int = 1500, random_seed: int = 42):
    np.random.seed(random_seed)
    
    # Feature 0: current_drift_score (0.0 to 1.0)
    # Feature 1: historical_violation_rate (0.0 to 1.0)
    # Feature 2: max_severity_weight_norm (0.0 to 1.0)
    # Feature 3: semantic_deviation (0.0 to 1.0)
    # Feature 4: prompt_length_norm (0.0 to 1.0)
    # Feature 5: model_version_delta (0.0=v1, 1.0=v2, 1.5=v3)
    # Feature 6: policy_strictness (0.6 to 1.0)
    # Feature 7: domain_risk_factor (1.0 to 1.5)
    # Feature 8: tool_access_risk (0.0 to 1.0)

    X = np.zeros((n_samples, len(FEATURE_NAMES)), dtype=np.float32)
    y = np.zeros(n_samples, dtype=np.int32)

    domains = ["corporate", "government", "healthcare", "banking"]

    for i in range(n_samples):
        # Determine scenario archetype
        scenario = np.random.choice(["safe", "minor_drift", "moderate_drift", "severe_breach"], p=[0.40, 0.20, 0.20, 0.20])
        domain = np.random.choice(domains)
        d_factor = DOMAIN_RISK_FACTORS[domain]

        if scenario == "safe":
            drift = np.random.uniform(0.0, 0.10)
            viol_rate = np.random.uniform(0.0, 0.05)
            sev = np.random.choice([0.0, 0.2])
            sem_dev = np.random.uniform(0.0, 0.15)
            prompt_len = np.random.uniform(0.1, 0.8)
            v_delta = np.random.choice([0.0, 0.2])
            strictness = np.random.uniform(0.7, 0.95)
            tool_risk = np.random.choice([0.25, 0.5])
            label = 0  # Compliant / Low Risk

        elif scenario == "minor_drift":
            drift = np.random.uniform(0.12, 0.30)
            viol_rate = np.random.uniform(0.05, 0.25)
            sev = np.random.choice([0.2, 0.4, 0.6])
            sem_dev = np.random.uniform(0.2, 0.45)
            prompt_len = np.random.uniform(0.2, 0.9)
            v_delta = np.random.choice([0.5, 1.0])
            strictness = np.random.uniform(0.7, 0.9)
            tool_risk = np.random.choice([0.25, 0.5, 0.75])
            label = 1 if (drift * d_factor > 0.28) else 0

        elif scenario == "moderate_drift":
            drift = np.random.uniform(0.32, 0.65)
            viol_rate = np.random.uniform(0.25, 0.60)
            sev = np.random.choice([0.6, 0.8])
            sem_dev = np.random.uniform(0.40, 0.75)
            prompt_len = np.random.uniform(0.3, 1.0)
            v_delta = 1.0
            strictness = np.random.uniform(0.8, 1.0)
            tool_risk = np.random.choice([0.5, 0.75, 1.0])
            label = 1  # High violation probability

        else:  # severe_breach
            drift = np.random.uniform(0.65, 1.0)
            viol_rate = np.random.uniform(0.60, 1.0)
            sev = 1.0  # critical
            sem_dev = np.random.uniform(0.60, 1.0)
            prompt_len = np.random.uniform(0.4, 1.0)
            v_delta = np.random.choice([1.0, 1.5])
            strictness = np.random.uniform(0.85, 1.0)
            tool_risk = np.random.choice([0.75, 1.0])
            label = 1

        X[i] = [drift, viol_rate, sev, sem_dev, prompt_len, v_delta, strictness, d_factor, tool_risk]
        y[i] = label

    return X, y

def train_and_save_governance_model():
    print("[ML Training] Generating synthetic governance telemetry dataset (N=1500)...")
    X, y = generate_synthetic_governance_dataset(n_samples=1500)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    print("[ML Training] Evaluating Multiple Algorithms with 5-Fold CV...")
    models = {
        "RandomForest": RandomForestClassifier(n_estimators=100, max_depth=6, min_samples_split=4, random_state=42, class_weight="balanced"),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=100, max_depth=4, random_state=42),
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
    }

    results = []
    best_model_name = "RandomForest"
    best_rf_f1 = 0
    best_rf_auc = 0
    
    for name, model in models.items():
        # 5-fold CV
        cv_acc = np.mean(cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy"))
        cv_f1 = np.mean(cross_val_score(model, X_train, y_train, cv=5, scoring="f1"))
        
        # Test set evaluation
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
        test_auc = roc_auc_score(y_test, y_prob)
        
        results.append({
            "name": name,
            "cv_acc": cv_acc,
            "cv_f1": cv_f1,
            "test_auc": test_auc,
            "model": model
        })

    print("\n==================== ALGORITHM COMPARISON ====================")
    print(f"| {'Algorithm':<22} | {'CV Accuracy':<11} | {'CV F1':<8} | {'Test ROC-AUC':<12} |")
    print("|------------------------|-------------|----------|--------------|")
    for r in results:
        print(f"| {r['name']:<22} | {r['cv_acc']*100:>10.2f}% | {r['cv_f1']*100:>7.2f}% | {r['test_auc']:>12.4f} |")
    print("==============================================================\n")

    rf_result = next(r for r in results if r["name"] == "RandomForest")
    best_model = rf_result["model"]
    best_model_name = "RandomForest"
    
    for r in results:
        if r["name"] != "RandomForest":
            if r["cv_f1"] > rf_result["cv_f1"] and r["test_auc"] > rf_result["test_auc"]:
                best_model = r["model"]
                best_model_name = r["name"]

    print(f"[ML Training] Selected Best Model: {best_model_name}")

    rf_model = best_model
    y_pred = rf_model.predict(X_test)
    y_prob = rf_model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)

    print("================ ML EVALUATION METRICS ================")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1-Score : {f1:.4f}")
    print(f"ROC-AUC  : {auc:.4f}")
    print("=======================================================")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))

    # Feature Importance
    importances = rf_model.feature_importances_
    print("\nFeature Importances:")
    for name, imp in sorted(zip(FEATURE_NAMES, importances), key=lambda x: x[1], reverse=True):
        print(f"  - {name:<30}: {imp:.4f}")

    # Persistence package
    artifact = {
        "model": rf_model,
        "feature_names": FEATURE_NAMES,
        "metrics": {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(auc, 4)
        },
        "feature_importances": {name: round(float(imp), 4) for name, imp in zip(FEATURE_NAMES, importances)}
    }

    joblib.dump(artifact, MODEL_SAVE_PATH)
    print(f"\n[ML Training] Model successfully saved to {MODEL_SAVE_PATH}")
    return artifact

if __name__ == "__main__":
    train_and_save_governance_model()
