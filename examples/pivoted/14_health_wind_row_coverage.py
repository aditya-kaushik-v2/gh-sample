"""Example 14: 90% of one device's health rows must be covered by wind rows.

Both frames are already pivoted batches for one device. The first
expectation counts health rows. 90% of that count becomes the minimum
row count for the wind batch.

Chain:
    health batch -> ExpectTableRowCountToBeBetween -> observed_value
    -> observed_value * 0.9 -> min_value of the wind row-count check

The rule is: 0.9 * health rows <= wind rows.

Run:
    conda run -n py312 python examples/pivoted/14_health_wind_row_coverage.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    # One device, already a batch. Health has 10 connection rows.
    health = pd.DataFrame(
        {
            "device_id": ["D1"] * 10,
            "connected_at": pd.date_range("2026-12-18", periods=10, freq="5min"),
        }
    )
    # The same device has 8 wind rows. 90% of 10 is 9, and 9 <= 8 is false.
    wind = pd.DataFrame(
        {
            "device_id": ["D1"] * 8,
            "wind_speed_ms": [3.2, 5.1, 4.4, 6.0, 5.5, 4.8, 7.1, 6.3],
        }
    )

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("device_batch")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    # 1. Count the health rows. SUMMARY returns that count as observed_value.
    health_batch = batch_definition.get_batch(batch_parameters={"dataframe": health})
    first = health_batch.validate(
        gxe.ExpectTableRowCountToBeBetween(min_value=1, max_value=100000),
        result_format="SUMMARY",
    )
    health_rows = int(first.result["observed_value"])
    min_wind_rows = health_rows * 0.9

    # 2. Wind rows must be at least that 90% value.
    wind_batch = batch_definition.get_batch(batch_parameters={"dataframe": wind})
    second = wind_batch.validate(
        gxe.ExpectTableRowCountToBeBetween(
            min_value={"$PARAMETER": "min_wind_rows"},
        ),
        result_format="SUMMARY",
        expectation_parameters={"min_wind_rows": min_wind_rows},
    )

    print("=== 14_health_wind_row_coverage ===")
    print(f"Health rows: {health_rows}")
    print(f"90% of health rows: {min_wind_rows}")
    print(f"Wind rows: {second.result['observed_value']}")
    print(f"90% <= wind rows: {second.success}")


if __name__ == "__main__":
    main()
