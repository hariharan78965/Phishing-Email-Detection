"""
Model pipeline: TF-IDF + hand-crafted features → RandomForest.
Handles training, evaluation, saving, loading, and prediction.
"""

import os
import json
import joblib
import numpy as np

from sklearn.pipeline          import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble          import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model      import LogisticRegression
from sklearn.svm               import LinearSVC
from sklearn.base              import BaseEstimator, TransformerMixin
from sklearn.model_selection   import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics           import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report, roc_auc_score,
)

from model.dataset  import EMAILS
from model.features import extract_features, FEATURE_NAMES


# ── Custom transformer ────────────────────────────────────────────────────────

class HandFeatureTransformer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        return np.array([extract_features(t) for t in X])


# ── Pipeline builder ──────────────────────────────────────────────────────────

def build_pipeline(classifier_name: str = "random_forest") -> Pipeline:
    word_tfidf = TfidfVectorizer(
        analyzer="word", ngram_range=(1, 2),
        max_features=5000, sublinear_tf=True,
        stop_words="english", min_df=1,
    )
    char_tfidf = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5),
        max_features=3000, sublinear_tf=True, min_df=1,
    )
    union = FeatureUnion([
        ("word_tfidf",    word_tfidf),
        ("char_tfidf",    char_tfidf),
        ("hand_features", HandFeatureTransformer()),
    ])

    clfs = {
        "random_forest":       RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        "logistic_regression": LogisticRegression(C=1.0, max_iter=1000, random_state=42),
        "gradient_boosting":   GradientBoostingClassifier(n_estimators=150, random_state=42),
        "linear_svc":          LinearSVC(C=1.0, max_iter=2000, random_state=42),
    }
    return Pipeline([("features", union), ("classifier", clfs.get(classifier_name, clfs["random_forest"]))])


# ── Train ─────────────────────────────────────────────────────────────────────

def train_model(
    save_path_model: str = "models/phishing_model.pkl",
    save_path_vec:   str = "models/vectorizer.pkl",
    classifier_name: str = "random_forest",
    test_size:       float = 0.25,
) -> dict:

    texts  = [e[0] for e in EMAILS]
    labels = [e[1] for e in EMAILS]

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_size, random_state=42, stratify=labels
    )

    pipeline = build_pipeline(classifier_name)
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    try:
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        auc    = round(roc_auc_score(y_test, y_prob), 4)
    except AttributeError:
        auc = None

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    cv_scores = cross_val_score(
        pipeline, texts, labels,
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
        scoring="accuracy",
    )

    metrics = {
        "classifier":       classifier_name,
        "train_size":       len(X_train),
        "test_size":        len(X_test),
        "accuracy":         round(accuracy_score(y_test, y_pred), 4),
        "precision":        round(precision_score(y_test, y_pred), 4),
        "recall":           round(recall_score(y_test, y_pred), 4),
        "f1_score":         round(f1_score(y_test, y_pred), 4),
        "roc_auc":          auc,
        "cv_mean_accuracy": round(float(cv_scores.mean()), 4),
        "cv_std_accuracy":  round(float(cv_scores.std()),  4),
        "confusion_matrix": {"TP": int(tp), "TN": int(tn), "FP": int(fp), "FN": int(fn)},
        "classification_report": classification_report(
            y_test, y_pred, target_names=["Safe", "Phishing"], output_dict=True
        ),
        "test_predictions": [
            {
                "text":      X_test[i][:100] + ("..." if len(X_test[i]) > 100 else ""),
                "actual":    int(y_test[i]),
                "predicted": int(y_pred[i]),
                "correct":   int(y_test[i]) == int(y_pred[i]),
            }
            for i in range(len(X_test))
        ],
    }

    os.makedirs(os.path.dirname(save_path_model), exist_ok=True)
    joblib.dump(pipeline, save_path_model)
    joblib.dump({"info": "vectorizer embedded in pipeline"}, save_path_vec)
    with open(save_path_model.replace(".pkl", "_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    return metrics


# ── Predict ───────────────────────────────────────────────────────────────────

def predict_email(text: str, model_path: str = "models/phishing_model.pkl") -> dict:
    pipeline = joblib.load(model_path)
    pred     = pipeline.predict([text])[0]
    try:
        proba      = pipeline.predict_proba([text])[0]
        phish_prob = float(proba[1])
        safe_prob  = float(proba[0])
    except AttributeError:
        score      = float(pipeline.decision_function([text])[0])
        phish_prob = float(1 / (1 + np.exp(-score)))
        safe_prob  = 1 - phish_prob

    return {
        "label":                int(pred),
        "verdict":              "Phishing" if pred == 1 else "Safe",
        "phishing_probability": round(phish_prob, 4),
        "safe_probability":     round(safe_prob,  4),
        "confidence":           round(max(phish_prob, safe_prob), 4),
    }


# ── Load metrics ──────────────────────────────────────────────────────────────

def get_metrics(model_path: str = "models/phishing_model.pkl") -> dict:
    metrics_path = model_path.replace(".pkl", "_metrics.json")
    if os.path.exists(metrics_path):
        with open(metrics_path) as f:
            return json.load(f)
    return train_model(model_path)
