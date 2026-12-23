#!/usr/bin/env python3
"""Independently evaluate the Mosca and capstone dashboard spreadsheets.

    pip install openpyxl==3.1.5 formulas==1.3.4
    python3 scripts/check_spreadsheets.py
"""
import os
import sys
import tempfile

import formulas
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("labs/03-mosca-calculator/mosca_calculator.xlsx", "CALCULATOR", {
        2: ["RED", "RED", "RED"],        # patient records: x=20, y=5
        3: ["GREEN", "GREEN", "GREEN"],  # marketing data: x=1, y=2
        4: ["", "", ""],                 # blank row stays blank
        13: ["", "", ""],                # last blank row
    }),
    ("capstone/example/quantum_readiness_pack_example.xlsx", "2 MOSCA ASSESSMENT", {
        2: ["RED", "RED", "RED"],        # 20 + 5
        4: ["GREEN", "RED", "RED"],      # 8 + 3 = 11
        5: ["GREEN", "GREEN", "RED"],    # 7 + 2 = 9
        6: ["GREEN", "GREEN", "GREEN"],  # 1 + 2 = 3
    }),
]

failed = 0
for rel, sheet, expected in CHECKS:
    sol = formulas.ExcelModel().loads(os.path.join(ROOT, rel)).finish().calculate()
    values = {}
    for key, val in sol.items():
        if f"[{os.path.basename(rel).upper()}]{sheet}!" in key.upper().replace("'", ""):
            values[key.split("!")[-1]] = val.value[0][0]
    for row, want in expected.items():
        got = [values.get(f"{col}{row}") for col in "HIJ"]
        ok = got == want
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {rel} row {row}: {got}" + ("" if ok else f" (expected {want})"))


def dashboard_values(path):
    sol = formulas.ExcelModel().loads(path).finish().calculate()
    return {
        key.split("!")[-1]: val.value[0][0]
        for key, val in sol.items()
        if "]DASHBOARD'!" in key.upper()
    }


def check_dashboard(label, path, expected):
    global failed
    values = dashboard_values(path)
    for cell, want in expected.items():
        got = values.get(cell)
        ok = abs(got - want) < 1e-9 if isinstance(want, float) else got == want
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {label} {cell}: {got!r}"
              + ("" if ok else f" (expected {want!r})"))


example_path = os.path.join(ROOT, "capstone", "example", "quantum_readiness_pack_example.xlsx")
blank_path = os.path.join(ROOT, "capstone", "quantum_readiness_pack.xlsx")
check_dashboard("example", example_path, {
    "B3": 13, "B4": 11, "B5": 11 / 13, "B6": 11, "B7": 2,
    "B8": 2, "B9": 1, "B10": 3, "B11": 1, "B12": 445000,
    "B13": 0, "B14": 0, "B16": 0, "B17": 0, "B18": 0, "B19": 0, "B20": 0,
})
check_dashboard("blank", blank_path, {"B3": 0, "B4": 0, "B5": "", "B7": 0, "B9": ""})

with tempfile.TemporaryDirectory(prefix="quantum-dashboard-check-") as tmp:
    modified = os.path.join(tmp, "scenario.xlsx")
    workbook = openpyxl.load_workbook(example_path)
    workbook["6 Systems"]["A15"] = "SYS-01"
    workbook["6 Systems"]["C15"] = "Yes"
    workbook["6 Systems"]["C4"] = None
    workbook["1 Crypto inventory"]["N2"] = "NO-SUCH-SYSTEM"
    workbook["1 Crypto inventory"]["N3"] = None
    workbook["1 Crypto inventory"]["J4"] = "Unknown"
    workbook["1 Crypto inventory"]["A101"] = "INV-100"
    workbook["1 Crypto inventory"]["N101"] = "SYS-12"
    workbook["1 Crypto inventory"]["J101"] = "Unknown"
    workbook["1 Crypto inventory"]["A100"] = "INV-099"
    workbook["1 Crypto inventory"]["N100"] = "SYS-11"
    workbook["1 Crypto inventory"]["J100"] = "Unknown"
    workbook["5 Roadmap"]["H2"] = None
    workbook["7 Risk register"]["J2"] = None
    workbook["7 Risk register"]["K2"] = None
    workbook["7 Risk register"]["J3"] = "Accepted"
    workbook["8 Vendors"]["E2"] = "Unknown"
    workbook.save(modified)
    check_dashboard("modified", modified, {
        "B3": 13, "B4": 10, "B7": 6, "B8": 2, "B9": 0, "B11": 0, "B13": 1,
        "B14": 1, "B16": 1, "B17": 1, "B18": 1, "B19": 1, "B20": 1,
    })

print("All spreadsheet checks passed." if not failed else f"{failed} spreadsheet check(s) failed.")
sys.exit(1 if failed else 0)
