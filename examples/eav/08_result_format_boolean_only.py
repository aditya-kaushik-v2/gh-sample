"""Example 8: BOOLEAN_ONLY on EAV wind rows.

Select sensor == wind, then check `value`. BOOLEAN_ONLY returns success
and leaves result empty. Examples 09 to 12 reuse this wind slice.

Run:
    conda run -n py312 python examples/eav/08_result_format_boolean_only.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def wind_rows() -> pd.DataFrame:
    eav = pd.DataFrame(
        {
            "device_id": ["D1", "D1", "D2", "D2", "D3", "D3", "D4", "D4", "D5", "D5"],
            "sensor": ["wind", "temp"] * 5,
            "value": [3.2, 22.0, 5.1, 23.5, 12.4, 21.0, 31.5, 24.0, -0.5, 20.5],
        }
    )
    return eav[eav["sensor"] == "wind"]


def main() -> None:
    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
        .get_batch(batch_parameters={"dataframe": wind_rows()})
    )

    expectation = gxe.ExpectColumnValuesToBeBetween(
        column="value",
        min_value=0.0,
        max_value=30.0,
    )
    result = batch.validate(expectation, result_format="BOOLEAN_ONLY")

    print("=== 08_result_format_boolean_only ===")
    print(f"Success: {result.success}")
    print(f"Result: {dict(result.result)}")


if __name__ == "__main__":
    main()
