"""Example 2: An ExpectationSuite on EAV rows.

EAV repeats `device_id` once per sensor, so uniqueness is the pair
(device_id, sensor). Sensor and status are checked on the full table.
Temperature limits apply only to the temp rows, where the measurement
is `value`.

Run:
    conda run -n py312 python examples/eav/02_expectation_suite.py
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
            "sensor": ["wind", "temp", "wind", "temp", "wind", "temp", "wind", "temp", "wind", "temp"],
            "value": [4.0, 21.5, 5.5, 24.0, 6.0, None, 3.8, 19.8, 7.1, 65.0],
            "status": ["active", "active", "active", "active", "offline", "offline", "unknown", "unknown", "active", "active"],
        }
    )
    temp = eav[eav["sensor"] == "temp"]

    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("device_snapshot")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    structure = gx.ExpectationSuite(name="eav_structure_suite")
    structure.add_expectation(gxe.ExpectTableRowCountToBeBetween(min_value=1, max_value=1000))
    structure.add_expectation(
        gxe.ExpectCompoundColumnsToBeUnique(column_list=["device_id", "sensor"])
    )
    structure.add_expectation(
        gxe.ExpectColumnValuesToBeInSet(
            column="sensor",
            value_set=["wind", "temp", "pressure", "relative_humidity", "soil_moisture"],
        )
    )
    structure.add_expectation(
        gxe.ExpectColumnValuesToBeInSet(
            column="status",
            value_set=["active", "offline", "maintenance"],
        )
    )

    values = gx.ExpectationSuite(name="temp_value_suite")
    values.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="value"))
    values.add_expectation(
        gxe.ExpectColumnValuesToBeBetween(column="value", min_value=-20.0, max_value=55.0)
    )

    result_format = {
        "result_format": "COMPLETE",
        "unexpected_index_column_names": ["device_id", "sensor"],
    }
    structure_result = batch_definition.get_batch(
        batch_parameters={"dataframe": eav}
    ).validate(structure, result_format=result_format)
    value_result = batch_definition.get_batch(
        batch_parameters={"dataframe": temp}
    ).validate(values, result_format=result_format)

    print("=== 02_expectation_suite ===")
    for title, result in [("structure", structure_result), ("temp values", value_result)]:
        print(
            f"{title}: {result.success} "
            f"({result.statistics['successful_expectations']}/{result.statistics['evaluated_expectations']} passed)"
        )
        for r in result.results:
            status = "PASS" if r.success else "FAIL"
            col = r.expectation_config.kwargs.get("column", "<table-level>")
            print(f"  [{status}] {r.expectation_config.type} (column={col})")
            if not r.success and r.result.get("unexpected_index_list"):
                print(f"         failing rows: {r.result['unexpected_index_list']}")


if __name__ == "__main__":
    main()
