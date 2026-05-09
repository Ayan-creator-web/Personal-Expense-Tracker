"""
main.py
───────
CLI entry point. Run the full pipeline:
  1. Generate synthetic data (if not already present)
  2. Load & clean data
  3. Run analysis
  4. Generate all 8 charts
  5. Generate reports
  6. Print insights to console

Usage:
    python main.py                      # runs student profile
    python main.py --profile employee
    python main.py --profile freelancer
    python main.py --profile all
    python main.py --csv path/to/file.csv
"""

import argparse
import os
import sys

# ensure src/ is importable
sys.path.insert(0, os.path.dirname(__file__))

from src.data_generator import generate_all_profiles
from src.data_loader    import load_profile, load_csv, get_available_profiles
from src.analyzer       import (
    total_spent, average_daily_spending, average_monthly_spending,
    highest_spending_category, category_summary, monthly_summary,
    financial_health_score,
)
from src.insights       import generate_insights
from src.visualizer     import generate_all_charts
from src.report_generator import generate_all_reports


def print_header():
    print("\n" + "═" * 62)
    print("  💰  PERSONAL EXPENSE TRACKER  ·  Data Visualization")
    print("═" * 62)


def print_quick_stats(df, profile):
    total    = total_spent(df)
    avg_day  = average_daily_spending(df)
    avg_mo   = average_monthly_spending(df)
    top_cat  = highest_spending_category(df)
    health   = financial_health_score(df)

    print(f"\n  Profile        : {profile.upper()}")
    print(f"  Records        : {len(df):,}")
    print(f"  Date range     : {str(df['date'].min())[:10]}  →  {str(df['date'].max())[:10]}")
    print(f"  Total Spent    : ₹{total:>12,.2f}")
    print(f"  Avg Daily      : ₹{avg_day:>12,.2f}")
    print(f"  Avg Monthly    : ₹{avg_mo:>12,.2f}")
    print(f"  Top Category   : {top_cat['category']} ({top_cat['percentage']}%)")
    print(f"  Health Score   : {health['emoji']}  {health['score']}/100 – {health['grade']}")


def print_insights(df):
    print("\n  📌  KEY INSIGHTS\n  " + "─" * 55)
    insights = generate_insights(df)
    for ins in insights:
        severity_icon = {"info": "ℹ️ ", "warning": "⚠️ ",
                         "success": "✅", "danger": "🚨"}.get(ins["severity"], "•")
        print(f"\n  {severity_icon}  [{ins['category']}] {ins['title']}")
        print(f"      {ins['body']}")


def run(profile: str = "student", csv_path: str = None):
    print_header()

    # ── load data ─────────────────────────────────────────────────────────────
    print("\n[1/4] Loading data...")
    if csv_path:
        df = load_csv(csv_path)
        profile = "custom"
    else:
        available = get_available_profiles()
        if profile not in available:
            print(f"  Profile '{profile}' not found. Generating all profiles first...")
            generate_all_profiles()
        df = load_profile(profile)

    print_quick_stats(df, profile)

    # ── charts ────────────────────────────────────────────────────────────────
    print("\n[2/4] Generating charts → outputs/charts/")
    generate_all_charts(df)

    # ── reports ───────────────────────────────────────────────────────────────
    print("\n[3/4] Generating reports → outputs/reports/")
    generate_all_reports(df, profile)

    # ── insights ──────────────────────────────────────────────────────────────
    print("\n[4/4] Insights")
    print_insights(df)

    print("\n" + "═" * 62)
    print("  ✅  All done!  Charts + Reports saved in outputs/")
    print("  🚀  To launch the interactive dashboard:")
    print("       streamlit run app.py")
    print("═" * 62 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Personal Expense Tracker – CLI Runner"
    )
    parser.add_argument(
        "--profile",
        type=str,
        default="student",
        choices=["student", "employee", "freelancer", "all"],
        help="Which user profile to analyse (default: student)",
    )
    parser.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Path to a custom expense CSV file",
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Force regenerate all synthetic datasets",
    )
    args = parser.parse_args()

    if args.generate:
        print("\n🔄 Regenerating all synthetic datasets...")
        generate_all_profiles()

    if args.profile == "all":
        for p in ["student", "employee", "freelancer"]:
            run(profile=p)
    else:
        run(profile=args.profile, csv_path=args.csv)
