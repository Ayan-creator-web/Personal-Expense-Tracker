"""
data_loader.py
──────────────
Handles all CSV loading, schema validation, and type conversion.
Works with both generated synthetic data and user-uploaded CSVs.
"""

import pandas as pd
import numpy as np
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ── Required columns for a valid expense CSV ────────────────────────────────
REQUIRED_COLS = {"date", "amount", "category"}

# ── Accepted date formats ────────────────────────────────────────────────────
DATE_FORMATS = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"]


def _parse_dates(series: pd.Series) -> pd.Series:
    """Try multiple date formats until one works."""
    for fmt in DATE_FORMATS:
        try:
            parsed = pd.to_datetime(series, format=fmt, errors="raise")
            return parsed
        except Exception:
            continue
    # fallback: let pandas infer
    return pd.to_datetime(series, infer_datetime_format=True, errors="coerce")


def load_csv(filepath: str) -> pd.DataFrame:
    """
    Load an expense CSV file with validation.

    Parameters
    ----------
    filepath : path to the .csv file

    Returns
    -------
    pd.DataFrame (validated + date-parsed)

    Raises
    ------
    FileNotFoundError, ValueError
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} rows from '{filepath}'")

    # ── validate required columns ────────────────────────────────────────────
    missing = REQUIRED_COLS - set(df.columns.str.lower())
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    # normalise column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # ── parse date column ────────────────────────────────────────────────────
    df["date"] = _parse_dates(df["date"])
    invalid_dates = df["date"].isna().sum()
    if invalid_dates > 0:
        logger.warning(f"  {invalid_dates} rows had unparseable dates → dropped")
        df = df.dropna(subset=["date"])

    # ── ensure amount is numeric ─────────────────────────────────────────────
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    invalid_amounts = df["amount"].isna().sum()
    if invalid_amounts > 0:
        logger.warning(f"  {invalid_amounts} rows had non-numeric amounts → dropped")
        df = df.dropna(subset=["amount"])

    # ── drop negatives ───────────────────────────────────────────────────────
    neg = (df["amount"] <= 0).sum()
    if neg > 0:
        logger.warning(f"  {neg} rows with zero/negative amounts → dropped")
        df = df[df["amount"] > 0]

    # ── add derived columns if missing ───────────────────────────────────────
    df = _add_derived_columns(df)

    logger.info(f"  ✓ Clean dataset: {len(df)} rows")
    return df.reset_index(drop=True)


def _add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add month, weekday, year etc. if not already present."""
    if "month" not in df.columns:
        df["month"] = df["date"].dt.strftime("%B %Y")
    if "month_num" not in df.columns:
        df["month_num"] = df["date"].dt.month
    if "year" not in df.columns:
        df["year"] = df["date"].dt.year
    if "weekday" not in df.columns:
        df["weekday"] = df["date"].dt.strftime("%A")
    if "is_weekend" not in df.columns:
        df["is_weekend"] = df["date"].dt.weekday >= 5
    if "tag" not in df.columns:
        ESSENTIAL = {
            "food & mess", "rent & housing", "groceries", "utilities",
            "transport", "health & medical", "education",
        }
        df["tag"] = df["category"].str.lower().apply(
            lambda c: "Essential" if c in ESSENTIAL else "Non-Essential"
        )
    if "payment_method" not in df.columns:
        df["payment_method"] = "Unknown"
    if "description" not in df.columns:
        df["description"] = ""
    return df


def load_profile(profile: str, data_dir: str = "data") -> pd.DataFrame:
    """
    Load a specific profile CSV.

    profile : "student" | "employee" | "freelancer" | "all"
    """
    fname = f"expenses_{profile}.csv"
    path  = os.path.join(data_dir, fname)
    if not os.path.exists(path):
        logger.warning(f"Profile CSV not found at {path}. Generating now...")
        from src.data_generator import generate_all_profiles
        generate_all_profiles(data_dir)
    return load_csv(path)


def get_available_profiles(data_dir: str = "data") -> list:
    """Return list of available profile CSVs."""
    if not os.path.exists(data_dir):
        return []
    return [
        f.replace("expenses_", "").replace(".csv", "")
        for f in os.listdir(data_dir)
        if f.startswith("expenses_") and f.endswith(".csv")
    ]
