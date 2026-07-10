"""Task 4 - Satisfaction Analysis."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score


def _least_engaged_cluster(engagement_clustered: pd.DataFrame) -> int:
    """The cluster with the lowest mean total traffic is the 'least engaged' cluster."""
    means = engagement_clustered.groupby("engagement_cluster")["Total Traffic (Bytes)"].mean()
    return int(means.idxmin())


def _worst_experience_cluster(experience_clustered: pd.DataFrame) -> int:
    """The cluster with the highest mean RTT + TCP retrans and lowest throughput is 'worst'."""
    g = experience_clustered.groupby("experience_cluster").agg(
        {"Avg RTT (ms)": "mean", "Avg TCP Retrans (Bytes)": "mean", "Avg Throughput (kbps)": "mean"}
    )
    # Rank: higher RTT+retrans and lower throughput => worse. Build a composite score.
    score = g["Avg RTT (ms)"].rank() + g["Avg TCP Retrans (Bytes)"].rank() - g["Avg Throughput (kbps)"].rank()
    return int(score.idxmax())


def compute_scores(engagement_clustered: pd.DataFrame, experience_clustered: pd.DataFrame,
                    engagement_scaler: StandardScaler, experience_scaler: StandardScaler,
                    engagement_km: KMeans, experience_km: KMeans) -> pd.DataFrame:
    eng_metrics = ["Sessions Frequency", "Total Duration (ms)", "Total Traffic (Bytes)"]
    exp_metrics = ["Avg TCP Retrans (Bytes)", "Avg RTT (ms)", "Avg Throughput (kbps)"]

    least_engaged = _least_engaged_cluster(engagement_clustered)
    worst_exp = _worst_experience_cluster(experience_clustered)

    least_engaged_center = engagement_km.cluster_centers_[least_engaged]
    worst_exp_center = experience_km.cluster_centers_[worst_exp]

    eng_X = engagement_scaler.transform(engagement_clustered[eng_metrics])
    exp_X = experience_scaler.transform(experience_clustered[exp_metrics])

    engagement_clustered = engagement_clustered.copy()
    experience_clustered = experience_clustered.copy()
    engagement_clustered["engagement_score"] = np.linalg.norm(eng_X - least_engaged_center, axis=1)
    experience_clustered["experience_score"] = np.linalg.norm(exp_X - worst_exp_center, axis=1)

    merged = engagement_clustered[["MSISDN/Number", "engagement_score"]].merge(
        experience_clustered[["MSISDN/Number", "experience_score"]], on="MSISDN/Number", how="inner"
    )
    merged["satisfaction_score"] = merged[["engagement_score", "experience_score"]].mean(axis=1)
    return merged


def top_10_satisfied(scores_df: pd.DataFrame) -> pd.DataFrame:
    return scores_df.nlargest(10, "satisfaction_score")


def train_satisfaction_regressor(scores_df: pd.DataFrame, random_state: int = 42):
    X = scores_df[["engagement_score", "experience_score"]]
    y = scores_df["satisfaction_score"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=random_state)
    model = LinearRegression()
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    metrics = {
        "rmse": float(np.sqrt(mean_squared_error(y_test, preds))),
        "r2": float(r2_score(y_test, preds)),
    }
    return model, metrics, (X_train, X_test, y_train, y_test)


def cluster_satisfaction(scores_df: pd.DataFrame, k: int = 2, random_state: int = 42):
    X = scores_df[["engagement_score", "experience_score"]]
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
    labels = km.fit_predict(Xs)
    out = scores_df.copy()
    out["satisfaction_cluster"] = labels
    return out, km
