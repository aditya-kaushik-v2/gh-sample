"""Example 13: One EAV expectation result becomes the next expectation's argument.

Select wind rows on the baseline, read observed_value from the max check,
and pass that number as max_value for the later wind rows.

Chain:
    baseline wind rows -> ExpectColumnMaxToBeBetween -> observed_value
    -> expectation_parameters -> max_value of the current wind check

Run:
    conda run -n py312 python examples/eav/13_expectation_result_as_parameter.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def wind_rows(device_ids, wind_values, temp_values) -> pd.DataFrame:
    eav = pd.DataFrame(
        {
            "device_id": [device for device in device_ids for _ in (0, 1)],
            "sensor": ["wind", "temp"] * len(device_ids),
            "value": [item for pair in zip(wind_values, temp_values) for item in pair],
        }
    )
    return eav[eav["sensor"] == "wind"]


def main() -> None:
    baseline = wind_rows(["D1", "D2", "D3"], [3.2, 5.1, 12.4], [22.0, 23.0, 21.5])
    current = wind_rows(["D1", "D2", "D3", "D4"], [4.0, 11.0, 15.2, -0.5], [22.5, 23.5, 24.0, 21.0])

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    first = batch_definition.get_batch(batch_parameters={"dataframe": baseline}).validate(
        gxe.ExpectColumnMaxToBeBetween(column="value", min_value=0.0, max_value=20.0),
        result_format="SUMMARY",
    )
    observed_max = float(first.result["observed_value"])

    second = batch_definition.get_batch(batch_parameters={"dataframe": current}).validate(
        gxe.ExpectColumnValuesToBeBetween(
            column="value",
            min_value=0.0,
            max_value={"$PARAMETER": "observed_max"},
        ),
        result_format="BASIC",
        expectation_parameters={"observed_max": observed_max},
    )

    print("=== 13_expectation_result_as_parameter ===")
    print(f"First expectation success: {first.success}")
    print(f"Observed max from baseline wind rows: {observed_max}")
    print(f"Second expectation success: {second.success}")
    print(f"Values above that max or below 0: {second.result['partial_unexpected_list']}")


if __name__ == "__main__":
    main()
