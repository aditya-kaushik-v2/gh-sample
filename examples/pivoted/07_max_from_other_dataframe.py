"""Example 7: A threshold computed from another DataFrame, then used as max_value.

Great Expectations validates one DataFrame. The limit is prepared first:
read the other frame, apply a formula, and pass the resulting number into
the expectation as a $PARAMETER.

Chain:
    limits frame -> rated_max_ms * 1.2 -> wind_max -> max_value of the check

Run:
    conda run -n py312 python examples/07_max_from_other_dataframe.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    # The frame the expectation will check.
    readings = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4", "D5"],
            "wind_speed_ms": [3.2, 5.1, 12.4, 31.5, -0.5],
        }
    )

    # A different frame: the rated limit, fetched separately from the readings.
    limits = pd.DataFrame({"site": ["north"], "rated_max_ms": [25.0]})

    # Formula on the fetched value. 25.0 * 1.2 = 30.0, the bound used below.
    rated_max_ms = float(limits["rated_max_ms"].iloc[0])
    wind_max = rated_max_ms * 1.2

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": readings})

    # max_value is filled at validation time from the number computed above.
    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="wind_speed_ms",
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
