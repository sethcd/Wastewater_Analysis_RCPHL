# Wastewater Analysis Tool

A Python-based post-analytical data processing application for Bio-Rad QX600 digital PCR (dPCR) data. Designed to streamline the normalization, quality control, analysis, and reporting of wastewater surveillance results.

The application provides a graphical interface for importing QX600 analytical exports and specimen metadata, performing automated result interpretation, and generating standardized reports for epidemiological surveillance and laboratory submitters.

## Features

- **QX600 Data Import:** Import analytical data exported from the Bio-Rad QX600 in `.xlsx` or `.csv` format.
- **Automated Analysis:** Calculate wastewater target concentrations from raw analytical measurements.
- **Quality Control:** Evaluate replicate validity using configurable analytical criteria and flag specimens that fail QC.
- **Metadata Integration:** Merge analytical results with specimen collection and submitter metadata from an Excel specimen log.
- **Configurable Targets:** Define target names, limits of detection (LOD), and reporting preferences through an external YAML configuration file.
- **Automated Reporting:** Generate formatted CSV reports for public health surveillance and epidemiological applications, alongside PDF reports for individual wastewater submitters.
- **Graphical Interface:** CustomTkinter-based desktop application requiring no direct interaction with Python scripts during routine operation.

## Application Workflow

The application follows a sequential processing pipeline:

1. **Import:** Load raw QX600 analytical data and specimen metadata.
2. **Normalize:** Standardize analytical column names and associate configured target information.
3. **Analyze:** Calculate sample concentrations from analytical measurements.
4. **Merge:** Associate analytical results with specimen collection and submitter metadata.
5. **Validate:** Apply replicate-level quality control criteria and exclude specimens that fail acceptance requirements.
6. **Aggregate:** Calculate mean concentrations across valid replicates.
7. **Export:** Generate surveillance reports and individual submitter reports.

A diagram of the pipeline and the primary modules associated is included below:

![Wastewater Analysis Tool Data Pipeline](./assets/wastewater_workflow.png)

## Requirements

### Operating System
- Windows 10 or Windows 11

### Software
- Python 3.14
- Conda or Miniforge recommended for environment management
- GNU Make (for Makefile-based packaging)

### Python Dependencies

The application uses the following external Python packages:

| Package | Purpose |
|---|---|
| pandas | Data manipulation and tabular data processing |
| NumPy | Numerical calculations |
| CustomTkinter | Graphical user interface |
| ReportLab | PDF report generation |
| Pillow | Image processing and GUI assets |
| PyYAML | YAML configuration loading |
| openpyxl | Excel workbook import |

PyInstaller is additionally required for packaging the application into a standalone executable.

All dependencies are specified in `environment.yaml`.

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd Wastewater_Analysis_RCPHL
```

### 2. Create the Conda environment

```bash
conda env create -f environment.yaml
```

### 3. Activate the environment

```bash
conda activate wastewater-env
```

### 4. Launch the application

```bash
python src/gui.py
```

### 5. Building the Application

To package the application into a standalone Windows executable using PyInstaller, run:

```bash
make package
```

The resulting executable will be located in the `dist/` directory.

To remove generated build artifacts, execute:

```bash
make clean
```

## Configuration

Application settings are maintained in an external YAML configuration file. This allows individual laboratories to customize target definitions, reporting destinations, analyst information, and submitter details without modifying the underlying Python source code.

The configuration file contains four primary sections:

### Output Paths

>[!IMPORTANT]
>_Output Directory Configuration_: By default, all generated outputs are directed to the included `examples/` directory. Laboratories should update the output paths in `config.yaml` to reflect their local directory structure prior to routine use.

Defines the directories where generated surveillance reports are saved. 

```yaml
output_paths:
  cdph: "C:/Wastewater/Reports/CDPH"
  epi: "C:/Wastewater/Reports/EPI"
```

### Analysts

Defines the available analysts displayed in the application interface.

```yaml
analysts:
  - Example Analyst
  - Example Analyst 2
```

### Targets / Analytes

Defines the analytical targets recognized by the application.

Each target requires:
- `report_name`: Formal name used in reporting.
- `lod`: Target-specific limit of detection, expressed in copies/µL.
- `submitter_report`: Boolean indicating whether the target is included in individual submitter reports.

```yaml
targets:
  FluA:
    report_name: Influenza A Virus
    lod: 1.0
    submitter_report: true

  SC2:
    report_name: SARS-CoV-2
    lod: 1.0
    submitter_report: true
```

Target identifiers must match the corresponding target names in the QX600 analytical export.

LOD values shown above are examples and must be replaced with laboratory-established values.

### Submitter Information

Defines facility-specific information used for individual PDF report generation.

Each submitter must be identified using the same facility name appearing in the specimen log.

Similar to output paths `report_dir` must be updated by users prior to routine usage.

```yaml
submitters:
  Example Wastewater Treatment Plant:
    facility: Example Wastewater Treatment Plant
    point_of_contact: Example Contact
    address: 123 Example Street
    submitter_email: example@email.com
    submitter_phone: 123-456-7890
    contact_phone_number: 123-456-7890
    fax_number: N/A
    report_dir: "C:/Wastewater/Reports/ExampleFacility"
```

The `report_dir` field specifies the destination for individual submitter PDF reports.

## Input Files

The application requires two input files.

### 1. QX600 Analytical Export

Export the analytical **data table** from the Bio-Rad QX600 software. An example QX600 data table is included in `examples/`

Supported formats:
- `.xlsx`
- `.csv`

The analytical export must contain the following columns:

| Required Column | Description |
|---|---|
| Well | Analytical well identifier |
| Sample description 1 | Specimen identifier |
| Sample description 2 | Additional sample metadata |
| Sample description 3 | Additional sample metadata |
| Sample description 4 | Additional sample metadata |
| Target | Analytical target identifier |
| Conc(copies/µL) | Measured concentration |
| Accepted Droplets | Number of accepted droplets |
| Positives | Number of positive droplets |
| Negatives | Number of negative droplets |

### 2. Specimen Log

>[!IMPORTANT]
>_Workflow Compatibility_: This application was developed specifically for the Riverside County Public Health Laboratory's wastewater surveillance workflow and is not designed to accommodate arbitrary specimen log formats. Laboratories seeking to incorporate this tool into their own post-analytical workflows should anticipate modifications to the source code to accommodate differences in data structure, formatting, and reporting requirements.

An Excel workbook containing specimen collection and submitter metadata. An example specimen log is included in `examples/`

The application reads the `Specimen Log` worksheet.

Required columns:

- `Utility ID`
- `RC PHL Accession #`
- `Collection Date Range`

Additional metadata fields may include collection date, collection time, flow rate, temperature on receipt, result date, and reporting comments.

Specimen identifiers must match those present in the QX600 analytical export.

## Quality Control and Result Interpretation

Analytical validity is evaluated using predefined replicate-level acceptance criteria.

The current implementation uses the following criteria:

- Minimum accepted droplet count: 10,000 per well.
- Expected replicates: 3 per specimen and target.
- Minimum valid replicates: 2.
- Minimum detected replicates for a qualitative positive interpretation: 2.

Specimens failing the minimum replicate acceptance criteria are excluded from downstream reporting and generate warnings for the user.

Analytical criteria are defined in `criteria.py` and can be modified to accommodate laboratory-specific validation requirements.

**Important:** These criteria are implementation defaults, not universally applicable analytical standards. Laboratories must independently establish and verify appropriate acceptance criteria for their assays.

## Output Files

The application generates three categories of reports:

### CDPH Surveillance Report

A CSV file containing normalized analytical results and associated specimen metadata for public health surveillance reporting.

### Epidemiological Report

A CSV file containing specimen-level analytical summaries, with target concentrations organized into individual columns.

### Submitter Reports

Individual PDF reports generated for configured wastewater treatment facilities.

Reports include analytical results, specimen information, and facility-specific contact information.

Output destinations are defined in the YAML configuration file.

## Packaging

The application can be packaged into a standalone Windows executable using PyInstaller.

With the Conda environment activated, execute:

```bash
make package
```

The packaged executable is generated in the `dist` directory.

## Project Structure

```text
Wastewater_Analysis_RCPHL/
│
├── assets/                      # GUI and report images
├── example/                     # Example input files
├── environment.yaml             # Conda environment specification
├── Makefile                     # Packaging automation
├── LICENSE                      # MIT License
├── README.md
└── src/                         # Source Code
    ├── config.yaml              # Application configuration
    ├── gui.py                   # Desktop application interface
    ├── main.py                  # Processing pipeline orchestrator
    ├── importer.py              # QX600 data importer
    ├── join_metadata.py         # Specimen metadata integration
    ├── normalize_analysis.py    # Analytical data normalization
    ├── analysis.py              # Concentration calculations
    ├── validate_results.py      # Replicate QC and interpretation
    ├── aggregate_results.py     # Replicate aggregation
    ├── load_config.py           # YAML configuration loader
    ├── criteria.py              # Analytical acceptance criteria
    ├── cdph_report.py           # CDPH surveillance report
    ├── epi_report.py            # Epidemiological report
    └── submitter_report_gen.py  # Individual PDF report generation
```

## Limitations and Intended Use

This application is intended as a post-analytical data processing and reporting utility for wastewater surveillance applications.

It does not perform primary laboratory testing, instrument control, or independent verification of analytical assay performance.

Laboratories adopting this software are responsible for:
- Establishing appropriate assay-specific analytical acceptance criteria.
- Verifying calculations and reporting outputs.
- Configuring target definitions and reporting requirements.
- Ensuring compatibility with their own QX600 analytical workflows.
- Evaluating the application under their applicable quality management and regulatory requirements.

The application should not be considered a validated diagnostic system or used as a substitute for laboratory-developed verification and validation procedures.

## License

Distributed under the MIT License. See `LICENSE` for additional information.