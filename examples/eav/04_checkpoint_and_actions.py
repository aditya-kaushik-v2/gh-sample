"""Example 4: Checkpoint and custom action on EAV battery rows.

Battery readings arrive as sensor == battery_pct. The checkpoint checks
`value` on those rows. The custom action prints PASSED or FAILED.

Run:
    conda run -n py312 python examples/eav/04_checkpoint_and_actions.py
"""

import warnings
from typing import Literal

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.checkpoint import CheckpointResult, ValidationAction
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


class PrintSummaryAction(ValidationAction):
    """Minimal custom action that runs automatically after a Checkpoint executes."""

    type: Literal["print_summary"] = "print_summary"
    tag: str = "alert"

    def run(self, checkpoint_result: CheckpointResult, **kwargs) -> dict:
        status = "PASSED" if checkpoint_result.success else "FAILED"
        print(f"  [Action:{self.tag}] Checkpoint '{checkpoint_result.checkpoint_config.name}' {status}")
        return {"status": status, "success": checkpoint_result.success}


def battery_rows(device_ids, battery_pct) -> pd.DataFrame:
    eav = pd.DataFrame(
        {
            "device_id": [device for device in device_ids for _ in (0, 1)],
            "sensor": ["battery_pct", "wind"] * len(device_ids),
            "value": [item for pair in zip(battery_pct, [4.0] * len(device_ids)) for item in pair],
        }
    )
    return eav[eav["sensor"] == "battery_pct"]


def main() -> None:
    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)

    batch_definition = (
        context.data_sources.add_pandas("pandas_src")
        .add_dataframe_asset("battery_metrics")
        .add_batch_definition_whole_dataframe("whole_df")
    )

    suite = context.suites.add(gx.ExpectationSuite(name="battery_suite"))
    suite.add_expectation(
        gxe.ExpectColumnValuesToBeBetween(column="value", min_value=20, max_value=100)
    )
    suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column="device_id"))

    validation_def = context.validation_definitions.add(
        gx.ValidationDefinition(
            name="battery_validation",
            data=batch_definition,
            suite=suite,
        )
    )
    checkpoint = context.checkpoints.add(
        gx.Checkpoint(
            name="battery_checkpoint",
            validation_definitions=[validation_def],
            actions=[PrintSummaryAction(name="print_summary_action", tag="ops")],
            result_format="SUMMARY",
        )
    )

    print("=== 04_checkpoint_and_actions ===")
    for label, frame in [
        ("good_df", battery_rows(["D1", "D2"], [85, 62])),
        ("bad_df", battery_rows(["D1", "D2"], [85, 10])),
    ]:
        print(f"Running checkpoint on {label}:")
        cp_result = checkpoint.run(batch_parameters={"dataframe": frame})
        print(f"  checkpoint_result.success = {cp_result.success}")


if __name__ == "__main__":
    main()
