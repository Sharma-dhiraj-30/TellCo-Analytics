"""
Feature engineering utilities.

Provides the per-user aggregation required by Task 1 (user overview) and
the application-level totals used across Tasks 1-2.
"""
from __future__ import annotations
import pandas as pd
from .cleaning import APP_COLUMNS


def add_app_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Add a 'Total <App> (Bytes)' column = DL + UL for each tracked application."""
    df = df.copy()
    for app, (dl, ul) in APP_COLUMNS.items():
        df[f"Total {app} (Bytes)"] = df[dl].fillna(0) + df[ul].fillna(0)
    return df


def aggregate_user_overview(df: pd.DataFrame) -> pd.DataFrame:
    """
    Task 1.1: Aggregate per user (MSISDN/Number):
      - number of xDR sessions
      - total session duration
      - total DL and UL data
      - total data volume per application
    """
    df = add_app_totals(df)
    app_total_cols = [f"Total {app} (Bytes)" for app in APP_COLUMNS]

    agg_dict = {
        "Bearer Id": "count",
        "Dur. (ms)": "sum",
        "Total DL (Bytes)": "sum",
        "Total UL (Bytes)": "sum",
    }
    for col in app_total_cols:
        agg_dict[col] = "sum"

    user_agg = df.groupby("MSISDN/Number").agg(agg_dict).rename(
        columns={"Bearer Id": "xDR Sessions", "Dur. (ms)": "Total Duration (ms)"}
    )
    user_agg["Total Data Volume (Bytes)"] = (
        user_agg["Total DL (Bytes)"] + user_agg["Total UL (Bytes)"]
    )
    return user_agg.reset_index()


def top_handsets(df: pd.DataFrame, n: int = 10) -> pd.Series:
    return df["Handset Type"].value_counts().head(n)


def top_manufacturers(df: pd.DataFrame, n: int = 3) -> pd.Series:
    return df["Handset Manufacturer"].value_counts().head(n)


def top_handsets_per_manufacturer(df: pd.DataFrame, manufacturers: list[str], n: int = 5) -> dict:
    result = {}
    for m in manufacturers:
        sub = df[df["Handset Manufacturer"] == m]
        result[m] = sub["Handset Type"].value_counts().head(n)
    return result
