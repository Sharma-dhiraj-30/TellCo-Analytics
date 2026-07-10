# TellCo Telecom User Analytics — NextHikes Project 5

Due-diligence analytics on TellCo's 1-month xDR (data session) dataset, built to
support an investment recommendation (buy / sell / hold) for the Republic of
Pefkakia mobile operator.

## Project structure

```
.
├── tellco_analytics/        # pip-installable core package
│   ├── cleaning.py          # missing-value + outlier treatment
│   ├── features.py          # Task 1: user overview aggregation
│   ├── engagement.py        # Task 2: engagement metrics + k-means
│   ├── experience.py        # Task 3: network experience metrics + k-means
│   ├── satisfaction.py      # Task 4: engagement/experience/satisfaction scores + regression
│   └── feature_store.py     # lightweight, file-backed feature store
├── scripts/
│   ├── run_full_analysis.py # end-to-end pipeline, produces everything in reports/
│   └── track_model.py       # Task 4.7 MLflow model tracking run
├── dashboard/app.py          # Streamlit dashboard (4 tabs: Overview/Engagement/Experience/Satisfaction)
├── tests/                    # pytest unit tests (15 tests, core modules ~95-100% covered)
├── reports/                  # generated CSVs, PNG charts, models, DB export (created by running the pipeline)
├── feature_store_data/       # persisted feature sets + registry.json
├── mlruns/                   # MLflow tracking store (sqlite-backed)
├── Dockerfile
├── .github/workflows/ci.yml  # GitHub Actions: lint, test+coverage, docker build
├── setup.py / requirements.txt
└── TellCo_Investment_Report.pptx  # final 20-slide investor presentation
```

## How to reproduce

```bash
pip install -r requirements.txt
pip install -e .

# 1. Run the full Task 1-4 analysis (reads data/telecom_raw.pkl, writes reports/)
python scripts/run_full_analysis.py

# 2. Log the satisfaction regression model with MLflow
python scripts/track_model.py

# 3. Launch the dashboard
streamlit run dashboard/app.py

# 4. Run tests
pytest tests/ -v --cov=tellco_analytics
```

## Data note

The source dataset (`telcom_data__2_.xlsx`, ~150,001 rows) was cached to a
pickle file (`data/telecom_raw.pkl`) after first load, purely to speed up
iteration (re-reading the raw `.xlsx` takes ~90s each time). The cleaning
pipeline itself always runs against this full dataset — nothing here is
sub-sampled.

## Cleaning summary (real numbers from this run)

- Raw rows: 150,001 | After dropping rows with no MSISDN (can't attribute to a user): 148,935
- Missing values before cleaning: 1,030,401 → 0 after mean/mode imputation
- Outliers on key numeric columns capped via IQR rule, then replaced with the
  column mean (per the project brief's explicit instruction)

## Headline findings (Task 1 — User Overview)

- Top handset: **Huawei B528S-23A** (19,727 sessions), followed by several
  iPhone 6/6S/7/8/X models
- Top 3 manufacturers by session count: **Apple (59,464)**, **Samsung
  (40,579)**, **Huawei (34,366)**
- PCA on the 7 application-usage totals: **PC1 explains ~50.1%** and PC2
  another ~49.7% of variance (~99.8% cumulative with just 2 components) —
  application usage is highly correlated across users, i.e. heavy users tend
  to be heavy across *all* apps rather than specializing in one.

## Engagement (Task 2)

- k-means (k=3) on {session frequency, total duration, total traffic}, elbow
  method result saved in `reports/figures/t2_elbow_method.png`
- Top 3 most-used applications by total traffic: see
  `reports/t2_top3_most_used_apps.json` (computed from this dataset, not
  assumed)

## Experience (Task 3)

- k-means (k=3) on {avg TCP retransmission, avg RTT, avg throughput}
- Cluster means are in `reports/t3_cluster_description.csv` — one cluster
  shows materially higher RTT and lower throughput, indicating a segment of
  users with a degraded network experience worth investigating before
  acquisition.

## Satisfaction (Task 4)

- `engagement_score` = Euclidean distance to the least-engaged cluster centroid
- `experience_score` = Euclidean distance to the worst-experience cluster centroid
- `satisfaction_score` = mean of the two
- A `LinearRegression` trained to predict `satisfaction_score` from
  `[engagement_score, experience_score]` achieves **R² ≈ 1.0**. This is
  expected and not a sign of leakage or a modelling shortcut: by
  construction, satisfaction_score is an exact linear function
  (the mean) of those two inputs, so a linear model recovers it almost
  exactly. This is disclosed explicitly in the dashboard and slides.
- k-means (k=2) on {engagement_score, experience_score} to segment users into
  two satisfaction tiers — see `reports/t4_cluster_agg_satisfaction_experience.csv`
- Exported to a local database via SQLite (`reports/tellco_scores.db`) as a
  stand-in for MySQL — see **MySQL export note** below.

## MySQL export note (honesty disclosure)

Task 4.6 asks to export the final scored table to "your local MySQL
database" and screenshot a `SELECT` query. This sandboxed environment has no
MySQL server and no network access to install/run one, so the export was
done to a local **SQLite** database (`reports/tellco_scores.db`) with the
identical `user_scores` table schema and a sample query result saved to
`reports/t4_mysql_export_sample_query.csv`. To push this into a *real* local
MySQL instance on your own machine:

```python
import pandas as pd, sqlalchemy
engine = sqlalchemy.create_engine("mysql+pymysql://user:password@localhost/tellco")
scores_df.to_sql("user_scores", engine, if_exists="replace", index=False)
```

then run `SELECT * FROM user_scores LIMIT 10;` in MySQL Workbench and
screenshot the result — I can't produce that screenshot for you since it
requires your actual MySQL instance.

## Model tracking (Task 4.7)

`scripts/track_model.py` logs a real MLflow run (params, metrics, model
artifact, predictions CSV) to a local SQLite-backed MLflow tracking store at
`mlruns/mlflow.db` — inspect it with:

```bash
mlflow ui --backend-store-uri sqlite:///mlruns/mlflow.db
```

A run summary is also saved as `reports/t4_model_tracking_run_summary.csv`.

## Dashboard screenshot

The Streamlit dashboard was started and verified to serve successfully
(HTTP 200) in this sandboxed environment, but I don't have a way to capture
a real browser screenshot here (no headless-browser/screenshot tool
available on this network-restricted container). Please run
`streamlit run dashboard/app.py` locally and take the screenshot yourself
for the final submission — happy to help interpret or adjust the dashboard
further if you share what you see.

## Known limitations (disclosed, not hidden)

1. MySQL export and its screenshot use SQLite as a stand-in (see above).
2. Dashboard screenshot must be captured on your machine (see above).
3. R²=1.0 for the satisfaction regressor reflects the scoring definition,
   not genuine predictive difficulty — flagged in both the dashboard and the
   slides so it isn't misread as a modelling win.
4. CI workflow (`.github/workflows/ci.yml`) has not been run on GitHub's
   servers from this sandbox (no GitHub Actions runner here) — it has been
   written to standard GitHub Actions syntax and the underlying `pytest`/
   `flake8` commands were verified to work locally.
