"""Example 6: row_condition and a custom expectation on EAV rows.

row_condition can name the sensor, so a signal limit applies only to
signal_dbm rows of active devices. The custom multiple-of-five check
runs on the sample_interval_min rows, against `value`.

Run:
    conda run -n py312 python examples/eav/06_conditional_and_custom.py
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
    """Custom expectation checking that sample interval values are multiples of 5."""

    map_metric = "column_values.is_multiple_of_five"
    success_keys = ("mostly",)


def main() -> None:
    eav = pd.DataFrame(
        {
            "device_id": ["D1", "D1", "D2", "D2", "D3", "D3", "D4", "D4"],
            "status": ["active", "active", "active", "active", "offline", "offline", "active", "active"],
            "sensor": ["signal_dbm", "sample_interval_min"] * 4,
            "value": [-70, 5, -82, 10, -130, 15, -65, 7],  # D4 interval 7 is not a multiple of 5
        }
    )
    intervals = eav[eav["sensor"] == "sample_interval_min"]

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("device_telemetry")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    suite = gx.ExpectationSuite(name="conditional_and_custom_suite")
    # Signal limit applies only to active devices, and only to signal_dbm rows.
    suite.add_expectation(
        gxe.ExpectColumnValuesToBeBetween(
            column="value",
            min_value=-100,
            max_value=0,
            row_condition='status=="active" and sensor=="signal_dbm"',
            condition_parser="pandas",
        )
    )

    full_batch = batch_definition.get_batch(batch_parameters={"dataframe": eav})
    signal_result = full_batch.validate(suite)

    interval_batch = batch_definition.get_batch(batch_parameters={"dataframe": intervals})
    interval_result = interval_batch.validate(
        ExpectColumnValuesToBeMultiplesOfFive(column="value")
    )

    print("=== 06_conditional_and_custom ===")
    for r in list(signal_result.results) + [interval_result]:
        status = "PASS" if r.success else "FAIL"
        print(f"  [{status}] {r.expectation_config.type} (column={r.expectation_config.kwargs.get('column')})")
        if not r.success:
            print(f"         unexpected={r.result.get('partial_unexpected_list')}")


if __name__ == "__main__":
    main()
