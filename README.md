# Insurance Claim Analytics: Approvals, Rejections, and Payout Delays

An end-to-end data analysis project examining insurance claim workflows to uncover why specific claim types are rejected most frequently and what drives payout delays across medical and life claims.

## Demo Link

- **Visual Report:** [View Charts & Results on GitHub](https://github.com/hongggf/hw_1#screenshots-of-visualizationsresults)
- **Cleaned Dataset:** [data/cleaned_insurance_claims.csv](data/cleaned_insurance_claims.csv)

## Table of Contents

- [Business Understanding](#business-understanding)
- [Data Understanding](#data-understanding)
- [Screenshots of Visualizations/Results](#screenshots-of-visualizationsresults)
- [Technologies](#technologies)
- [Setup](#setup)
- [Approach](#approach)
- [Status](#status)
- [Credits](#credits)

## Business Understanding

Insurance operations teams face growing pressure to process claims accurately while keeping payout turnaround times low. High rejection rates create customer dissatisfaction and rework, while slow payouts—especially for medical and life claims—hurt policyholder trust and strain operational capacity.

This project focuses on answering two core business questions:
1. **Which claim type gets rejected the most this quarter?**
2. **Why are medical and life claims taking too long to pay out?**

**Goal:** Identify root causes behind claim rejections and processing bottlenecks, and deliver actionable operational recommendations to claims and finance managers.

## Data Understanding

To capture the full lifecycle of each claim, data is gathered from multiple operational systems—online customer portals, branch offices, core policy systems, and finance platforms—stored in [`data/raw_insurance_claims.csv`](data/raw_insurance_claims.csv) and cleaned into [`data/cleaned_insurance_claims.csv`](data/cleaned_insurance_claims.csv).

### Data Sources
- **Claim Submissions:** Claim IDs, claim types (Medical, Life, Property, Auto), submission channels, and submission timestamps.
- **Policy Statuses:** Policy IDs and coverage status (Active vs. Recently Reinstated).
- **Document Checklists:** Required vs. received documents and completeness flags (`docs_complete`).
- **Adjuster Notes:** Review outcomes (`Approved` / `Rejected`) and rejection reasons.
- **Approval Timestamps:** Stage-by-stage durations across Intake, Document Verification, Adjuster Review, and Finance Payout.
- **Finance Payouts:** Approved payout amounts across `USD`, `EUR`, and `GBP` (normalized to `USD`) and payout timestamps.

### Initial Data Quality Audit Results
Auditing `1,221` raw cross-system records uncovered and resolved the following issues before analysis:
- **Test Entries Removed:** `6` test records (`TEST-*`) dropped.
- **Duplicates Removed:** `15` duplicate `claim_id` rows removed.
- **Chronological Errors Removed:** `5` records where `approved_at < submitted_at` removed.
- **Missing Rejection Reasons Flagged:** `8` blank rejection reasons labeled as *Unspecified / Under Audit*.
- **Final Clean Dataset:** **`1,195` valid quarterly claims** ready for analysis.

## Screenshots of Visualizations/Results

### 1. Quarterly Rejection Rates by Claim Type & Policy Status
![Quarterly Rejection Rate by Claim Type](images/rejection_by_claim_type.png)

### 2. Average Payout Turnaround Time by Processing Stage
![Average Claim Payout Turnaround by Processing Stage](images/payout_turnaround_stages.png)

### 3. Top Root Causes of Claim Rejections (After Label Standardization)
![Top Root Causes of Claim Rejections](images/rejection_reasons_breakdown.png)

### Key Findings & Recommendations
- **Medical Claims Have the Highest Rejection Rate:** **Medical claims lead at 27.1%** (121/447), followed by **Life (15.8%)**, **Property (12.5%)**, and **Auto (12.1%)**.
- **Recently Reinstated Policies Are 2.3× More Likely to Be Rejected:** Claims on recently reinstated policies are rejected at **34.9%** vs. **14.9%** on active policies (reaching **50.7%** for reinstated Medical policies).
- **Incomplete Documentation Dominates Rejections:** After merging *"Missing Docs"* and *"Incomplete Document"* into *Incomplete Documentation*, missing paperwork accounts for **67.7% (149 claims)** of all rejections.
- **Adjuster Review & Document Verification Bottleneck Medical and Life Payouts:** **Life claims average 22.7 days** and **Medical claims average 18.3 days** to pay out (compared to **9.3 days** for Property and **7.2 days** for Auto). Document Verification and Adjuster Review alone account for **73%+** of total turnaround time.
- **Recommended Actions:**
  1. **Simpler Document Checklists:** Redesign customer submission checklists with clear required-document guides for Medical and Life claims.
  2. **Automated Pre-Review Validation:** Add portal/mobile completeness checks and reinstated-policy eligibility alerts before claims enter adjuster queues.
  3. **Peak-Period Staffing:** Allocate additional adjusters to Medical and Life review queues during high-volume periods to clear the review bottleneck.

## Technologies

- **SQL & Spreadsheets** (Excel / Google Sheets) – Cross-system querying, data auditing, and summary tables
- **Python** (`pandas`, `matplotlib`, `seaborn`) – Data cleaning, exploratory analysis, and chart generation
- **BI & Visualization** (Power BI / Tableau) – Executive reporting and visual summaries
- **Git & GitHub** – Version control and project documentation

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/hongggf/hw_1.git
   cd hw_1
   ```
2. Open [`data/raw_insurance_claims.csv`](data/raw_insurance_claims.csv) or [`data/cleaned_insurance_claims.csv`](data/cleaned_insurance_claims.csv) in Excel, Google Sheets, SQL, or your preferred BI tool to explore the records.
3. View all charts directly in this `README.md` or inside the `images/` folder.

## Approach

This project follows the **6-Step Data Analysis Lifecycle**:

1. **Asking the Question:** Defined clear, measurable business questions around quarterly claim rejection leaders and medical/life payout delays.
2. **Getting the Data:** Consolidated claim submissions, policy statuses, document checklists, adjuster notes, approval timestamps, and finance payout records across portals, branches, core systems, and finance.
3. **Investigating the Data:** Audited cross-system consistency—checking for blank rejection reasons, mismatched/duplicate claim IDs, and out-of-order timestamps.
4. **Preparing the Data:** Cleaned the dataset by dropping `6` test rows, `15` duplicates, and `5` invalid timestamp records; standardized inconsistent labels (merging *"Missing Docs"* and *"Incomplete Document"* into *"Incomplete Documentation"*); and aligned multi-currency amounts (`EUR`/`GBP` → `USD`) and timestamps.
5. **Analyzing the Data:** Analyzed `1,195` cleaned claims in Python to quantify rejection rates by claim type and policy status, break down turnaround times by processing stage, and rank rejection root causes.
6. **Presenting the Results:** Summarized insights in visual charts with targeted operational fixes (simpler checklists, automated pre-review validation, and peak-period adjuster staffing).

## Status

- [x] Define business questions and project scope
- [x] Build raw dataset and run data quality audit rules
- [x] Clean, standardize, and analyze quarterly claim records
- [x] Generate and embed visualizations in README
- [x] Publish repository on GitHub

*Project Status: **Completed (v1.0)***

## Credits

- **Author:** [hongggf](https://github.com/hongggf)
- **Framework:** Structured using the Data Analysis Lifecycle and GitHub README best practices.
- **Acknowledgments:** Course instructors and peers for review and feedback.
