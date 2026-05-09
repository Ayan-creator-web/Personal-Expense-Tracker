"""
insights.py
───────────
Generates natural-language, actionable financial insights.
These are the "smart sentences" that make the project feel like a real product.
"""

import pandas as pd
from src.analyzer import (
    total_spent, average_daily_spending, highest_spending_category,
    monthly_summary, essential_vs_nonessential, detect_anomalies,
    payment_method_summary, weekend_vs_weekday, top_n_categories,
    savings_opportunity,
)


def _pct_change_label(pct: float) -> str:
    if pct > 0:
        return f"📈 rose by {pct:.1f}%"
    elif pct < 0:
        return f"📉 fell by {abs(pct):.1f}%"
    return "stayed flat"


def generate_insights(df: pd.DataFrame) -> list[dict]:
    """
    Produce a list of insight dicts.

    Each dict has:
      category : str  – grouping label (Spending, Budget, etc.)
      icon     : str  – emoji
      title    : str  – short headline
      body     : str  – full insight sentence
      severity : str  – "info" | "warning" | "success" | "danger"
    """
    insights = []

    if df.empty:
        return [{"category": "Info", "icon": "ℹ️",
                 "title": "No data", "body": "No expense data found.",
                 "severity": "info"}]

    total = total_spent(df)
    avg_daily = average_daily_spending(df)

    # ── 1. Total spending ─────────────────────────────────────────────────────
    insights.append({
        "category": "Overview",
        "icon": "💰",
        "title": "Total Spending",
        "body": f"You spent ₹{total:,.2f} across {len(df)} transactions "
                f"(avg ₹{avg_daily:,.2f}/day).",
        "severity": "info",
    })

    # ── 2. Highest category ───────────────────────────────────────────────────
    top = highest_spending_category(df)
    insights.append({
        "category": "Spending",
        "icon": "🏆",
        "title": "Biggest Expense Category",
        "body": f"'{top['category']}' is your highest spending category "
                f"at ₹{top['amount']:,.2f} ({top['percentage']}% of total).",
        "severity": "warning" if top["percentage"] > 40 else "info",
    })

    # ── 3. Monthly trend ──────────────────────────────────────────────────────
    monthly = monthly_summary(df)
    if len(monthly) >= 2:
        last = monthly.iloc[-1]
        prev = monthly.iloc[-2]
        change_pct = last["mom_change_pct"]
        insights.append({
            "category": "Trend",
            "icon": "📅",
            "title": "Month-over-Month Change",
            "body": f"Spending in {last['month']} (₹{last['total_spent']:,.2f}) "
                    f"{_pct_change_label(change_pct)} compared to {prev['month']} "
                    f"(₹{prev['total_spent']:,.2f}).",
            "severity": "warning" if change_pct > 20 else
                        "success" if change_pct < -10 else "info",
        })

        # highest month
        peak_row = monthly.loc[monthly["total_spent"].idxmax()]
        insights.append({
            "category": "Trend",
            "icon": "🔥",
            "title": "Highest Spending Month",
            "body": f"Your biggest spending month was {peak_row['month']} "
                    f"with ₹{peak_row['total_spent']:,.2f} "
                    f"({peak_row['transactions']} transactions).",
            "severity": "info",
        })

    # ── 4. Essential vs non-essential ────────────────────────────────────────
    ene = essential_vs_nonessential(df)
    if ene:
        non_ess = ene.get("Non-Essential", {})
        ess     = ene.get("Essential", {})
        insights.append({
            "category": "Budget Health",
            "icon": "⚖️",
            "title": "Needs vs Wants Breakdown",
            "body": f"Essential spending: {ess.get('pct',0)}% (₹{ess.get('amount',0):,.0f}). "
                    f"Non-essential: {non_ess.get('pct',0)}% (₹{non_ess.get('amount',0):,.0f}). "
                    + ("⚠️ Non-essential share is high – consider cutting back."
                       if non_ess.get("pct", 0) > 50
                       else "✅ You're spending sensibly on essentials."),
            "severity": "warning" if non_ess.get("pct", 0) > 50 else "success",
        })

    # ── 5. Payment method insight ─────────────────────────────────────────────
    pm_df = payment_method_summary(df)
    if not pm_df.empty:
        top_pm = pm_df.iloc[0]
        insights.append({
            "category": "Payments",
            "icon": "💳",
            "title": "Most Used Payment Method",
            "body": f"'{top_pm['payment_method']}' is your go-to payment method "
                    f"({top_pm['pct_of_total']}% of spend, "
                    f"{top_pm['transactions']} transactions).",
            "severity": "info",
        })

    # ── 6. Weekend spending ───────────────────────────────────────────────────
    ww = weekend_vs_weekday(df)
    if ww:
        wkend_pct = ww.get("Weekend", {}).get("pct", 0)
        insights.append({
            "category": "Behaviour",
            "icon": "🎉",
            "title": "Weekend Spending Pattern",
            "body": f"Weekend spending accounts for {wkend_pct}% of total "
                    f"(₹{ww.get('Weekend',{}).get('amount',0):,.0f}). "
                    + ("Weekends are your splurge days!" if wkend_pct > 40
                       else "Your weekend spending is fairly controlled."),
            "severity": "warning" if wkend_pct > 40 else "info",
        })

    # ── 7. Anomaly detection ──────────────────────────────────────────────────
    anomalies = detect_anomalies(df)
    if not anomalies.empty:
        top_anm = anomalies.iloc[0]
        insights.append({
            "category": "Anomalies",
            "icon": "⚡",
            "title": f"{len(anomalies)} Unusual Transactions Detected",
            "body": f"Highest spike: ₹{top_anm['amount']:,.2f} on "
                    f"{str(top_anm['date'])[:10]} in '{top_anm['category']}'. "
                    f"Review these {len(anomalies)} transactions.",
            "severity": "danger",
        })

    # ── 8. Savings opportunity ────────────────────────────────────────────────
    sav = savings_opportunity(df)
    if not sav.empty:
        total_potential = sav["potential_saving"].sum()
        top_save_cat = sav.iloc[0]["category"]
        insights.append({
            "category": "Savings",
            "icon": "🐷",
            "title": "Savings Opportunity",
            "body": f"By cutting non-essential spending by 20%, you could save "
                    f"₹{total_potential:,.0f}. "
                    f"Biggest opportunity: '{top_save_cat}'.",
            "severity": "success",
        })

    # ── 9. Top 3 categories share ─────────────────────────────────────────────
    top3 = top_n_categories(df, n=3)
    if len(top3) >= 3:
        top3_total = top3["total_spent"].sum()
        top3_pct   = round(top3_total / total * 100, 1)
        names = ", ".join(f"'{r['category']}'" for _, r in top3.iterrows())
        insights.append({
            "category": "Focus",
            "icon": "🎯",
            "title": "Top 3 Spending Categories",
            "body": f"{names} together account for {top3_pct}% of your total spend. "
                    f"Control these three to control your budget.",
            "severity": "info",
        })

    # ── 10. Recurring bills ───────────────────────────────────────────────────
    if "is_recurring" in df.columns:
        recurring = df[df["is_recurring"] == True]
        if not recurring.empty:
            rec_total = recurring["amount"].sum()
            insights.append({
                "category": "Subscriptions",
                "icon": "🔁",
                "title": "Recurring / Fixed Bills",
                "body": f"You have ₹{rec_total:,.2f} in recurring expenses "
                        f"({recurring['category'].nunique()} categories). "
                        f"Review subscriptions you might not use.",
                "severity": "info",
            })

    return insights


def insights_to_dataframe(insights: list[dict]) -> pd.DataFrame:
    """Convert insight list to a tidy DataFrame."""
    return pd.DataFrame(insights)[["category", "icon", "title", "body", "severity"]]
