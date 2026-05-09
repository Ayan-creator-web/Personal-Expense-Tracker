"""
report_generator.py
───────────────────
Generates CSV summaries and a nicely formatted text report.
"""

import os
import pandas as pd
from datetime import datetime
from src.analyzer import (
    total_spent, average_daily_spending, average_monthly_spending,
    highest_spending_category, category_summary, monthly_summary,
    payment_method_summary, essential_vs_nonessential,
    detect_anomalies, savings_opportunity, financial_health_score,
)

REPORT_DIR = os.path.join("outputs", "reports")
os.makedirs(REPORT_DIR, exist_ok=True)


def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_category_report(df: pd.DataFrame) -> str:
    """Save category summary to CSV."""
    path = os.path.join(REPORT_DIR, "category_summary.csv")
    category_summary(df).to_csv(path, index=False)
    print(f"  ✓ Category report saved → {path}")
    return path


def save_monthly_report(df: pd.DataFrame) -> str:
    """Save monthly summary to CSV."""
    path = os.path.join(REPORT_DIR, "monthly_summary.csv")
    monthly_summary(df).to_csv(path, index=False)
    print(f"  ✓ Monthly report saved → {path}")
    return path


def save_anomaly_report(df: pd.DataFrame) -> str:
    """Save anomaly transactions to CSV."""
    path = os.path.join(REPORT_DIR, "anomalies.csv")
    detect_anomalies(df).to_csv(path, index=False)
    print(f"  ✓ Anomaly report saved → {path}")
    return path


def generate_text_report(df: pd.DataFrame, profile: str = "User") -> str:
    """
    Generate a comprehensive finance summary as a plain-text report.
    Returns the report string AND saves it to outputs/reports/.
    """
    sep  = "─" * 60
    sep2 = "═" * 60

    total        = total_spent(df)
    avg_day      = average_daily_spending(df)
    avg_month    = average_monthly_spending(df)
    top_cat      = highest_spending_category(df)
    cat_df       = category_summary(df)
    monthly_df   = monthly_summary(df)
    pm_df        = payment_method_summary(df)
    ene          = essential_vs_nonessential(df)
    anomalies    = detect_anomalies(df)
    savings      = savings_opportunity(df)
    health       = financial_health_score(df)

    lines = []
    lines.append(sep2)
    lines.append("  💰 PERSONAL EXPENSE TRACKER – FINANCE SUMMARY REPORT")
    lines.append(sep2)
    lines.append(f"  Profile     : {profile}")
    lines.append(f"  Period      : {str(df['date'].min())[:10]} → {str(df['date'].max())[:10]}")
    lines.append(f"  Generated   : {datetime.now().strftime('%d %b %Y  %H:%M')}")
    lines.append(sep2)

    lines.append("\n📊 OVERVIEW\n" + sep)
    lines.append(f"  Total Spent          : ₹{total:>12,.2f}")
    lines.append(f"  Total Transactions   : {len(df):>12,}")
    lines.append(f"  Avg Daily Spend      : ₹{avg_day:>12,.2f}")
    lines.append(f"  Avg Monthly Spend    : ₹{avg_month:>12,.2f}")
    lines.append(f"  Date Range           : {(df['date'].max()-df['date'].min()).days+1} days")

    lines.append("\n🏆 TOP SPENDING CATEGORY\n" + sep)
    lines.append(f"  Category   : {top_cat['category']}")
    lines.append(f"  Amount     : ₹{top_cat['amount']:,.2f}")
    lines.append(f"  Share      : {top_cat['percentage']}% of total")

    lines.append("\n📋 CATEGORY-WISE BREAKDOWN\n" + sep)
    for _, row in cat_df.iterrows():
        lines.append(
            f"  {row['category']:<28}  ₹{row['total_spent']:>10,.2f}  "
            f"({row['pct_of_total']:>5.1f}%)  "
            f"{row.get('budget_status', '')}"
        )

    lines.append("\n📅 MONTHLY SPENDING\n" + sep)
    for _, row in monthly_df.iterrows():
        mom = f"  {row['mom_direction']}" if pd.notna(row.get("mom_direction")) else ""
        lines.append(
            f"  {row['month']:<18}  ₹{row['total_spent']:>10,.2f}  "
            f"({row['transactions']:>4} txns){mom}"
        )

    lines.append("\n💳 PAYMENT METHODS\n" + sep)
    for _, row in pm_df.iterrows():
        lines.append(
            f"  {row['payment_method']:<20}  ₹{row['total_spent']:>10,.2f}  "
            f"({row['pct_of_total']:>5.1f}%)"
        )

    lines.append("\n⚖️  NEEDS vs WANTS\n" + sep)
    for label, vals in ene.items():
        lines.append(f"  {label:<25}  ₹{vals['amount']:>10,.2f}  ({vals['pct']}%)")

    lines.append("\n⚡ ANOMALIES DETECTED\n" + sep)
    if anomalies.empty:
        lines.append("  No anomalies detected. Great!")
    else:
        for _, row in anomalies.head(5).iterrows():
            lines.append(
                f"  [{str(row['date'])[:10]}] {row['category']:<22}  ₹{row['amount']:>10,.2f}"
            )
        if len(anomalies) > 5:
            lines.append(f"  ... and {len(anomalies)-5} more (see anomalies.csv)")

    lines.append("\n🐷 SAVINGS OPPORTUNITY (20% cut on non-essentials)\n" + sep)
    if savings.empty:
        lines.append("  N/A")
    else:
        for _, row in savings.iterrows():
            lines.append(
                f"  {row['category']:<28}  save ₹{row['potential_saving']:>8,.2f}"
            )
        lines.append(f"  {'TOTAL POTENTIAL SAVINGS':<28}  ₹{savings['potential_saving'].sum():>8,.2f}")

    lines.append(f"\n🏥 FINANCIAL HEALTH SCORE\n" + sep)
    lines.append(f"  Score   : {health['score']}/100")
    lines.append(f"  Grade   : {health['emoji']}  {health['grade']}")
    if health["flags"]:
        lines.append("  Areas to improve:")
        for flag in health["flags"]:
            lines.append(f"    • {flag}")

    lines.append("\n" + sep2)
    lines.append("  Report generated by Personal Expense Tracker")
    lines.append("  github.com/yourusername/Personal-Expense-Tracker-Visualization")
    lines.append(sep2)

    report_text = "\n".join(lines)

    path = os.path.join(REPORT_DIR, f"finance_summary_{_timestamp()}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"  ✓ Text report saved → {path}")

    return report_text


def generate_all_reports(df: pd.DataFrame, profile: str = "User") -> dict:
    """Run all report generators. Returns dict of paths."""
    print("  Generating reports...")
    return {
        "category": save_category_report(df),
        "monthly":  save_monthly_report(df),
        "anomaly":  save_anomaly_report(df),
        "summary":  generate_text_report(df, profile),
    }
