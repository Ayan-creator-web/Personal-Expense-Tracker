"""
analyzer.py
───────────
Core analytics engine. All heavy calculations live here.
Returns clean DataFrames and dicts ready for visualisation or reporting.
"""

import pandas as pd
import numpy as np
from typing import Optional


# ── SUMMARY METRICS ──────────────────────────────────────────────────────────

def total_spent(df: pd.DataFrame) -> float:
    return round(df["amount"].sum(), 2)


def average_daily_spending(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0
    n_days = (df["date"].max() - df["date"].min()).days + 1
    return round(total_spent(df) / max(n_days, 1), 2)


def average_monthly_spending(df: pd.DataFrame) -> float:
    monthly = df.groupby("month_num")["amount"].sum()
    return round(monthly.mean(), 2) if not monthly.empty else 0.0


def highest_spending_category(df: pd.DataFrame) -> dict:
    cat = df.groupby("category")["amount"].sum().idxmax()
    amt = df.groupby("category")["amount"].sum().max()
    pct = round(amt / total_spent(df) * 100, 1) if total_spent(df) > 0 else 0
    return {"category": cat, "amount": round(amt, 2), "percentage": pct}


def top_n_categories(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
        .rename(columns={"amount": "total_spent"})
    )


# ── CATEGORY ANALYSIS ────────────────────────────────────────────────────────

def category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-category total, count, avg, % share, budget status."""
    total = total_spent(df)
    summary = (
        df.groupby("category")
        .agg(
            total_spent=("amount", "sum"),
            transaction_count=("amount", "count"),
            avg_per_transaction=("amount", "mean"),
            max_transaction=("amount", "max"),
            min_transaction=("amount", "min"),
        )
        .reset_index()
    )
    summary["pct_of_total"] = round(summary["total_spent"] / total * 100, 1)
    summary["total_spent"] = summary["total_spent"].round(2)
    summary["avg_per_transaction"] = summary["avg_per_transaction"].round(2)

    # budget status (if budget_limit column exists)
    if "budget_limit" in df.columns:
        budget_map = df.groupby("category")["budget_limit"].first()
        summary["monthly_budget"] = summary["category"].map(budget_map).round(2)
        summary["budget_status"] = summary.apply(
            lambda r: "⚠ Over Budget"
            if r["total_spent"] > r["monthly_budget"]
            else "✓ Within Budget",
            axis=1,
        )

    return summary.sort_values("total_spent", ascending=False).reset_index(drop=True)


# ── MONTHLY ANALYSIS ─────────────────────────────────────────────────────────

def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly totals with MoM % change."""
    monthly = (
        df.groupby(["year", "month_num", "month"])
        .agg(total_spent=("amount", "sum"), transactions=("amount", "count"))
        .reset_index()
        .sort_values(["year", "month_num"])
        .reset_index(drop=True)
    )
    monthly["total_spent"] = monthly["total_spent"].round(2)
    monthly["mom_change_pct"] = monthly["total_spent"].pct_change() * 100
    monthly["mom_change_pct"] = monthly["mom_change_pct"].round(1)
    monthly["mom_direction"] = monthly["mom_change_pct"].apply(
        lambda x: "▲ Increased" if x > 0 else ("▼ Decreased" if x < 0 else "━ No Change")
    )
    return monthly


def monthly_category_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Month × Category pivot table (amounts)."""
    pivot = df.pivot_table(
        index="month", columns="category", values="amount",
        aggfunc="sum", fill_value=0,
    )
    return pivot


# ── DAILY ANALYSIS ───────────────────────────────────────────────────────────

def daily_summary(df: pd.DataFrame) -> pd.DataFrame:
    daily = (
        df.groupby("date")
        .agg(total_spent=("amount", "sum"), transactions=("amount", "count"))
        .reset_index()
    )
    daily["total_spent"] = daily["total_spent"].round(2)
    # 7-day rolling average
    daily = daily.sort_values("date")
    daily["rolling_7d_avg"] = daily["total_spent"].rolling(7, min_periods=1).mean().round(2)
    return daily


# ── PAYMENT METHOD ANALYSIS ──────────────────────────────────────────────────

def payment_method_summary(df: pd.DataFrame) -> pd.DataFrame:
    total = total_spent(df)
    pm = (
        df.groupby("payment_method")
        .agg(total_spent=("amount", "sum"), transactions=("amount", "count"))
        .reset_index()
    )
    pm["pct_of_total"] = round(pm["total_spent"] / total * 100, 1)
    pm["total_spent"] = pm["total_spent"].round(2)
    return pm.sort_values("total_spent", ascending=False).reset_index(drop=True)


# ── ESSENTIAL vs NON-ESSENTIAL ───────────────────────────────────────────────

def essential_vs_nonessential(df: pd.DataFrame) -> dict:
    if "tag" not in df.columns:
        return {}
    breakdown = df.groupby("tag")["amount"].sum().to_dict()
    total = sum(breakdown.values())
    return {
        k: {"amount": round(v, 2), "pct": round(v / total * 100, 1)}
        for k, v in breakdown.items()
    }


# ── ANOMALY / SPIKE DETECTION ────────────────────────────────────────────────

def detect_anomalies(df: pd.DataFrame, z_thresh: float = 2.5) -> pd.DataFrame:
    """
    Flag transactions whose amount is more than z_thresh standard deviations
    above the category mean.
    """
    df = df.copy()
    df["z_score"] = df.groupby("category")["amount"].transform(
        lambda x: (x - x.mean()) / (x.std() + 1e-9)
    )
    anomalies = df[df["z_score"] > z_thresh].copy()
    anomalies["anomaly_label"] = anomalies.apply(
        lambda r: f"⚡ Unusual {r['category']} spend (₹{r['amount']:.0f})", axis=1
    )
    return anomalies.sort_values("z_score", ascending=False).reset_index(drop=True)


# ── WEEKEND vs WEEKDAY ───────────────────────────────────────────────────────

def weekend_vs_weekday(df: pd.DataFrame) -> dict:
    if "is_weekend" not in df.columns:
        return {}
    grouped = df.groupby("is_weekend")["amount"].sum()
    total = grouped.sum()
    result = {}
    for key, label in [(False, "Weekday"), (True, "Weekend")]:
        amt = grouped.get(key, 0)
        result[label] = {"amount": round(float(amt), 2), "pct": round(float(amt) / total * 100, 1)}
    return result


# ── FINANCIAL HEALTH SCORE ───────────────────────────────────────────────────

def financial_health_score(df: pd.DataFrame, monthly_income: float = 0) -> dict:
    """
    Score 0–100 based on spending habits.
    Factors: essential ratio, month consistency, anomaly count, savings rate.
    """
    score = 100
    flags = []

    ene = essential_vs_nonessential(df)
    non_ess_pct = ene.get("Non-Essential", {}).get("pct", 0)
    if non_ess_pct > 50:
        score -= 20
        flags.append(f"Non-essential spending is {non_ess_pct}% (target: <50%)")
    elif non_ess_pct > 35:
        score -= 10
        flags.append(f"Non-essential spending is {non_ess_pct}% (slightly high)")

    monthly = monthly_summary(df)
    if len(monthly) > 1:
        std_monthly = monthly["total_spent"].std()
        mean_monthly = monthly["total_spent"].mean()
        cv = std_monthly / (mean_monthly + 1e-9)
        if cv > 0.4:
            score -= 15
            flags.append("High month-to-month spending variability")
        elif cv > 0.2:
            score -= 5
            flags.append("Moderate spending variability")

    anomalies = detect_anomalies(df)
    if len(anomalies) > 10:
        score -= 15
        flags.append(f"{len(anomalies)} unusual transactions detected")
    elif len(anomalies) > 5:
        score -= 5

    if monthly_income > 0:
        savings_rate = 1 - (total_spent(df) / (monthly_income * 12 + 1e-9))
        if savings_rate < 0.1:
            score -= 20
            flags.append(f"Savings rate is very low ({savings_rate*100:.1f}%)")
        elif savings_rate < 0.2:
            score -= 10
            flags.append(f"Savings rate is below 20% ({savings_rate*100:.1f}%)")

    score = max(0, min(100, score))

    if score >= 80:
        grade, emoji = "A – Excellent", "🟢"
    elif score >= 65:
        grade, emoji = "B – Good", "🟡"
    elif score >= 50:
        grade, emoji = "C – Average", "🟠"
    else:
        grade, emoji = "D – Needs Attention", "🔴"

    return {
        "score": score,
        "grade": grade,
        "emoji": emoji,
        "flags": flags,
    }


# ── TOP MERCHANTS ─────────────────────────────────────────────────────────────

def top_merchants(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if "subcategory" not in df.columns:
        return pd.DataFrame()
    return (
        df.groupby("subcategory")
        .agg(total_spent=("amount", "sum"), visits=("amount", "count"))
        .reset_index()
        .rename(columns={"subcategory": "merchant"})
        .sort_values("total_spent", ascending=False)
        .head(n)
        .reset_index(drop=True)
    )


# ── SAVINGS OPPORTUNITY ───────────────────────────────────────────────────────

def savings_opportunity(df: pd.DataFrame, cut_pct: float = 0.20) -> pd.DataFrame:
    """
    If user reduced non-essential spending by cut_pct, how much would they save?
    """
    if "tag" not in df.columns:
        return pd.DataFrame()
    non_ess = df[df["tag"] == "Non-Essential"]
    cat_totals = non_ess.groupby("category")["amount"].sum().reset_index()
    cat_totals["potential_saving"] = (cat_totals["amount"] * cut_pct).round(2)
    cat_totals["amount"] = cat_totals["amount"].round(2)
    return cat_totals.sort_values("potential_saving", ascending=False).reset_index(drop=True)
