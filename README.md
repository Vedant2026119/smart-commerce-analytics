# 📊 Smart-Commerce Revenue, Retention & Data Quality Engine

An end-to-end Business Intelligence and Data Analytics pipeline built to transform raw, noisy e-commerce transaction logs (40,000+ records) into actionable revenue recovery and customer retention strategies.

## 🏗️ Architecture & Pipeline
1. **Automated Data Quality Audit (`src/clean_data.py`):** Profiles missing values, mixed data types, and malformed categorical noise (e.g., `Cl!oth`, `""""Delivered""""`, `Undelivered;;`), outputting `docs/data_quality_report.csv` and a standardized dataset.
2. **Customer & Revenue Analytics (`src/analyze_insights.py`):** Computes executive KPIs, RFM (Recency, Frequency, Monetary) customer segments, Pareto product revenue concentration, and logistics leakage metrics.
3. **Interactive BI Dashboard (`dashboard/app.py`):** A dark-mode Streamlit + Plotly web app with dynamic region/status filtering and dedicated audit tabs.

## 💡 Key Business Findings
* **₹38.94 Cr Revenue Leakage:** Over 66% of orders face delivery failures/delays (16.8-day average turnaround), creating massive recoverable revenue.
* **73% Revenue Concentration:** *Champions* and *Loyal Customers* drive ₹61.26 Cr of total ₹83.78 Cr revenue, while **4,815 At-Risk High-Value users** hold ₹15.75 Cr in potential churn.
* **Top Growth Drivers:** Mobile Phones (₹5.14 Cr), Clothing (₹3.55 Cr), and Laptops (₹3.08 Cr) lead category performance.

## 🚀 Run Locally
```bash
pip install -r requirements.txt
python src/clean_data.py
python src/analyze_insights.py
streamlit run dashboard/app.py
```
