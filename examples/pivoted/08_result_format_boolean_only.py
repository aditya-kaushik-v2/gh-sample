"""Example 8: BOOLEAN_ONLY returns only success, True or False.

A validation always has result.success. result_format chooses what else
GX computes and returns. BOOLEAN_ONLY keeps the boolean and leaves
result empty.

The same wind-speed check is reused in examples 09 to 12, each with a
richer result_format.

Run:
    conda run -n py312 python examples/08_result_format_boolean_only.py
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
    result = batch.validate(expectation, result_format="BOOLEAN_ONLY")

    print("=== 08_result_format_boolean_only ===")
    print(f"Success: {result.success}")
    print(f"Result: {dict(result.result)}")


if __name__ == "__main__":
    main()
