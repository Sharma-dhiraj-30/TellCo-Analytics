import pandas as pd
from tellco_analytics import features


def make_df():
    return pd.DataFrame({
        "MSISDN/Number": [1, 1, 2],
        "Bearer Id": ["a", "b", "c"],
        "Dur. (ms)": [100, 200, 300],
        "Total DL (Bytes)": [1000, 2000, 3000],
        "Total UL (Bytes)": [100, 200, 300],
        "Social Media DL (Bytes)": [10, 20, 30],
        "Social Media UL (Bytes)": [1, 2, 3],
        "Google DL (Bytes)": [10, 20, 30],
        "Google UL (Bytes)": [1, 2, 3],
        "Email DL (Bytes)": [10, 20, 30],
        "Email UL (Bytes)": [1, 2, 3],
        "Youtube DL (Bytes)": [10, 20, 30],
        "Youtube UL (Bytes)": [1, 2, 3],
        "Netflix DL (Bytes)": [10, 20, 30],
        "Netflix UL (Bytes)": [1, 2, 3],
        "Gaming DL (Bytes)": [10, 20, 30],
        "Gaming UL (Bytes)": [1, 2, 3],
        "Other DL (Bytes)": [10, 20, 30],
        "Other UL (Bytes)": [1, 2, 3],
        "Handset Type": ["iPhone", "iPhone", "Galaxy"],
        "Handset Manufacturer": ["Apple", "Apple", "Samsung"],
    })


def test_add_app_totals_sums_dl_ul():
    df = make_df()
    out = features.add_app_totals(df)
    assert out.loc[0, "Total Social Media (Bytes)"] == 11


def test_aggregate_user_overview_groups_by_user():
    df = make_df()
    out = features.aggregate_user_overview(df)
    assert set(out["MSISDN/Number"]) == {1, 2}
    user1 = out[out["MSISDN/Number"] == 1].iloc[0]
    assert user1["xDR Sessions"] == 2
    assert user1["Total Duration (ms)"] == 300


def test_top_handsets_and_manufacturers():
    df = make_df()
    th = features.top_handsets(df, 2)
    assert th.iloc[0] == 2  # iPhone appears twice
    tm = features.top_manufacturers(df, 1)
    assert tm.index[0] == "Apple"
