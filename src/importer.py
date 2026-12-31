from pathlib import Path

import pandas as pd


class DataImporter:

    #relevant column headers from QX600 data table.
    QX600_COLUMNS = ["Well",
                      "Sample description 1",
                      "Sample description 2",
                      "Sample description 3",
                      "Sample description 4",
                      "Target",
                      "Conc(copies/µL)", 
                      "Accepted Droplets", 
                      "Positives", 
                      "Negatives",
                      ]

    NUMERIC_COLUMNS = ["Conc(copies/µL)", 
                          "Accepted Droplets", 
                          "Positives", 
                          "Negatives",]

    def _import_LOD(self, target_config: dict) -> pd.Series:
        """
        Helper function that will retrieve LODs from a the config.yaml file and will convert them into a series that can be added to the results data frame.
        Private

        args:
        -----
            - target_config: dictionary. Config obtained from YAML

        returns:
        --------
            - lod_df: pd.Series object. Will be used to assemble the final dataframe for analysis.
        """
        #fetching LODs from YAML via dict comp
        lods = {target : properties["lod"] for target, properties in target_config.items()}

        #return series of LODs as floats
        return pd.Series(lods, dtype = float)

            

    def _validate_QX600(self, data: pd.DataFrame) -> None:
        """
        Helper function that will check if filtered data is in the correct format for analysis.
        Private.

        args:
        -----
            - data: pandas dataframe object. Original QX600 Data Table read into a dataframe.
        """
        missing = set(self.QX600_COLUMNS) - set(data.columns)

        if missing:
            raise ValueError(f"QX600 file is missing required columns:\n{sorted(missing)}")


    def import_QX600(self, excel_file, target_config) -> pd.DataFrame:

        """
        Formats QX600 data into a readable format for downstream analysis method.

        args:
        -----
            - excel_file: .xlsx or .csv uploaded to tool by user. 
            - lod_source: filepath to excel file storing LOD key value pairs. 

        returns:
        --------
            - clean_df: pd.Dataframe object. Final dataframe filtered for analysis. Input for analysis() method.
        """

        #creating absolute path obj
        file_path = Path(excel_file).resolve()

        #parsing file conditionally depending on which extension is used
        if file_path.suffix.lower() == ".csv":
            data_df = pd.read_csv(file_path)

        elif file_path.suffix.lower() == ".xlsx":
            data_df = pd.read_excel(file_path)

        else:
            raise ValueError("Input file not acceptable, please upload an Excel file (.xlsx) or Comma Separated Value (.csv) file")

        #making sure dataframe contains all necessary columns
        self._validate_QX600(data_df)

        #filtering generated dataframe to contain relevant data for analysis
        clean_df = data_df[self.QX600_COLUMNS].copy()

        #type enforcing - coverts any sneaky strings into numeric values
        for column in self.NUMERIC_COLUMNS:
            clean_df[column] = pd.to_numeric(clean_df[column], errors="raise")

        #importing LOD
        LOD = self._import_LOD(target_config)

        #building new column of LODs for each target
        clean_df["LOD"] = clean_df["Target"].map(LOD)

        #handling undefined LOD values. Might be useful as we add on more targets?
        missing_lod = clean_df.loc[clean_df["LOD"].isna(), "Target"].unique()

        if len(missing_lod):
            raise ValueError("No LOD defined for target(s): " + f"{', '.join(map(str, missing_lod))}")
        
        return clean_df
