from datetime import datetime
from pathlib import Path

import pandas as pd
from Wastewater_Analysis_RCPHL.src.aggregate_results import aggregate_results
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

#logo image path
LOGO_PATH = Path(__file__).parent / "assets" / "RUHS_PH_logo.png"

#predefining a color palette
navy = colors.HexColor('#21384A'); grey=colors.HexColor('#586773'); line=colors.HexColor('#BAC3CB')

#predefining a dictionary of styles used in the report
styles={'header':ParagraphStyle('Header',fontName='Helvetica-Bold',fontSize=12.6,leading=15,alignment=TA_CENTER,spaceAfter=3),
        'rightheader':ParagraphStyle('RightHeader',fontName='Helvetica-Bold',fontSize=12.6,leading=15,alignment=TA_RIGHT,spaceAfter=3),
        'smallcenter':ParagraphStyle('SmallCenter',fontName='Helvetica',fontSize=9,leading=12,alignment=TA_CENTER),
        'smallright':ParagraphStyle('SmallRight',fontName='Helvetica',fontSize=9,leading=12,alignment=TA_RIGHT),
        'heading':ParagraphStyle('Heading',fontName='Helvetica-Bold',fontSize=14,leading=18,spaceAfter=8),
        'body':ParagraphStyle('Body',fontName='Helvetica',fontSize=9,leading=13),
        'bold':ParagraphStyle('Bold',fontName='Helvetica-Bold',fontSize=9,leading=13),
        'small':ParagraphStyle('Small',fontName='Helvetica',fontSize=8,leading=11),
        'tiny':ParagraphStyle('Tiny',fontName='Helvetica',fontSize=7.4,leading=10),
    }

p = lambda s,sty='body':Paragraph(str(s),styles[sty])

#table gen helper
def t(data,widths,padding=6,background=None):

    tab=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=0)
    
    sty=[('VALIGN',(0,0),(-1,-1),'TOP'),
         ('LEFTPADDING',(0,0),(-1,-1),padding),
         ('RIGHTPADDING',(0,0),(-1,-1),padding),
         ('TOPPADDING',(0,0),(-1,-1),3),
         ('BOTTOMPADDING',(0,0),(-1,-1),3),
         ('LINEBELOW',(0,-1),(-1,-1),0.6,line)
         ]
    
    if background:
       sty.append(('BACKGROUND',(0,0),(-1,-1),background))
    
    tab.setStyle(TableStyle(sty))
    
    return tab

#Build page
def page(c,doc):
    c.drawImage(
        str(LOGO_PATH), 
        x = 42, 
        y = letter[1] - 130, 
        width = 125, 
        height = 125, 
        preserveAspectRatio = True, 
        mask = 'auto'
        )
    c.setFont('Helvetica-Oblique',8)
    c.setFillColor(grey)
    c.drawRightString(letter[0]-42,24,f'Page {doc.page}')

def generate_submitter_report(results: pd.DataFrame, submitter: dict, output:str | Path, analyst_name: str) -> None:
    """
    Parameterized report factory. Draws each report in a standardized, reproducible manner.
    """
    doc = SimpleDocTemplate(str(output),
                            pagesize=letter,
                            leftMargin=42,
                            rightMargin=42,
                            topMargin=36,
                            bottomMargin=40,
                            title='Wastewater Testing Report - Layout Prototype'
                            )

    story=[p('Riverside County Public Health Laboratory','rightheader'),
        p('4065 County Circle Drive, Room 106','smallright'),
        p('Riverside, CA 92503','smallright'),
        p('Phone: 951-358-5070  |  Fax: 951-358-5015','smallright'),Spacer(1,30),
        p('Wastewater Testing Report','header'), Spacer(1,15),
        ]

    W=letter[0]-84

    #get specimen to be reported
    specimen = results.iloc[0]

    ############################################################################################################
                                                #Facility Information 
    ############################################################################################################

    #facility information and point of contact
    story.append(t([[
        p('Facility:','bold'),p(submitter["facility"],'body'),
        p('Point of contact:','bold'),p(submitter["point_of_contact"],'body')]], 
        [62,212,112,142]))
    story.append(t([[
        p('Address:','bold'),p(submitter["address"]),
        p('Email:','bold'),p(submitter["submitter_email"])]], 
        [62,212,112,142]))
    story.append(t([[
        p('Phone:','bold'),p(submitter["submitter_phone"]),
        p('Contact Phone:','bold'),p(submitter["contact_phone_number"])]], 
        [62,212,112,142]))
    story.append(t([[
        p('Fax #:','bold'),p(submitter["fax_number"])]], 
        [62,212,112,142]))

    #adding spacer to separate report fields cleanly 
    story.append(Spacer(1,12))

    #specimen information
    collected = specimen["sample_collect_date"].strftime("%m/%d/%Y")
    if pd.notna(specimen["sample_collect_time"]):
        collected += " " + specimen["sample_collect_time"].strftime("%H:%M")

    story.append(t([[
        p('Accession #:', 'bold'),
        p(specimen["sample_id"])
    ]], [100, 428], 4))

    story.append(t([[
        p('Specimen Source:', 'bold'),
        p('Influent Raw Wastewater Composite'),
        p('Collection Date/Time:', 'bold'),
        p(collected)
    ]], [100, 150, 135, 143], 4))

    story.append(Spacer(1, 14))
    
    
    ############################################################################################################
                                                #Analysis fields
    ############################################################################################################
    
    #headers
    rows=[[p('Analyte','bold'),p('Result (Detected/Not detected)','bold'),p('Concentration (gene copies/liter)','bold'),p('Reported Date','bold')]]

    #Dynamically fetching results from results dataframe
    reportable = results.loc[results["submitter_report"]]
    
    columns = [
        "report_name",
        "interpretation",
        "conc_copies_per_liter",
        "test_result_date"
    ]

    #iterating through each field and dynamically building report depending on analyte presence
    for analyte, interpretation, conc, report_date in (
        reportable[columns].itertuples(index=False, name=None)
    ):
        rows.append([
            p(analyte, "small"),
            p(interpretation, "small"),
            p("Invalid" if pd.isna(conc) else f"{conc:,.0f}", "small"),
            p(report_date.strftime("%m/%d/%Y"), "small")
        ])

    tab=Table(rows,colWidths=[99,174,120,135],repeatRows=1,hAlign='LEFT')

    styles_table=[('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EDF1')),
                ('LINEBELOW',(0,0),(-1,0),0.9,navy),
                ('LINEBELOW',(0,1),(-1,-1),0.25,line),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F7F9FA')]),
                ('LEFTPADDING',(0,0),(-1,-1),6),
                ('RIGHTPADDING',(0,0),(-1,-1),6),
                ('TOPPADDING',(0,0),(-1,-1),7),
                ('BOTTOMPADDING',(0,0),(-1,-1),7)]

    tab.setStyle(TableStyle(styles_table));story.append(tab)

    #disclaimer text
    story.extend([Spacer(1,15),p('<b>Disclaimer:</b> Reliable results are dependent on adequate specimen, collection, transport, storage, and processing.','small'),Spacer(1,15),p('<b>Submitter Comments:</b> None','body'),Spacer(1,9),p('<b>Lab Comments:</b> None','body'),Spacer(1,24)])

    #reported by field. Should get analyst name from dropdown
    story.append(t([[
        p('Reported By:','bold'),p(analyst_name),
        p('Date:','bold'),p(datetime.now().strftime("%m/%d/%Y %H:%M"))]], 
        [88,260,42,138]))

    doc.build(story,onFirstPage=page,onLaterPages=page)


def generate_submitter_reports(merged: pd.DataFrame, submitters: dict, analyst_name: str, interpret) -> list[Path]:
    """
    Generates one PDF per specimen, saved to that submitter's report_dir.

    interpret(n_detected, n_valid) returns the result text for one analyte.
    Everything is checked before the first PDF is written.
    """
    #error handling
    if not analyst_name.strip():
        raise ValueError("Select an analyst before generating reports")

    specimens = merged.loc[merged["wwtp_name"].notna()]  #drops controls and unknown IDs
    if specimens.empty:
        raise ValueError("No wells matched the specimen log")

    problems = []
    for name in specimens["wwtp_name"].unique():
        if name not in submitters:
            problems.append(f"'{name}' is not listed under submitters in config.yaml")
        elif not Path(submitters[name].get("report_dir") or "missing").is_dir():
            problems.append(f"'{name}' has no reachable report_dir")

    for column, label in (("sample_collect_date", "collection date"), ("test_result_date", "result date")):
        ids = list(specimens.loc[specimens[column].isna(), "sample_id"].unique())
        if ids:
            problems.append(f"No {label} in the specimen log for: {ids}")

    if problems:
        raise ValueError("No reports written:\n" + "\n".join(problems))

    #average replicates, then add back the fields the report prints
    info = specimens.drop_duplicates(["sample_id", "target"])[
        ["sample_id", "target", "report_name", "submitter_report",
         "sample_collect_time", "test_result_date"]
    ]

    summary = aggregate_results(specimens).merge(info, on=["sample_id", "target"], validate="one_to_one")
    summary = summary.rename(columns={"mean_copies_per_l": "conc_copies_per_liter"})
    summary["interpretation"] = [
        interpret(detected, valid) for detected, valid in zip(summary["n_detected"], summary["n_valid"])
    ]

    written = []
    for sample_id, results in summary.groupby("sample_id", sort=False):
        submitter = submitters[results["wwtp_name"].iloc[0]]
        output = Path(submitter["report_dir"]) / f"{submitter["facility"]}_{datetime.now().strftime("%Y%m%d")}_{sample_id}.pdf"
        generate_submitter_report(results, submitter, output, analyst_name)
        written.append(output)

    return written