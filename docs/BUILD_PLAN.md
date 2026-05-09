# 📅 Day-wise Proof Building Strategy

## The Goal
By Day 7, you will have a complete, polished GitHub project that proves:
- Python programming skills
- Data analysis ability  
- Visualisation expertise
- Product thinking
- Software engineering maturity

---

## Day 1: Setup & Structure
**What to do:**
1. Install Python 3.10+, VS Code, Git
2. Create virtual environment: `python -m venv venv`
3. Install libraries: `pip install -r requirements.txt`
4. Create the full folder structure manually

**What to commit:**
```
data/           (empty)
src/__init__.py (empty)
outputs/        (empty)
requirements.txt
.gitignore
README.md       (just the title section)
```

**Commit message:** `feat: initialise project structure with requirements and gitignore`

**Screenshot to save:** Project folder open in VS Code

---

## Day 2: Synthetic Data Generation
**What to do:**
1. Copy `src/data_generator.py` into your project
2. Run: `python -c "from src.data_generator import generate_all_profiles; generate_all_profiles()"`
3. Verify 3 CSV files appear in `data/`

**What to commit:**
```
src/data_generator.py
data/expenses_student.csv
data/expenses_employee.csv
data/expenses_freelancer.csv
data/expenses_all.csv
```

**Commit message:** `feat: add synthetic expense data generator with 3 user profiles`

**Screenshot to save:** CSV open in Excel/VS Code showing first 10 rows with all 16 columns

---

## Day 3: Data Loading & Analysis Engine
**What to do:**
1. Copy `src/data_loader.py` and `src/analyzer.py`
2. Test in terminal:
   ```python
   from src.data_loader import load_profile
   from src.analyzer import category_summary, financial_health_score
   df = load_profile('student')
   print(category_summary(df))
   print(financial_health_score(df))
   ```

**What to commit:**
```
src/data_loader.py
src/analyzer.py
```

**Commit message:** `feat: add data loader with validation and 15-function analysis engine`

**Screenshot to save:** Terminal showing category summary output

---

## Day 4: Insights Engine
**What to do:**
1. Copy `src/insights.py`
2. Test: `from src.insights import generate_insights; [print(i['title']) for i in generate_insights(df)]`

**What to commit:**
```
src/insights.py
```

**Commit message:** `feat: add smart insights engine with anomaly detection and health scoring`

**Screenshot to save:** Terminal showing all 10 insight titles

---

## Day 5: Visualisations
**What to do:**
1. Copy `src/visualizer.py`
2. Run: `from src.visualizer import generate_all_charts; generate_all_charts(df)`
3. Verify 8 PNG files saved in `outputs/charts/`

**What to commit:**
```
src/visualizer.py
outputs/charts/01_category_bar.png
outputs/charts/02_monthly_trend.png
outputs/charts/03_payment_pie.png
outputs/charts/04_daily_trend.png
outputs/charts/05_heatmap.png
outputs/charts/06_essential_donut.png
outputs/charts/07_top_merchants.png
outputs/charts/08_weekday_pattern.png
```

**Commit message:** `feat: add 8-chart visualizer with category, trend, heatmap and anomaly charts`

**Screenshot to save:** All 8 charts open as PNG files

---

## Day 6: Dashboard
**What to do:**
1. Copy `src/report_generator.py` and `app.py`
2. Run: `streamlit run app.py`
3. Navigate all 8 pages, take screenshots

**What to commit:**
```
src/report_generator.py
app.py
images/screenshot_home.png
images/screenshot_insights.png
images/screenshot_budget.png
```

**Commit message:** `feat: add 8-page Streamlit dashboard with real-time filters and budget tracker`

**Screenshot to save:** Dashboard Home page, Smart Insights page, Budget Tracker page

---

## Day 7: CLI, Polish, Documentation
**What to do:**
1. Copy `main.py`
2. Run: `python main.py --profile all`
3. Update README with screenshots
4. Copy `docs/INTERVIEW_PREP.md`
5. Final push

**What to commit:**
```
main.py
docs/INTERVIEW_PREP.md
README.md (with screenshots filled in)
```

**Commit message:** `docs: add complete README, CLI runner, and interview preparation guide`

---

## GitHub Repository Setup

### Best Repo Name:
`Personal-Expense-Tracker-Visualization`

### Description:
> "A smart Python expense intelligence system with 8-page Streamlit dashboard, 
> anomaly detection, financial health scoring, and 10+ auto insights. 
> 3 user profiles: Student | Employee | Freelancer."

### Topics / Tags:
```
python  pandas  data-visualization  streamlit  expense-tracker  
data-analysis  matplotlib  seaborn  personal-finance  portfolio-project
```

### Initial Setup Commands:
```bash
git init
git add .
git commit -m "feat: initialise project structure"
git branch -M main
git remote add origin https://github.com/yourusername/Personal-Expense-Tracker-Visualization.git
git push -u origin main
```

---

## What to Put in GitHub Profile README
> **Featured Project: Personal Expense Tracker**  
> Python · Pandas · Streamlit · Matplotlib  
> [→ View Project](link)  
> Smart expense analytics with anomaly detection and financial health scoring.
