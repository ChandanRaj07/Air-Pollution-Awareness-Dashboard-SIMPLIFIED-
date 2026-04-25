#!/usr/bin/env python3
"""
data_processor.py
AQI Dashboard Data Processor
Cleans and prepares CSV air quality data for the dashboard.
Outputs a processed JSON file consumed by dashboard.js.

Usage: python3 data_processor.py [input_csv] [output_json]
Default: reads air_quality_data.csv, writes dashboard_data.json
"""

import pandas as pd
import json
import sys
import os
from datetime import datetime

# ── AQI category definitions (Indian AQI standard) ──────────────────────────
AQI_CATEGORIES = [
    {"label": "Good",      "min": 0,   "max": 50,  "color": "#34a853"},
    {"label": "Satisfactory", "min": 51, "max": 100, "color": "#8bc34a"},
    {"label": "Moderate", "min": 101, "max": 200, "color": "#fbbc04"},
    {"label": "Poor",     "min": 201, "max": 300, "color": "#ff6d00"},
    {"label": "Very Poor","min": 301, "max": 400, "color": "#d32f2f"},
    {"label": "Severe",   "min": 401, "max": 500, "color": "#6a1b9a"},
]

# Approximate lat/lon for each city in the dataset
CITY_COORDS = {
    "Delhi":     {"lat": 28.6139, "lon": 77.2090},
    "Mumbai":    {"lat": 19.0760, "lon": 72.8777},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Chennai":   {"lat": 13.0827, "lon": 80.2707},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Kolkata":   {"lat": 22.5726, "lon": 88.3639},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714},
    "Lucknow":   {"lat": 26.8467, "lon": 80.9462},
    "Patna":     {"lat": 25.5941, "lon": 85.1376},
}


def get_aqi_category(aqi_value):
    """Return the AQI category dict for a given numeric AQI value."""
    for cat in AQI_CATEGORIES:
        if cat["min"] <= aqi_value <= cat["max"]:
            return cat
    # Clamp above 500
    return AQI_CATEGORIES[-1]


def normalise_columns(df):
    """
    Normalise column names so the rest of the script always sees:
      'City', 'date', 'AQI', 'AQI_Bucket'
    Handles common Kaggle variants like 'Date', 'city', 'aqi', etc.
    Prints a mapping so the user can see what was renamed.
    """
    # Build a lower-case → original lookup
    col_map = {c.lower().strip(): c for c in df.columns}

    renames = {}

    # ── date ──────────────────────────────────────────────────────
    for candidate in ["date", "Date", "DATE", "Timestamp", "timestamp"]:
        if candidate in df.columns:
            renames[candidate] = "date"
            break
    else:
        # Try lower-case lookup
        if "date" in col_map and col_map["date"] != "date":
            renames[col_map["date"]] = "date"

    # ── City ──────────────────────────────────────────────────────
    for candidate in ["City", "city", "CITY", "Station", "station", "Location"]:
        if candidate in df.columns and candidate != "City":
            renames[candidate] = "City"
            break

    # ── AQI ───────────────────────────────────────────────────────
    for candidate in ["AQI", "aqi", "Aqi", "AQI_index"]:
        if candidate in df.columns and candidate != "AQI":
            renames[candidate] = "AQI"
            break

    # ── SO2 (sometimes written SO3 in some datasets) ──────────────
    if "SO2" not in df.columns and "SO3" in df.columns:
        renames["SO3"] = "SO2"

    if renames:
        print(f"      Column renames applied: {renames}")
        df = df.rename(columns=renames)

    return df


def clean_data(df):
    """
    Clean and validate the raw DataFrame:
    - Normalise column names (handles Date vs date, city vs City, etc.)
    - Parse dates
    - Drop rows missing AQI
    - Clamp numeric outliers
    - Fill remaining NaNs with column median
    """
    # ── Step 0: normalise column names ────────────────────────────
    df = normalise_columns(df)

    # ── Confirm required columns exist ────────────────────────────
    for required in ["date", "City", "AQI"]:
        if required not in df.columns:
            available = list(df.columns)
            raise KeyError(
                f"Column '{required}' not found after normalisation.\n"
                f"Available columns: {available}\n"
                f"Please rename the column in your CSV and try again."
            )

    # ── Parse date column ──────────────────────────────────────────
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "AQI"])

    # ── Ensure AQI is numeric ──────────────────────────────────────
    df["AQI"] = pd.to_numeric(df["AQI"], errors="coerce")
    df = df.dropna(subset=["AQI"])
    df["AQI"] = df["AQI"].clip(0, 999)

    # ── Numeric pollutant columns ──────────────────────────────────
    pollutant_cols = ["PM2.5","PM10","NO","NO2","NOx","NH3","CO","SO2","O3",
                      "Benzene","Toluene","Xylene"]
    for col in pollutant_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())

    # ── Sort by city then date ─────────────────────────────────────
    df = df.sort_values(["City", "date"]).reset_index(drop=True)
    return df


def build_city_summaries(df):
    """
    For the map markers: latest AQI per city + yearly averages.
    """
    summaries = []
    for city, grp in df.groupby("City"):
        latest = grp.iloc[-1]
        aqi_val = float(latest["AQI"])
        cat = get_aqi_category(aqi_val)

        # Yearly averages
        grp["year"] = grp["date"].dt.year
        yearly = (
            grp.groupby("year")["AQI"]
            .mean()
            .round(1)
            .reset_index()
            .rename(columns={"AQI": "avg_aqi"})
        )

        coords = CITY_COORDS.get(city, {"lat": 20.5, "lon": 78.9})

        summaries.append({
            "city": city,
            "lat": coords["lat"],
            "lon": coords["lon"],
            "latest_aqi": round(aqi_val, 1),
            "latest_date": latest["date"].strftime("%Y-%m-%d"),
            "category": cat["label"],
            "color": cat["color"],
            "yearly_avg": yearly.to_dict(orient="records"),
        })
    return summaries


def build_trend_series(df):
    """
    Monthly averages of AQI per city — drives the line chart.
    """
    df["month"] = df["date"].dt.to_period("M")
    trend = {}
    for city, grp in df.groupby("City"):
        monthly = (
            grp.groupby("month")["AQI"]
            .mean()
            .round(1)
            .reset_index()
        )
        monthly["month"] = monthly["month"].astype(str)
        trend[city] = monthly.to_dict(orient="records")
    return trend


def build_pollutant_breakdown(df):
    """
    Average of each pollutant per city (for tooltip / detail panel).
    """
    pollutant_cols = ["PM2.5","PM10","NO","NO2","NOx","NH3","CO","SO2","O3",
                      "Benzene","Toluene","Xylene"]
    existing = [c for c in pollutant_cols if c in df.columns]
    breakdown = {}
    for city, grp in df.groupby("City"):
        breakdown[city] = {
            col: round(float(grp[col].mean()), 2)
            for col in existing
        }
    return breakdown


def process(input_path, output_path):
    print(f"[1/4] Reading {input_path} …")
    df = pd.read_csv(input_path)
    print(f"      Loaded {len(df):,} rows, {len(df.columns)} columns.")

    print("[2/4] Cleaning data …")
    df = clean_data(df)
    print(f"      {len(df):,} rows after cleaning.")

    print("[3/4] Building summaries …")
    city_summaries  = build_city_summaries(df)
    trend_series    = build_trend_series(df)
    pollutant_breakdown = build_pollutant_breakdown(df)

    output = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "cities": city_summaries,
        "trends": trend_series,
        "pollutants": pollutant_breakdown,
        "aqi_categories": AQI_CATEGORIES,
    }

    print(f"[4/4] Writing {output_path} …")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"\n✅ Done! {len(city_summaries)} cities processed.")
    print(f"   Output → {output_path}")


if __name__ == "__main__":
    input_csv  = sys.argv[1] if len(sys.argv) > 1 else "air_quality_data.csv"
    output_json = sys.argv[2] if len(sys.argv) > 2 else "dashboard_data.json"

    if not os.path.exists(input_csv):
        print(f"❌ File not found: {input_csv}")
        sys.exit(1)

    process(input_csv, output_json)
