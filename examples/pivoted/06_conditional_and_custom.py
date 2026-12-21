"""Example 6: Conditional expectations (row_condition) and a custom expectation.

Demonstrates:
- Applying a built-in expectation only to a subset of rows using `row_condition`
  with `condition_parser="pandas"`.
- Defining a lightweight custom ColumnMapExpectation (via PandasColumnMapMetricProvider)
  for domain-specific DataFrame logic not covered by built-in expectations.

Run:
    conda run -n py312 python examples/06_conditional_and_custom.py
"""

import warnings

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.data_context.types.base import ProgressBarsConfig
from great_expectations.execution_engine import PandasExecutionEngine
from great_expectations.expectations.expectation import ColumnMapExpectation
from great_expectations.expectations.metrics import ColumnMapMetricProvider, column_condition_partial

warnings.filterwarnings("ignore")


class ColumnValuesAreMultiplesOfFive(ColumnMapMetricProvider):
    """Metric provider: True where each non-null value is divisible by 5."""

    condition_metric_name = "column_values.is_multiple_of_five"

    @column_condition_partial(engine=PandasExecutionEngine)
    def _pandas(cls, column: pd.Series, **kwargs) -> pd.Series:
        return (column % 5) == 0


class ExpectColumnValuesToBeMultiplesOfFive(ColumnMapExpectation):
    """Custom expectation checking that sample_interval_min values are multiples of 5."""

    map_metric = "column_values.is_multiple_of_five"
    success_keys = ("mostly",)


def main() -> None:
    df = pd.DataFrame(
        {
            "device_id": ["D1", "D2", "D3", "D4"],
            "status": ["active", "active", "offline", "active"],
            "signal_dbm": [-70, -82, -130, -65],  # -130 is only on offline device D3
            "sample_interval_min": [5, 10, 15, 7],  # 7 is not a multiple of 5
        }
    )

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("device_telemetry")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    suite = gx.ExpectationSuite(name="conditional_and_custom_suite")

    # 1. Conditional expectation: only enforce signal_dbm >= -100 on active devices.
    suite.add_expectation(
        gxe.ExpectColumnValuesToBeBetween(
            column="signal_dbm",
            min_value=-100,
            max_value=0,
            row_condition='status=="active"',
            condition_parser="pandas",
        )
    )

    # 2. Custom expectation: sample_interval_min must be a multiple of 5.
    suite.add_expectation(
        ExpectColumnValuesToBeMultiplesOfFive(column="sample_interval_min")
    )

    batch = batch_definition.get_batch(batch_parameters={"dataframe": df})
    result = batch.validate(suite)

    print("=== 06_conditional_and_custom ===")
    for r in result.results:
        status = "PASS" if r.success else "FAIL"
        print(f"  [{status}] {r.expectation_config.type} (column={r.expectation_config.kwargs.get('column')})")
        if not r.success:
            print(f"         unexpected={r.result.get('partial_unexpected_list')}")


if __name__ == "__main__":
    main()
