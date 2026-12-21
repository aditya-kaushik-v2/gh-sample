"""Example 12: An aggregate expectation on EAV wind values.

ExpectColumnMeanToBeBetween computes the mean of `value` on the wind
rows. That number is observed_value. Temperature rows are left out, so
they do not change the wind mean.

Run:
    conda run -n py312 python examples/eav/12_observed_value.py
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
        gxe.ExpectColumnMeanToBeBetween(column="value", min_value=0.0, max_value=10.0),
        result_format="SUMMARY",
    )

    print("=== 12_observed_value ===")
    print(f"Success: {result.success}")
    print(f"Observed wind mean: {result.result['observed_value']}")
    print("Allowed mean: 0.0 to 10.0")


if __name__ == "__main__":
    main()
