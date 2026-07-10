import numpy as np
import pandas as pd
import pytest
from tellco_analytics import cleaning


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "MSISDN/Number": [1.0, 2.0, 3.0, np.nan],
        "Avg RTT DL (ms)": [10.0, np.nan, 30.0, 40.0],
        "Handset Manufacturer": ["Apple", "Samsung", None, "Apple"],
        "Handset Type": ["iPhone 8", "Galaxy S8", "iPhone 8", "iPhone 8"],
        "Last Location Name": ["A", "B", "C", None],
        "Total DL (Bytes)": [100.0, 200.0, 300.0, 400.0],
    })


def test_impute_missing_fills_numeric_with_mean(sample_df):
    out = cleaning.impute_missing(sample_df)
    assert out["Avg RTT DL (ms)"].isna().sum() == 0
    expected_mean = sample_df["Avg RTT DL (ms)"].mean()
    filled_val = out.loc[sample_df["Avg RTT DL (ms)"].isna(), "Avg RTT DL (ms)"].iloc[0]
    assert filled_val == pytest.approx(expected_mean)


def test_impute_missing_drops_rows_without_msisdn(sample_df):
    out = cleaning.impute_missing(sample_df)
    assert out["MSISDN/Number"].isna().sum() == 0
    assert len(out) == 3


def test_impute_missing_fills_categorical_with_mode(sample_df):
    out = cleaning.impute_missing(sample_df)
    assert out["Handset Manufacturer"].isna().sum() == 0
    # mode of ["Apple", "Samsung", "Apple"] (last row dropped due to missing MSISDN) is Apple
    assert out["Handset Manufacturer"].iloc[-1] in {"Apple"}


def test_cap_outliers_iqr_replaces_extreme_values():
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 1000]})
    out = cleaning.cap_outliers_iqr(df, ["x"])
    assert out["x"].max() < 1000
    # the outlier (1000) should have been replaced by the column mean
    assert out.loc[out["x"] != df["x"], "x"].iloc[0] == pytest.approx(df["x"].mean())


def test_clean_pipeline_leaves_no_missing_values(sample_df):
    out = cleaning.clean_pipeline(sample_df, outlier_cols=["Total DL (Bytes)"])
    assert out.isna().sum().sum() == 0
