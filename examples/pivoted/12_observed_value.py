"""Example 12: An aggregate expectation evaluates a number, then compares it.

ExpectColumnMeanToBeBetween computes the column mean. That computed
number is observed_value. success is True when observed_value sits
between min_value and max_value.

Run:
    conda run -n py312 python examples/12_observed_value.py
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

    expectation = gxe.ExpectColumnMeanToBeBetween(
        column="wind_speed_ms",
        min_value=0.0,
        max_value=10.0,
    )
    result = batch.validate(expectation, result_format="SUMMARY")

    print("=== 12_observed_value ===")
    print(f"Success: {result.success}")
    print(f"Observed mean: {result.result['observed_value']}")
    print("Allowed mean: 0.0 to 10.0")


if __name__ == "__main__":
    main()
