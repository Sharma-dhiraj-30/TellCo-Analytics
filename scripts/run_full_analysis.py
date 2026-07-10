"""
Master pipeline: runs Task 1 (Overview) -> Task 2 (Engagement) ->
Task 3 (Experience) -> Task 4 (Satisfaction), saving every artefact
(CSV tables + PNG charts) needed for the report/slides/dashboard into
./reports/.

Run with:  python scripts/run_full_analysis.py
"""
import os
import sys
import json
import time
import pickle
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tellco_analytics import cleaning, features, engagement, experience, satisfaction
from tellco_analytics.feature_store import FeatureStore

sns.set_style("whitegrid")
REPORTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
os.makedirs(REPORTS, exist_ok=True)
FIG = os.path.join(REPORTS, "figures")
os.makedirs(FIG, exist_ok=True)


def savefig(name):
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, name), dpi=140, bbox_inches="tight")
    plt.close()


def main():
    t0 = time.time()
    print("Loading raw data...")
    df_raw = pd.read_pickle(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "telecom_raw.pkl"))
    print(f"Raw shape: {df_raw.shape}")

    # ---------------- Cleaning ----------------
    print("Cleaning data (missing values + outlier treatment)...")
    df = cleaning.clean_pipeline(df_raw)
    df.to_pickle(os.path.join(REPORTS, "cleaned_data.pkl"))
    missing_before = df_raw.isna().sum().sum()
    missing_after = df.isna().sum().sum()
    with open(os.path.join(REPORTS, "cleaning_summary.json"), "w") as f:
        json.dump({"missing_before": int(missing_before), "missing_after": int(missing_after),
                    "rows": int(len(df)), "cols": int(df.shape[1])}, f, indent=2)
    print(f"Missing values: {missing_before} -> {missing_after}")

    # ============================================================
    # TASK 1 - USER OVERVIEW ANALYSIS
    # ============================================================
    print("\n=== TASK 1: User Overview ===")
    top_hs = features.top_handsets(df, 10)
    top_hs.to_csv(os.path.join(REPORTS, "t1_top10_handsets.csv"))
    plt.figure(figsize=(9, 5))
    top_hs.sort_values().plot(kind="barh", color="#1C7293")
    plt.title("Top 10 Handsets Used by Customers")
    plt.xlabel("Number of xDR Sessions")
    savefig("t1_top10_handsets.png")

    top_mfr = features.top_manufacturers(df, 3)
    top_mfr.to_csv(os.path.join(REPORTS, "t1_top3_manufacturers.csv"))
    plt.figure(figsize=(6, 5))
    top_mfr.plot(kind="bar", color="#065A82")
    plt.title("Top 3 Handset Manufacturers")
    plt.ylabel("Number of xDR Sessions")
    plt.xticks(rotation=20)
    savefig("t1_top3_manufacturers.png")

    top_per_mfr = features.top_handsets_per_manufacturer(df, top_mfr.index.tolist(), 5)
    with pd.ExcelWriter(os.path.join(REPORTS, "t1_top5_handsets_per_manufacturer.xlsx")) as writer:
        for mfr, s in top_per_mfr.items():
            s.to_frame("sessions").to_excel(writer, sheet_name=mfr[:31])

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    for ax, (mfr, s) in zip(axes, top_per_mfr.items()):
        s.sort_values().plot(kind="barh", ax=ax, color="#21295C")
        ax.set_title(mfr)
    plt.suptitle("Top 5 Handsets per Top 3 Manufacturer")
    savefig("t1_top5_per_manufacturer.png")

    user_overview = features.aggregate_user_overview(df)
    user_overview.to_csv(os.path.join(REPORTS, "t1_user_overview_aggregated.csv"), index=False)

    # Basic metrics
    numeric_desc = df.select_dtypes(include=[np.number]).describe().T
    numeric_desc.to_csv(os.path.join(REPORTS, "t1_basic_metrics_describe.csv"))

    # Non-graphical univariate: dispersion params
    quant_vars = ["Dur. (ms)", "Total DL (Bytes)", "Total UL (Bytes)",
                  "Avg RTT DL (ms)", "Avg Bearer TP DL (kbps)"]
    dispersion = pd.DataFrame({
        "range": df[quant_vars].max() - df[quant_vars].min(),
        "variance": df[quant_vars].var(),
        "std": df[quant_vars].std(),
        "IQR": df[quant_vars].quantile(0.75) - df[quant_vars].quantile(0.25),
        "CV": df[quant_vars].std() / df[quant_vars].mean(),
    })
    dispersion.to_csv(os.path.join(REPORTS, "t1_dispersion_parameters.csv"))

    # Graphical univariate
    for col in quant_vars:
        plt.figure(figsize=(7, 4))
        sns.histplot(df[col], bins=50, color="#028090", kde=True)
        plt.title(f"Distribution of {col}")
        safe_name = col.replace('/', '_').replace(' ', '_').replace('.', '').replace('(', '').replace(')', '')
        savefig(f"t1_univariate_{safe_name}.png")

    # Bivariate: each app vs total DL+UL
    df_app = features.add_app_totals(df)
    app_total_cols = [f"Total {app} (Bytes)" for app in cleaning.APP_COLUMNS]
    df_app["Total Data (Bytes)"] = df_app["Total DL (Bytes)"] + df_app["Total UL (Bytes)"]
    bivariate_corr = {}
    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    axes = axes.flatten()
    for i, col in enumerate(app_total_cols):
        axes[i].scatter(df_app[col], df_app["Total Data (Bytes)"], s=3, alpha=0.3, color="#990011")
        axes[i].set_title(col.replace(" (Bytes)", ""))
        axes[i].set_xlabel(col)
        axes[i].set_ylabel("Total DL+UL (Bytes)")
        bivariate_corr[col] = df_app[col].corr(df_app["Total Data (Bytes)"])
    for j in range(len(app_total_cols), len(axes)):
        fig.delaxes(axes[j])
    plt.suptitle("Bivariate Analysis: Each Application vs Total Data Volume")
    savefig("t1_bivariate_app_vs_total.png")
    pd.Series(bivariate_corr, name="correlation_with_total").to_csv(os.path.join(REPORTS, "t1_bivariate_correlations.csv"))

    # Variable transformation: decile classes by total duration
    user_dur = df.groupby("MSISDN/Number")["Dur. (ms)"].sum().reset_index()
    user_dur["decile"] = pd.qcut(user_dur["Dur. (ms)"], 10, labels=False, duplicates="drop") + 1
    user_dur_data = user_dur.merge(
        df_app.groupby("MSISDN/Number")["Total Data (Bytes)"].sum().reset_index(),
        on="MSISDN/Number"
    )
    top5_deciles = user_dur_data[user_dur_data["decile"] >= user_dur_data["decile"].max() - 4]
    decile_summary = top5_deciles.groupby("decile")["Total Data (Bytes)"].sum().sort_index()
    decile_summary.to_csv(os.path.join(REPORTS, "t1_top5_decile_total_data.csv"))
    plt.figure(figsize=(7, 4))
    decile_summary.plot(kind="bar", color="#F96167")
    plt.title("Total Data (DL+UL) per Top-5 Decile Classes (by Duration)")
    plt.ylabel("Total Data (Bytes)")
    savefig("t1_decile_total_data.png")

    # Correlation matrix across app data
    corr_matrix = df_app[app_total_cols].corr()
    corr_matrix.to_csv(os.path.join(REPORTS, "t1_app_correlation_matrix.csv"))
    plt.figure(figsize=(8, 6))
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0)
    plt.title("Correlation Matrix: Application Data Usage")
    savefig("t1_correlation_heatmap.png")

    # PCA
    pca_input = df_app[app_total_cols].fillna(0)
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(pca_input)
    explained_var = pca.explained_variance_ratio_
    with open(os.path.join(REPORTS, "t1_pca_summary.json"), "w") as f:
        json.dump({"explained_variance_ratio": explained_var.tolist(),
                    "cumulative_variance": float(explained_var.sum())}, f, indent=2)
    plt.figure(figsize=(7, 6))
    plt.scatter(pca_result[:, 0], pca_result[:, 1], s=3, alpha=0.3, color="#2C5F2D")
    plt.xlabel(f"PC1 ({explained_var[0]*100:.1f}% var)")
    plt.ylabel(f"PC2 ({explained_var[1]*100:.1f}% var)")
    plt.title("PCA: Application Usage (2 Components)")
    savefig("t1_pca_scatter.png")

    print(f"Task 1 complete. ({time.time()-t0:.1f}s elapsed)")

    # ============================================================
    # TASK 2 - USER ENGAGEMENT ANALYSIS
    # ============================================================
    print("\n=== TASK 2: User Engagement ===")
    eng_df = engagement.aggregate_engagement(df)
    top10_metrics = engagement.top_10_per_metric(eng_df)
    with pd.ExcelWriter(os.path.join(REPORTS, "t2_top10_per_engagement_metric.xlsx")) as writer:
        for metric, sub in top10_metrics.items():
            sub.to_excel(writer, sheet_name=metric[:31], index=False)

    eng_clustered, eng_km, eng_scaler = engagement.normalize_and_cluster(eng_df, k=3)
    eng_clustered.to_csv(os.path.join(REPORTS, "t2_engagement_clusters.csv"), index=False)

    metrics = ["Sessions Frequency", "Total Duration (ms)", "Total Traffic (Bytes)"]
    cluster_stats = engagement.cluster_summary(eng_clustered, metrics)
    cluster_stats.to_csv(os.path.join(REPORTS, "t2_cluster_summary_stats.csv"))

    plt.figure(figsize=(8, 5))
    sns.boxplot(data=eng_clustered, x="engagement_cluster", y="Total Traffic (Bytes)", palette="viridis")
    plt.title("Total Traffic Distribution by Engagement Cluster")
    savefig("t2_cluster_traffic_boxplot.png")

    plt.figure(figsize=(8, 6))
    scatter = plt.scatter(eng_clustered["Total Duration (ms)"], eng_clustered["Total Traffic (Bytes)"],
                           c=eng_clustered["engagement_cluster"], cmap="viridis", s=6, alpha=0.5)
    plt.xlabel("Total Duration (ms)")
    plt.ylabel("Total Traffic (Bytes)")
    plt.title("Engagement Clusters (k=3)")
    plt.colorbar(scatter, label="Cluster")
    savefig("t2_cluster_scatter.png")

    top_per_app = engagement.top_engaged_users_per_app(df, 10)
    app_totals_sum = {app: df_app[f"Total {app} (Bytes)"].sum() for app in cleaning.APP_COLUMNS}
    top3_apps = sorted(app_totals_sum, key=app_totals_sum.get, reverse=True)[:3]
    plt.figure(figsize=(8, 5))
    pd.Series(app_totals_sum).sort_values(ascending=False).plot(kind="bar", color="#00A896")
    plt.title("Total Traffic by Application (All Users)")
    plt.ylabel("Total Bytes")
    savefig("t2_top3_apps_usage.png")
    with open(os.path.join(REPORTS, "t2_top3_most_used_apps.json"), "w") as f:
        json.dump(top3_apps, f)

    ks, inertias = engagement.elbow_method(eng_df, range(1, 10))
    plt.figure(figsize=(7, 4))
    plt.plot(ks, inertias, marker="o", color="#F9E795")
    plt.plot(ks, inertias, color="#2F3C7E")
    plt.xlabel("k")
    plt.ylabel("Inertia")
    plt.title("Elbow Method for Optimal k (Engagement Clustering)")
    savefig("t2_elbow_method.png")

    print(f"Task 2 complete. ({time.time()-t0:.1f}s elapsed)")

    # ============================================================
    # TASK 3 - EXPERIENCE ANALYTICS
    # ============================================================
    print("\n=== TASK 3: Experience Analytics ===")
    exp_df = experience.aggregate_experience(df)
    exp_df.to_csv(os.path.join(REPORTS, "t3_experience_aggregated.csv"), index=False)

    tcp_tbf = experience.top_bottom_frequent(df["TCP DL Retrans. Vol (Bytes)"].dropna(), 10)
    rtt_tbf = experience.top_bottom_frequent(df["Avg RTT DL (ms)"].dropna(), 10)
    tp_tbf = experience.top_bottom_frequent(df["Avg Bearer TP DL (kbps)"].dropna(), 10)
    with pd.ExcelWriter(os.path.join(REPORTS, "t3_top_bottom_frequent.xlsx")) as writer:
        for name, tbf in [("TCP", tcp_tbf), ("RTT", rtt_tbf), ("Throughput", tp_tbf)]:
            for kind, series in tbf.items():
                series.to_frame("value").to_excel(writer, sheet_name=f"{name}_{kind}"[:31])

    tp_by_handset = df.groupby("Handset Type")["Avg Bearer TP DL (kbps)"].mean().sort_values(ascending=False)
    tp_by_handset.head(15).to_csv(os.path.join(REPORTS, "t3_throughput_by_handset.csv"))
    plt.figure(figsize=(9, 6))
    tp_by_handset.head(15).sort_values().plot(kind="barh", color="#69A297")
    plt.title("Avg Downlink Throughput by Handset Type (Top 15)")
    plt.xlabel("Avg Throughput DL (kbps)")
    savefig("t3_throughput_by_handset.png")

    tcp_by_handset = df.groupby("Handset Type")["TCP DL Retrans. Vol (Bytes)"].mean().sort_values(ascending=False)
    tcp_by_handset.head(15).to_csv(os.path.join(REPORTS, "t3_tcp_retrans_by_handset.csv"))
    plt.figure(figsize=(9, 6))
    tcp_by_handset.head(15).sort_values().plot(kind="barh", color="#B85042")
    plt.title("Avg TCP DL Retransmission by Handset Type (Top 15)")
    plt.xlabel("Avg TCP DL Retrans. Vol (Bytes)")
    savefig("t3_tcp_retrans_by_handset.png")

    exp_clustered, exp_km, exp_scaler = experience.cluster_experience(exp_df, k=3)
    exp_clustered.to_csv(os.path.join(REPORTS, "t3_experience_clusters.csv"), index=False)

    plt.figure(figsize=(8, 6))
    scatter = plt.scatter(exp_clustered["Avg RTT (ms)"], exp_clustered["Avg Throughput (kbps)"],
                           c=exp_clustered["experience_cluster"], cmap="plasma", s=6, alpha=0.5)
    plt.xlabel("Avg RTT (ms)")
    plt.ylabel("Avg Throughput (kbps)")
    plt.title("Experience Clusters (k=3)")
    plt.colorbar(scatter, label="Cluster")
    savefig("t3_cluster_scatter.png")

    exp_cluster_desc = exp_clustered.groupby("experience_cluster")[
        ["Avg TCP Retrans (Bytes)", "Avg RTT (ms)", "Avg Throughput (kbps)"]
    ].mean()
    exp_cluster_desc.to_csv(os.path.join(REPORTS, "t3_cluster_description.csv"))

    print(f"Task 3 complete. ({time.time()-t0:.1f}s elapsed)")

    # ============================================================
    # TASK 4 - SATISFACTION ANALYSIS
    # ============================================================
    print("\n=== TASK 4: Satisfaction Analysis ===")
    scores_df = satisfaction.compute_scores(eng_clustered, exp_clustered, eng_scaler, exp_scaler, eng_km, exp_km)
    scores_df.to_csv(os.path.join(REPORTS, "t4_satisfaction_scores.csv"), index=False)

    top10_satisfied = satisfaction.top_10_satisfied(scores_df)
    top10_satisfied.to_csv(os.path.join(REPORTS, "t4_top10_satisfied.csv"), index=False)

    model, reg_metrics, splits = satisfaction.train_satisfaction_regressor(scores_df)
    with open(os.path.join(REPORTS, "t4_regression_metrics.json"), "w") as f:
        json.dump(reg_metrics, f, indent=2)
    with open(os.path.join(REPORTS, "t4_regression_model.pkl"), "wb") as f:
        pickle.dump(model, f)

    sat_clustered, sat_km = satisfaction.cluster_satisfaction(scores_df, k=2)
    sat_clustered.to_csv(os.path.join(REPORTS, "t4_satisfaction_clusters.csv"), index=False)
    sat_cluster_agg = sat_clustered.groupby("satisfaction_cluster")[
        ["satisfaction_score", "experience_score"]
    ].mean()
    sat_cluster_agg.to_csv(os.path.join(REPORTS, "t4_cluster_agg_satisfaction_experience.csv"))

    plt.figure(figsize=(8, 6))
    scatter = plt.scatter(scores_df["engagement_score"], scores_df["experience_score"],
                           c=sat_clustered["satisfaction_cluster"], cmap="cool", s=6, alpha=0.5)
    plt.xlabel("Engagement Score")
    plt.ylabel("Experience Score")
    plt.title("Satisfaction Clusters (k=2) on Engagement vs Experience Score")
    plt.colorbar(scatter, label="Cluster")
    savefig("t4_satisfaction_cluster_scatter.png")

    # Feature store: persist reusable feature sets
    fs = FeatureStore(base_dir=os.path.join(REPORTS, "..", "feature_store_data"))
    fs.save("user_overview", user_overview, "Task 1 per-user aggregated overview features")
    fs.save("engagement_features", eng_clustered, "Task 2 engagement metrics + cluster labels")
    fs.save("experience_features", exp_clustered, "Task 3 experience metrics + cluster labels")
    fs.save("satisfaction_scores", sat_clustered, "Task 4 engagement/experience/satisfaction scores + cluster")
    print("Feature store contents:\n", fs.list_features())

    # MySQL-style export (SQLite used locally as a stand-in; see README for
    # instructions to point this at a real MySQL instance).
    import sqlite3
    conn = sqlite3.connect(os.path.join(REPORTS, "tellco_scores.db"))
    sat_clustered.to_sql("user_scores", conn, if_exists="replace", index=False)
    check = pd.read_sql("SELECT * FROM user_scores LIMIT 10", conn)
    check.to_csv(os.path.join(REPORTS, "t4_mysql_export_sample_query.csv"), index=False)
    conn.close()

    print(f"\nALL TASKS COMPLETE. Total time: {time.time()-t0:.1f}s")
    return {
        "user_overview": user_overview,
        "eng_clustered": eng_clustered,
        "exp_clustered": exp_clustered,
        "scores_df": scores_df,
        "sat_clustered": sat_clustered,
        "reg_metrics": reg_metrics,
    }


if __name__ == "__main__":
    main()
