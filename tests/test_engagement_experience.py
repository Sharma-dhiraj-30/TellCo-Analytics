import numpy as np
import pandas as pd
from tellco_analytics import engagement, experience


def make_engagement_df(n=60, seed=1):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "MSISDN/Number": np.arange(n),
        "Bearer Id": [f"b{i}" for i in range(n)],
        "Dur. (ms)": rng.integers(1000, 100000, n),
        "Total DL (Bytes)": rng.integers(1000, 1_000_000, n),
        "Total UL (Bytes)": rng.integers(100, 100_000, n),
    })


def test_aggregate_engagement_shape():
    df = make_engagement_df()
    out = engagement.aggregate_engagement(df)
    assert set(out.columns) >= {"MSISDN/Number", "Sessions Frequency", "Total Duration (ms)", "Total Traffic (Bytes)"}
    assert len(out) == df["MSISDN/Number"].nunique()


def test_normalize_and_cluster_assigns_k_clusters():
    df = make_engagement_df()
    eng = engagement.aggregate_engagement(df)
    clustered, km, scaler = engagement.normalize_and_cluster(eng, k=3)
    assert clustered["engagement_cluster"].nunique() <= 3
    assert "engagement_cluster" in clustered.columns


def make_experience_df(n=60, seed=2):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "MSISDN/Number": np.arange(n),
        "TCP DL Retrans. Vol (Bytes)": rng.integers(0, 1_000_000, n).astype(float),
        "TCP UL Retrans. Vol (Bytes)": rng.integers(0, 1_000_000, n).astype(float),
        "Avg RTT DL (ms)": rng.integers(1, 200, n).astype(float),
        "Avg RTT UL (ms)": rng.integers(1, 200, n).astype(float),
        "Avg Bearer TP DL (kbps)": rng.integers(1, 10000, n).astype(float),
        "Avg Bearer TP UL (kbps)": rng.integers(1, 10000, n).astype(float),
        "Handset Type": rng.choice(["iPhone", "Galaxy", "Pixel"], n),
    })


def test_aggregate_experience_columns():
    df = make_experience_df()
    out = experience.aggregate_experience(df)
    expected_cols = {"MSISDN/Number", "Avg TCP Retrans (Bytes)", "Avg RTT (ms)", "Avg Throughput (kbps)", "Handset Type"}
    assert expected_cols.issubset(set(out.columns))
    assert len(out) == df["MSISDN/Number"].nunique()


def test_cluster_experience_runs():
    df = make_experience_df()
    exp = experience.aggregate_experience(df)
    clustered, km, scaler = experience.cluster_experience(exp, k=3)
    assert "experience_cluster" in clustered.columns
