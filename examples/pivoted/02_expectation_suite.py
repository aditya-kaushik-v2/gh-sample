"""Example 2: Grouping multiple expectations in an ExpectationSuite.

Demonstrates:
- Combining schema, nullability, uniqueness, value-range, set-membership,
  and table-level expectations into a reusable ExpectationSuite.
- Using result_format="COMPLETE" with unexpected_index_column_names so GX
  reports the exact key (e.g. device_id) of every failing row.

Run:
    conda run -n py312 python examples/02_expectation_suite.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    df = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4", "D5"],
            "status": ["active", "active", "offline", "unknown", "active"],
            "temp_c": [21.5, 24.0, None, 19.8, 65.0],
        }
    )

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("device_snapshot")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    # Build a suite with multiple column and table expectations.
    suite = gx.ExpectationSuite(name="device_snapshot_suite")
    suite.add_expectation(
        gxe.ExpectTableRowCountToBeBetween(min_value=1, max_value=1000)
    )
    suite.add_expectation(gxe.ExpectColumnValuesToBeUnique(column="device_id"))
    suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="temp_c"))
    suite.add_expectation(
        gxe.ExpectColumnValuesToBeBetween(column="temp_c", min_value=-20.0, max_value=55.0)
    )
    suite.add_expectation(
        gxe.ExpectColumnValuesToBeInSet(
            column="status",
            value_set=["active", "offline", "maintenance"],
        )
    )

    batch = batch_definition.get_batch(batch_parameters={"dataframe": df})
    result = batch.validate(
        suite,
        result_format={
            "result_format": "COMPLETE",
            "unexpected_index_column_names": ["device_id"],
        },
    )

    print("=== 02_expectation_suite ===")
    print(f"Suite success: {result.success} ({result.statistics['successful_expectations']}/{result.statistics['evaluated_expectations']} passed)")
    for r in result.results:
        status = "PASS" if r.success else "FAIL"
        exp_type = r.expectation_config.type
        col = r.expectation_config.kwargs.get("column", "<table-level>")
        print(f"  [{status}] {exp_type} (column={col})")
        if not r.success and r.result.get("unexpected_index_list"):
            print(f"         failing rows: {r.result['unexpected_index_list']}")


if __name__ == "__main__":
    main()
