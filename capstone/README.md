# Capstone: Your Quantum Readiness Pack

> Risk and governance expansion: 22 December 2026

Bring your lab results together into a readiness pack you could hand to your CISO or board. Labs 13–17 add a risk register, governance, vendor assessment and an executive dashboard.

| Part | What | Minimum | Built from | File |
|---|---|---|---|---|
| 1 | Crypto inventory | 10+ systems | Labs 1, 5, 8, 9 | `quantum_readiness_pack.xlsx` → *1 Crypto inventory* (or `templates/1_crypto_inventory.csv`) |
| 2 | Mosca assessment | 5+ data types × 3 scenarios | Lab 3 | *2 Mosca assessment* (or `templates/2_mosca_assessment.csv`) |
| 3 | P-256 CA findings | Every public site you own | Lab 5 | *3 P-256 CA findings* (or `templates/3_p256_ca_findings.csv`) |
| 4 | Board briefing | One page | Lab 4 | [`templates/4_board_briefing.md`](templates/4_board_briefing.md) |
| 5 | 3-year migration roadmap | Owners, vendors, milestones, budget | All labs | *5 Roadmap* (or `templates/5_roadmap.csv`) and [`templates/5_roadmap_narrative.md`](templates/5_roadmap_narrative.md) |
| 6 | System register | One row per system, unique ID, criticality and owner | Labs 9, 17 | *6 Systems* |
| 7 | Risk register | 3+ risks including confidentiality and integrity | Lab 13 | *7 Risk register* |
| 8 | Vendor register | 3+ vendors with plan status and next action | Lab 15 | *8 Vendors* |
| 9 | Governance | RACI, decision log and exception | Lab 14 | [`templates/4_governance.md`](templates/4_governance.md) |
| 10 | Executive dashboard | Measures, reporting date, data quality and decision | Lab 17 | *Dashboard* |

## How to start

1. Make a copy of [`quantum_readiness_pack.xlsx`](quantum_readiness_pack.xlsx). Open it in Excel with automatic calculation enabled. Formulas calculate when opened; the generator does not calculate or cache results.
2. Copy [`templates/4_board_briefing.md`](templates/4_board_briefing.md), [`templates/4_governance.md`](templates/4_governance.md) and [`templates/5_roadmap_narrative.md`](templates/5_roadmap_narrative.md).
3. Fill **6 Systems** with one row and a unique system ID per system; mark criticality `Yes` or `No`. In **1 Crypto inventory**, enter that system ID on every related asset row. Each system can have multiple asset rows.
4. Enter evidence and owner details, then fill **7 Risk register**, **8 Vendors**, and the existing Mosca and roadmap sheets. Enter risk due dates and the dashboard's reporting date as real Excel dates.
5. Review the **Dashboard**, including data-quality warnings. The [worked example](example/) uses a fictional clinic group, **Larkspur Health**. Follow [Lab 17](../labs/17-executive-dashboard/README.md) for a guided exercise and an optional PQC-Calc comparison.

## Dashboard definitions and limits

- The workbook supports **100 data rows per source sheet**, rows 2–101. Entries beyond row 101 are not included in dashboard metrics or system helper formulas. Split larger inventories or redesign the ranges before use.
- Coverage = critical systems with at least one linked inventory row / critical systems registered. It does not measure the completeness of a system's discovery. Duplicate IDs and orphan links invalidate the figures; review the data-quality indicators.
- Exposed = a critical system has at least one linked inventory row marked `Yes` or `Partly`. Unknown = it is not inventoried or at least one linked row has blank, `Unknown`, or another unrecognized exposure value. The categories can overlap.
- High/critical unresolved risks include `Accepted` and any status other than `Closed`. Overdue means a real due date earlier than the entered reporting date and a status other than `Closed`; missing dates are not counted as overdue. Review blank status and dates manually.
- Vendor plans count only critical vendors marked `Received`. Unknown, missing and requested plans are not received. Budget is the sum of numeric roadmap estimates; check the separate count of milestone rows without estimates. A known zero must be entered as 0.
- Status values, criticality and IDs require review; the workbook is an educational example, not automated assurance, an authoritative asset register or a compliance certification. The chart and metrics do not automatically refresh source evidence.
- The dashboard flags missing system criticality, risk status and invalid or missing risk due dates. Validate all source rows as well: spreadsheet validation can be bypassed by pasting data.
- The CSV files are interchange templates, not full dashboard replacements: formatting and the dashboard/chart are Excel-only. Keep formulas and system links intact if importing CSV data.

## Rules

- **Only include systems you own or are authorised to test.** See [SAFETY.md](../SAFETY.md).
- **Remove anything confidential** before sharing your pack publicly, such as hostnames, IP addresses, vendor contract details and real budget figures. Use placeholders like `portal.example.com`.
- **Separate fact from speculation**, as in Lab 4. Don't name algorithms as "broken" unless an official source has.

## Sharing

Share your pack in the course Q&A section for feedback.

## Worked example

| File | Part |
|---|---|
| [`example/quantum_readiness_pack_example.xlsx`](example/quantum_readiness_pack_example.xlsx) | Dashboard, inventory, assessments, roadmap, systems, risks and vendors |
| [`example/4_board_briefing_example.md`](example/4_board_briefing_example.md) | Part 4 |
| [`example/5_roadmap_narrative_example.md`](example/5_roadmap_narrative_example.md) | Part 5 (narrative) |

Larkspur Health and all its systems, hostnames, CAs and figures are **fictional**.

The spreadsheets are generated by [`scripts/build_spreadsheets.py`](../scripts/build_spreadsheets.py). Rebuilding overwrites the distributed workbooks and CSV templates; save learner work in separate copies.
