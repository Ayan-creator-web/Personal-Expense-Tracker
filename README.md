# 💰 Personal Expense Tracker with Data Visualization

> **A smart expense intelligence system for students, employees & freelancers**  
> Track · Analyse · Visualise · Act on your spending data.

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red?logo=streamlit)](https://streamlit.io)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-green?logo=pandas)](https://pandas.pydata.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 📌 Product Vision

> "Stop guessing where your money goes. Get a personal finance co-pilot that shows you."

---

## 🎯 Problem Statement

Most people overspend because they have **zero visibility** into their daily habits. Spreadsheets are tedious. Banking apps show transactions but no **insights**. This project bridges that gap — turning raw expense data into an **interactive intelligence layer** that tells you:

- Where your money is going
- What your biggest risks are
- How much you could save
- Whether your financial habits are healthy

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧑 3 User Profiles | Student / Employee / Freelancer with realistic data |
| 📊 8 Charts | Bar, Line, Pie, Heatmap, Donut, Merchant, Weekday, Daily Trend |
| 🎯 Smart Insights | 10+ auto-generated actionable insights |
| 🏥 Financial Health Score | Score 0–100 with grade + action flags |
| 💰 Budget Tracker | Set per-category budgets, visual Budget vs Actual |
| 📥 Add Expense | Manual entry form with CSV persistence |
| ⚡ Anomaly Detection | Z-score based unusual transaction flagging |
| 🐷 Savings Calculator | How much you could save by cutting non-essentials |
| 📄 Reports | Download CSV summaries + full .txt finance report |
| 🔍 Filters | Filter by month, category, payment method in real-time |

---

## 🧱 Tech Stack

- **Python 3.10+**
- **Pandas** – data loading, cleaning, analysis
- **NumPy** – statistical calculations, z-scores
- **Matplotlib + Seaborn** – all 8 chart types
- **Streamlit** – interactive 8-page web dashboard
- **CSV files** – lightweight, portable data storage

---

## 📁 Folder Structure

```
Personal-Expense-Tracker-Visualization/
│
├── app.py                    ← Streamlit dashboard (8 pages)
├── main.py                   ← CLI runner (charts + reports)
├── requirements.txt
├── .gitignore
├── README.md
│
├── data/
│   ├── expenses_student.csv     ← ~400 synthetic transactions
│   ├── expenses_employee.csv
│   ├── expenses_freelancer.csv
│   └── expenses_all.csv         ← combined dataset
│
├── src/
│   ├── __init__.py
│   ├── data_generator.py     ← synthetic data with realistic patterns
│   ├── data_loader.py        ← CSV loading + validation
│   ├── analyzer.py           ← 15+ analysis functions
│   ├── insights.py           ← natural-language insight engine
│   ├── visualizer.py         ← 8 chart functions
│   └── report_generator.py   ← CSV + text report generation
│
├── outputs/
│   ├── charts/               ← saved PNG charts
│   └── reports/              ← saved CSV + TXT reports
│
├── images/                   ← screenshots for README
├── notebooks/                ← Jupyter exploration notebooks
└── docs/                     ← additional documentation
```

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/Personal-Expense-Tracker-Visualization.git
cd Personal-Expense-Tracker-Visualization
```

### 2. Create a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Generate Data + Run CLI Analysis
```bash
# Student profile (default)
python main.py

# Other profiles
python main.py --profile employee
python main.py --profile freelancer
python main.py --profile all

# Use your own CSV
python main.py --csv path/to/your/expenses.csv
```

### 5. Launch the Dashboard
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 📊 Data Schema

Each expense record contains:

| Field | Type | Description |
|---|---|---|
| `expense_id` | str | Unique transaction ID |
| `date` | date | Transaction date |
| `month` | str | e.g. "January 2024" |
| `weekday` | str | Day name |
| `category` | str | e.g. "Food & Mess" |
| `subcategory` | str | Merchant name |
| `amount` | float | Amount in ₹ |
| `payment_method` | str | UPI / Cash / Card etc. |
| `tag` | str | Essential / Non-Essential |
| `is_recurring` | bool | Monthly fixed expense? |
| `is_weekend` | bool | Weekend transaction? |
| `budget_limit` | float | Monthly budget for category |

---

## 📸 Screenshots

> _Add screenshots from outputs/charts/ and Streamlit dashboard here_

| Dashboard Home | Smart Insights | Budget Tracker |
|---|---|---|
| _(screenshot)_ | _(screenshot)_ | _(screenshot)_ |

---

## 🗺 Architecture

```
Raw Expense Data (CSV / Manual Entry)
          │
          ▼
   data_loader.py
   (load, validate, type-cast)
          │
          ▼
   analyzer.py
   (category summary, monthly trends,
    anomaly detection, health score)
          ├──────────────────────────────────┐
          ▼                                  ▼
   visualizer.py                      insights.py
   (8 Matplotlib charts)         (10+ insight sentences)
          │                                  │
          └──────────────┬───────────────────┘
                         ▼
               report_generator.py
               (CSV + TXT reports)
                         │
                         ▼
               app.py (Streamlit)
               8-page interactive dashboard
```

---

## 💡 Sample Insights Generated

- 🏆 **"Food & Mess is your highest spending category at ₹12,450 (31% of total)."**
- 📈 **"Spending in March rose by 18.3% compared to February."**
- ⚡ **"14 unusual transactions detected. Highest: ₹4,200 in Shopping."**
- 🐷 **"By cutting non-essential spending by 20%, you could save ₹6,840/year."**
- 🏥 **"Financial Health Score: 72/100 – B (Good)"**

---

## 🧪 Interview Preparation

### "Tell me about your project."
> "I built a Personal Expense Intelligence System in Python that tracks, analyses and visualises spending patterns for 3 different user profiles. It uses Pandas for data analysis, Matplotlib and Seaborn for 8 types of visualisations, and Streamlit for an 8-page interactive dashboard. The system auto-generates 10+ natural-language insights, a financial health score out of 100, anomaly detection using z-scores, and a savings opportunity calculator. The project demonstrates skills in data engineering, analytics, visualisation, and full-stack product thinking."

### Key Technical Talking Points
- **Modular architecture**: 5 separate modules, each with single responsibility
- **Anomaly detection**: statistical z-score approach per category
- **Financial health scoring**: multi-factor scoring system (essential ratio, MoM variability, anomaly count)
- **Realistic synthetic data**: 3 profiles, 400 transactions each, with weekend spikes and month-end pressure patterns
- **Streamlit dashboard**: 8 pages, real-time filters, file upload, form input, chart downloads

---

## 📅 Day-wise Build Plan

| Day | Task | Commit Message |
|---|---|---|
| Day 1 | Setup + folder structure | `feat: initialise project structure` |
| Day 2 | Data generator (3 profiles) | `feat: add synthetic expense data generator` |
| Day 3 | Data loader + cleaner | `feat: add data loader with validation` |
| Day 4 | Analyzer + insights | `feat: add core analysis engine and insight generator` |
| Day 5 | All 8 charts | `feat: add full visualizer with 8 chart types` |
| Day 6 | Streamlit dashboard | `feat: add 8-page Streamlit dashboard` |
| Day 7 | Reports + polish | `feat: add report generator and README` |

---

## 🔮 Future Improvements

- [ ] Google Sheets integration for live sync
- [ ] Bank statement PDF parser (auto-import transactions)
- [ ] Monthly email report via Gmail API
- [ ] Multi-currency support
- [ ] Goal-based savings tracker
- [ ] Mobile-optimised Streamlit layout

---

## 🎓 Learning Outcomes

- Real-world pandas data manipulation and aggregation
- Multi-type Matplotlib/Seaborn chart creation
- Streamlit multi-page app development
- Statistical anomaly detection (z-scores)
- Modular Python architecture and packaging
- GitHub project documentation best practices

---

## 📄 License

MIT License – free to use, modify, and distribute.

---

<p align="center">
Built with ❤️ by a Python Developer in training · 
<a href="https://github.com/yourusername">GitHub</a>
</p>
