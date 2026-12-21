"""Example 3: Declarative YAML ExpectationSuite with runtime expectation_parameters.

Demonstrates:
- Defining an ExpectationSuite declaratively in YAML (no Python needed to add rules).
- Using {"$PARAMETER": "param_name"} placeholders so the same suite can validate
  different DataFrames or slices with different runtime thresholds.

Run:
    conda run -n py311 python examples/03_yaml_and_parameters.py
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
      column: temp_c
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
    df = pd.DataFrame(
        {
            "region": ["north", "north", "north", "south", "south"],
            "temp_c": [12.0, 15.5, 18.0, 29.0, 44.5],
        }
    )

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
        region_df = df[df["region"] == region]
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
