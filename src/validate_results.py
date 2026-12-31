import warnings
import pandas as pd

from Wastewater_Analysis_RCPHL.src.criteria import MIN_ACCEPTED_DROPLETS, MIN_VALID_REPILCATES, MIN_DETECTED_REPLICATES

def interpret(n_detected, n_valid):
    """
    Interprets and assigns a qualitative result depending on how many wells are positive
    """
    if n_valid < MIN_VALID_REPILCATES:
        return "Invalid"
    
    if n_detected >= MIN_DETECTED_REPLICATES:
        return "Detected"
    
    return "Not detected"

def filter_invalid_specimens(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filtering function that automatically omits invalid samples from downstream processes.

    Eliminates the possibility of inadvertently reporting an invalid sample.
    """

    data = df.copy()

    #identify accessioned samples
    specimens = data.loc[data["wwtp_name"].notna()].copy()

    #determine validity
    specimens["is_valid"] = specimens["accepted_droplets"] > MIN_ACCEPTED_DROPLETS

    #get count of valid reps
    valid_counts = specimens.groupby(["sample_id", "target"])["is_valid"].sum().reset_index(name = "n_valid")

    #check against criteria
    invalid = valid_counts.loc[valid_counts["n_valid"] < MIN_VALID_REPILCATES]

    invalid_ids = invalid["sample_id"].unique()

    #display list of specimen IDs to user if present
    if len(invalid_ids):
        warnings.warn(f"Specimen excluded due to insufficient valid replicates: {invalid_ids.tolist()}")

    #return filtered data with invalid ID's dropped from downstream processes
    return data.loc[~data["sample_id"].isin(invalid_ids)].reset_index(drop=True)
