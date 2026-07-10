"""Task 2 - User Engagement Analysis."""
from __future__ import annotations
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from .cleaning import APP_COLUMNS


def aggregate_engagement(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate engagement metrics per customer: session frequency, duration, total traffic."""
    df = df.copy()
    df["Total Traffic (Bytes)"] = df["Total DL (Bytes)"] + df["Total UL (Bytes)"]
    agg = df.groupby("MSISDN/Number").agg(
        **{
            "Sessions Frequency": ("Bearer Id", "count"),
            "Total Duration (ms)": ("Dur. (ms)", "sum"),
            "Total Traffic (Bytes)": ("Total Traffic (Bytes)", "sum"),
        }
    ).reset_index()
    return agg


def top_10_per_metric(engagement_df: pd.DataFrame) -> dict:
    return {
        "Sessions Frequency": engagement_df.nlargest(10, "Sessions Frequency"),
        "Total Duration (ms)": engagement_df.nlargest(10, "Total Duration (ms)"),
        "Total Traffic (Bytes)": engagement_df.nlargest(10, "Total Traffic (Bytes)"),
    }


def normalize_and_cluster(engagement_df: pd.DataFrame, k: int = 3, random_state: int = 42):
    metrics = ["Sessions Frequency", "Total Duration (ms)", "Total Traffic (Bytes)"]
    scaler = StandardScaler()
    X = scaler.fit_transform(engagement_df[metrics])
    km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
    labels = km.fit_predict(X)
    out = engagement_df.copy()
    out["engagement_cluster"] = labels
    return out, km, scaler


def cluster_summary(clustered_df: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    return clustered_df.groupby("engagement_cluster")[metrics].agg(["min", "max", "mean", "sum"])


def top_engaged_users_per_app(df: pd.DataFrame, n: int = 10) -> dict:
    result = {}
    for app, (dl, ul) in APP_COLUMNS.items():
        total_col = f"_tmp_total_{app}"
        tmp = df.copy()
        tmp[total_col] = tmp[dl].fillna(0) + tmp[ul].fillna(0)
        agg = tmp.groupby("MSISDN/Number")[total_col].sum().reset_index()
        result[app] = agg.nlargest(n, total_col)
    return result


def elbow_method(engagement_df: pd.DataFrame, k_range=range(1, 10), random_state: int = 42):
    metrics = ["Sessions Frequency", "Total Duration (ms)", "Total Traffic (Bytes)"]
    scaler = StandardScaler()
    X = scaler.fit_transform(engagement_df[metrics])
    inertias = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        km.fit(X)
        inertias.append(km.inertia_)
    return list(k_range), inertias
