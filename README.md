# 🌫️ AQI Dashboard — Air Pollution Awareness
### India · 26 Cities · 2015–2020

A fully **static, responsive, single-file** web dashboard that visualises real Indian city air quality data from the CPCB monitoring network. No backend server, no API keys, no build step — just one HTML file in a browser.

![AQI Categories](https://img.shields.io/badge/Cities-26-blue) ![Data](https://img.shields.io/badge/Data%20Points-24%2C850-green) ![Period](https://img.shields.io/badge/Period-2015–2020-orange) ![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Using Your Own Data](#-using-your-own-data)
- [Dashboard Components](#-dashboard-components)
- [AQI Categories](#-aqi-categories-cpcb-india-standard)
- [Cities Covered](#-cities-covered)
- [Tech Stack](#-tech-stack)
- [Dependencies](#-dependencies)
- [Browser Compatibility](#-browser-compatibility)
- [Adding New Cities](#️-adding-new-cities)
- [Data Source](#-data-source)
- [Troubleshooting](#-troubleshooting)

---

## 🔍 Overview

This dashboard bridges the gap between raw government air quality data and meaningful public understanding. It presents AQI trends, pollutant breakdowns, and health guidance in a visually accessible format for the general public.

Key design principles:
- **Single file** — all data, styles, and logic are embedded in `index.html` (~87 KB)
- **No dependencies to install** — libraries loaded from CDN, fonts from Google
- **Works offline** after first load (map tiles cached by the browser)
- **Mobile + desktop responsive** — tested across all screen sizes

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗺️ **Interactive Map** | 26 city markers colour-coded by AQI with pulsing animation; click any marker for pollutant details |
| 🌡️ **AQI Gauge** | Semi-circle canvas dial showing current AQI with colour-coded needle and category badge |
| 📈 **Trend Chart** | Monthly average AQI from 2015–2020, selectable per city, with AQI threshold lines |
| 🧪 **Pollutant Cards** | 12 pollutants per city (PM2.5, PM10, NO₂, O₃, CO, SO₂, etc.) with contextual tooltips |
| 🏥 **Health Guide** | All 6 AQI categories with health concerns and plain-language precautions |
| 🔽 **City Selector** | Dropdown synced with map — switching cities animates the map to that location |

---

## 📁 Project Structure

```
aqi-dashboard/
│
├── index.html              ← Self-contained dashboard (open this in browser)
├── styles.css              ← Responsive stylesheet — dark-sky theme
├── dashboard.js            ← Chart.js, Leaflet map, canvas gauge, interactivity
│
├── data_processor.py       ← Python script: cleans CSV → dashboard_data.json
├── city_day.csv            ← Raw data from Kaggle (29,531 rows)
├── dashboard_data.json     ← Processed JSON (auto-embedded into index.html)
│
└── README.md               ← This file
```

> **Note:** `index.html` already has all data baked in. You only need `data_processor.py` if you want to update the data with a new CSV.

---

## 🚀 Quick Start

### Step 1 — Download the files

Download all files and keep them in **one folder** (e.g., `aqi-dashboard` on your Desktop).

### Step 2 — Start a local server

Open **Terminal** (Mac/Linux) or **Command Prompt** (Windows), navigate to your folder, and run:

```bash
cd path/to/aqi-dashboard
python3 -m http.server 8080
```

You should see:
```
Serving HTTP on :: port 8080 (http://[::]:8080/) ...
```

### Step 3 — Open the dashboard

Open your browser and go to:
```
http://localhost:8080
```

### Step 4 — Stop the server

Press `Ctrl + C` in the terminal.

> **Why not just double-click index.html?**
> Browsers block local `fetch()` requests from `file://` URLs for security reasons. The local server bypasses this. Alternatively, dragging `index.html` directly into a browser also works — all data is embedded, so no fetch is needed.

---

## 🐍 Using Your Own Data

### 1. Install the dependency

```bash
pip install pandas
```

### 2. Prepare your CSV

The processor auto-detects common column name variants (e.g., `Date` vs `date`), but your CSV should contain these columns:

| Column | Type | Description |
|--------|------|-------------|
| `City` | string | City name |
| `date` or `Date` | string | Date (YYYY-MM-DD format) |
| `PM2.5` | float | Fine particulate matter (µg/m³) |
| `PM10` | float | Coarse particulate matter (µg/m³) |
| `NO` | float | Nitric oxide (µg/m³) |
| `NO2` | float | Nitrogen dioxide (µg/m³) |
| `NOx` | float | Nitrogen oxides (µg/m³) |
| `NH3` | float | Ammonia (µg/m³) |
| `CO` | float | Carbon monoxide (mg/m³) |
| `SO2` | float | Sulphur dioxide (µg/m³) |
| `O3` | float | Ozone (µg/m³) |
| `Benzene` | float | Benzene (µg/m³) |
| `Toluene` | float | Toluene (µg/m³) |
| `Xylene` | float | Xylene (µg/m³) |
| `AQI` | float | Air Quality Index value |
| `AQI_Bucket` | string | Category (Good / Moderate / etc.) |

### 3. Run the processor

```bash
python3 data_processor.py city_day.csv dashboard_data.json
```

Expected output:
```
[1/4] Reading city_day.csv …
      Loaded 29,531 rows, 16 columns.
[2/4] Cleaning data …
      Column renames applied: {'Date': 'date'}
      24,850 rows after cleaning.
[3/4] Building summaries …
[4/4] Writing dashboard_data.json …

✅ Done! 26 cities processed.
```

### 4. Embed the new data into index.html

After generating a fresh `dashboard_data.json`, run this Python script to embed it:

```python
import json

with open('dashboard_data.json') as f:
    data = json.load(f)

# Month alignment — ensures all cities share the same x-axis
all_months = sorted(set(t['month'] for v in data['trends'].values() for t in v))
for city, trend in data['trends'].items():
    m = {t['month']: t['AQI'] for t in trend}
    data['trends'][city] = [{'month': mo, 'AQI': m.get(mo)} for mo in all_months]
data['all_months'] = all_months

new_data = json.dumps(data, separators=(',', ':'))

with open('index.html') as f:
    html = f.read()

start = html.index('const DB=') + len('const DB=')
end = html.index(';\nconst AQI_META=')
html = html[:start] + new_data + html[end:]

with open('index.html', 'w') as f:
    f.write(html)
print("Done! index.html updated.")
```

### 5. Hard refresh the browser

Press `Ctrl + Shift + R` (or `Cmd + Shift + R` on Mac).

---

## 📊 Dashboard Components

### 🗺️ Interactive Map
- Dark CartoDB base map centred on India
- 26 city markers, each coloured by their latest AQI category
- Pulsing ring animation on each marker
- Click any marker → popup with PM2.5, PM10, NO₂, O₃ values
- Selecting a city from the dropdown → smooth flyTo animation

### 🌡️ AQI Gauge
- HTML5 Canvas semi-circle dial (no external library)
- 5-segment background scale in muted AQI category colours
- Solid coloured arc up to the current AQI value
- Displays: numeric AQI, unit, category badge, and date

### 📈 Trend Chart
- Chart.js line chart with unified 67-month x-axis (Jan 2015 – Jul 2020)
- Cities with partial monitoring coverage show gaps (`spanGaps: true`)
- Dashed horizontal threshold lines at AQI 50, 100, 200, 300, 400
- Toggle cities via the legend; hover for exact monthly values

### 🧪 Pollutant Cards
- 12 pollutants in a responsive CSS grid
- Each card: name · city average · measurement unit
- Hover tooltip explains the pollutant's source and health impact

### 🏥 Health Guide
Scrollable reference panel covering all 6 AQI categories with colour-coded ranges, health concern descriptions, and plain-language recommended precautions.

---

## 🎨 AQI Categories (CPCB India Standard)

| Range | Category | Health Implication | Precaution |
|-------|----------|--------------------|------------|
| 0–50 | 🟢 **Good** | Minimal impact | No action needed |
| 51–100 | 🟩 **Satisfactory** | Minor discomfort for sensitive people | Sensitive groups limit exertion |
| 101–200 | 🟡 **Moderate** | Discomfort for asthma / heart patients | At-risk groups reduce outdoor activity |
| 201–300 | 🟠 **Poor** | Discomfort for most on prolonged exposure | Avoid long outdoor activity; use N95 mask |
| 301–400 | 🔴 **Very Poor** | Respiratory illness on prolonged exposure | Avoid outdoors; keep windows closed |
| 401+ | 🟣 **Severe** | Serious effects even for healthy people | Stay indoors; seek medical help if breathless |

---

## 🏙️ Cities Covered

| | | | |
|---|---|---|---|
| Ahmedabad | Aizawl | Amaravati | Amritsar |
| Bengaluru | Bhopal | Brajrajnagar | Chandigarh |
| Chennai | Coimbatore | Delhi | Ernakulam |
| Gurugram | Guwahati | Hyderabad | Jaipur |
| Jorapokhar | Kochi | Kolkata | Lucknow |
| Mumbai | Patna | Shillong | Talcher |
| Thiruvananthapuram | Visakhapatnam | | |

---

## 🛠️ Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Data processing | Python + pandas | 3.x / 2.x |
| Interactive map | Leaflet.js + CartoDB tiles | 1.9.4 |
| Charts | Chart.js | 4.4.1 |
| Frontend | HTML5 / CSS3 / Vanilla JS | ES6+ |
| Typography | Space Mono + DM Sans | Google Fonts |
| Deployment | Static file / Python http.server | — |

---

## 📦 Dependencies

All frontend dependencies load from CDN — nothing to install.

| Library | Version | Source |
|---------|---------|--------|
| Leaflet.js | 1.9.4 | cdnjs.cloudflare.com |
| Chart.js | 4.4.1 | cdnjs.cloudflare.com |
| CartoDB Dark Matter tiles | — | basemaps.cartocdn.com |
| Space Mono (font) | — | fonts.googleapis.com |
| DM Sans (font) | — | fonts.googleapis.com |

**Python (data processing only):**
```bash
pip install pandas
```

---

## 🌐 Browser Compatibility

| Browser | Minimum Version |
|---------|----------------|
| Chrome | 120+ |
| Firefox | 121+ |
| Safari | 17+ |
| Edge | 120+ |

---

## 🗺️ Adding New Cities

Open `data_processor.py` and add the city's coordinates to `CITY_COORDS`:

```python
CITY_COORDS = {
    # ... existing cities ...
    "YourCity": {"lat": 00.0000, "lon": 00.0000},
}
```

Find coordinates at [latlong.net](https://www.latlong.net) or right-click any location on [Google Maps](https://maps.google.com).

Then rerun the processor and embed the new data using the embed script in [Using Your Own Data](#-using-your-own-data).

---

## 📝 Data Source

| Attribute | Detail |
|-----------|--------|
| Dataset | [India Air Quality Data — Kaggle](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) |
| Original source | Central Pollution Control Board (CPCB), India |
| Raw rows | 29,531 daily readings |
| After cleaning | 24,850 rows |
| Cities | 26 |
| Period | January 2015 – July 2020 |
| AQI Standard | CPCB India (6 categories, 0–500+) |

---

## 🔧 Troubleshooting

**Black screen / dashboard not loading**
> All data is embedded in `index.html` — no external files are needed. Try a hard refresh: `Ctrl + Shift + R`.

**Map tiles not showing**
> Map tiles require an internet connection on first load. After that they are cached by the browser.

**`KeyError: 'date'` when running data_processor.py**
> Your CSV uses `Date` (capital D). The updated processor handles this automatically — make sure you have the latest version of `data_processor.py`.

**`Port already in use` error**
> Try a different port:
> ```bash
> python3 -m http.server 8081
> ```
> Then open `http://localhost:8081`.

**Chart lines overlapping / misaligned**
> Run the embed script in [Using Your Own Data](#-using-your-own-data) to regenerate `index.html` with the corrected month-aligned data.

**City missing from map**
> The city's coordinates are not in `CITY_COORDS` in `data_processor.py`. See [Adding New Cities](#️-adding-new-cities) above.

---

## 📄 License

Released under the [MIT License](https://opensource.org/licenses/MIT) — free to use, modify, and distribute with attribution.

---

<p align="center">Built with Python · Leaflet.js · Chart.js &nbsp;|&nbsp; Data: CPCB India via Kaggle &nbsp;|&nbsp; AQI Standard: CPCB India</p>
