"""
data_generator.py
─────────────────
Generates realistic synthetic expense data for three user profiles:
  • Student     – tight budget, mostly food / transport / education
  • Employee    – moderate budget, rent / groceries / lifestyle
  • Freelancer  – variable income, mixed professional + personal

Each profile captures real-life patterns:
  • weekend spikes (entertainment, dining out)
  • month-end pressure (EMI, rent, subscriptions)
  • recurring bills (phone, internet, OTT)
  • seasonal purchases (exam stationery, festival shopping)
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

# ── reproducible randomness ──────────────────────────────────────────────────
SEED = 42
np.random.seed(SEED)
random.seed(SEED)


# ── PROFILE CONFIGURATIONS ───────────────────────────────────────────────────

PROFILES = {
    "student": {
        "monthly_budget": 8000,
        "categories": {
            "Food & Mess":        (0.30, 80,  350),
            "Transport":          (0.12, 20,  200),
            "Education":          (0.15, 50,  800),
            "Entertainment":      (0.08, 30,  300),
            "Shopping":           (0.10, 50,  500),
            "Health & Medical":   (0.05, 50,  400),
            "Subscriptions":      (0.07, 149, 299),
            "Personal Care":      (0.05, 50,  250),
            "Miscellaneous":      (0.08, 20,  200),
        },
        "payment_methods": ["UPI", "Cash", "Debit Card"],
        "payment_weights":  [0.60, 0.25, 0.15],
        "merchants": {
            "Food & Mess":      ["College Canteen", "Mess", "Zomato", "Swiggy", "Local Dhaba", "Tea Stall"],
            "Transport":        ["Metro", "Bus", "Ola", "Uber", "Auto"],
            "Education":        ["Amazon Books", "Udemy", "Coursera", "Stationery Shop", "Library Fine"],
            "Entertainment":    ["PVR Cinema", "Netflix", "Spotify", "BookMyShow", "Gaming"],
            "Shopping":         ["Flipkart", "Amazon", "D-Mart", "Reliance Fresh", "Campus Store"],
            "Health & Medical": ["Pharmacy", "Apollo Clinic", "Gym", "Yoga Class"],
            "Subscriptions":    ["Netflix", "Spotify", "YouTube Premium", "Hotstar"],
            "Personal Care":    ["Salon", "BigBazaar", "Nykaa", "Myntra"],
            "Miscellaneous":    ["ATM Withdrawal", "Friend Transfer", "Printing", "Post Office"],
        },
    },
    "employee": {
        "monthly_budget": 35000,
        "categories": {
            "Rent & Housing":     (0.30, 8000, 15000),
            "Groceries":          (0.12, 300,  1500),
            "Food & Dining":      (0.10, 100,  800),
            "Transport":          (0.08, 50,   600),
            "Utilities":          (0.07, 200,  1200),
            "Shopping":           (0.10, 200,  3000),
            "Entertainment":      (0.06, 100,  1000),
            "Health & Medical":   (0.06, 100,  2000),
            "Subscriptions":      (0.05, 149,  999),
            "Personal Care":      (0.03, 100,  500),
            "Investment & Savings":(0.02, 500, 5000),
            "Miscellaneous":      (0.01, 50,   500),
        },
        "payment_methods": ["UPI", "Credit Card", "Debit Card", "Net Banking"],
        "payment_weights":  [0.45, 0.30, 0.15, 0.10],
        "merchants": {
            "Rent & Housing":       ["Landlord", "Society Maintenance", "Property Tax"],
            "Groceries":            ["BigBazaar", "D-Mart", "Blinkit", "Zepto", "Reliance Fresh"],
            "Food & Dining":        ["Zomato", "Swiggy", "Starbucks", "Office Canteen", "Restaurant"],
            "Transport":            ["Ola", "Uber", "Petrol Pump", "Metro Card", "Parking"],
            "Utilities":            ["Electricity Board", "Jio", "Airtel", "BWSSB", "Gas Agency"],
            "Shopping":             ["Amazon", "Flipkart", "Myntra", "Croma", "Decathlon"],
            "Entertainment":        ["PVR", "BookMyShow", "Goa Trip", "Weekend Getaway"],
            "Health & Medical":     ["Apollo", "Medplus", "Cult.fit", "Yoga Studio"],
            "Subscriptions":        ["Netflix", "Prime Video", "Spotify", "Hotstar", "ChatGPT Plus"],
            "Personal Care":        ["Salon", "Spa", "Nykaa", "Grooming"],
            "Investment & Savings": ["SIP - HDFC", "PPF", "NPS", "Gold ETF"],
            "Miscellaneous":        ["Gift", "Donation", "ATM", "Courier"],
        },
    },
    "freelancer": {
        "monthly_budget": 25000,
        "categories": {
            "Rent & Housing":      (0.28, 6000, 12000),
            "Food & Dining":       (0.12, 80,   1000),
            "Professional Tools":  (0.10, 200,  3000),
            "Transport":           (0.06, 50,   500),
            "Marketing":           (0.08, 500,  3000),
            "Shopping":            (0.08, 100,  2000),
            "Health & Medical":    (0.07, 100,  1500),
            "Subscriptions":       (0.08, 149,  1499),
            "Entertainment":       (0.05, 50,   700),
            "Personal Care":       (0.04, 100,  500),
            "Miscellaneous":       (0.04, 50,   500),
        },
        "payment_methods": ["UPI", "Credit Card", "Net Banking", "Cash"],
        "payment_weights":  [0.40, 0.35, 0.20, 0.05],
        "merchants": {
            "Rent & Housing":       ["Landlord", "Co-Working Space", "Society"],
            "Food & Dining":        ["Zomato", "Swiggy", "Cafe Coffee Day", "Local Restaurant"],
            "Professional Tools":   ["Adobe CC", "Figma", "GitHub Pro", "Notion", "Canva Pro"],
            "Transport":            ["Ola", "Uber", "Petrol Pump", "Rapido"],
            "Marketing":            ["Google Ads", "Meta Ads", "Fiverr Promotion", "LinkedIn Premium"],
            "Shopping":             ["Amazon", "Flipkart", "IKEA", "Office Supplies"],
            "Health & Medical":     ["Medplus", "Apollo", "Cult.fit", "Psychiatrist"],
            "Subscriptions":        ["Netflix", "Hotstar", "AWS", "Zoom Pro", "Slack"],
            "Entertainment":        ["BookMyShow", "Spotify", "Trip", "Weekend"],
            "Personal Care":        ["Salon", "Grooming", "Gym"],
            "Miscellaneous":        ["Client Gift", "Courier", "ATM", "Books"],
        },
    },
}

# ── TAGS (essential vs non-essential) ────────────────────────────────────────
ESSENTIAL_CATEGORIES = {
    "Food & Mess", "Rent & Housing", "Groceries", "Utilities",
    "Transport", "Health & Medical", "Education",
}


def _is_recurring(category: str) -> bool:
    """Mark categories that are typically recurring bills."""
    return category in {"Subscriptions", "Rent & Housing", "Utilities"}


def _get_tag(category: str) -> str:
    return "Essential" if category in ESSENTIAL_CATEGORIES else "Non-Essential"


def _add_weekend_spike(date: datetime, base_amount: float) -> float:
    """Increase spending slightly on weekends."""
    if date.weekday() >= 5:  # Saturday=5, Sunday=6
        return base_amount * random.uniform(1.1, 1.5)
    return base_amount


def _add_month_end_pressure(day: int, base_amount: float) -> float:
    """Simulate month-end higher spending (EMI, rent, bulk buys)."""
    if day >= 28:
        return base_amount * random.uniform(1.1, 1.3)
    return base_amount


def generate_profile_data(
    profile_name: str,
    start_date: str = "2024-01-01",
    end_date: str = "2024-12-31",
    target_transactions: int = 400,
) -> pd.DataFrame:
    """
    Generate synthetic expense data for a given profile.

    Parameters
    ----------
    profile_name       : "student" | "employee" | "freelancer"
    start_date         : ISO date string
    end_date           : ISO date string
    target_transactions: approximate number of rows to generate

    Returns
    -------
    pd.DataFrame with all expense fields
    """
    profile = PROFILES[profile_name]
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end   = datetime.strptime(end_date,   "%Y-%m-%d")
    total_days = (end - start).days + 1
    per_day = target_transactions / total_days

    records = []
    date_cursor = start

    categories   = list(profile["categories"].keys())
    cat_weights  = [profile["categories"][c][0] for c in categories]
    cat_weights  = [w / sum(cat_weights) for w in cat_weights]  # normalise

    while date_cursor <= end:
        n_today = max(0, int(np.random.poisson(per_day)))

        for _ in range(n_today):
            category = random.choices(categories, weights=cat_weights, k=1)[0]
            _, low, high = profile["categories"][category]

            # generate amount
            amount = round(random.uniform(low, high), 2)
            amount = _add_weekend_spike(date_cursor, amount)
            amount = _add_month_end_pressure(date_cursor.day, amount)

            # recurring bills: paid once per month on a fixed day
            if _is_recurring(category):
                if date_cursor.day != 1:
                    continue
                amount = round(random.uniform(low, high), 2)

            amount = round(amount, 2)

            payment_method = random.choices(
                profile["payment_methods"],
                weights=profile["payment_weights"],
                k=1,
            )[0]

            merchant_list = profile["merchants"].get(category, ["Unknown"])
            merchant = random.choice(merchant_list)

            records.append({
                "date":           date_cursor.strftime("%Y-%m-%d"),
                "amount":         amount,
                "category":       category,
                "subcategory":    merchant,
                "payment_method": payment_method,
                "description":    f"{merchant} – {category}",
                "month":          date_cursor.strftime("%B %Y"),
                "weekday":        date_cursor.strftime("%A"),
                "month_num":      date_cursor.month,
                "year":           date_cursor.year,
                "is_weekend":     date_cursor.weekday() >= 5,
                "is_recurring":   _is_recurring(category),
                "tag":            _get_tag(category),
                "profile":        profile_name.capitalize(),
                "budget_limit":   round(
                    profile["monthly_budget"]
                    * profile["categories"][category][0],
                    2,
                ),
            })

        date_cursor += timedelta(days=1)

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
    df["expense_id"] = ["EXP{:05d}".format(i + 1) for i in range(len(df))]

    # reorder columns
    cols = [
        "expense_id", "date", "month", "weekday", "year", "month_num",
        "category", "subcategory", "amount", "payment_method",
        "description", "tag", "is_recurring", "is_weekend",
        "profile", "budget_limit",
    ]
    return df[cols]


def generate_all_profiles(output_dir: str = "data") -> dict:
    """
    Generate data for all 3 profiles and save to CSV.

    Returns dict of DataFrames keyed by profile name.
    """
    os.makedirs(output_dir, exist_ok=True)
    all_data = {}

    for profile_name in ["student", "employee", "freelancer"]:
        print(f"  ↳ Generating data for profile: {profile_name.upper()}")
        df = generate_profile_data(profile_name)
        path = os.path.join(output_dir, f"expenses_{profile_name}.csv")
        df.to_csv(path, index=False)
        print(f"    ✓ {len(df)} records saved → {path}")
        all_data[profile_name] = df

    # also create a combined dataset
    combined = pd.concat(all_data.values(), ignore_index=True)
    combined.to_csv(os.path.join(output_dir, "expenses_all.csv"), index=False)
    print(f"  ✓ Combined dataset ({len(combined)} rows) → {output_dir}/expenses_all.csv")

    return all_data


if __name__ == "__main__":
    print("\n🚀 Generating synthetic expense datasets...\n")
    data = generate_all_profiles()
    for name, df in data.items():
        print(f"\n[{name.upper()}] Sample:")
        print(df.head(3).to_string(index=False))
    print("\n✅ Data generation complete.")
