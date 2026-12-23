# Lab 13 - Build a quantum risk register

## Track and time

Risk and governance (no code) · 35 minutes

## Goal

Turn technical findings into actionable risks. Work with the fictional Larkspur Health example in `capstone/example/quantum_readiness_pack_example.xlsx`, or a copy of the blank pack. No scanning is required.

## Steps

1. Open **6 Systems**, **1 Crypto inventory**, **2 Mosca assessment**, and **7 Risk register**. Follow the links in the [capstone guide](../../capstone/README.md).
2. Select at least three different risks, including long-lived data confidentiality, signature integrity, and vendor dependency. Give each a unique risk ID and a system ID from **6 Systems**.
3. Write each risk as a cause, event and business impact. For example: "If a vendor cannot migrate firmware verification, future signature compromise could affect device update integrity."
4. Record the accountable owner, likelihood, impact, priority, treatment, status, due date, evidence and assumptions. Use `High`, `Medium` or `Low` for likelihood and impact; use `Critical`, `High`, `Medium` or `Low` for priority. These are professional judgments, not calculated probabilities.
5. Use `Open`, `Accepted` or `Closed` for status. A risk is closed only when its owner confirms the treatment and evidence; acceptance is not closure. Enter a real Excel date, not text.
6. For confidentiality, consider Mosca's scenarios and whether information could be captured. Assess signature integrity separately; Mosca's confidentiality inequality does not measure signature risk.

## Expected output

At least three traceable risk rows, each with a named owner, an action and a review date. The example's R-01 and R-02 illustrate confidentiality and integrity; their ratings and dates are fictional. Compare the unresolved high-priority count and overdue count on **Dashboard**.

## Debrief

- Which input is least certain? What evidence would change the rating?
- Does the treatment address the business impact, and who approves residual risk?
- A RED scenario is an indicator under stated assumptions, not proof of compromise.

## For your capstone

Keep the risk register in the workbook. Use fictional or authorized, sanitized data only. Go to [Lab 14](../14-governance-and-accountability/README.md).
