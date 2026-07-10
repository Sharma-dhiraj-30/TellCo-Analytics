"""
Data cleaning utilities for TellCo xDR dataset.

Handles:
- Missing value imputation (mean for numeric, mode for categorical)
- Outlier treatment via IQR capping (winsorization) then mean replacement
  as required by the project brief ("replace outliers with the mean of
  the corresponding column").
- Basic dtype fixes.

All functions are pure (return a new DataFrame) so they are safe to unit test.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

APP_COLUMNS = {
    "Social Media": ["Social Media DL (Bytes)", "Social Media UL (Bytes)"],
    "Google": ["Google DL (Bytes)", "Google UL (Bytes)"],
    "Email": ["Email DL (Bytes)", "Email UL (Bytes)"],
    "Youtube": ["Youtube DL (Bytes)", "Youtube UL (Bytes)"],
    "Netflix": ["Netflix DL (Bytes)", "Netflix UL (Bytes)"],
    "Gaming": ["Gaming DL (Bytes)", "Gaming UL (Bytes)"],
    "Other": ["Other DL (Bytes)", "Other UL (Bytes)"],
}

NUMERIC_MEAN_IMPUTE_COLS = [
    "Avg RTT DL (ms)", "Avg RTT UL (ms)",
    "Avg Bearer TP DL (kbps)", "Avg Bearer TP UL (kbps)",
    "TCP DL Retrans. Vol (Bytes)", "TCP UL Retrans. Vol (Bytes)",
    "HTTP DL (Bytes)", "HTTP UL (Bytes)",
    "Dur. (ms)", "Activity Duration DL (ms)", "Activity Duration UL (ms)",
    "Total UL (Bytes)", "Total DL (Bytes)",
]

CATEGORICAL_MODE_IMPUTE_COLS = ["Handset Manufacturer", "Handset Type", "Last Location Name"]


def impute_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Impute missing values: mean for numeric columns, mode for categorical."""
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    id_cols = {"Bearer Id", "IMSI", "MSISDN/Number", "IMEI"}
    for col in numeric_cols:
        if col in id_cols:
            continue  # identifiers: don't mean-impute, drop rows with missing IDs later
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].mean())
    # Identifier columns: rows with missing MSISDN can't be attributed to a user, drop them
    if "MSISDN/Number" in df.columns:
        df = df[df["MSISDN/Number"].notna()]
    for col in CATEGORICAL_MODE_IMPUTE_COLS:
        if col in df.columns and df[col].isna().any():
            mode_val = df[col].mode(dropna=True)
            fill_val = mode_val.iloc[0] if not mode_val.empty else "Undefined"
            df[col] = df[col].fillna(fill_val)
    return df


def cap_outliers_iqr(df: pd.DataFrame, columns: list[str], k: float = 1.5) -> pd.DataFrame:
    """
    Winsorize outliers using the IQR rule, then replace the capped values
    with the column mean (per the project brief instruction to replace
    outliers with the mean of the corresponding column).
    """
    df = df.copy()
    for col in columns:
        if col not in df.columns:
            continue
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - k * iqr, q3 + k * iqr
        mean_val = df[col].mean()
        mask = (df[col] < lower) | (df[col] > upper)
        df.loc[mask, col] = mean_val
    return df


def clean_pipeline(df: pd.DataFrame, outlier_cols: list[str] | None = None) -> pd.DataFrame:
    """Full cleaning pipeline: missing value impute -> outlier treatment."""
    df = impute_missing(df)
    if outlier_cols is None:
        outlier_cols = NUMERIC_MEAN_IMPUTE_COLS
    df = cap_outliers_iqr(df, outlier_cols)
    return df
