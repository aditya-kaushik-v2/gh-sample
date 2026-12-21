"""Example 11: COMPLETE returns every failing value, and can name the device.

COMPLETE includes the full unexpected_list and unexpected_index_list.
A result_format dict can also ask for the key of each failing row
(unexpected_index_column_names) and the failing rows themselves
(include_unexpected_rows).

Run:
    conda run -n py312 python examples/11_result_format_complete.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    readings = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4", "D5"],
            "wind_speed_ms": [3.2, 5.1, 12.4, 31.5, -0.5],
        }
    )

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
        .get_batch(batch_parameters={"dataframe": readings})
    )

    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="wind_speed_ms",
        min_value=0.0,
        max_value=30.0,
    )
    result = batch.validate(
        expectation,
        result_format={
            "result_format": "COMPLETE",
            "unexpected_index_column_names": ["device_id"],
            "include_unexpected_rows": True,
        },
    )

    print("=== 11_result_format_complete ===")
    print(f"Success: {result.success}")
    print(f"All failing values: {result.result['unexpected_list']}")
    print(f"Failing devices: {result.result['unexpected_index_list']}")
    print("Failing rows:")
    print(result.result["unexpected_rows"])


if __name__ == "__main__":
    main()
