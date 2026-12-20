"""Runs GX suites (suites/*.yaml) against logical assets built by prep.py.

    python run.py                                   # every suite
    python run.py suites/health_wind_data.yaml      # one suite

A suite file is a plain GX ExpectationSuite. Its `meta` says where it runs:

    meta:
      asset: device              # logical asset from assets.yaml
      per_key: false             # false: one validation over all keys; failing keys are listed
                                 # true:  one validation per key, so table and aggregate
                                 #        expectations (row count, mean, ...) apply per key
      parameters_from: device    # per_key only: that key's row in this asset fills {$PARAMETER: ...}

Exits 1 if any suite fails.
"""

import sys
import warnings
from pathlib import Path

import great_expectations as gx
import yaml
from great_expectations.data_context.types.base import ProgressBarsConfig

from prep import ROOT, Prep

warnings.filterwarnings("ignore")
HIDDEN_KWARGS = {"batch_id"}


def describe(config) -> str:
    kwargs = ", ".join(f"{k}={v!r}" for k, v in config.kwargs.items() if k not in HIDDEN_KWARGS)
    return f"{config.type}({kwargs})"


def plain(value):
    return value.item() if hasattr(value, "item") else value


def show(value) -> str:
    value = plain(value)
    return f"{value:.4g}" if isinstance(value, float) else str(value)


def run_suite(path: Path, prep: Prep, source) -> bool:
    spec = yaml.safe_load(path.read_text())
    meta = spec.get("meta", {})
    asset, key = meta["asset"], prep.key(meta["asset"])
    suite = gx.ExpectationSuite(**spec)
    df = prep.get(asset)
    batch_definition = source.add_dataframe_asset(name=suite.name).add_batch_definition_whole_dataframe("whole")

    def validate(frame, params=None, result_format="SUMMARY"):
        batch = batch_definition.get_batch(batch_parameters={"dataframe": frame})
        return batch.validate(suite, result_format=result_format, expectation_parameters=params)

    if not meta.get("per_key"):
        print(f"\n{suite.name}  (asset {asset}, {len(df)} rows, one validation)")
        result_format = {"result_format": "COMPLETE", "unexpected_index_column_names": [key]} if key else "SUMMARY"
        result = validate(df, result_format=result_format)
        for r in result.results:
            print(f"  {'PASS' if r.success else 'FAIL'}  {describe(r.expectation_config)}")
            if r.success:
                continue
            failing = r.result.get("unexpected_index_list") or []
            if failing:
                column = r.expectation_config.kwargs.get("column")
                shown = ", ".join(f"{row[key]} ({show(row.get(column))})" for row in failing[:20])
                print(f"        failing {key}: {shown}{' ...' if len(failing) > 20 else ''}")
            elif r.result.get("observed_value") is not None:
                print(f"        observed {r.result['observed_value']!r}")
        return result.success

    params_asset = meta.get("parameters_from")
    params = prep.get(params_asset).set_index(key) if params_asset else None
    keys = list(params.index) if params is not None else sorted(df[key].unique())
    via = f", parameters from {params_asset}" if params_asset else ""
    print(f"\n{suite.name}  (asset {asset}, one validation per {key}{via})")

    failed_keys = []
    for k in keys:
        key_params = {c: plain(v) for c, v in params.loc[k].items()} if params is not None else None
        result = validate(df[df[key] == k], key_params)
        if result.success:
            continue
        failed_keys.append(k)
        for r in result.results:
            if not r.success:
                observed, bad = r.result.get("observed_value"), r.result.get("unexpected_count")
                if observed is not None:
                    detail = f"observed {show(observed)}"
                elif bad:
                    detail = f"{bad} bad rows, e.g. {r.result.get('partial_unexpected_list', [])[:5]}"
                else:
                    detail = "no data for this key"
                print(f"  FAIL  {k}: {describe(r.expectation_config)}  {detail}")
    print(f"  {len(keys) - len(failed_keys)}/{len(keys)} {key} values passed")
    return not failed_keys


def main(paths) -> int:
    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    source = context.data_sources.add_pandas("prep")
    prep = Prep()

    suite_paths = [Path(p) for p in paths] or sorted((ROOT / "suites").glob("*.yaml"))
    results = {p.stem: run_suite(p, prep, source) for p in suite_paths}

    failed = [name for name, ok in results.items() if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} suites passed{': failed ' + ', '.join(failed) if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
