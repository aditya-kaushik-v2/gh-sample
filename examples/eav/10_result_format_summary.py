"""Example 10: SUMMARY on EAV wind rows.

SUMMARY adds failing-value counts and the row indexes inside the wind
slice. Those indexes refer to the filtered wind rows.

Run:
    conda run -n py312 python examples/eav/10_result_format_summary.py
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

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("wind_readings")
        .add_batch_definition_whole_dataframe("whole_df")
        .get_batch(batch_parameters={"dataframe": wind})
    )

    result = batch.validate(
        gxe.ExpectColumnValuesToBeBetween(column="value", min_value=0.0, max_value=30.0),
        result_format="SUMMARY",
    )

    print("=== 10_result_format_summary ===")
    print(f"Success: {result.success}")
    print(f"Unexpected count: {result.result['unexpected_count']}")
    print(f"Sample failing values: {result.result['partial_unexpected_list']}")
    print(f"Failing value counts: {result.result['partial_unexpected_counts']}")
    print(f"Sample failing indexes: {result.result['partial_unexpected_index_list']}")


if __name__ == "__main__":
    main()
