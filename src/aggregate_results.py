import warnings

import pandas as pd
from Wastewater_Analysis_RCPHL.src.criteria import MIN_ACCEPTED_DROPLETS, EXPECTED_REPLICATES

CONC = "Sample Concentration(copies/L)"
METADATA = ["wwtp_name", "sample_collect_date", "flow_rate_mgd"] 

def aggregate_results(df: pd.DataFrame) -> pd.DataFrame:
    """
    Function that collapses rows in merged dataframe into one row per (sample_id, target)

    Non-detected (0) count toward the mean. Wells failing the droplet QC are omitted. Does not modify merged DF.
    """
    #defining needed cols
    needed = {"sample_id", "target", "accepted_droplets", CONC, *METADATA}
    
    #error handling
    missing = needed - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns for aggregation: {sorted(missing)}")

    if df["sample_id"].isna().any() or df["sample_id"].eq("").any():
        raise ValueError("Some wells have no sample_id")

    #copy dataframe
    data = df.copy()


    valid = data["accepted_droplets"] > MIN_ACCEPTED_DROPLETS
    data["valid_conc"] = data[CONC].where(valid)  #NaN is skipped by mean
    data["is_valid"] = valid
    data["is_detected"] = valid & (data[CONC] > 0)

    #averaging data if valid
    out = data.groupby(["sample_id", "target"], as_index = False, sort = False).agg(
        **{col: (col, "first") for col in METADATA},
        mean_copies_per_l = ("valid_conc", "mean"),
        n_replicates = ("is_valid", "size"),
        n_valid = ("is_valid", "sum"),
        n_detected = ("is_detected", "sum"),
    )

    odd = out.loc[
        (out["n_replicates"] != EXPECTED_REPLICATES) | 
        (out["n_valid"] < out["n_replicates"]), "sample_id",].unique()

    #if there are samples that do not meet acceptance criteria list them in a warning to user
    if len(odd):
        warnings.warn(f"Check replicates (count or droplet QC) for: {list(odd)}")

    return out