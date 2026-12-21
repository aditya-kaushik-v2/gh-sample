"""Example 5: File DataContext and Data Docs for EAV rain rows.

Rain arrives as sensor == rain_mm on each field. The checkpoint checks
`value` and writes Data Docs from a file-backed context.

Run:
    conda run -n py312 python examples/eav/05_file_context_and_data_docs.py
"""

import tempfile
import warnings
from pathlib import Path

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
from great_expectations.checkpoint import UpdateDataDocsAction
from great_expectations.data_context.types.base import ProgressBarsConfig

warnings.filterwarnings("ignore")


def main() -> None:
    eav = pd.DataFrame(
        {
            "field_id": ["F1", "F1", "F2", "F2", "F3", "F3"],
            "sensor": ["rain_mm", "temp", "rain_mm", "temp", "rain_mm", "temp"],
            "value": [0.0, 22.0, 4.2, 21.5, 12.8, 23.0],
        }
    )
    rain = eav[eav["sensor"] == "rain_mm"]

    with tempfile.TemporaryDirectory(prefix="gx_eav_example_") as tmpdir:
        project_dir = Path(tmpdir)
        context = gx.get_context(mode="file", project_root_dir=project_dir)
        context.variables.progress_bars = ProgressBarsConfig(globally=False)

        batch_definition = (
            context.data_sources.add_pandas("pandas_src")
            .add_dataframe_asset("rain_daily")
            .add_batch_definition_whole_dataframe("whole_df")
        )

        suite = context.suites.add(gx.ExpectationSuite(name="rain_daily_suite"))
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeBetween(column="value", min_value=0.0, max_value=200.0)
        )

        validation_def = context.validation_definitions.add(
            gx.ValidationDefinition(
                name="rain_daily_validation",
                data=batch_definition,
                suite=suite,
            )
        )
        checkpoint = context.checkpoints.add(
            gx.Checkpoint(
                name="rain_daily_checkpoint",
                validation_definitions=[validation_def],
                actions=[UpdateDataDocsAction(name="update_data_docs")],
            )
        )

        cp_result = checkpoint.run(batch_parameters={"dataframe": rain})
        docs_urls = context.get_docs_sites_urls()

        print("=== 05_file_context_and_data_docs ===")
        print(f"Checkpoint success: {cp_result.success}")
        print(f"Persisted GX root: {project_dir / 'gx'}")
        for site in docs_urls:
            print(f"Data Docs ({site['site_name']}): {site['site_url']}")


if __name__ == "__main__":
    main()
