from pathlib import Path

import pandas as pd

CDPH_COLUMN_MAP = {
                    "wwtp_name": "wwtp_name",
                    "sample_id": "sample_id",
                    "test_result_date": "test_result_date",
                    "target": "target",
                    "Sample Concentration(copies/L)": "conc_copies_per_liter",
                    "percent_recovery": "percent_recovery",
                    "report_1_comment": "comment",
                    "sample_collect_date": "sample_collect_date",
                    "sample_collect_time": "sample_collect_time",
                    "flow_rate_mgd": "flow_rate",
                    "temp_celsius": "temp_celsius",
                    "ph": "ph",
                    "conductivity": "conductivity",
                    "tss": "tss",
                    "meta_comment": "meta_comment",
                }

CDPH_COLUMNS = list(CDPH_COLUMN_MAP.values())


def export_cdph(df: pd.DataFrame, output_path: str | Path,) -> None:
    """
    Format analyzed wastewater results for CDPH reporting.
    
    Path to be defined dynamically by user. Maybe use a context window?
    """

    report = (
        df.rename(columns=CDPH_COLUMN_MAP)
        .reindex(columns=CDPH_COLUMNS)
    )

    report.to_csv(output_path, index=False)