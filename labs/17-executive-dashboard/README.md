# Lab 17 - Create and brief an executive dashboard

## Track and time

Risk and governance (no code) · 40 minutes

## Goal

Use the Excel dashboard to report progress and request a decision without hiding uncertainty.

## Steps

1. Open `capstone/example/quantum_readiness_pack_example.xlsx` in Excel and enable automatic calculation. The example is fictional. On **Dashboard**, enter an **as-of date**; changing it changes the overdue calculation, not the underlying evidence.
2. Inspect **6 Systems**. Each system must have one unique ID. Link each row in **1 Crypto inventory** to that ID in its final column; two cryptographic assets can belong to the same system.
3. Update criticality, owner, exposure, risk and vendor data. Do not enter real private keys or confidential information in a shared workbook. Excel formulas and chart update on recalculation.
4. Examine the measures and data-quality warnings. Resolve duplicate system IDs, missing links and unregistered links; label unassessed exposure `Unknown`. Blank or invalid exposure is also counted as unknown. Systems with both exposed and unknown assets appear in both measures.
5. Explain the denominator and date behind each number. Coverage means a system has at least one linked inventory row, not that every component has been found. The workbook includes only rows 2-101: at most 100 records per source sheet.
6. Create a five-sentence briefing: evidence, business impact, uncertainty, proposed plan and decision requested. Compare it to the [board template](../../capstone/templates/4_board_briefing.md).

## Expected output

With the untouched worked example and as-of date 2026-12-22, expect **13 critical systems**, **11 inventoried**, **11 with exposed assets**, **2 with unknowns** (not inventoried), **2 high/critical unresolved risks**, **1 overdue unresolved risk**, and **1 of 3 critical vendor plans received**. Coverage is 11/13, approximately 85%. Check the source rows if you edit the example.

## Optional: compare PQC-Calc

Use [PQC-Calc](https://github.com/mihirhbhatt/PQC-Calc) as an optional, separate advanced exercise. Obtain it from its repository, check its license and your organization's approval before use, and use fictional data. Its README says its inventory supports a downloadable CSV template; consult the version you run rather than assuming compatibility with this workbook.

In the tool, download its inventory template and manually map a system name and its known algorithms from the workbook. Map data lifetime in **years** and migration effort in **months** only when supported by evidence (multiply years by 12). Fill the remaining required fields only with documented, explicitly fictional assumptions. Do not import an unmodified workbook CSV or rely on undocumented default values. Compare the tool's scores with this dashboard's counts; they use different models and denominators.

Treat scores, modelled exposure amounts and framework mappings as decision aids, not measured losses, evidence of harvesting, regulatory certification or a universal board threshold. Review the tool's own privacy behavior and license before using real data or commercial distribution; its README notes a noncommercial license for its graph component. This course does not bundle or independently verify that tool.

## For your capstone

Save the workbook and briefing as your final readiness pack. Review the [capstone guide](../../capstone/README.md) before sharing.
