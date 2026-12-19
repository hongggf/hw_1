"""
Insurance Claim Analytics: Approvals, Rejections, and Payout Delays
Generates a realistic raw dataset, performs data quality audits & cleaning,
runs analysis, and outputs executive-ready visualizations to images/.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
IMG_DIR = ROOT / "images"
DATA_DIR.mkdir(exist_ok=True)
IMG_DIR.mkdir(exist_ok=True)

RAW_PATH = DATA_DIR / "raw_insurance_claims.csv"
CLEAN_PATH = DATA_DIR / "cleaned_insurance_claims.csv"

FX_TO_USD = {"USD": 1.0, "EUR": 1.09, "GBP": 1.27}


def generate_raw_dataset(seed: int = 42, n_valid: int = 1200) -> pd.DataFrame:
    """Create a realistic quarterly insurance claims dataset with raw data issues."""
    rng = np.random.default_rng(seed)

    claim_types = ["Medical", "Life", "Property", "Auto"]
    type_probs = [0.36, 0.16, 0.22, 0.26]
    channels = ["Online Portal", "Branch Office", "Mobile App", "Agent Desk"]
    currencies = ["USD", "EUR", "GBP"]
    curr_probs = [0.80, 0.12, 0.08]

    base_reject_prob = {
        "Medical": 0.21,
        "Life": 0.17,
        "Property": 0.11,
        "Auto": 0.08,
    }

    # Mean stage durations in days: (intake, doc_verification, adjuster_review, finance_payout)
    stage_means = {
        "Medical": (1.6, 5.8, 7.6, 3.2),
        "Life": (1.9, 6.9, 9.4, 4.1),
        "Property": (1.2, 2.4, 3.8, 2.1),
        "Auto": (0.9, 1.5, 2.9, 1.7),
    }

    amount_params = {
        "Medical": (3200, 1800),
        "Life": (24000, 9500),
        "Property": (6500, 3200),
        "Auto": (2400, 1100),
    }

    # Intentionally messy raw labels to clean in Step 4
    raw_reject_reasons = [
        "Missing Docs",
        "Incomplete Document",
        "Policy Waiting Period",
        "Recently Reinstated Ineligible",
        "Non-Covered Procedure",
        "Late Submission",
        "Duplicate Claim",
    ]
    reason_probs = [0.24, 0.19, 0.17, 0.15, 0.12, 0.08, 0.05]

    start_date = pd.Timestamp("2026-07-01")
    rows = []

    for i in range(1, n_valid + 1):
        ctype = rng.choice(claim_types, p=type_probs)
        policy_status = rng.choice(["Active", "Recently Reinstated"], p=[0.84, 0.16])
        channel = rng.choice(channels, p=[0.42, 0.23, 0.20, 0.15])
        currency = rng.choice(currencies, p=curr_probs)

        # Higher rejection rate for recently reinstated policies
        p_reject = base_reject_prob[ctype] * (2.35 if policy_status == "Recently Reinstated" else 1.0)
        p_reject = min(p_reject, 0.65)
        status = "Rejected" if rng.random() < p_reject else "Approved"

        submitted_offset = int(rng.integers(0, 90))
        submitted_at = start_date + pd.Timedelta(days=submitted_offset, hours=int(rng.integers(8, 18)))

        docs_complete = (
            rng.random() < (0.35 if status == "Rejected" else 0.78)
        )

        # Stage durations (in days)
        m_in, m_doc, m_adj, m_fin = stage_means[ctype]
        doc_penalty = 1.45 if not docs_complete else 0.85

        d_intake = max(0.3, rng.gamma(2.5, m_in / 2.5))
        d_doc = max(0.5, rng.gamma(2.5, (m_doc * doc_penalty) / 2.5))
        d_adj = max(0.8, rng.gamma(3.0, m_adj / 3.0))
        d_fin = max(0.4, rng.gamma(2.5, m_fin / 2.5))

        approved_at = (
            submitted_at + pd.Timedelta(days=float(d_intake + d_doc + d_adj))
            if status == "Approved"
            else pd.NaT
        )
        paid_at = (
            approved_at + pd.Timedelta(days=float(d_fin))
            if status == "Approved"
            else pd.NaT
        )

        mu, sigma = amount_params[ctype]
        amount_usd = max(250.0, float(rng.normal(mu, sigma)))
        amount_local = round(amount_usd / FX_TO_USD[currency], 2)

        if status == "Rejected":
            if not docs_complete and rng.random() < 0.72:
                reason = rng.choice(["Missing Docs", "Incomplete Document"], p=[0.55, 0.45])
            elif policy_status == "Recently Reinstated" and rng.random() < 0.60:
                reason = "Recently Reinstated Ineligible"
            else:
                reason = rng.choice(raw_reject_reasons, p=reason_probs)
            # Introduce a few blank rejection reasons for Step 3 audit
            if rng.random() < 0.04:
                reason = np.nan
        else:
            reason = np.nan

        rows.append(
            {
                "claim_id": f"CLM-{10000 + i}",
                "policy_id": f"POL-{5000 + int(rng.integers(1, 900))}",
                "claim_type": ctype,
                "policy_status": policy_status,
                "channel": channel,
                "docs_complete": docs_complete,
                "status": status,
                "rejection_reason": reason,
                "currency": currency,
                "claim_amount": amount_local,
                "submitted_at": submitted_at.strftime("%Y-%m-%d %H:%M:%S"),
                "approved_at": approved_at.strftime("%Y-%m-%d %H:%M:%S") if pd.notna(approved_at) else "",
                "paid_at": paid_at.strftime("%Y-%m-%d %H:%M:%S") if pd.notna(paid_at) else "",
                "intake_days": round(d_intake, 2),
                "doc_verification_days": round(d_doc, 2),
                "adjuster_review_days": round(d_adj, 2),
                "finance_payout_days": round(d_fin, 2) if status == "Approved" else np.nan,
            }
        )

    df = pd.DataFrame(rows)

    # Inject raw-data anomalies to catch during Investigation & Preparation
    # 1. Duplicate records
    dups = df.sample(15, random_state=seed)
    # 2. Test entries
    test_rows = df.sample(6, random_state=seed + 1).copy()
    test_rows["claim_id"] = [f"TEST-00{k}" for k in range(1, 7)]
    # 3. Chronological timestamp errors (approved_at before submitted_at)
    bad_idx = df[df["status"] == "Approved"].sample(5, random_state=seed + 2).index
    df.loc[bad_idx, "approved_at"] = "2026-06-15 09:00:00"

    raw = pd.concat([df, dups, test_rows], ignore_index=True)
    return raw


def clean_dataset(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Audit and clean the raw claims dataset (Steps 3 & 4)."""
    audit = {"raw_rows": len(raw)}

    # Drop test records
    is_test = raw["claim_id"].astype(str).str.startswith("TEST-")
    audit["test_rows_dropped"] = int(is_test.sum())
    df = raw[~is_test].copy()

    # Drop duplicate claim IDs
    dup_count = int(df.duplicated(subset=["claim_id"]).sum())
    audit["duplicates_dropped"] = dup_count
    df = df.drop_duplicates(subset=["claim_id"], keep="first").copy()

    # Parse timestamps and remove chronological errors
    for col in ["submitted_at", "approved_at", "paid_at"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    bad_dates = (
        (df["status"] == "Approved")
        & ((df["approved_at"] < df["submitted_at"]) | (df["paid_at"] < df["approved_at"]))
    )
    audit["invalid_timestamps_dropped"] = int(bad_dates.sum())
    df = df[~bad_dates].copy()

    # Standardize rejection reason labels
    label_map = {
        "Missing Docs": "Incomplete Documentation",
        "Incomplete Document": "Incomplete Documentation",
        "Recently Reinstated Ineligible": "Reinstated Policy Restriction",
    }
    df["rejection_reason"] = df["rejection_reason"].replace(label_map)
    missing_reason = (df["status"] == "Rejected") & (df["rejection_reason"].isna())
    audit["blank_rejection_reasons_imputed"] = int(missing_reason.sum())
    df.loc[missing_reason, "rejection_reason"] = "Unspecified / Under Audit"

    # Normalize currency to USD
    df["claim_amount_usd"] = (df["claim_amount"] * df["currency"].map(FX_TO_USD)).round(2)

    # Calculate total turnaround days for approved & paid claims
    df["total_payout_days"] = (
        (df["paid_at"] - df["submitted_at"]).dt.total_seconds() / 86400.0
    ).round(2)

    audit["clean_rows"] = len(df)
    return df, audit


def set_plot_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "axes.edgecolor": "#D1D5DB",
            "axes.linewidth": 0.8,
            "grid.color": "#E5E7EB",
            "grid.linestyle": "--",
            "grid.alpha": 0.7,
            "figure.dpi": 180,
            "savefig.dpi": 180,
            "savefig.bbox": "tight",
            "savefig.facecolor": "white",
        }
    )


def plot_rejection_by_claim_type(df: pd.DataFrame) -> None:
    """Chart 1: Rejection Rate by Claim Type & Policy Status comparison."""
    set_plot_style()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})

    # Left panel: Overall rejection rate by claim type
    summary = (
        df.groupby("claim_type", as_index=False)
        .agg(total=("claim_id", "count"), rejected=("status", lambda s: (s == "Rejected").sum()))
    )
    summary["rejection_rate"] = summary["rejected"] / summary["total"] * 100
    summary = summary.sort_values("rejection_rate", ascending=False)

    palette = ["#DC2626", "#EA580C", "#2563EB", "#0D9488"]
    ax = axes[0]
    bars = ax.bar(summary["claim_type"], summary["rejection_rate"], color=palette, width=0.58)
    ax.set_title("Quarterly Rejection Rate by Claim Type", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Rejection Rate (%)", fontsize=11)
    ax.set_xlabel("")
    ax.set_ylim(0, summary["rejection_rate"].max() + 7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, (_, row) in zip(bars, summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.8,
            f"{row['rejection_rate']:.1f}%\n({int(row['rejected'])}/{int(row['total'])})",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#1F2937",
        )

    # Right panel: Active vs Recently Reinstated policy status
    pol = (
        df.groupby(["claim_type", "policy_status"], as_index=False)
        .agg(rate=("status", lambda s: (s == "Rejected").mean() * 100))
    )
    order = summary["claim_type"].tolist()
    ax2 = axes[1]
    sns.barplot(
        data=pol,
        x="claim_type",
        y="rate",
        hue="policy_status",
        order=order,
        hue_order=["Active", "Recently Reinstated"],
        palette={"Active": "#3B82F6", "Recently Reinstated": "#EF4444"},
        ax=ax2,
    )
    ax2.set_title("Impact of Recently Reinstated Policies", fontsize=13, fontweight="bold", pad=12)
    ax2.set_ylabel("Rejection Rate (%)", fontsize=11)
    ax2.set_xlabel("")
    ax2.set_ylim(0, pol["rate"].max() + 10)
    ax2.legend(title="Policy Status", frameon=True, facecolor="white", loc="upper right")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    for container in ax2.containers:
        ax2.bar_label(container, fmt="%.1f%%", padding=3, fontsize=8.5, fontweight="bold")

    fig.suptitle(
        "Insurance Claim Rejections: Medical & Life Lead, Amplified by Reinstated Policies",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(IMG_DIR / "rejection_by_claim_type.png")
    plt.close(fig)


def plot_payout_turnaround_stages(df: pd.DataFrame) -> None:
    """Chart 2: Stacked horizontal bar chart of payout turnaround time by stage."""
    set_plot_style()
    paid = df[df["status"] == "Approved"].copy()

    stages = paid.groupby("claim_type")[
        ["intake_days", "doc_verification_days", "adjuster_review_days", "finance_payout_days"]
    ].mean()
    stages["total"] = stages.sum(axis=1)
    stages = stages.sort_values("total", ascending=True)

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    stage_cols = [
        ("intake_days", "1. Intake & Triage", "#60A5FA"),
        ("doc_verification_days", "2. Document Verification", "#F59E0B"),
        ("adjuster_review_days", "3. Adjuster Review (Bottleneck)", "#EF4444"),
        ("finance_payout_days", "4. Finance Payout", "#10B981"),
    ]

    left = np.zeros(len(stages))
    y_pos = np.arange(len(stages))

    for col, label, color in stage_cols:
        vals = stages[col].values
        ax.barh(y_pos, vals, left=left, height=0.55, label=label, color=color, edgecolor="white")
        for idx, val in enumerate(vals):
            if val >= 1.8:
                ax.text(
                    left[idx] + val / 2,
                    y_pos[idx],
                    f"{val:.1f}d",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=9,
                    fontweight="bold",
                )
        left += vals

    for idx, total in enumerate(stages["total"].values):
        ax.text(
            total + 0.45,
            y_pos[idx],
            f"{total:.1f} days",
            ha="left",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color="#111827",
        )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(stages.index, fontsize=11, fontweight="bold")
    ax.set_xlabel("Average Turnaround Time (Days)", fontsize=11)
    ax.set_xlim(0, stages["total"].max() + 4.5)
    ax.set_title(
        "Average Claim Payout Turnaround by Processing Stage",
        fontsize=13.5,
        fontweight="bold",
        pad=14,
    )
    ax.legend(
        loc="lower right",
        frameon=True,
        facecolor="white",
        edgecolor="#E5E7EB",
        fontsize=9.5,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.grid(True)
    ax.yaxis.grid(False)

    plt.tight_layout()
    fig.savefig(IMG_DIR / "payout_turnaround_stages.png")
    plt.close(fig)


def plot_rejection_reasons(df: pd.DataFrame) -> None:
    """Chart 3: Standardized root causes of claim rejections."""
    set_plot_style()
    rej = df[df["status"] == "Rejected"]
    counts = rej["rejection_reason"].value_counts().sort_values(ascending=True)
    pcts = counts / len(rej) * 100

    fig, ax = plt.subplots(figsize=(10.0, 4.8))
    colors = ["#94A3B8"] * (len(counts) - 2) + ["#F97316", "#DC2626"]
    bars = ax.barh(counts.index, pcts.values, color=colors, height=0.6)

    for bar, cnt, pct in zip(bars, counts.values, pcts.values):
        ax.text(
            bar.get_width() + 0.7,
            bar.get_y() + bar.get_height() / 2,
            f"{pct:.1f}% ({cnt} claims)",
            va="center",
            ha="left",
            fontsize=9.5,
            fontweight="bold",
            color="#1F2937",
        )

    ax.set_xlim(0, pcts.max() + 12)
    ax.set_xlabel("Share of All Rejected Claims (%)", fontsize=11)
    ax.set_title(
        "Top Root Causes of Claim Rejections (After Standardizing Labels)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.grid(True)
    ax.yaxis.grid(False)

    plt.tight_layout()
    fig.savefig(IMG_DIR / "rejection_reasons_breakdown.png")
    plt.close(fig)


def main() -> None:
    raw = generate_raw_dataset()
    raw.to_csv(RAW_PATH, index=False)

    clean, audit = clean_dataset(raw)
    clean.to_csv(CLEAN_PATH, index=False)

    plot_rejection_by_claim_type(clean)
    plot_payout_turnaround_stages(clean)
    plot_rejection_reasons(clean)

    print("=== DATA QUALITY AUDIT ===")
    for k, v in audit.items():
        print(f"  {k}: {v}")

    print("\n=== REJECTION RATE BY CLAIM TYPE ===")
    rej_summary = (
        clean.groupby("claim_type")
        .agg(
            total=("claim_id", "count"),
            rejected=("status", lambda s: (s == "Rejected").sum()),
            rejection_rate=("status", lambda s: round((s == "Rejected").mean() * 100, 1)),
        )
        .sort_values("rejection_rate", ascending=False)
    )
    print(rej_summary.to_string())

    print("\n=== AVERAGE PAYOUT TURNAROUND (DAYS) ===")
    paid = clean[clean["status"] == "Approved"]
    turnaround = (
        paid.groupby("claim_type")[
            ["intake_days", "doc_verification_days", "adjuster_review_days", "finance_payout_days", "total_payout_days"]
        ]
        .mean()
        .round(1)
        .sort_values("total_payout_days", ascending=False)
    )
    print(turnaround.to_string())

    print("\n=== TOP REJECTION REASONS ===")
    rej = clean[clean["status"] == "Rejected"]
    reasons = pd.DataFrame(
        {
            "count": rej["rejection_reason"].value_counts(),
            "pct": (rej["rejection_reason"].value_counts(normalize=True) * 100).round(1),
        }
    )
    print(reasons.to_string())

    print("\n=== POLICY STATUS REJECTION RATE ===")
    pol_summary = (
        clean.groupby("policy_status")["status"]
        .apply(lambda s: round((s == "Rejected").mean() * 100, 1))
    )
    print(pol_summary.to_string())


if __name__ == "__main__":
    main()
