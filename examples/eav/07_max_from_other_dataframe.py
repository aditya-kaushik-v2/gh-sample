"""Example 7: A threshold from another DataFrame, applied to EAV wind rows.

The limits frame is separate from the readings. The formula produces
wind_max, the wind rows are selected, and that number becomes max_value
for `value`.

Chain:
    limits frame -> rated_max_ms * 1.2 -> wind_max -> max_value on wind value

Run:
    conda run -n py312 python examples/eav/07_max_from_other_dataframe.py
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
            "device_id": ["D1", "D1", "D2", "D2", "D3", "D3", "D4", "D4", "D5", "D5"],
            "sensor": ["wind", "temp"] * 5,
            "value": [3.2, 22.0, 5.1, 23.5, 12.4, 21.0, 31.5, 24.0, -0.5, 20.5],
        }
    )
    wind = eav[eav["sensor"] == "wind"]

    limits = pd.DataFrame({"site": ["north"], "rated_max_ms": [25.0]})
    rated_max_ms = float(limits["rated_max_ms"].iloc[0])
    wind_max = rated_max_ms * 1.2

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
        .get_batch(batch_parameters={"dataframe": wind})
    )

    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="value",
        min_value=0.0,
        max_value={"$PARAMETER": "wind_max"},
    )
    result = batch.validate(
        expectation,
        expectation_parameters={"wind_max": wind_max},
    )

    print("=== 07_max_from_other_dataframe ===")
    print(f"rated_max_ms from limits: {rated_max_ms}")
    print(f"wind_max = rated_max_ms * 1.2: {wind_max}")
    print(f"Success: {result.success}")
    print(f"Unexpected count: {result.result.get('unexpected_count')}")
    print(f"Unexpected values: {result.result.get('partial_unexpected_list')}")


if __name__ == "__main__":
    main()
