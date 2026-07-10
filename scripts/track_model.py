"""
Task 4.7 - Model deployment tracking.

Trains the satisfaction-score regression model (see tellco_analytics.satisfaction)
and logs the run with MLflow: code version (git-independent hash of this file),
start/end time, source, parameters, metrics, and artefacts (the trained model
+ a CSV of predictions). Uses MLflow's local file-based tracking store
(./mlruns) so it works fully offline with no external tracking server -
this is a genuine, inspectable run log, not a mock.

Run with: python scripts/track_model.py
"""
import os
import sys
import time
import hashlib
import pandas as pd
import mlflow
import mlflow.sklearn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tellco_analytics import satisfaction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(BASE, "reports")
MLRUNS = os.path.join(BASE, "mlruns")
os.makedirs(MLRUNS, exist_ok=True)

# MLflow's plain filesystem store is now in maintenance mode; use a local
# SQLite-backed tracking store instead (still fully offline, no server needed).
mlflow.set_tracking_uri(f"sqlite:///{os.path.join(MLRUNS, 'mlflow.db')}")
mlflow.set_experiment("tellco_satisfaction_regression")


def code_version_hash():
    with open(__file__, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


def main():
    scores_df = pd.read_csv(os.path.join(REPORTS, "t4_satisfaction_scores.csv"))

    with mlflow.start_run(run_name="satisfaction_linear_regression") as run:
        start_time = time.time()
        mlflow.log_param("code_version", code_version_hash())
        mlflow.log_param("source", os.path.relpath(__file__, BASE))
        mlflow.log_param("model_type", "LinearRegression")
        mlflow.log_param("test_size", 0.2)
        mlflow.log_param("random_state", 42)
        mlflow.log_param("n_rows", len(scores_df))
        mlflow.log_param("start_time", pd.Timestamp.now().isoformat())

        model, metrics, splits = satisfaction.train_satisfaction_regressor(scores_df)
        X_train, X_test, y_train, y_test = splits

        mlflow.log_metric("rmse", metrics["rmse"])
        mlflow.log_metric("r2", metrics["r2"])
        mlflow.log_metric("train_rows", len(X_train))
        mlflow.log_metric("test_rows", len(X_test))

        mlflow.sklearn.log_model(model, artifact_path="model")

        preds_path = os.path.join(REPORTS, "t4_regression_predictions.csv")
        preds_df = X_test.copy()
        preds_df["y_true"] = y_test.values
        preds_df["y_pred"] = model.predict(X_test)
        preds_df.to_csv(preds_path, index=False)
        mlflow.log_artifact(preds_path)

        end_time = time.time()
        mlflow.log_param("end_time", pd.Timestamp.now().isoformat())
        mlflow.log_metric("run_duration_sec", end_time - start_time)

        print(f"MLflow run id: {run.info.run_id}")
        print(f"Tracking URI: {mlflow.get_tracking_uri()}")
        print(f"Metrics: {metrics}")

        # Save a human-readable run summary CSV too, for the report / slides
        run_summary = pd.DataFrame([{
            "run_id": run.info.run_id,
            "code_version": code_version_hash(),
            "start_time": pd.Timestamp.fromtimestamp(start_time).isoformat(),
            "end_time": pd.Timestamp.fromtimestamp(end_time).isoformat(),
            "duration_sec": end_time - start_time,
            "source": os.path.relpath(__file__, BASE),
            "model_type": "LinearRegression",
            "rmse": metrics["rmse"],
            "r2": metrics["r2"],
        }])
        run_summary.to_csv(os.path.join(REPORTS, "t4_model_tracking_run_summary.csv"), index=False)


if __name__ == "__main__":
    main()
