"""
app.py
──────
Full Streamlit Dashboard for Personal Expense Tracker.

Pages:
  🏠 Home          – KPI cards + quick overview
  📊 Analysis      – Category & monthly deep-dives
  📅 Monthly View  – Month-by-month breakdown
  💳 Payment Lens  – Payment method analysis
  🎯 Smart Insights – Auto-generated insights
  💰 Budget Tracker – Budget vs actual
  📥 Add Expense   – Manual entry form
  📄 Reports       – Download reports

Run:
    streamlit run app.py
"""

import os, sys, io
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))

from src.data_generator  import generate_all_profiles, PROFILES
from src.data_loader     import load_profile, load_csv, get_available_profiles
from src.analyzer        import (
    total_spent, average_daily_spending, average_monthly_spending,
    highest_spending_category, category_summary, monthly_summary,
    payment_method_summary, essential_vs_nonessential, detect_anomalies,
    savings_opportunity, financial_health_score, top_merchants,
    weekend_vs_weekday, daily_summary,
)
from src.insights        import generate_insights
from src.visualizer      import (
    plot_category_bar, plot_monthly_trend, plot_payment_pie,
    plot_daily_trend, plot_monthly_category_heatmap,
    plot_essential_donut, plot_top_merchants, plot_weekday_pattern,
)
from src.report_generator import generate_text_report, save_category_report, save_monthly_report

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="💰 Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* main bg */
    .stApp { background-color: #F0F2F6; }

    /* metric cards */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #E0E0E0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    [data-testid="metric-container"] label { color: #555 !important; font-size:13px; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-size: 24px !important; font-weight: 700; color: #1A1A2E;
    }

    /* insight cards */
    .insight-card {
        background: white;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        border-left: 5px solid #4361EE;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }
    .insight-card.warning { border-left-color: #F9C74F; }
    .insight-card.success { border-left-color: #43AA8B; }
    .insight-card.danger  { border-left-color: #F72585; }
    .insight-title { font-weight: 700; font-size: 14px; color: #1A1A2E; }
    .insight-body  { font-size: 13px; color: #555; margin-top: 4px; }

    /* section headers */
    .section-header {
        font-size: 20px; font-weight: 800;
        color: #1A1A2E; margin: 24px 0 12px 0;
        padding-bottom: 6px;
        border-bottom: 3px solid #4361EE;
    }

    /* health score */
    .health-score {
        text-align: center; padding: 20px;
        background: white; border-radius: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .score-number { font-size: 56px; font-weight: 900; color: #4361EE; }
    .score-grade  { font-size: 18px; font-weight: 600; color: #555; }

    /* sidebar */
    [data-testid="stSidebar"] { background: #1A1A2E; }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stSelectbox label { color: #CCC !important; }

    /* dataframe */
    .stDataFrame { border-radius: 10px; overflow: hidden; }

    /* page title */
    .page-title {
        font-size: 28px; font-weight: 900; color: #1A1A2E;
        margin-bottom: 4px;
    }
    .page-subtitle { font-size: 14px; color: #888; margin-bottom: 20px; }

    /* hide streamlit branding */
    #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── HELPERS ───────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def get_data(profile: str):
    available = get_available_profiles("data")
    if profile not in available:
        generate_all_profiles("data")
    return load_profile(profile, "data")


def render_insight_card(ins: dict):
    cls = {"warning": "warning", "success": "success", "danger": "danger"}.get(
        ins["severity"], ""
    )
    st.markdown(f"""
    <div class="insight-card {cls}">
        <div class="insight-title">{ins['icon']}  {ins['title']}</div>
        <div class="insight-body">{ins['body']}</div>
    </div>
    """, unsafe_allow_html=True)


def fig_to_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    return buf.read()


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


# ── SIDEBAR ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 💰 Expense Tracker")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Home",
         "📊 Analysis",
         "📅 Monthly View",
         "💳 Payment Lens",
         "🎯 Smart Insights",
         "💰 Budget Tracker",
         "📥 Add Expense",
         "📄 Reports"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("**🧑 Profile**")
    profile_map = {
        "🎓 Student":    "student",
        "👔 Employee":   "employee",
        "💼 Freelancer": "freelancer",
    }
    profile_label = st.selectbox("Select Profile", list(profile_map.keys()))
    selected_profile = profile_map[profile_label]

    st.markdown("**📂 Or upload your CSV**")
    uploaded = st.file_uploader("Upload expense CSV", type="csv",
                                label_visibility="collapsed")

    st.markdown("---")
    if st.button("🔄 Regenerate Data"):
        with st.spinner("Generating..."):
            generate_all_profiles("data")
            st.cache_data.clear()
        st.success("Data regenerated!")

    st.markdown("---")
    st.markdown(
        "<small style='color:#AAA'>Personal Expense Tracker v2.0<br>"
        "Built with Python + Streamlit</small>",
        unsafe_allow_html=True,
    )


# ── LOAD DATA ─────────────────────────────────────────────────────────────────

if uploaded:
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = tmp.name
    df_raw = load_csv(tmp_path)
    profile_display = "Custom Upload"
else:
    with st.spinner("Loading data..."):
        df_raw = get_data(selected_profile)
    profile_display = profile_label

# ── FILTERS (always visible) ──────────────────────────────────────────────────
with st.expander("🔍 Filters", expanded=False):
    col1, col2, col3 = st.columns(3)

    months_avail = sorted(
        df_raw["month"].unique().tolist(),
        key=lambda m: pd.to_datetime(m, format="%B %Y"),
    )
    selected_months = col1.multiselect("Month", months_avail, default=months_avail)

    cats_avail = sorted(df_raw["category"].unique().tolist())
    selected_cats = col2.multiselect("Category", cats_avail, default=cats_avail)

    pms_avail = sorted(df_raw["payment_method"].unique().tolist())
    selected_pms = col3.multiselect("Payment Method", pms_avail, default=pms_avail)

df = df_raw.copy()
if selected_months:
    df = df[df["month"].isin(selected_months)]
if selected_cats:
    df = df[df["category"].isin(selected_cats)]
if selected_pms:
    df = df[df["payment_method"].isin(selected_pms)]


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Home":
    st.markdown(f'<div class="page-title">🏠 Dashboard Overview</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">Profile: {profile_display} &nbsp;·&nbsp; '
                f'{len(df):,} transactions &nbsp;·&nbsp; '
                f'{str(df["date"].min())[:10]} → {str(df["date"].max())[:10]}</div>',
                unsafe_allow_html=True)

    # ── KPI row ───────────────────────────────────────────────────────────────
    total   = total_spent(df)
    avg_d   = average_daily_spending(df)
    avg_m   = average_monthly_spending(df)
    top_cat = highest_spending_category(df)
    health  = financial_health_score(df)
    monthly = monthly_summary(df)

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("💰 Total Spent",   f"₹{total:,.0f}")
    k2.metric("📆 Avg / Day",     f"₹{avg_d:,.0f}")
    k3.metric("📅 Avg / Month",   f"₹{avg_m:,.0f}")
    k4.metric("🏆 Top Category",  top_cat["category"],
              delta=f"{top_cat['percentage']}% of spend")
    k5.metric("🏥 Health Score",  f"{health['score']}/100",
              delta=health["grade"].split("–")[1].strip())

    st.markdown("---")

    # ── Charts row ────────────────────────────────────────────────────────────
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("#### 📊 Category Spending")
        fig = plot_category_bar(df, save=False)
        st.pyplot(fig)
        plt.close(fig)
    with c2:
        st.markdown("#### ⚖️ Needs vs Wants")
        fig = plot_essential_donut(df, save=False)
        if fig:
            st.pyplot(fig)
            plt.close(fig)

    c3, c4 = st.columns([3, 2])
    with c3:
        st.markdown("#### 📈 Monthly Trend")
        fig = plot_monthly_trend(df, save=False)
        st.pyplot(fig)
        plt.close(fig)
    with c4:
        st.markdown("#### 💳 Payment Methods")
        fig = plot_payment_pie(df, save=False)
        st.pyplot(fig)
        plt.close(fig)

    # ── health flags ─────────────────────────────────────────────────────────
    if health["flags"]:
        st.markdown("#### ⚠️ Action Items")
        for flag in health["flags"]:
            st.warning(f"• {flag}")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Analysis":
    st.markdown('<div class="page-title">📊 Expense Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Deep-dive into category & daily patterns</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📋 Category Summary", "📅 Daily Trend", "🗓 Weekday Pattern"])

    with tab1:
        cat_df = category_summary(df)
        st.dataframe(cat_df, use_container_width=True)
        st.markdown("---")
        fig = plot_category_bar(df, save=False)
        st.pyplot(fig); plt.close(fig)
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "⬇️ Download Category Report",
                df_to_csv_bytes(cat_df),
                "category_report.csv", "text/csv",
            )

    with tab2:
        fig = plot_daily_trend(df, save=False)
        st.pyplot(fig); plt.close(fig)
        daily_df = daily_summary(df)
        st.markdown("**Daily Summary Table**")
        st.dataframe(daily_df.tail(30), use_container_width=True)

    with tab3:
        fig = plot_weekday_pattern(df, save=False)
        st.pyplot(fig); plt.close(fig)
        ww = weekend_vs_weekday(df)
        c1, c2 = st.columns(2)
        if ww:
            c1.metric("🏢 Weekday Spend", f"₹{ww.get('Weekday',{}).get('amount',0):,.0f}",
                      f"{ww.get('Weekday',{}).get('pct',0)}%")
            c2.metric("🎉 Weekend Spend", f"₹{ww.get('Weekend',{}).get('amount',0):,.0f}",
                      f"{ww.get('Weekend',{}).get('pct',0)}%")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: MONTHLY VIEW
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📅 Monthly View":
    st.markdown('<div class="page-title">📅 Monthly View</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Track how spending changes month over month</div>',
                unsafe_allow_html=True)

    monthly_df = monthly_summary(df)
    st.dataframe(monthly_df[["month","total_spent","transactions","mom_change_pct","mom_direction"]],
                 use_container_width=True)

    st.markdown("---")
    fig = plot_monthly_trend(df, save=False)
    st.pyplot(fig); plt.close(fig)

    st.markdown("---")
    st.markdown("#### 🔥 Monthly × Category Heatmap")
    fig = plot_monthly_category_heatmap(df, save=False)
    st.pyplot(fig); plt.close(fig)

    # month selector for drill-down
    st.markdown("---")
    st.markdown("#### 🔎 Drill Into a Specific Month")
    chosen_month = st.selectbox("Pick a month", months_avail)
    month_df = df[df["month"] == chosen_month]
    if not month_df.empty:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Spent",    f"₹{total_spent(month_df):,.0f}")
        c2.metric("Transactions",   f"{len(month_df)}")
        c3.metric("Avg per Txn",    f"₹{month_df['amount'].mean():,.0f}")
        st.dataframe(
            month_df[["date","category","subcategory","amount","payment_method","tag"]]
            .sort_values("amount", ascending=False),
            use_container_width=True,
        )


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: PAYMENT LENS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💳 Payment Lens":
    st.markdown('<div class="page-title">💳 Payment Lens</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">How do you pay? Where does each method go?</div>',
                unsafe_allow_html=True)

    pm_df = payment_method_summary(df)
    c1, c2 = st.columns([2, 3])
    with c1:
        st.markdown("#### Summary")
        st.dataframe(pm_df, use_container_width=True)
    with c2:
        fig = plot_payment_pie(df, save=False)
        st.pyplot(fig); plt.close(fig)

    st.markdown("---")
    st.markdown("#### Payment Method × Category Breakdown")
    pm_cat = df.pivot_table(
        index="payment_method", columns="category",
        values="amount", aggfunc="sum", fill_value=0,
    ).round(0)
    st.dataframe(pm_cat.style.background_gradient(cmap="Blues", axis=1),
                 use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: SMART INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎯 Smart Insights":
    st.markdown('<div class="page-title">🎯 Smart Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">AI-style actionable insights about your money</div>',
                unsafe_allow_html=True)

    # health score
    health = financial_health_score(df)
    hcol1, hcol2, hcol3 = st.columns([1, 1, 2])
    with hcol1:
        st.markdown(f"""
        <div class="health-score">
            <div class="score-number">{health['score']}</div>
            <div style="font-size:13px;color:#888">out of 100</div>
            <div class="score-grade">{health['emoji']} {health['grade']}</div>
        </div>
        """, unsafe_allow_html=True)
    with hcol2:
        sav = savings_opportunity(df)
        if not sav.empty:
            st.metric("💡 Savings Potential",
                      f"₹{sav['potential_saving'].sum():,.0f}/yr",
                      "by cutting 20% non-essentials")
        anomalies = detect_anomalies(df)
        st.metric("⚡ Unusual Transactions", f"{len(anomalies)}")
    with hcol3:
        st.markdown("**🚩 Areas to Improve**")
        if health["flags"]:
            for flag in health["flags"]:
                st.warning(f"• {flag}")
        else:
            st.success("✅ No major issues found!")

    st.markdown("---")
    st.markdown("#### 📌 All Insights")
    insights = generate_insights(df)
    col_a, col_b = st.columns(2)
    for i, ins in enumerate(insights):
        with (col_a if i % 2 == 0 else col_b):
            render_insight_card(ins)

    st.markdown("---")
    st.markdown("#### ⚡ Anomalous Transactions")
    anomaly_df = detect_anomalies(df)
    if anomaly_df.empty:
        st.success("No anomalies detected.")
    else:
        st.dataframe(
            anomaly_df[["date","category","subcategory","amount","z_score","anomaly_label"]]
            .head(20),
            use_container_width=True,
        )

    st.markdown("---")
    st.markdown("#### 🐷 Savings Opportunity")
    if not sav.empty:
        st.dataframe(sav, use_container_width=True)
        st.info(f"💡 Total annual savings if 20% cut on non-essentials: "
                f"**₹{sav['potential_saving'].sum():,.0f}**")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: BUDGET TRACKER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💰 Budget Tracker":
    st.markdown('<div class="page-title">💰 Budget Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Set budgets per category and track performance</div>',
                unsafe_allow_html=True)

    profile_key = selected_profile
    if profile_key in PROFILES:
        default_budget = PROFILES[profile_key]["monthly_budget"]
    else:
        default_budget = 20000

    st.markdown(f"**Profile Monthly Budget: ₹{default_budget:,}**")

    cat_df = category_summary(df)

    # allow user to set custom budgets
    st.markdown("#### ✏️ Set Custom Budget per Category")
    budget_inputs = {}
    ncols = 3
    cats = cat_df["category"].tolist()
    rows = [cats[i:i+ncols] for i in range(0, len(cats), ncols)]
    for row in rows:
        cols = st.columns(ncols)
        for j, cat in enumerate(row):
            default_val = float(
                cat_df.loc[cat_df["category"]==cat, "monthly_budget"].values[0]
            ) if "monthly_budget" in cat_df.columns else 1000.0
            budget_inputs[cat] = cols[j].number_input(
                cat, min_value=0.0, value=default_val, step=100.0,
                label_visibility="visible",
            )

    st.markdown("---")
    st.markdown("#### 📊 Budget vs Actual")
    rows_list = []
    for _, r in cat_df.iterrows():
        budget = budget_inputs.get(r["category"], 0)
        actual = r["total_spent"]
        status = "⚠️ Over" if actual > budget else "✅ OK"
        rows_list.append({
            "Category": r["category"],
            "Budget (₹)": budget,
            "Actual (₹)": actual,
            "Remaining (₹)": round(budget - actual, 2),
            "Used %": round(actual / budget * 100, 1) if budget > 0 else 0,
            "Status": status,
        })
    budget_df = pd.DataFrame(rows_list)
    st.dataframe(
        budget_df.style
        .applymap(lambda v: "color: red; font-weight: bold"
                  if isinstance(v, str) and "Over" in v else "", subset=["Status"])
        .format({"Budget (₹)": "₹{:,.0f}", "Actual (₹)": "₹{:,.0f}",
                 "Remaining (₹)": "₹{:,.0f}", "Used %": "{:.1f}%"}),
        use_container_width=True,
    )

    # visual bar
    import matplotlib.pyplot as plt2
    fig, ax = plt2.subplots(figsize=(12, 5))
    x = range(len(budget_df))
    ax.bar([i - 0.2 for i in x], budget_df["Budget (₹)"], width=0.38,
           label="Budget", color="#4CC9F0", alpha=0.8)
    ax.bar([i + 0.2 for i in x], budget_df["Actual (₹)"], width=0.38,
           label="Actual", color="#F72585", alpha=0.8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(budget_df["Category"], rotation=35, ha="right", fontsize=8)
    ax.set_title("Budget vs Actual by Category", fontsize=14, fontweight="bold")
    ax.legend()
    ax.yaxis.set_major_formatter(
        __import__("matplotlib.ticker", fromlist=["FuncFormatter"])
        .FuncFormatter(lambda v, _: f"₹{v:,.0f}")
    )
    plt2.tight_layout()
    st.pyplot(fig); plt2.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: ADD EXPENSE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📥 Add Expense":
    st.markdown('<div class="page-title">📥 Add New Expense</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Log a transaction manually and append to your dataset</div>',
                unsafe_allow_html=True)

    st.info("💡 New entries will be saved to `data/expenses_custom.csv`")

    with st.form("add_expense_form"):
        c1, c2 = st.columns(2)
        date_val = c1.date_input("📅 Date")
        amount_val = c2.number_input("💵 Amount (₹)", min_value=0.01, step=1.0)

        c3, c4 = st.columns(2)
        category_val = c3.selectbox("🏷 Category",
            ["Food & Mess", "Transport", "Education", "Entertainment",
             "Shopping", "Health & Medical", "Subscriptions", "Personal Care",
             "Rent & Housing", "Groceries", "Utilities", "Professional Tools",
             "Marketing", "Investment & Savings", "Miscellaneous"])
        pm_val = c4.selectbox("💳 Payment Method",
            ["UPI", "Cash", "Debit Card", "Credit Card", "Net Banking"])

        c5, c6 = st.columns(2)
        merchant_val = c5.text_input("🏪 Merchant / Description", placeholder="e.g. Zomato")
        tag_val = c6.selectbox("🏷 Tag", ["Essential", "Non-Essential"])

        submitted = st.form_submit_button("✅ Save Expense", type="primary")

    if submitted:
        new_row = {
            "expense_id":     f"CUST{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}",
            "date":           str(date_val),
            "month":          pd.to_datetime(str(date_val)).strftime("%B %Y"),
            "weekday":        pd.to_datetime(str(date_val)).strftime("%A"),
            "year":           date_val.year,
            "month_num":      date_val.month,
            "category":       category_val,
            "subcategory":    merchant_val or category_val,
            "amount":         amount_val,
            "payment_method": pm_val,
            "description":    merchant_val,
            "tag":            tag_val,
            "is_recurring":   False,
            "is_weekend":     date_val.weekday() >= 5,
            "profile":        "Custom",
            "budget_limit":   0,
        }
        custom_path = os.path.join("data", "expenses_custom.csv")
        new_df = pd.DataFrame([new_row])
        if os.path.exists(custom_path):
            existing = pd.read_csv(custom_path)
            new_df = pd.concat([existing, new_df], ignore_index=True)
        new_df.to_csv(custom_path, index=False)
        st.success(f"✅ Expense of ₹{amount_val:,.2f} for '{category_val}' saved!")
        st.balloons()

    # show existing custom entries
    custom_path = os.path.join("data", "expenses_custom.csv")
    if os.path.exists(custom_path):
        st.markdown("---")
        st.markdown("#### 📋 Your Custom Entries")
        cdf = pd.read_csv(custom_path)
        st.dataframe(cdf[["date","category","amount","payment_method","description"]],
                     use_container_width=True)
        st.download_button(
            "⬇️ Download Custom Expenses",
            df_to_csv_bytes(cdf),
            "my_expenses.csv", "text/csv",
        )


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: REPORTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📄 Reports":
    st.markdown('<div class="page-title">📄 Reports</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Generate and download professional reports</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📊 Category Report", "📅 Monthly Report", "📝 Full Summary"])

    with tab1:
        cat_df = category_summary(df)
        st.dataframe(cat_df, use_container_width=True)
        st.download_button("⬇️ Download CSV", df_to_csv_bytes(cat_df),
                           "category_report.csv", "text/csv")

    with tab2:
        monthly_df = monthly_summary(df)
        st.dataframe(monthly_df, use_container_width=True)
        st.download_button("⬇️ Download CSV", df_to_csv_bytes(monthly_df),
                           "monthly_report.csv", "text/csv")

    with tab3:
        if st.button("🔄 Generate Full Summary", type="primary"):
            with st.spinner("Generating report..."):
                report_text = generate_text_report(df, profile_display)
            st.code(report_text, language="text")
            st.download_button(
                "⬇️ Download .txt Report",
                report_text.encode("utf-8"),
                "finance_summary.txt", "text/plain",
            )

    st.markdown("---")
    st.markdown("#### 📸 Download Charts")
    chart_fns = {
        "Category Bar Chart":       plot_category_bar,
        "Monthly Trend":            plot_monthly_trend,
        "Payment Pie Chart":        plot_payment_pie,
        "Daily Trend":              plot_daily_trend,
        "Heatmap":                  plot_monthly_category_heatmap,
        "Needs vs Wants Donut":     plot_essential_donut,
        "Top Merchants":            plot_top_merchants,
        "Weekday Pattern":          plot_weekday_pattern,
    }
    cols_chart = st.columns(4)
    for idx, (name, fn) in enumerate(chart_fns.items()):
        try:
            fig = fn(df, save=False)
            if fig:
                png_bytes = fig_to_bytes(fig)
                cols_chart[idx % 4].download_button(
                    f"⬇️ {name}", png_bytes,
                    f"{name.lower().replace(' ','_')}.png", "image/png",
                )
                plt.close(fig)
        except Exception:
            pass
