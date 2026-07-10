import pandas as pd
from tellco_analytics.feature_store import FeatureStore


def test_save_and_load_roundtrip(tmp_path):
    fs = FeatureStore(base_dir=str(tmp_path))
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    fs.save("my_features", df, description="test set")
    loaded = fs.load("my_features")
    pd.testing.assert_frame_equal(loaded, df)


def test_list_features_reports_metadata(tmp_path):
    fs = FeatureStore(base_dir=str(tmp_path))
    df = pd.DataFrame({"a": [1, 2, 3]})
    fs.save("feat_a", df, description="desc a")
    listing = fs.list_features()
    assert "feat_a" in listing["name"].values
    assert listing.loc[listing["name"] == "feat_a", "n_rows"].iloc[0] == 3


def test_load_missing_feature_raises(tmp_path):
    fs = FeatureStore(base_dir=str(tmp_path))
    try:
        fs.load("does_not_exist")
        assert False, "expected KeyError"
    except KeyError:
        pass
