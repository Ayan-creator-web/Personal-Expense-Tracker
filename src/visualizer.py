"""
visualizer.py
─────────────
All Matplotlib / Seaborn chart functions.
Each function saves a chart to outputs/charts/ AND returns the Figure.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend (safe for scripts + Streamlit)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

CHART_DIR = os.path.join("outputs", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# ── THEME ─────────────────────────────────────────────────────────────────────
PALETTE     = "husl"
BG_COLOR    = "#F8F9FA"
ACCENT      = "#4361EE"
FONT_FAMILY = "DejaVu Sans"

CHART_COLORS = [
    "#4361EE", "#F72585", "#4CC9F0", "#7209B7", "#3A0CA3",
    "#F3722C", "#43AA8B", "#90BE6D", "#F9C74F", "#277DA1",
]


def _apply_theme(ax, title="", xlabel="", ylabel=""):
    ax.set_facecolor(BG_COLOR)
    ax.get_figure().set_facecolor("white")
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12, color="#1A1A2E")
    ax.set_xlabel(xlabel, fontsize=10, color="#555")
    ax.set_ylabel(ylabel, fontsize=10, color="#555")
    ax.tick_params(colors="#555", labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor("#DDD")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    return ax


def _save(fig, filename):
    path = os.path.join(CHART_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path


# ── 1. CATEGORY BAR CHART ────────────────────────────────────────────────────

def plot_category_bar(df: pd.DataFrame, top_n: int = 10, save=True):
    cat = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(
        cat["category"][::-1],
        cat["amount"][::-1],
        color=CHART_COLORS[:len(cat)],
        edgecolor="white",
        height=0.6,
    )

    # value labels
    for bar in bars:
        width = bar.get_width()
        ax.text(
            width * 1.01, bar.get_y() + bar.get_height() / 2,
            f"₹{width:,.0f}", va="center", fontsize=8, color="#333"
        )

    _apply_theme(ax, title="Category-wise Spending", xlabel="Total Amount (₹)", ylabel="")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    plt.tight_layout()

    if save:
        _save(fig, "01_category_bar.png")
    return fig


# ── 2. MONTHLY LINE CHART ─────────────────────────────────────────────────────

def plot_monthly_trend(df: pd.DataFrame, save=True):
    monthly = (
        df.groupby(["year", "month_num", "month"])["amount"]
        .sum()
        .reset_index()
        .sort_values(["year", "month_num"])
    )
    labels = monthly["month"].tolist()
    values = monthly["amount"].tolist()

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(labels, values, color=ACCENT, linewidth=2.5, marker="o",
            markersize=6, markerfacecolor="white", markeredgecolor=ACCENT)
    ax.fill_between(range(len(labels)), values, alpha=0.12, color=ACCENT)

    for i, (lbl, v) in enumerate(zip(labels, values)):
        ax.annotate(f"₹{v:,.0f}", (lbl, v),
                    textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=7.5, color="#333")

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=40, ha="right", fontsize=8)
    _apply_theme(ax, title="Monthly Spending Trend", ylabel="Total Amount (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    plt.tight_layout()

    if save:
        _save(fig, "02_monthly_trend.png")
    return fig


# ── 3. PAYMENT METHOD PIE CHART ───────────────────────────────────────────────

def plot_payment_pie(df: pd.DataFrame, save=True):
    pm = df.groupby("payment_method")["amount"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        pm.values,
        labels=pm.index,
        autopct="%1.1f%%",
        colors=CHART_COLORS[:len(pm)],
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
        pctdistance=0.82,
    )
    for txt in texts:
        txt.set_fontsize(9)
    for atext in autotexts:
        atext.set_fontsize(8)
        atext.set_color("white")
        atext.set_fontweight("bold")

    ax.set_title("Payment Method Distribution", fontsize=14, fontweight="bold",
                 color="#1A1A2E", pad=12)
    plt.tight_layout()

    if save:
        _save(fig, "03_payment_pie.png")
    return fig


# ── 4. DAILY SPENDING TREND ───────────────────────────────────────────────────

def plot_daily_trend(df: pd.DataFrame, save=True):
    daily = (
        df.groupby("date")["amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )
    rolling = daily["amount"].rolling(7, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(14, 4))
    ax.bar(daily["date"], daily["amount"], color=ACCENT, alpha=0.35,
           width=0.8, label="Daily Spend")
    ax.plot(daily["date"], rolling, color="#F72585", linewidth=1.8,
            label="7-day avg", linestyle="--")

    ax.set_xlabel("Date", fontsize=9, color="#555")
    ax.set_ylabel("Amount (₹)", fontsize=9, color="#555")
    ax.set_title("Daily Spending with 7-day Rolling Average",
                 fontsize=14, fontweight="bold", color="#1A1A2E")
    ax.legend(fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.tick_params(axis="x", rotation=30, labelsize=7)
    plt.tight_layout()

    if save:
        _save(fig, "04_daily_trend.png")
    return fig


# ── 5. HEATMAP: MONTH × CATEGORY ─────────────────────────────────────────────

def plot_monthly_category_heatmap(df: pd.DataFrame, save=True):
    pivot = df.pivot_table(
        index="month", columns="category",
        values="amount", aggfunc="sum", fill_value=0,
    )
    # sort months chronologically
    month_order = (
        df.groupby(["month_num", "month"])
        .size()
        .reset_index()
        .sort_values("month_num")["month"]
        .tolist()
    )
    pivot = pivot.reindex([m for m in month_order if m in pivot.index])

    fig, ax = plt.subplots(figsize=(max(12, len(pivot.columns) * 1.2), 7))
    sns.heatmap(
        pivot, ax=ax, cmap="YlOrRd", annot=True, fmt=".0f",
        linewidths=0.4, linecolor="#EEE",
        cbar_kws={"label": "Amount (₹)", "shrink": 0.7},
        annot_kws={"size": 7},
    )
    ax.set_title("Monthly × Category Spending Heatmap",
                 fontsize=14, fontweight="bold", color="#1A1A2E", pad=12)
    ax.set_xlabel("", fontsize=9)
    ax.set_ylabel("Month", fontsize=9)
    ax.tick_params(axis="x", rotation=35, labelsize=7.5)
    ax.tick_params(axis="y", rotation=0,  labelsize=7.5)
    plt.tight_layout()

    if save:
        _save(fig, "05_heatmap.png")
    return fig


# ── 6. ESSENTIAL vs NON-ESSENTIAL DONUT ──────────────────────────────────────

def plot_essential_donut(df: pd.DataFrame, save=True):
    if "tag" not in df.columns:
        return None

    ene = df.groupby("tag")["amount"].sum()

    fig, ax = plt.subplots(figsize=(7, 6))
    colors = ["#4361EE", "#F72585"]
    wedges, texts, autotexts = ax.pie(
        ene.values,
        labels=ene.index,
        colors=colors,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.78,
        wedgeprops={"width": 0.55, "edgecolor": "white", "linewidth": 2},
    )
    for atext in autotexts:
        atext.set_color("white")
        atext.set_fontweight("bold")
        atext.set_fontsize(10)

    ax.set_title("Needs vs Wants", fontsize=14, fontweight="bold", color="#1A1A2E")
    total = ene.sum()
    ax.text(0, 0, f"₹{total:,.0f}\nTotal", ha="center", va="center",
            fontsize=11, fontweight="bold", color="#333")
    plt.tight_layout()

    if save:
        _save(fig, "06_essential_donut.png")
    return fig


# ── 7. TOP MERCHANTS BAR ──────────────────────────────────────────────────────

def plot_top_merchants(df: pd.DataFrame, n: int = 10, save=True):
    if "subcategory" not in df.columns:
        return None

    merchants = (
        df.groupby("subcategory")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(merchants))]
    ax.barh(merchants.index[::-1], merchants.values[::-1],
            color=colors[::-1], edgecolor="white", height=0.55)

    for i, (val, name) in enumerate(zip(merchants.values[::-1], merchants.index[::-1])):
        ax.text(val * 1.01, i, f"₹{val:,.0f}", va="center", fontsize=8, color="#333")

    _apply_theme(ax, title=f"Top {n} Merchants by Spend",
                 xlabel="Total Amount (₹)", ylabel="")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    plt.tight_layout()

    if save:
        _save(fig, "07_top_merchants.png")
    return fig


# ── 8. WEEKDAY SPENDING PATTERN ───────────────────────────────────────────────

def plot_weekday_pattern(df: pd.DataFrame, save=True):
    ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday"]
    wday = (
        df.groupby("weekday")["amount"]
        .mean()
        .reindex([d for d in ORDER if d in df["weekday"].unique()])
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    bar_colors = [
        "#F72585" if d in ("Saturday", "Sunday") else ACCENT
        for d in wday.index
    ]
    ax.bar(wday.index, wday.values, color=bar_colors,
           edgecolor="white", width=0.6)
    for i, v in enumerate(wday.values):
        ax.text(i, v + 10, f"₹{v:,.0f}", ha="center", fontsize=8, color="#333")

    _apply_theme(ax, title="Avg Spending by Day of Week",
                 ylabel="Avg Amount (₹)", xlabel="Day")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    plt.tight_layout()

    if save:
        _save(fig, "08_weekday_pattern.png")
    return fig


# ── GENERATE ALL CHARTS ───────────────────────────────────────────────────────

def generate_all_charts(df: pd.DataFrame) -> list[str]:
    """Generate and save all 8 charts. Returns list of saved paths."""
    print("  Generating charts...")
    paths = []
    fns = [
        plot_category_bar,
        plot_monthly_trend,
        plot_payment_pie,
        plot_daily_trend,
        plot_monthly_category_heatmap,
        plot_essential_donut,
        plot_top_merchants,
        plot_weekday_pattern,
    ]
    for fn in fns:
        try:
            fig = fn(df, save=True)
            if fig:
                print(f"    ✓ {fn.__name__}")
        except Exception as e:
            print(f"    ✗ {fn.__name__}: {e}")
    return paths
