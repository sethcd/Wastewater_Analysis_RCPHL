"""
Read-only specimen registry importer for a locally synced SharePoint workbook.

No Microsoft Graph, token, or SharePoint-specific integration is required.
The caller passes the local path selected by a user in the desktop application.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pandas as pd


class SpecimenLog:
    """
    Class that encapsulates all functions associated with processing the specimen log for downstream use.
    """
    #static parameters
    SHEET = "Specimen Log"

    COLUMNS = {
                "Utility ID": "wwtp_name",
                "RC PHL Accession #": "sample_id",
                "Collection Date Range": "collection_date_range",
                "Collection Date": "sample_collect_date_raw",
                "Collection Time": "sample_collect_time",
                "Flow Rate [Millions Gallons/Day]": "flow_rate_mgd",
                "Temperature on Receipt (°C)": "temp_celsius",
                "Result Date": "test_result_date",
                "Comments to Appear on Report 1": "report_1_comment",
                "Comments to Appear on Report 2": "report_2_comment",
                "Comment": "internal_comment",
            }

    REQUIRED = {"Utility ID", "RC PHL Accession #", "Collection Date Range"}
   
    def __init__(self, filepath: str | Path):

        self.filepath = Path(filepath).expanduser().resolve(strict=True)

        if not self.filepath.is_file():
            raise ValueError(f"Not a file: {self.filepath}")
        
        if self.filepath.suffix.lower() != ".xlsx":
            raise ValueError("Specimen log must be an .xlsx workbook")

    @staticmethod
    def _as_date(value: object) -> date | None:

        if pd.isna(value) or value == "":
            return None
        
        if isinstance(value, (datetime, pd.Timestamp)):
            return value.date()
        
        if isinstance(value, date):
            return value
        
        if isinstance(value, (int, float)):
            #Excel's 1900 date system; useful if the workbook stores serial dates.
            return (datetime(1899, 12, 30) + timedelta(days=float(value))).date()
        
        try:
            return datetime.strptime(str(value).strip(), "%m/%d/%Y").date()
        except ValueError:
            return None

    @classmethod
    def _collection_date(cls, raw: object, date_range: object) -> date | None:
        
        parsed = cls._as_date(raw)
        
        if parsed is not None:
            return parsed
        
        if pd.isna(date_range) or not str(date_range).strip():
            return None
        
        #Existing collection ranges normally start MM/DD/YYYY-MM/DD/YYYY.
        match = re.match(r"\s*(\d{1,2}/\d{1,2}/\d{4})", str(date_range))
        
        return cls._as_date(match.group(1)) if match else None

    @staticmethod
    def _as_time(value: object) -> time | None:

        if pd.isna(value) or value == "":
            return None
        
        if isinstance(value, (datetime, pd.Timestamp)):
            return value.time().replace(microsecond=0)
        
        if isinstance(value, time):
            return value.replace(microsecond=0)
        
        if isinstance(value, (float, int)) and 0 <= float(value) < 1:
            seconds = round(float(value) * 86400) % 86400

            return (datetime.min + timedelta(seconds=seconds)).time()

        #error handling
        try:
            return pd.to_datetime(str(value).strip(), format="mixed").time().replace(microsecond=0)
        
        except (ValueError, TypeError):
            return None

    @classmethod
    def clean_metadata(cls, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize a DataFrame from the Specimen Log worksheet.

        Returns one row per accession, never overwrites or saves the workbook.
        """

        df = df.copy()
        df.columns = df.columns.map(lambda col: str(col).strip())

        missing = cls.REQUIRED - set(df.columns)
        
        if missing:
            raise ValueError(f"Missing required specimen log columns: {sorted(missing)}")
        
        selected = [name for name in cls.COLUMNS if name in df.columns]
        
        data = df[selected].rename(columns=cls.COLUMNS).copy()
        
        for optional in cls.COLUMNS.values():
            if optional not in data:
                data[optional] = None

        data["sample_id"] = data["sample_id"].astype("string").str.strip()
        
        data = data.loc[data["sample_id"].notna() & data["sample_id"].ne("")].copy()
        
        if data["sample_id"].duplicated().any():
            duplicates = data.loc[data["sample_id"].duplicated(keep=False), "sample_id"].unique().tolist()
            raise ValueError(f"Duplicate specimen IDs: {duplicates}")

        data["sample_collect_date"] = [
            cls._collection_date(raw, window)
            for raw, window in zip(data["sample_collect_date_raw"], data["collection_date_range"])
        ]
        
        data["sample_collect_time"] = data["sample_collect_time"].map(cls._as_time)
        
        data["test_result_date"] = data["test_result_date"].map(cls._as_date)
        
        for column in ("flow_rate_mgd", "temp_celsius"):
            data[column] = pd.to_numeric(data[column], errors="coerce")
        
        return data.drop(columns=["sample_collect_date_raw"]).reset_index(drop=True)

    def import_metadata(self) -> pd.DataFrame:
        
        #pd.read_excel reads the cached value of formulas; date-range fallback
        #allows us to recover the start date when the cache is empty.
        
        raw = pd.read_excel(self.filepath, sheet_name=self.SHEET, engine="openpyxl")
        
        return self.clean_metadata(raw)


def join_specimen_metadata(results: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    """
    Attach one metadata row to each analytical result; fail on missing IDs.
    """
   
    if "sample_id" not in results or "sample_id" not in metadata:
        raise ValueError("Both results and metadata must contain sample_id")
   
    left, right = results.copy(), metadata.copy()
   
    for frame in (left, right):
        frame["sample_id"] = frame["sample_id"].astype("string").str.strip()
   
    overlap = (set(left.columns) & set(right.columns)) - {"sample_id"}
   
    if overlap:
        raise ValueError(f"Ambiguous duplicate columns during join: {sorted(overlap)}")
   
    merged = left.merge(right, how="left", on="sample_id", validate="many_to_one", indicator=True)

    return merged.drop(columns="_merge")
