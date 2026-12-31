import warnings
from pathlib import Path

import pandas as pd
from Wastewater_Analysis_RCPHL.src.aggregate_results import aggregate_results

EPI_MAP = {
    "sample_id": "Accession Number",
    "wwtp_name": "Utility ID",
    "sample_collect_date": "Collection Date",
    "flow_rate_mgd": "Flow Rate [Millions Gallons/Day]",
    }

TARGET_HEADERS = {
    "FluA": "Average Influenza A [copies/L]",
    "FluB": "Average Influenza B [copies/L]",
    "SC2": "Average SARS-CoV-2 [copies/L]",
    "RSVA-B": "Average RSV [copies/L]"
    }

EPI_HEADERS = [
    "Utility ID",
    "Accession Number",
    "Collection Date",
    "Flow Rate [Millions Gallons/Day]",
    *TARGET_HEADERS.values(),
]

def epi_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Line list for epidemiology: one row per specimen, one column per analyte.

    Input is the merged dataframe from join_specimen_metadata() 
    """
    results_summary = aggregate_results(df)

    #error handling
    unmatched = results_summary["wwtp_name"].isna()
    if unmatched.any():
        #get list of unique specimen ids that do not match and warn user
        ids = list(results_summary.loc[unmatched, "sample_id"].unique())
        warnings.warn(f"Not in specimen log, not included in specimen report: {ids}")
    results_summary = results_summary.loc[~unmatched]       #not unmatched

    #transposing data
    line = results_summary.pivot(index = "sample_id", columns = "target", values = "mean_copies_per_l")

    #fixed bug caused by misplaced parentheses
    line =  (
        line.reindex(columns = list(TARGET_HEADERS))
            .rename(columns = TARGET_HEADERS)
    )

    #metadata
    metadata = results_summary.drop_duplicates("sample_id").set_index("sample_id")
    metadata = metadata[["wwtp_name", "sample_collect_date", "flow_rate_mgd"]]

    populated_lines = metadata.join(line).reset_index().rename(columns=EPI_MAP)

    #return formatted data
    return populated_lines[EPI_HEADERS].sort_values(["Utility ID", "Collection Date"]).reset_index(drop=True)

def export_epi_report(df: pd.DataFrame, output_path: Path | str) -> None:
    """
    Generates a report for epi and exports to a specified location
    """
    report = epi_report(df)
    report.to_csv(output_path, index=False)