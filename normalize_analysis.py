import pandas as pd

#static data
QX600_COLUMN_MAP = {
                    "Well": "well",
                    "Sample description 1": "sample_id",
                    "Sample description 2": "sample_description_2",
                    "Sample description 3": "sample_description_3",
                    "Sample description 4": "sample_description_4",
                    "Target": "target",
                    "Conc(copies/µL)": "conc_copies_per_ul",
                    "Accepted Droplets": "accepted_droplets",
                    "Positives": "positive_droplets",
                    "Negatives": "negative_droplets",
                    }


def normalize_analysis_results(df: pd.DataFrame, target_config: dict) -> pd.DataFrame:

    #error handling
    missing = set(QX600_COLUMN_MAP) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required analytical columns: {sorted(missing)}")

    #renaming columns
    normalized = df.rename(columns=QX600_COLUMN_MAP).copy()

    normalized["sample_id"] = (normalized["sample_id"].astype("string").str.strip())

    normalized["report_name"] = normalized["target"].map(
        lambda target: target_config.get(
            target, {}
        ).get("report_name")
    )

    normalized["submitter_report"] = normalized["target"].map(
        lambda target: target_config.get(
            target, {}
        ).get("submitter_report", False)
    )

    return normalized