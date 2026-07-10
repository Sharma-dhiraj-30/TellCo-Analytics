"""Task 3 - Experience Analytics."""
from __future__ import annotations
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


def aggregate_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Per-customer aggregation of TCP retrans, RTT, throughput, handset type."""
    df = df.copy()
    df["TCP Retrans (Bytes)"] = (
        df["TCP DL Retrans. Vol (Bytes)"].fillna(0) + df["TCP UL Retrans. Vol (Bytes)"].fillna(0)
    )
    df["RTT (ms)"] = df[["Avg RTT DL (ms)", "Avg RTT UL (ms)"]].mean(axis=1)
    df["Throughput (kbps)"] = df[["Avg Bearer TP DL (kbps)", "Avg Bearer TP UL (kbps)"]].mean(axis=1)

    agg = df.groupby("MSISDN/Number").agg(
        **{
            "Avg TCP Retrans (Bytes)": ("TCP Retrans (Bytes)", "mean"),
            "Avg RTT (ms)": ("RTT (ms)", "mean"),
            "Avg Throughput (kbps)": ("Throughput (kbps)", "mean"),
        }
    ).reset_index()

    handset = df.groupby("MSISDN/Number")["Handset Type"].agg(
        lambda s: s.mode().iloc[0] if not s.mode().empty else "Unknown"
    ).reset_index()
    return agg.merge(handset, on="MSISDN/Number", how="left")


def top_bottom_frequent(series: pd.Series, n: int = 10) -> dict:
    return {
        "top": series.nlargest(n),
        "bottom": series.nsmallest(n),
        "most_frequent": series.value_counts().head(n),
    }


def cluster_experience(exp_df: pd.DataFrame, k: int = 3, random_state: int = 42):
    metrics = ["Avg TCP Retrans (Bytes)", "Avg RTT (ms)", "Avg Throughput (kbps)"]
    scaler = StandardScaler()
    X = scaler.fit_transform(exp_df[metrics])
    km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
    labels = km.fit_predict(X)
    out = exp_df.copy()
    out["experience_cluster"] = labels
    return out, km, scaler
