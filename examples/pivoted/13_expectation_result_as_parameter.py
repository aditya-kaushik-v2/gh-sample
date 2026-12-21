"""Example 13: Use one expectation's result as the next expectation's argument.

GX does not pass values from one expectation to another inside a suite.
Read the evaluated field from the first result, then pass that number
into the second expectation with expectation_parameters.

Chain:
    baseline batch -> ExpectColumnMaxToBeBetween -> observed_value
    -> expectation_parameters -> max_value of the current batch check

Run:
    conda run -n py312 python examples/13_expectation_result_as_parameter.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    # Earlier readings. The first expectation evaluates their maximum.
    baseline = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3"],
            "wind_speed_ms": [3.2, 5.1, 12.4],
        }
    )
    # Later readings, checked against the maximum observed on the baseline.
    current = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4"],
            "wind_speed_ms": [4.0, 11.0, 15.2, -0.5],
        }
    )

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    # 1. Evaluate the baseline. SUMMARY includes observed_value, the computed max.
    baseline_batch = batch_definition.get_batch(batch_parameters={"dataframe": baseline})
    first = baseline_batch.validate(
        gxe.ExpectColumnMaxToBeBetween(
            column="wind_speed_ms",
            min_value=0.0,
            max_value=20.0,
        ),
        result_format="SUMMARY",
    )
    observed_max = float(first.result["observed_value"])

    # 2. Pass that observed max into the next expectation as max_value.
    current_batch = batch_definition.get_batch(batch_parameters={"dataframe": current})
    second = current_batch.validate(
        gxe.ExpectColumnValuesToBeBetween(
            column="wind_speed_ms",
            min_value=0.0,
            max_value={"$PARAMETER": "observed_max"},
        ),
        result_format="BASIC",
        expectation_parameters={"observed_max": observed_max},
    )

    print("=== 13_expectation_result_as_parameter ===")
    print(f"First expectation success: {first.success}")
    print(f"Observed max from baseline: {observed_max}")
    print(f"Second expectation success: {second.success}")
    print(f"Values above that max or below 0: {second.result['partial_unexpected_list']}")


if __name__ == "__main__":
    main()
