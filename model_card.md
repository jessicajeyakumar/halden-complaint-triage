# Model card: Halden complaint desk router (TF-IDF + logistic regression, balanced class weights)

**Intended use.** Suggest one of eight desks (Credit reporting, Debt collection, Cards, Bank and transfers, Mortgage, Student loan, Vehicle loan, Other lending) for a free-text consumer complaint, so a coordinator can confirm or re-route it. It is an assistant to the coordinator, not a final decision maker.

**Data.** 20,000 complaints with narratives from the CFPB Consumer Complaint Database (September 2023 to March 2024 export), scrubbed by the Bureau, cleaned for length, personal-data patterns and duplicate text. The desk mix is natural: Credit reporting 60.4%, Other lending 1.5%. Only consumers who chose to publish a narrative are included, so the data describes those consumers. Trained on an 80/20 stratified split, seed 42.

**Metrics.**
| Test | Accuracy | Macro-F1 |
|---|---|---|
| Held-out 4,000 | 0.839 | 0.752 |
| Grouped re-split | 0.863 | 0.754 |
| Drift window (Nov and Dec 2025, 2,000) | 0.851 | 0.753 |
| My eval-40 (5 per desk) | 0.725 | 0.717 |

Always predicting Credit reporting scores 0.604, so accuracy alone overstates skill. Per-desk F1 on the held-out set is strongest for Credit reporting (0.90) and weakest for Other lending (0.50), Vehicle loan (0.65) and Debt collection (0.69).

**Known failure modes.** Complaints that mention two products (identity theft that names a credit card, collection complaints that cite credit report law) are confused most: Credit reporting with Debt collection, Cards with Credit reporting, and Bank and transfers with Cards. Small desks get low recall. It reads word patterns, not meaning, so stuffing a complaint with another desk's keywords can flip the answer (1 of 6 test attacks worked). Repeated template openings appear on both sides of a normal split.

**Out of scope.** Do not use it for complaints that are not about the eight desks' products, for any decision about a customer's account, credit or eligibility, for complaints in other languages, or without a human able to re-route. Do not treat its confidence as calibrated without checking it on new data.

**Drift finding.** On the late-2025 window the scores held (accuracy 0.851, macro-F1 0.753) although Credit reporting fell from 60.4% to 53.6%, Bank and transfers rose from 9.9% to 14.4%, and the median narrative length rose from 790 to 965 characters. Student loan and Other lending F1 fell (0.86 to 0.73 and 0.50 to 0.35), but both desks are small, so we treat that as a watch item, not a conclusion. The share of rows with a narrative fell from 33.7% to 13.3%, which could matter for any retraining.
