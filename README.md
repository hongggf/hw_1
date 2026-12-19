# Insurance Claim Analytics: Approvals, Rejections, and Payout Delays

An end-to-end data analysis project examining insurance claim workflows to uncover why specific claim types are rejected most frequently and what drives payout delays across medical and life claims.

## Demo Link

- **Interactive Dashboard / Report:** [View Project Demo](https://hongggf.github.io/hw_1) *(update with your live dashboard, notebook, or presentation link)*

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

To capture the full lifecycle of each claim, data is gathered from multiple operational systems—online customer portals, branch offices, core policy systems, and finance platforms.

### Data Sources
- **Claim Submissions:** Claim IDs, claim types (medical, life, auto, property), submission channels, and submission timestamps.
- **Policy Statuses:** Policy IDs, coverage status (active, lapsed, recently reinstated), and effective dates.
- **Document Checklists:** Required vs. received documents and completeness flags.
- **Adjuster Notes:** Review outcomes, rejection reasons, and escalation logs.
- **Approval Timestamps:** Stage-by-stage timestamps across intake, verification, review, and final approval.
- **Finance Payouts:** Approved payout amounts, currencies, and disbursement timestamps.

### Initial Data Quality Checks
Before analysis, cross-system records are audited to verify integrity:
- **Completeness:** Checking whether rejection reasons are populated for all rejected claims.
- **Referential Integrity:** Confirming every `claim_id` accurately maps to a valid `policy_id`.
- **Chronological Consistency:** Validating that dates follow a logical sequence (`submitted_at` ≤ `approved_at` ≤ `paid_at`).

## Screenshots of Visualizations/Results

> *Replace the placeholder paths below with screenshots from your dashboard or notebook once generated.*

| Rejection Rate by Claim Type | Average Payout Turnaround by Stage |
| :---: | :---: |
| ![Rejection Rate by Claim Type](images/rejection_by_claim_type.png) | ![Payout Turnaround Time](images/payout_turnaround_stages.png) |

### Key Findings & Recommendations
- **Missing Documents Drive Delays:** Incomplete submission checklists are a leading cause of back-and-forth holds on medical and life claims.
- **Reinstated Policy Risk:** Recently reinstated policies experience noticeably higher rejection rates due to waiting periods and eligibility checks.
- **Approval Bottleneck:** A single manual review stage accounts for a disproportionate share of total turnaround time during peak volume periods.
- **Recommended Actions:**
  1. Simplify customer-facing document checklists with clearer submission instructions.
  2. Introduce automated pre-review validation checks before claims enter adjuster queues.
  3. Allocate flexible/extra review staff during seasonal peak claim periods.

## Technologies

- **SQL** – Querying, joining, and validating multi-system claim and policy tables
- **Python** (`pandas`, `numpy`, `matplotlib`, `seaborn`) – Data cleaning, transformation, and exploratory analysis
- **Spreadsheets** (Excel / Google Sheets) – Quick pivot checks and stakeholder summary tables
- **BI & Visualization** (Power BI / Tableau) – Executive dashboards for management reporting

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/hongggf/hw_1.git
   cd hw_1
   ```
2. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the data preparation and analysis scripts (or open the notebook):
   ```bash
   jupyter notebook notebooks/claim_analytics.ipynb
   ```

## Approach

This project follows the **6-Step Data Analysis Lifecycle**:

1. **Asking the Question:** Defined clear, measurable business questions around quarterly claim rejection leaders and medical/life payout delays.
2. **Getting the Data:** Consolidated claim submissions, policy statuses, document checklists, adjuster notes, approval timestamps, and finance payout records across portals, branches, core systems, and finance.
3. **Investigating the Data:** Audited cross-system consistency—checking for blank rejection reasons, mismatched claim-to-policy IDs, and out-of-order timestamps.
4. **Preparing the Data:** Cleaned the dataset by dropping test and duplicate entries, standardizing inconsistent labels (e.g., merging *"Missing Docs"* and *"Incomplete Document"* into a single category), and aligning currencies and time zones/timestamps.
5. **Analyzing the Data:** Analyzed cleaned datasets using SQL, spreadsheets, Python, and dashboards to pinpoint missing-document holds, elevated rejection rates on recently reinstated policies, and specific approval-step bottlenecks.
6. **Presenting the Results:** Compiled findings into an executive visual summary with concrete recommendations (simpler document checklists, automated pre-review checks, and peak-period staffing).

## Status

- [x] Define business questions and project scope
- [x] Outline data sources and data quality audit rules
- [x] Document cleaning and analysis methodology
- [ ] Upload final charts and dashboard screenshots
- [ ] Publish live demo link

*Project Status: **In Progress (v1.0)***

## Credits

- **Author:** [hongggf](https://github.com/hongggf)
- **Framework:** Structured using the Data Analysis Lifecycle and GitHub README best practices.
- **Acknowledgments:** Course instructors and peers for review and feedback.
