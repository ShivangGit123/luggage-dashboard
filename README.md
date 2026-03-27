# 🧳 Luggage Brand Intelligence Dashboard

Competitive intelligence dashboard for luggage brands on Amazon India. Scrapes product listings and reviews, runs sentiment analysis, and presents an interactive multi-tab dashboard for decision-makers.

---

## Brands Tracked

- Nasher Miles (Premium)
- American Tourister (Premium)
- Safari (Mid-range)
- VIP (Mid-range)
- Skybags (Value)
- Aristocrat (Value)

---

## Dashboard Features

- Overview KPIs — brands, products, reviews, top sentiment brand
- Brand Comparison — price, discount, rating, sentiment side-by-side
- Sentiment vs Price and Discount — bubble charts showing who wins where
- Brand Scorecard — sortable table with pros, cons, anomaly flags
- Product Drilldown — filter and explore individual products
- Aspect-Level Sentiment — radar chart scoring wheels, zipper, handle, material, durability, size
- Agent Insights — 6 auto-generated non-obvious conclusions from the data

---

## Project Structure
luggage-dashboard/
├── scraper/
│   └── scrape_mock.py
├── analysis/
│   └── sentiment.py
├── data/
│   ├── products.csv
│   ├── reviews.csv
│   └── analyzed.json
├── dashboard/
│   └── app.py
├── requirements.txt
└── README.md

---

## Setup Instructions

1. Clone the repo and enter the folder
2. Create virtual environment: python -m venv venv
3. Activate it — Windows: venv\Scripts\activate
4. Install dependencies: pip install -r requirements.txt
5. Generate data: python scraper/scrape_mock.py
6. Run analysis: python analysis/sentiment.py
7. Launch dashboard: streamlit run dashboard/app.py
8. Open http://localhost:8501 in your browser

---

## Sentiment Methodology

- Engine: VADER (Valence Aware Dictionary and sEntiment Reasoner)
- Score: VADER compound score normalized to 0 to 100 percent
- Aspect extraction: keyword matching across 6 aspects — wheels, zipper, handle, material, durability, size
- Anomaly detection: flags brands where star rating and sentiment score diverge significantly

---

## Data Scope

- Brands: 6
- Products per brand: 12
- Reviews per brand: approximately 700
- Total reviews: 4,200+
- Total products: 72

Note: This submission uses realistically simulated data modelled on Amazon India pricing and review patterns. Real scraping was avoided due to Amazon bot detection and Terms of Service restrictions. The mock data generator uses brand-specific price ranges, sentiment biases, and review patterns derived from manual research.

---

## Tech Stack

- Data generation: Python, NumPy, Pandas
- Sentiment analysis: VADER
- Dashboard: Streamlit
- Charts: Plotly
- Data storage: CSV and JSON

---

## Limitations and Future Improvements

- Real scraping would yield richer and more varied review text
- LLM-based theme extraction would be more nuanced than keyword matching
- Could add time-series tracking to monitor sentiment trends over weeks
- Review trust signals such as duplicate detection not yet implemented
- Could expand to 10+ brands and 100+ products per brand