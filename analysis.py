import numpy as np
import pandas as pd


def analysis(dataframe: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates concentration in copies/L from raw data table from the BioRad QX600 droplet reader. 

        Arguments:
        ----------
        `dataframe`: `pd.DataFrame` 
            \nInput dataframe representative of QX600 data
            
        Returns:
        --------
        `df`: `pd.DataFrame` 
            \nDataframe containing back calculated values in genome copies/uL. Is used to assemble both the pdf reports for each submitter, and the .csv weekly report communicated to CDPH each week. 
        """

        df = dataframe.copy()

        #assigning backcalculation variables
        accepted_droplets   = pd.to_numeric(df["Accepted Droplets"], errors="raise")
        positive_droplets   = pd.to_numeric(df["Positives"], errors="raise")
        detection_limit     = pd.to_numeric(df["LOD"], errors="raise")
        concentration       = pd.to_numeric(df["Conc(copies/µL)"], errors="coerce").fillna(0)

        #backcalculating to cp/L
        backcalc_vals = 0.0244 * concentration * 1e6

        #assigning acceptance conditions
        conditions = [(accepted_droplets > 10000) & 
                      (positive_droplets >=3) & 
                      (concentration > detection_limit)
                      ]
        choices = [backcalc_vals]

        #assigning into df with a new column
        df["Sample Concentration(copies/L)"] = np.select(conditions, choices, default=0)

        return df