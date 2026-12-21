"""Example 3: YAML suite and runtime parameters on EAV temperature rows.

Keep sensor == temp, then slice by region. The same suite runs on each
slice, and expectation_parameters supplies that region's bounds.

Run:
    conda run -n py312 python examples/eav/03_yaml_and_parameters.py
"""

import warnings

import great_expectations as gx
import pandas as pd
import yaml
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")

SUITE_YAML = """
name: per_region_temperature_suite
expectations:
  - type: expect_column_values_to_be_between
    kwargs:
      column: value
      min_value:
        $PARAMETER: min_temp_c
      max_value:
        $PARAMETER: max_temp_c
  - type: expect_table_row_count_to_be_between
    kwargs:
      min_value:
        $PARAMETER: expected_min_rows
"""


def main() -> None:
    eav = pd.DataFrame(
        {
            "region": ["north", "north", "north", "north", "north", "north", "south", "south", "south", "south"],
            "sensor": ["temp", "wind", "temp", "wind", "temp", "wind", "temp", "wind", "temp", "wind"],
            "value": [12.0, 4.1, 15.5, 5.0, 18.0, 3.8, 29.0, 6.2, 44.5, 5.5],
        }
    )
    temp = eav[eav["sensor"] == "temp"]

    region_thresholds = {
        "north": {"min_temp_c": 0.0, "max_temp_c": 25.0, "expected_min_rows": 3},
        "south": {"min_temp_c": 10.0, "max_temp_c": 40.0, "expected_min_rows": 2},
    }

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("regional_temps")
        .add_batch_definition_whole_dataframe("whole_df")
    )
    suite = gx.ExpectationSuite(**yaml.safe_load(SUITE_YAML))

    print("=== 03_yaml_and_parameters ===")
    for region, params in region_thresholds.items():
        region_df = temp[temp["region"] == region]
        batch = batch_definition.get_batch(batch_parameters={"dataframe": region_df})
        result = batch.validate(suite, expectation_parameters=params)
        print(f"  region={region:5s}  success={result.success}  params={params}")
        for r in result.results:
            if not r.success:
                print(
                    f"    FAIL {r.expectation_config.type}: "
                    f"unexpected={r.result.get('partial_unexpected_list')}"
                )


if __name__ == "__main__":
    main()
