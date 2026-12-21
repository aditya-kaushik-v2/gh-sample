"""Example 10: SUMMARY adds failing-value counts and row indexes.

SUMMARY is the default for batch.validate(). It includes everything in
BASIC, plus how often each failing value occurred and a sample of the
row indexes where those values were found.

Run:
    conda run -n py312 python examples/10_result_format_summary.py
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
    # Omitting result_format uses SUMMARY. It is named here so the choice is visible.
    result = batch.validate(expectation, result_format="SUMMARY")

    print("=== 10_result_format_summary ===")
    print(f"Success: {result.success}")
    print(f"Unexpected count: {result.result['unexpected_count']}")
    print(f"Sample failing values: {result.result['partial_unexpected_list']}")
    print(f"Failing value counts: {result.result['partial_unexpected_counts']}")
    print(f"Sample failing indexes: {result.result['partial_unexpected_index_list']}")


if __name__ == "__main__":
    main()
