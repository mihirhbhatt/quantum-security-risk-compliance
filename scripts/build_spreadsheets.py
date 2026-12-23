#!/usr/bin/env python3
"""Build the spreadsheet templates used in Lab 3 and the capstone.

Run from the repository root:
    pip install openpyxl==3.1.5
    python3 scripts/build_spreadsheets.py

It writes:
    labs/03-mosca-calculator/mosca_calculator.xlsx  (+ .csv)
    capstone/quantum_readiness_pack.xlsx            (blank templates, + CSVs)
    capstone/example/quantum_readiness_pack_example.xlsx (filled-in example, + CSVs)
"""
import csv
import os
from datetime import date

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RED_FILL = PatternFill("solid", start_color="F4C7C3", end_color="F4C7C3")
RED_FONT = Font(bold=True, color="9C0006")
GREEN_FILL = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")
GREEN_FONT = Font(bold=True, color="006100")
AMBER_FILL = PatternFill("solid", start_color="FFEB9C", end_color="FFEB9C")
AMBER_FONT = Font(bold=True, color="9C5700")
HEADER_FILL = PatternFill("solid", start_color="1F3864", end_color="1F3864")
HEADER_FONT = Font(bold=True, color="FFFFFF")
INPUT_FILL = PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")

SCENARIOS = [15, 10, 6]  # years until a cryptographically relevant quantum computer


# ---------------------------------------------------------------- helpers
def style_header(ws, ncols, row=1):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 45
    # Use a string reference: ws.cell() would create an empty row and shift later appends.
    ws.freeze_panes = f"A{row + 1}"


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def red_green_rules(ws, rng):
    ws.conditional_formatting.add(
        rng, CellIsRule(operator="equal", formula=['"RED"'], fill=RED_FILL, font=RED_FONT))
    ws.conditional_formatting.add(
        rng, CellIsRule(operator="equal", formula=['"GREEN"'], fill=GREEN_FILL, font=GREEN_FONT))


def rag_rules(ws, rng):
    red_green_rules(ws, rng)
    ws.conditional_formatting.add(
        rng, CellIsRule(operator="equal", formula=['"AMBER"'], fill=AMBER_FILL, font=AMBER_FONT))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def sheet_rows(ws):
    return [[("" if c.value is None else c.value) for c in row] for row in ws.iter_rows()]


def add_validation(ws, cell_range, kind, formula1, formula2=None):
    dv = DataValidation(type=kind, formula1=formula1, formula2=formula2,
                        allow_blank=True, showErrorMessage=True, errorStyle="stop",
                        error="Choose a valid value for this column.")
    if kind == "date":
        dv.operator = "between"
    ws.add_data_validation(dv)
    dv.add(cell_range)


# ---------------------------------------------------------------- Mosca
MOSCA_HEADERS = [
    "Data type", "Owner", "x: years the data must stay secret",
    "y: years to migrate this system",
    "z: Scenario A (CRQC in 15 years)", "z: Scenario B (CRQC in 10 years)",
    "z: Scenario C (CRQC in 6 years)",
    "Result A", "Result B", "Result C", "Notes",
]


def mosca_formula(r, zcol):
    # Mosca's inequality: if x + y > z you are already late (RED).
    return f'=IF(OR(C{r}="",D{r}=""),"",IF(C{r}+D{r}>{zcol}{r},"RED","GREEN"))'


def add_mosca_sheet(ws, rows, blank_rows):
    ws.append(MOSCA_HEADERS)
    style_header(ws, len(MOSCA_HEADERS))
    all_rows = list(rows) + [("", "", None, None, "")] * blank_rows
    for i, (dtype, owner, x, y, notes) in enumerate(all_rows, start=2):
        ws.append([dtype, owner, x, y, *SCENARIOS,
                   mosca_formula(i, "E"), mosca_formula(i, "F"), mosca_formula(i, "G"), notes])
        for col in ("A", "B", "C", "D", "K"):
            ws[f"{col}{i}"].fill = INPUT_FILL
    last = len(all_rows) + 1
    red_green_rules(ws, f"H2:J{last}")
    dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="100",
                        showErrorMessage=True, error="Enter a number of years from 0 to 100.")
    ws.add_data_validation(dv)
    dv.add(f"C2:G{last}")
    set_widths(ws, [28, 18, 16, 16, 15, 15, 15, 11, 11, 11, 45])
    return last


def add_mosca_help(wb):
    ws = wb.create_sheet("How to use")
    lines = [
        "Mosca risk calculator",
        "",
        "Mosca's inequality: if x + y > z, you are already late.",
        "  x = how many years the data must stay secret",
        "  y = how many years it will take to migrate the system to post-quantum cryptography",
        "  z = how many years until a cryptographically relevant quantum computer (CRQC) exists",
        "",
        "1. Fill in the yellow cells on the Calculator sheet: data type, owner, x, y and notes.",
        "2. The three z scenarios (15, 10 and 6 years from now) are pre-filled. You can change them.",
        "3. Results calculate automatically: RED means x + y > z (late), GREEN means x + y <= z.",
        "",
        "Nobody knows z. The three scenarios are assumptions, not forecasts or probabilities.",
        "A RED result indicates urgency under that scenario, not proof of compromise.",
        "Harvest now, decrypt later is why x matters: data recorded today can be decrypted later.",
        "This is a confidentiality assessment. Assess signature integrity separately.",
    ]
    for line in lines:
        ws.append([line])
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 100


def build_mosca():
    out = os.path.join(ROOT, "labs", "03-mosca-calculator")
    wb = Workbook()
    ws = wb.active
    ws.title = "Calculator"
    examples = [
        ("Patient records (example)", "Head of Clinical Records", 20, 5,
         "Example: kept 20+ years by law; records-system migration estimated at 5 years. RED in every scenario."),
        ("Marketing data (example)", "Marketing Manager", 1, 2,
         "Example: only sensitive until the campaign launches. GREEN in every scenario."),
    ]
    add_mosca_sheet(ws, examples, blank_rows=10)
    add_mosca_help(wb)
    wb.save(os.path.join(out, "mosca_calculator.xlsx"))
    write_csv(os.path.join(out, "mosca_calculator.csv"), sheet_rows(ws))


# ---------------------------------------------------------------- Capstone
INVENTORY_HEADERS = [
    "Asset ID", "System / asset", "Owner", "Source lab", "Asset type (protocol / certificate / key / library)",
    "Algorithm", "Key size or curve / parameter set", "Protocol / version", "Key exchange group",
    "Quantum-vulnerable? (Yes / No / Partly / Unknown)", "Data protected", "Vendor", "Notes / evidence",
    "System ID",
]

MOSCA_CAP_HEADERS = MOSCA_HEADERS

P256_HEADERS = [
    "Site / service", "Owner", "Leaf key", "Intermediate CA name", "Intermediate CA key",
    "Root CA name", "Root CA key", "Affected by Chrome/Edge 15 Mar 2027 change? (Yes / No)",
    "Certificate expiry", "Action", "Due date", "Evidence (lab 5 output file)",
]

ROADMAP_HEADERS = [
    "Workstream", "Milestone", "Owner", "Vendor(s)", "Start", "Due", "Year",
    "Budget estimate (USD)", "Status (RED / AMBER / GREEN)", "Dependencies", "Notes",
]

SYSTEM_HEADERS = [
    "System ID", "System", "Critical? (Yes / No)", "Owner", "Inventory rows",
    "Exposure", "Rows with unknown exposure",
]
RISK_HEADERS = [
    "Risk ID", "System ID", "Risk statement", "Category", "Owner",
    "Likelihood", "Impact", "Priority", "Treatment", "Status", "Due date", "Evidence / assumptions",
]
VENDOR_HEADERS = [
    "Vendor ID", "Vendor", "Critical? (Yes / No)", "Owner",
    "PQC plan (Received / Requested / Unknown)", "Next action", "Review date", "Evidence / notes",
]

# The finite ranges keep the training workbook usable in Excel and independent evaluators.
MAX_ROWS = 100
LAST_ROW = MAX_ROWS + 1


def add_table_sheet(wb, title, headers, rows, widths, blank_rows=0, rag_col=None, yesno_col=None):
    ws = wb.create_sheet(title)
    ws.append(headers)
    style_header(ws, len(headers))
    for r in rows:
        ws.append(list(r))
    for _ in range(blank_rows):
        ws.append([""] * len(headers))
    last = ws.max_row
    for row in ws.iter_rows(min_row=2, max_row=last):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    set_widths(ws, widths)
    if rag_col:
        rag_rules(ws, f"{rag_col}2:{rag_col}{max(last, 2)}")
    if yesno_col:
        ws.conditional_formatting.add(
            f"{yesno_col}2:{yesno_col}{max(last, 2)}",
            CellIsRule(operator="equal", formula=['"Yes"'], fill=RED_FILL, font=RED_FONT))
        ws.conditional_formatting.add(
            f"{yesno_col}2:{yesno_col}{max(last, 2)}",
            CellIsRule(operator="equal", formula=['"No"'], fill=GREEN_FILL, font=GREEN_FONT))
    return ws


INV_W = [9, 26, 18, 10, 18, 16, 18, 14, 18, 14, 22, 16, 40, 14]
P256_W = [26, 16, 14, 26, 16, 26, 14, 18, 14, 34, 12, 26]
ROAD_W = [22, 40, 18, 20, 11, 11, 7, 14, 14, 24, 34]

def add_systems_sheet(wb, rows):
    ws = add_table_sheet(wb, "6 Systems", SYSTEM_HEADERS, rows,
                         [14, 35, 18, 22, 16, 22, 23],
                         blank_rows=MAX_ROWS - len(rows))
    for r in range(2, LAST_ROW + 1):
        system = f"A{r}"
        ids = f"'1 Crypto inventory'!$N$2:$N${LAST_ROW}"
        exposure = f"'1 Crypto inventory'!$J$2:$J${LAST_ROW}"
        yes = f'COUNTIFS({ids},{system},{exposure},"Yes")'
        partly = f'COUNTIFS({ids},{system},{exposure},"Partly")'
        no = f'COUNTIFS({ids},{system},{exposure},"No")'
        ws[f"E{r}"] = f'=IF({system}="","",COUNTIF({ids},{system}))'
        ws[f"G{r}"] = f'=IF({system}="","",E{r}-{yes}-{partly}-{no})'
        ws[f"F{r}"] = (
            f'=IF({system}="","",IF(E{r}=0,"Not inventoried",'
            f'IF({yes}+{partly}>0,"Exposed",IF(G{r}>0,"Unknown","No exposure recorded"))))'
        )
    return ws


def add_dashboard(wb, example):
    ws = wb.create_sheet("Dashboard", 0)
    ws.append(["Quantum readiness dashboard", "Value", "Definition / source"])
    style_header(ws, 3)
    ws.append(["Data as of", date(2026, 12, 22) if example else None,
               "Enter the reporting date; this does not refresh evidence."])
    ws["B2"].number_format = "yyyy-mm-dd"
    system = f"'6 Systems'!$A$2:$A${LAST_ROW}"
    critical = f"'6 Systems'!$C$2:$C${LAST_ROW}"
    observed = f"'6 Systems'!$E$2:$E${LAST_ROW}"
    exposure = f"'6 Systems'!$F$2:$F${LAST_ROW}"
    unknown = f"'6 Systems'!$G$2:$G${LAST_ROW}"
    risk_id = f"'7 Risk register'!$A$2:$A${LAST_ROW}"
    priority = f"'7 Risk register'!$H$2:$H${LAST_ROW}"
    status = f"'7 Risk register'!$J$2:$J${LAST_ROW}"
    due = f"'7 Risk register'!$K$2:$K${LAST_ROW}"
    vendor_id = f"'8 Vendors'!$A$2:$A${LAST_ROW}"
    vendor_critical = f"'8 Vendors'!$C$2:$C${LAST_ROW}"
    plan = f"'8 Vendors'!$E$2:$E${LAST_ROW}"
    metrics = [
        ("Critical systems registered", f'=COUNTIFS({system},"?*",{critical},"Yes")',
         "Unique system IDs, marked critical; 6 Systems."),
        ("Critical systems inventoried", f'=COUNTIFS({system},"?*",{critical},"Yes",{observed},">0")',
         "Critical systems with at least one linked inventory row; not a completeness guarantee."),
        ("Critical inventory coverage", '=IF(B3=0,"",B4/B3)',
         "Inventoried critical systems / critical systems registered; blank if denominator is zero."),
        ("Critical systems exposed", f'=COUNTIFS({system},"?*",{critical},"Yes",{exposure},"Exposed")',
         "At least one linked row marked Yes or Partly; may also have unknown rows."),
        ("Critical systems with unknowns", f'=COUNTIFS({system},"?*",{critical},"Yes",{unknown},">0")+COUNTIFS({system},"?*",{critical},"Yes",{observed},0)',
         "Systems with unknown/invalid inventory exposure, plus those not inventoried."),
        ("High/critical unresolved risks", f'=COUNTIFS({risk_id},"?*",{priority},"High",{status},"<>Closed")+COUNTIFS({risk_id},"?*",{priority},"Critical",{status},"<>Closed")',
         "Risk register: High or Critical and not Closed, including accepted risks."),
        ("Overdue unresolved risks", f'=IF(B2="","",COUNTIFS({risk_id},"?*",{status},"<>Closed",{due},">0",{due},"<"&B2))',
         "Due before the reporting date; enter real Excel dates. Blank until reporting date is entered."),
        ("Critical vendors registered", f'=COUNTIFS({vendor_id},"?*",{vendor_critical},"Yes")',
         "Critical vendors in 8 Vendors."),
        ("Critical vendor plans received", f'=COUNTIFS({vendor_id},"?*",{vendor_critical},"Yes",{plan},"Received")',
         "Critical vendors with a received plan; this does not assess plan quality."),
        ("Roadmap budget estimated (USD)", f'=SUM(\'5 Roadmap\'!$H$2:$H${LAST_ROW})',
         "Sum of entered estimates, not actual spend or an approved budget."),
        ("Roadmap rows missing estimates", f'=SUMPRODUCT((LEN(\'5 Roadmap\'!$B$2:$B${LAST_ROW})>0)*(1-ISNUMBER(\'5 Roadmap\'!$H$2:$H${LAST_ROW})))',
         "Milestone rows without numeric estimates; use 0 only for a known zero."),
        ("Inventory rows without system ID", f'=SUMPRODUCT((LEN(\'1 Crypto inventory\'!$A$2:$A${LAST_ROW})>0)*(LEN(\'1 Crypto inventory\'!$N$2:$N${LAST_ROW})=0))',
         "Rows with asset ID but no linked system; not included in system metrics."),
    ]
    for row in metrics:
        ws.append(row)
    ws["B5"].number_format = "0%"
    ws["B12"].number_format = '#,##0.00'
    ws.append(["Data quality", "", "Resolve these issues before relying on the dashboard."])
    ws.append(["Duplicate system IDs", f'=SUMPRODUCT(({system}<>"")/COUNTIF({system},{system}&"")*(COUNTIF({system},{system}&"")>1))',
               "A system ID must appear once in 6 Systems."])
    ws.append(["Inventory links not in systems", f'=SUMPRODUCT((\'1 Crypto inventory\'!$N$2:$N${LAST_ROW}<>"")*(COUNTIF({system},\'1 Crypto inventory\'!$N$2:$N${LAST_ROW})=0))',
               "Inventory rows referring to a missing system ID."])
    ws.append(["Systems with missing criticality", f'=SUMPRODUCT((LEN({system})>0)*({critical}<>"Yes")*({critical}<>"No"))',
               "Set system criticality to Yes or No before using coverage."])
    ws.append(["Risk rows missing status", f'=SUMPRODUCT((LEN({risk_id})>0)*(LEN({status})=0))',
               "Missing status is treated as unresolved; review the risk."])
    ws.append(["Risk rows missing valid due dates", f'=SUMPRODUCT((LEN({risk_id})>0)*(1-ISNUMBER({due})))',
               "Missing or non-date due dates are not counted as overdue."])
    ws.append(["Limits", "", f"Metrics include rows 2-{LAST_ROW} only in every source sheet. Do not exceed {MAX_ROWS} records per sheet."])
    ws.append(["Interpretation", "", "Scenario indicators are not probabilities, compliance certification, or proof of safety."])
    add_validation(ws, "B2", "date", "DATE(2000,1,1)", "DATE(2100,12,31)")
    set_widths(ws, [36, 20, 85])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A3"
    chart = BarChart()
    chart.title = "Critical systems"
    chart.y_axis.title = "Systems"
    chart.add_data(Reference(ws, min_col=2, min_row=3, max_row=4), titles_from_data=False)
    chart.set_categories(Reference(ws, min_col=1, min_row=3, max_row=4))
    chart.height = 7
    chart.width = 15
    ws.add_chart(chart, "E3")
    return ws


def build_capstone(example):
    wb = Workbook()
    wb.remove(wb.active)
    if example:
        inv = [row + (EXAMPLE_SYSTEM_IDS[i],) for i, row in enumerate(EXAMPLE_INVENTORY)]
        mosca = EXAMPLE_MOSCA
        p256 = EXAMPLE_P256
        road = EXAMPLE_ROADMAP
    else:
        inv, mosca, p256, road = [], [], [], []
    add_table_sheet(wb, "1 Crypto inventory", INVENTORY_HEADERS, inv, INV_W,
                    blank_rows=MAX_ROWS - len(inv), yesno_col="J")
    ws = wb.create_sheet("2 Mosca assessment")
    add_mosca_sheet(ws, mosca, blank_rows=MAX_ROWS - len(mosca))
    add_table_sheet(wb, "3 P-256 CA findings", P256_HEADERS, p256, P256_W,
                    blank_rows=MAX_ROWS - len(p256), yesno_col="H")
    add_table_sheet(wb, "5 Roadmap", ROADMAP_HEADERS, road, ROAD_W,
                    blank_rows=MAX_ROWS - len(road), rag_col="I")
    add_systems_sheet(wb, EXAMPLE_SYSTEMS if example else [])
    add_table_sheet(wb, "7 Risk register", RISK_HEADERS, EXAMPLE_RISKS if example else [],
                    [14, 14, 48, 18, 20, 14, 14, 14, 35, 15, 16, 42],
                    blank_rows=MAX_ROWS - (len(EXAMPLE_RISKS) if example else 0))
    add_table_sheet(wb, "8 Vendors", VENDOR_HEADERS, EXAMPLE_VENDORS if example else [],
                    [14, 28, 16, 20, 20, 38, 16, 40],
                    blank_rows=MAX_ROWS - (len(EXAMPLE_VENDORS) if example else 0))
    for title, column in (("7 Risk register", "K"), ("8 Vendors", "G")):
        for r in range(2, LAST_ROW + 1):
            wb[title][f"{column}{r}"].number_format = "yyyy-mm-dd"
        add_validation(wb[title], f"{column}2:{column}{LAST_ROW}", "date",
                       "DATE(2000,1,1)", "DATE(2100,12,31)")
    for title, cell_range, choices in (
        ("6 Systems", f"C2:C{LAST_ROW}", '"Yes,No"'),
        ("1 Crypto inventory", f"J2:J{LAST_ROW}", '"Yes,No,Partly,Unknown"'),
        ("7 Risk register", f"H2:H{LAST_ROW}", '"Critical,High,Medium,Low"'),
        ("7 Risk register", f"J2:J{LAST_ROW}", '"Open,Accepted,Closed"'),
        ("8 Vendors", f"C2:C{LAST_ROW}", '"Yes,No"'),
        ("8 Vendors", f"E2:E{LAST_ROW}", '"Received,Requested,Unknown"'),
    ):
        add_validation(wb[title], cell_range, "list", choices)
    add_dashboard(wb, example)
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    if example:
        path = os.path.join(ROOT, "capstone", "example", "quantum_readiness_pack_example.xlsx")
        csv_dir = os.path.join(ROOT, "capstone", "example")
        prefix = "example_"
    else:
        path = os.path.join(ROOT, "capstone", "quantum_readiness_pack.xlsx")
        csv_dir = os.path.join(ROOT, "capstone", "templates")
        prefix = ""
    os.makedirs(csv_dir, exist_ok=True)
    wb.save(path)
    names = {"1 Crypto inventory": "1_crypto_inventory", "2 Mosca assessment": "2_mosca_assessment",
             "3 P-256 CA findings": "3_p256_ca_findings", "5 Roadmap": "5_roadmap",
             "6 Systems": "6_systems", "7 Risk register": "7_risk_register", "8 Vendors": "8_vendors"}
    for ws in (wb[name] for name in names):
        write_csv(os.path.join(csv_dir, f"{prefix}{names[ws.title]}.csv"), sheet_rows(ws))


# Fictional company: Larkspur Health (a made-up, mid-sized private clinic group).
EXAMPLE_INVENTORY = [
    ("INV-01", "Patient portal (portal.larkspur.example)", "Digital Services", "1, 5, 9", "protocol",
     "ECDHE / ECDSA", "X25519; P-256 leaf", "TLS 1.3", "X25519MLKEM768", "Partly",
     "Patient records, appointments", "CDN vendor", "Key exchange is hybrid PQ (Lab 1). Certificate is classical."),
    ("INV-02", "Portal certificate chain", "Digital Services", "5", "certificate",
     "ECDSA", "P-256 intermediate, P-384 root", "X.509", "n/a", "Yes", "Portal identity", "Public CA",
     "Intermediate CA uses P-256: affected by Chrome/Edge change on 15 Mar 2027."),
    ("INV-03", "Staff email (SaaS)", "IT Operations", "1", "protocol", "ECDHE / RSA",
     "X25519; RSA-2048 leaf", "TLS 1.3", "X25519MLKEM768", "Partly", "Internal email", "Email SaaS",
     "Ask vendor for PQ certificate roadmap."),
    ("INV-04", "Billing system API", "Finance IT", "9", "protocol", "ECDHE / RSA", "P-256; RSA-2048",
     "TLS 1.2", "secp256r1", "Yes", "Billing and insurance", "In-house", "TLS 1.2 only: no PQ option. Upgrade to TLS 1.3."),
    ("INV-05", "Admin SSH to Linux servers", "IT Operations", "8", "protocol", "ML-KEM + X25519",
     "mlkem768x25519-sha256", "SSH-2 (OpenSSH 10.0)", "mlkem768x25519-sha256", "Partly",
     "Server administration", "In-house", "PQ key exchange; host and user keys still Ed25519."),
    ("INV-06", "Legacy lab-results SSH gateway", "Lab Systems", "8", "protocol", "ECDH",
     "curve25519-sha256", "SSH-2 (OpenSSH 8.4)", "curve25519-sha256", "Yes", "Lab results feed",
     "Lab equipment vendor", "Not PQ. Vendor firmware controls the SSH version."),
    ("INV-07", "Site-to-site VPN", "Network", "9", "protocol", "IKEv2 DH group 19", "P-256",
     "IKEv2", "ECP-256", "Yes", "All inter-site traffic", "Firewall vendor", "Ask vendor for ML-KEM (RFC 9370) support."),
    ("INV-08", "Backup encryption", "IT Operations", "9", "key", "AES-256-GCM, RSA-3072 key wrap",
     "AES-256; RSA-3072", "n/a", "n/a", "Partly", "All backups (20+ years)", "Backup vendor",
     "AES-256 is fine; the RSA key wrap is quantum-vulnerable."),
    ("INV-09", "Code signing for clinic app", "Digital Services", "6", "key", "ECDSA", "P-256",
     "n/a", "n/a", "Yes", "Software integrity", "In-house", "Plan ML-DSA signing alongside ECDSA."),
    ("INV-10", "Medical device firmware updates", "Biomedical Engineering", "9", "key", "RSA",
     "RSA-2048", "n/a", "n/a", "Yes", "Device integrity", "Device manufacturer", "Long device lifetime (10-15 years)."),
    ("INV-11", "Internal PKI (AD CS)", "IT Operations", "5", "certificate", "RSA", "RSA-2048 root",
     "X.509", "n/a", "Yes", "Device and user identity", "In-house", "Not browser-trusted, so the Chrome change does not apply."),
    ("INV-12", "Mobile app (iOS/Android) to API", "Digital Services", "11", "library", "ECDH, RSA",
     "P-256; RSA-2048", "TLS 1.3", "X25519MLKEM768", "Partly", "Patient data in transit", "In-house",
     "Hard-coded RSA-2048 found in app code (Lab 11)."),
]

EXAMPLE_MOSCA = [
    ("Patient medical records", "Head of Clinical Records", 20, 5, "Legal retention 20+ years."),
    ("Clinical trial data", "Research Director", 15, 4, "Sponsor contracts require 15 years."),
    ("Billing and insurance data", "Finance Director", 8, 3, "Retention 7-10 years."),
    ("Staff HR records", "HR Director", 7, 2, "Retention 6-7 years after leaving."),
    ("Appointment schedules", "Operations Manager", 1, 2, "Low sensitivity after the visit."),
    ("Archived payroll records", "HR Director", 12, 6, "Confidentiality required for 12 years; migration estimated at 6 years."),
]

EXAMPLE_SYSTEM_IDS = [
    "SYS-01", "SYS-01", "SYS-02", "SYS-03", "SYS-04", "SYS-05",
    "SYS-06", "SYS-07", "SYS-08", "SYS-09", "SYS-10", "SYS-11",
]

EXAMPLE_SYSTEMS = [
    ("SYS-01", "Patient portal", "Yes", "Digital Services"),
    ("SYS-02", "Staff email", "Yes", "IT Operations"),
    ("SYS-03", "Billing API", "Yes", "Finance IT"),
    ("SYS-04", "Admin SSH", "Yes", "IT Operations"),
    ("SYS-05", "Lab-results gateway", "Yes", "Lab Systems"),
    ("SYS-06", "Site-to-site VPN", "Yes", "Network"),
    ("SYS-07", "Backup service", "Yes", "IT Operations"),
    ("SYS-08", "Clinic app signing", "Yes", "Digital Services"),
    ("SYS-09", "Medical device firmware", "Yes", "Biomedical Engineering"),
    ("SYS-10", "Internal PKI", "Yes", "IT Operations"),
    ("SYS-11", "Mobile app", "Yes", "Digital Services"),
    ("SYS-12", "Clinical archive", "Yes", "Clinical Records"),
    ("SYS-13", "Partner gateway", "Yes", "Integration"),
]

EXAMPLE_RISKS = [
    ("R-01", "SYS-07", "Recorded backups could expose long-lived patient data.", "Confidentiality",
     "IT Operations", "Medium", "High", "High", "Assess vendor migration and archive protection.", "Open",
     date(2026, 12, 15), "Scenario; capture and future capabilities are uncertain."),
    ("R-02", "SYS-09", "Future signature compromise could affect device update integrity.", "Integrity",
     "Biomedical Engineering", "Medium", "High", "High", "Agree a supported signing migration plan.", "Open",
     date(2027, 3, 31), "Device lifetime and supplier schedule are estimates."),
    ("R-03", "SYS-05", "Vendor delay may prevent timely gateway migration.", "Third party",
     "Lab Systems", "Medium", "Medium", "Medium", "Review isolation and replacement options.", "Accepted",
     date(2027, 6, 30), "Acceptance requires risk-owner approval."),
    ("R-04", "SYS-01", "Certificate transition may affect service availability.", "Availability",
     "Digital Services", "Low", "High", "High", "Reissue and test affected chain.", "Closed",
     date(2026, 12, 10), "Fictional completed example."),
]

EXAMPLE_VENDORS = [
    ("V-01", "CDN vendor", "Yes", "Digital Services", "Received", "Review plan and evidence.", date(2027, 2, 1), "Fictional."),
    ("V-02", "Backup vendor", "Yes", "IT Operations", "Requested", "Request migration milestones.", date(2027, 2, 15), "Fictional."),
    ("V-03", "Lab equipment vendor", "Yes", "Lab Systems", "Unknown", "Identify owner and request plan.", date(2027, 3, 1), "Fictional."),
    ("V-04", "Office supplier", "No", "Procurement", "Unknown", "Review criticality annually.", date(2027, 6, 1), "Fictional."),
]

EXAMPLE_P256 = [
    ("portal.larkspur.example", "Digital Services", "ECDSA P-256", "Example ECC CA 1 (fictional)",
     "ECDSA P-256", "Example Root R2 (fictional)", "ECDSA P-384", "Yes", "2027-02-10",
     "Reissue from a CA with P-384 or RSA chain; check before 15 Feb 2027.", "2027-02-15", "evidence/portal-chain.txt"),
    ("book.larkspur.example", "Digital Services", "RSA-2048", "Example RSA CA 3 (fictional)", "RSA-2048",
     "Example Root R1 (fictional)", "RSA-4096", "No", "2027-05-01", "None for Chrome change. Track PQ certificates.",
     "", "evidence/book-chain.txt"),
    ("api.larkspur.example", "Finance IT", "ECDSA P-256", "Example ECC CA 2 (fictional)", "ECDSA P-384",
     "Example Root X2 (fictional)", "ECDSA P-384", "No", "2027-03-30", "None for Chrome change. Leaf is P-256 (not checked yet).",
     "", "evidence/api-chain.txt"),
]

EXAMPLE_ROADMAP = [
    ("Governance", "Name executive sponsor and PQC programme owner", "CISO", "", "2027-01", "2027-01", 2027, 0, "GREEN", "", "Board approval in January meeting."),
    ("Certificates", "Remove P-256 CA chains from public sites", "Digital Services", "Public CA", "2027-01", "2027-02", 2027, 5000, "AMBER", "Lab 5 findings", "Hard deadline: Chrome/Edge 15 Mar 2027."),
    ("Inventory", "Complete crypto inventory (CBOM) for top 50 systems", "Security Architecture", "", "2027-01", "2027-06", 2027, 60000, "AMBER", "", "Use Lab 9 template; tool-assisted scanning."),
    ("Vendors", "Get PQC roadmaps from 5 critical vendors", "Procurement", "CDN, email, firewall, backup, devices", "2027-01", "2027-04", 2027, 0, "AMBER", "", "Add PQC clauses to renewals."),
    ("TLS", "Move billing API to TLS 1.3 with X25519MLKEM768", "Finance IT", "", "2027-03", "2027-09", 2027, 40000, "RED", "Inventory", "Currently TLS 1.2 only."),
    ("SSH", "Upgrade or isolate legacy lab-results SSH gateway", "Lab Systems", "Lab equipment vendor", "2027-04", "2027-12", 2027, 25000, "RED", "Vendor", "Network isolation if no firmware update."),
    ("Backups", "Replace RSA key wrap with ML-KEM for new backups", "IT Operations", "Backup vendor", "2028-01", "2028-12", 2028, 80000, "AMBER", "Vendor", "Patient records are RED in every Mosca scenario."),
    ("VPN", "Enable hybrid ML-KEM in site-to-site VPN", "Network", "Firewall vendor", "2028-01", "2028-09", 2028, 50000, "AMBER", "Vendor firmware", ""),
    ("Code signing", "Add ML-DSA signatures to app releases", "Digital Services", "", "2028-03", "2028-12", 2028, 30000, "GREEN", "", "Dual-sign with ECDSA during transition."),
    ("Devices", "Require PQC firmware signing in device purchases", "Biomedical Engineering", "Device manufacturers", "2028-01", "2029-12", 2029, 20000, "AMBER", "Procurement", "Devices live 10-15 years."),
    ("PKI", "Plan internal PKI migration to ML-DSA", "IT Operations", "", "2029-01", "2029-12", 2029, 120000, "GREEN", "Vendor support", ""),
    ("Assurance", "Annual review of inventory and Mosca scores", "Risk", "", "2027-12", "2029-12", 2029, 15000, "GREEN", "", "Re-check deadlines each year."),
]


if __name__ == "__main__":
    build_mosca()
    build_capstone(example=False)
    build_capstone(example=True)
    print("Spreadsheets written.")
