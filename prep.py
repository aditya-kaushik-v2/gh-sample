"""Builds logical data assets from assets.yaml.

Generic: it knows nothing about devices or sensors. Assets can be built from
other assets, so steps chain: source -> filtered rows -> per-key metrics ->
metrics computed from metrics.
"""

from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import yaml

ROOT = Path(__file__).parent
# Aggregations where "no rows for this key" means 0 rather than missing.
ZERO_WHEN_EMPTY = {"count", "sum", "nunique"}


class Prep:
    def __init__(self, config_path: Path = ROOT / "assets.yaml"):
        config = yaml.safe_load(Path(config_path).read_text())
        self.sources: Dict[str, dict] = config.get("sources", {})
        self.assets: Dict[str, dict] = config.get("assets", {})
        self._cache: Dict[str, pd.DataFrame] = {}
        self._building: set = set()

    def _spec(self, name: str) -> dict:
        spec = self.sources.get(name) or self.assets.get(name)
        if spec is None:
            raise KeyError(f"unknown asset {name!r}; known: {sorted({**self.sources, **self.assets})}")
        return spec

    def key(self, name: str) -> Optional[str]:
        """Key column of an asset; rows assets inherit it from what they are built from."""
        spec = self._spec(name)
        return spec.get("key") or (self.key(spec["from"]) if "from" in spec else None)

    def get(self, name: str) -> pd.DataFrame:
        if name not in self._cache:
            if name in self._building:
                raise ValueError(f"asset {name!r} depends on itself")
            self._building.add(name)
            try:
                self._cache[name] = self._build(name)
            finally:
                self._building.discard(name)
        return self._cache[name].copy()

    def _build(self, name: str) -> pd.DataFrame:
        spec = self._spec(name)
        if name in self.sources:
            return pd.read_csv(ROOT / spec["path"], parse_dates=spec.get("parse_dates", []))
        if "metrics" in spec:
            return self._metrics(spec)
        df = self.get(spec["from"])
        if spec.get("filter"):
            df = df.query(spec["filter"])
        return df.reset_index(drop=True)

    def _metrics(self, spec: dict) -> pd.DataFrame:
        key = spec["key"]
        out = pd.DataFrame({key: sorted(self.get(spec["keys_from"])[key].dropna().unique())})
        for name, m in spec["metrics"].items():
            if "expr" in m:
                out[name] = out.eval(m["expr"])
                continue
            src = self.get(m["from"])
            if m.get("filter"):
                src = src.query(m["filter"])
            agg = m.get("agg", "count")
            grouped = src.groupby(key)
            values = grouped.size() if agg == "count" and "column" not in m else grouped[m["column"]].agg(agg)
            out[name] = out[key].map(values)
            if agg in ZERO_WHEN_EMPTY:
                out[name] = out[name].fillna(0)
            if agg in ("count", "nunique"):
                out[name] = out[name].astype(int)
        return out
