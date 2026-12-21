"""Example 1: One expectation on EAV rows for a single sensor.

EAV stores every sensor in `value`. Keep the wind rows first, then check
`value`. A temperature of 24 stays out of the wind check.

Run:
    conda run -n py312 python examples/eav/01_single_expectation.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    eav = pd.DataFrame(
        {
            "device_id": ["D1", "D1", "D2", "D2", "D3", "D3", "D4", "D4"],
            "sensor": ["wind", "temp", "wind", "temp", "wind", "temp", "wind", "temp"],
            "value": [3.2, 24.0, 5.1, 22.5, 12.4, 23.1, -0.5, 21.8],  # D4 wind is out of range
        }
    )
    wind = eav[eav["sensor"] == "wind"]

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": wind})
    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="value",
        min_value=0.0,
        max_value=30.0,
    )
    result = batch.validate(expectation)

    print("=== 01_single_expectation ===")
    print(f"EAV rows: {len(eav)}; wind rows checked: {len(wind)}")
    print(f"Success: {result.success}")
    print(f"Unexpected count: {result.result.get('unexpected_count')}")
    print(f"Unexpected values: {result.result.get('partial_unexpected_list')}")


if __name__ == "__main__":
    main()
