# 🇨🇦 CA YouTube Trending — Data Analysis Project

> **Student Project** | MCA 1st Year | St. Aloysius College  
> **Submitted by:** Dhanyashree &nbsp;·&nbsp; Roll No: 26250132 &nbsp;·&nbsp; Date: 19/12/2026

---

## 📌 Project Overview

This project performs a comprehensive data analysis on the **Canada YouTube Trending Videos** dataset sourced from Kaggle. It identifies popular content, understands viewer engagement patterns, and discovers what makes a video trend on YouTube.

The entire analysis pipeline — data loading, cleaning, statistics, distribution, and correlation — is written in **Python**. Results are presented as a **single self-contained HTML dashboard** with a 3-panel dark-themed layout.

---

## 🎯 Objectives

- Identify which **categories and channels** dominate the Canadian trending page
- Understand **viewer engagement** (views, likes, dislikes, comments)
- Analyse **distribution** of key metrics and their skewness
- Measure **correlation** between columns — how one metric affects another
- Track **trending activity over time** (Nov 2017 – Jun 2018)
- Determine **publish-to-trending lag** — how quickly videos reach trending

---

## 📂 Project Structure

```
IBM PROJECT/
│
├── CAvideos.csv                    # Raw dataset (Canada YouTube Trending)
│
├── analysis.py                     # Core analysis: cleaning, stats, 8 charts
├── cleaning_and_distribution.py    # Data quality audit + distribution charts
├── correlation_prep.py             # Correlation matrices + scatter charts
├── build_report.py                 # Assembles all outputs into HTML dashboard
├── explore.py                      # Exploratory data profiling script
│
├── CA_YouTube_Analysis_Report.html # ★ Final interactive dashboard (open this)
│
└── output/                         # All generated charts and JSON reports
    ├── stats.json
    ├── cleaning_report.json
    ├── correlation_report.json
    ├── correlation_matrix_pearson.csv
    ├── correlation_matrix_spearman.csv
    ├── chart_*.png                 # 8 core analysis charts
    ├── dist_*.png                  # Distribution charts (histograms + box plots)
    └── corr_*.png                  # Correlation charts (heatmaps + scatter plots)
```

---

## 📊 Dataset

| Property | Detail |
|---|---|
| **Name** | YouTube Trending Video Statistics |
| **Source** | [Kaggle — datasnaek/youtube-new](https://www.kaggle.com/datasets/datasnaek/youtube-new) |
| **Country** | 🇨🇦 Canada |
| **Licence** | CC0 1.0 — Public Domain |
| **Period** | November 2017 – June 2018 |
| **Rows** | 40,881 trending appearances |
| **Columns** | 16 |
| **Unique Videos** | 24,427 |
| **Unique Channels** | 5,076 |

**Granularity:** One row = one video on one trending date. The same video appears on multiple rows if it trended for several days.

**Key Columns:**

| Column | Type | Description |
|---|---|---|
| `video_id` | ID | YouTube's unique 11-character video identifier |
| `trending_date` | Date | Date the video appeared on CA Trending (YY.DD.MM) |
| `title` | Text | Video title as shown on YouTube |
| `channel_title` | Text | Name of the uploading channel |
| `category_id` | Category | Numeric YouTube category code (10=Music, 24=Entertainment…) |
| `publish_time` | Datetime | UTC timestamp when the video was first published |
| `views` | Numeric | Cumulative view count on the trending date |
| `likes` | Numeric | Cumulative likes on the trending date |
| `dislikes` | Numeric | Cumulative dislikes on the trending date |
| `comment_count` | Numeric | Total comments at time of scraping |
| `comments_disabled` | Boolean | True if comments were turned off |
| `ratings_disabled` | Boolean | True if likes/dislikes were disabled |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| **Python 3.11** | All data analysis and chart generation |
| **pandas** | Data loading, cleaning, transformation |
| **NumPy** | Numerical operations and log-scaling |
| **Matplotlib** | Chart generation (histograms, bar charts, scatter plots) |
| **Seaborn** | Heatmaps, pair plots, distribution charts |
| **HTML / CSS** | Final dashboard presentation (no frameworks) |

---

## 🚀 How to Run

### Prerequisites

Install required Python libraries:
```bash
pip install pandas numpy matplotlib seaborn
```

### Steps

Run the scripts **in order**:

```bash
# Step 1 — Core analysis (stats + 8 main charts)
python analysis.py

# Step 2 — Data cleaning audit + distribution charts
python cleaning_and_distribution.py

# Step 3 — Correlation analysis (heatmaps, scatter, pairplot)
python correlation_prep.py

# Step 4 — Build the HTML report
python build_report.py
```

Then open **`CA_YouTube_Analysis_Report.html`** in any browser.

> ⚠️ All 4 scripts must be run before `build_report.py` — it reads the PNG charts and JSON files from the `output/` folder.

---

## 📋 Dashboard Sections

The final HTML dashboard contains **11 sections** navigable from the left panel:

| # | Section | What it shows |
|---|---|---|
| 1 | 🗂️ **About Data** | Dataset source, licence, schema, colour-coded data table |
| 2 | 📊 **Dataset Overview** | KPI cards — total records, unique videos, channels, avg views |
| 3 | 🎭 **Content Analysis** | Top 10 categories and channels by trending count / views |
| 4 | 📅 **Trending Over Time** | Daily trending video count across the 7-month period |
| 5 | ❤️ **Views & Engagement** | Views distribution and like rate by category |
| 6 | 🔥 **Category Heatmap** | Multi-metric engagement heatmap across all categories |
| 7 | 🏆 **Top 10 Videos** | Most-viewed trending videos ranked by view count |
| 8 | 🧹 **Data Cleaning** | Before/after quality audit table — 13 checks performed |
| 9 | 🔗 **Data Correlation** | Spearman + Pearson matrices, scatter plots, pairplot |
| 10 | 🗃️ **Statistical Summary** | Full numerical statistics table |
| 11 | 💡 **Key Insights** | 4 insight cards summarising major findings |

---

## 🔍 Key Findings

### Data Quality
- ✅ **Zero negative values** across all numeric columns
- ✅ **Zero duplicate rows**
- ⚠️ **1,296 missing descriptions** (3.2%) — retained, no analysis depends on them
- ⚠️ Boolean columns stored as strings → standardised to Python `bool`

### Content
- 🎭 **Entertainment** is the #1 trending category (33% of appearances)
- 📺 **T-Series** leads all channels by total view volume
- 🏆 **YouTube Rewind 2017** is the most-viewed video at 137.8M views

### Distribution
- 📊 All engagement metrics are **heavily right-skewed**
- Mean views (836K) is **2.9× the median** (288K) — a few viral hits dominate
- Most trending videos sit between **100K and 2M views**

### Correlation (Spearman ρ vs Views)
| Column | ρ | Strength |
|---|---|---|
| Dislikes | +0.864 | 🟢 Strong — high visibility = polarising |
| Likes | +0.796 | 🟢 Strong — more views → more likes |
| Comments | +0.726 | 🟢 Strong — popular videos drive discussion |
| Days to Trend | +0.531 | 🟡 Moderate — longer trending = more views |
| Like Rate | +0.091 | ⚪ Weak — high views ≠ high like % |
| Engagement % | +0.052 | ⚪ Weak — volume and quality are independent |

---

## 📸 Dashboard Preview

> Open `CA_YouTube_Analysis_Report.html` in a browser to see the full interactive 3-panel dashboard.

**Layout:**
```
┌─────────────────────────────────────────────────────────────────────┐
│  🇨🇦 CA YouTube Trending  ·  Top Bar                               │
├──────────────┬───────────────────────────────┬──────────────────────┤
│  LEFT 20%    │       CENTER 60%              │  RIGHT 20%           │
│  Navigation  │  Analysis sections + charts   │  Student Details     │
│  Progress    │  (scrollable)                 │  Project Details     │
│  bar         │                               │  Data Quality        │
└──────────────┴───────────────────────────────┴──────────────────────┘
```

---

## 📁 Output Files

| File | Description |
|---|---|
| `output/stats.json` | Core KPI statistics |
| `output/cleaning_report.json` | Data quality audit results |
| `output/correlation_report.json` | Spearman/Pearson correlation values |
| `output/correlation_matrix_pearson.csv` | Full Pearson correlation matrix |
| `output/correlation_matrix_spearman.csv` | Full Spearman correlation matrix |
| `output/chart_*.png` | 8 core analysis charts |
| `output/dist_*.png` | Distribution charts (histograms + box plots) |
| `output/corr_*.png` | Correlation charts (heatmaps, scatter, pairplot) |

---

## 👩‍💻 Author

| Field | Detail |
|---|---|
| **Name** | Dhanyashree |
| **Roll No** | 26250132 |
| **Branch** | MCA |
| **Year** | 1st Year |
| **College** | St. Aloysius College |
| **Date** | 19/12/2026 |

---

## 📄 Licence

This project is for **academic purposes only**.  
The dataset is sourced from Kaggle under the **CC0 1.0 Public Domain** licence — free to use, share, and modify without restriction.

---

*Made with Python · pandas · matplotlib · seaborn · IBM Bob*
