"""Example 1: Minimal ad-hoc single expectation on a pandas DataFrame.

Shows the smallest possible Great Expectations 1.x flow using an ephemeral
DataContext and a single Expectation object validated directly against a Batch.

Run:
    conda run -n py312 python examples/01_single_expectation.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    df = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4"],
            "wind_speed_ms": [3.2, 5.1, 12.4, -0.5],  # -0.5 is out of range
        }
    )

    # 1. Create an in-memory (ephemeral) context — no files written to disk.
    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    # 2. Register a pandas data source, dataframe asset, and whole-dataframe batch definition.
    data_source = context.data_sources.add_pandas(name="pandas_src")
    data_asset = data_source.add_dataframe_asset(name="wind_readings")
    batch_definition = data_asset.add_batch_definition_whole_dataframe("whole_df")

    # 3. Bind the DataFrame to a Batch and validate a single expectation.
    batch = batch_definition.get_batch(batch_parameters={"dataframe": df})
    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="wind_speed_ms",
        min_value=0.0,
        max_value=30.0,
    )
    result = batch.validate(expectation)

    print("=== 01_single_expectation ===")
    print(f"Success: {result.success}")
    print(f"Unexpected count: {result.result.get('unexpected_count')}")
    print(f"Unexpected values: {result.result.get('partial_unexpected_list')}")


if __name__ == "__main__":
    main()
