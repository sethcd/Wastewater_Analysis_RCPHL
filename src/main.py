from datetime import datetime
from pathlib import Path

from Wastewater_Analysis_RCPHL.src.analysis import analysis
from Wastewater_Analysis_RCPHL.src.cdph_report import export_cdph
from Wastewater_Analysis_RCPHL.src.epi_report import export_epi_report

#modules
from Wastewater_Analysis_RCPHL.src.importer import DataImporter
from Wastewater_Analysis_RCPHL.src.validate_results import interpret, filter_invalid_specimens
from Wastewater_Analysis_RCPHL.src.join_metadata import SpecimenLog, join_specimen_metadata
from Wastewater_Analysis_RCPHL.src.normalize_analysis import normalize_analysis_results
from Wastewater_Analysis_RCPHL.src.submitter_report_gen import generate_submitter_reports


def pipeline(input_log: str | Path, 
             raw_data_input: str | Path, 
             config: dict, 
             cdph_output_dir: str | Path, 
             epi_output_dir: str | Path, 
             analyst_name: str) -> None:
    """
    Orchestrator script that details the order of operations the app will take after users have uploaded the relevant data.
    """
    ##############################################################
    #                   Processing Data
    ##############################################################

    cdph_output_path = Path(cdph_output_dir)
    epi_output_path = Path(epi_output_dir)
    timestamp = datetime.now().strftime("%Y-%m-%d")

    data_to_import = DataImporter()

    targets = config["targets"]
    submitters = config["submitters"]

    imported = data_to_import.import_QX600(raw_data_input, targets)          

    #analyzing data
    unnorm_results = analysis(imported)

    #normalizing analyzed output for merge
    results = normalize_analysis_results(unnorm_results, targets)

    #merging metadata with results into a single dataframe
    test_log = SpecimenLog(input_log)
    import_log = test_log.import_metadata()
    merged_dataframe = join_specimen_metadata(results, import_log)

    #filtering invalid samples
    reportable_dataframe = filter_invalid_specimens(merged_dataframe)

    ##############################################################
    #                   Generating Output
    ##############################################################

    #generating CDPH report with path from GUI
    export_cdph(reportable_dataframe, cdph_output_path / f"{timestamp}_RCPHL_CDPH_Wastewater_Report.csv")

    #generating report for EPI
    export_epi_report(reportable_dataframe, epi_output_path / f"{timestamp}_RCPHL_EPI_Wastewater_Report.csv")

    #generating submitter reports
    generate_submitter_reports(reportable_dataframe, submitters, analyst_name, interpret)