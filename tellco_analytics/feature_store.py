"""
Lightweight, dependency-free Feature Store.

Stores named, versioned feature sets (pandas DataFrames) as parquet/csv
files on disk with a small JSON registry describing each feature set
(owner task, columns, row count, created_at). This lets engagement,
experience, and satisfaction features engineered in one task be reused
by later tasks or future modelling work without recomputing them.

This is intentionally simple (local filesystem backed) so it has zero
external service dependencies, but the interface (`save`, `load`, `list`)
is the same shape you'd expect from a hosted feature store (e.g. Feast),
making it easy to swap out later.
"""
from __future__ import annotations
import json
import os
from datetime import datetime, timezone
import pandas as pd


class FeatureStore:
    def __init__(self, base_dir: str = "feature_store_data"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.registry_path = os.path.join(self.base_dir, "registry.json")
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, "w") as f:
                json.dump({}, f)

    def _load_registry(self) -> dict:
        with open(self.registry_path) as f:
            return json.load(f)

    def _save_registry(self, registry: dict) -> None:
        with open(self.registry_path, "w") as f:
            json.dump(registry, f, indent=2, default=str)

    def save(self, name: str, df: pd.DataFrame, description: str = "", version: str = "v1") -> str:
        fname = f"{name}__{version}.csv"
        path = os.path.join(self.base_dir, fname)
        df.to_csv(path, index=False)

        registry = self._load_registry()
        registry[f"{name}__{version}"] = {
            "name": name,
            "version": version,
            "description": description,
            "columns": list(df.columns),
            "n_rows": len(df),
            "path": path,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_registry(registry)
        return path

    def load(self, name: str, version: str = "v1") -> pd.DataFrame:
        registry = self._load_registry()
        key = f"{name}__{version}"
        if key not in registry:
            raise KeyError(f"Feature set '{key}' not found in feature store.")
        return pd.read_csv(registry[key]["path"])

    def list_features(self) -> pd.DataFrame:
        registry = self._load_registry()
        if not registry:
            return pd.DataFrame(columns=["name", "version", "description", "n_rows", "created_at"])
        return pd.DataFrame(list(registry.values()))[
            ["name", "version", "description", "n_rows", "created_at"]
        ]
