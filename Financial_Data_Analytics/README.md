# Financial Data Analytics System (Python & NumPy)

A data science project that cleans a financial dataset and measures returns, risk and correlation using **Python and NumPy only**. A Python API sends the results to a custom HTML/CSS/JavaScript dashboard.

> **The dataset is sample data for five fictional companies.** It is not live or historical market data, and nothing here is investment advice.

## Objectives
- Load, inspect, validate and clean a CSV dataset with Python and NumPy.
- Calculate price statistics, daily returns, volatility, drawdown and correlations.
- Show every result in a notebook and in a dashboard backed by a real Python API.

## Technologies
| Tool | Role |
|---|---|
| Python 3.9+ | Loading, cleaning, calculations, API |
| NumPy | All numerical work (the only external library) |
| Jupyter Notebook | Step-by-step analysis |
| HTML, CSS, JavaScript | Dashboard and SVG charts (no frameworks, no chart libraries) |
| Vercel | Hosting (static files + Python serverless function) |

## NumPy functions used
`np.array`, `np.mean`, `np.median`, `np.std`, `np.var`, `np.max`, `np.min`, `np.sum`, `np.diff`, `np.percentile`, `np.corrcoef`, `np.argmax`, `np.argmin`, `np.where`, `np.sort`, `np.round`, plus `np.maximum.accumulate`, `np.histogram`, `np.isnan` and `np.argsort`. The website's NumPy section runs each of the first sixteen live through the API.

## Folder structure
```
Financial_Data_Analytics/
├── notebooks/financial_analysis.ipynb   13-section notebook (already executed)
├── src/
│   ├── data_loader.py        read the CSV
│   ├── data_cleaning.py      duplicates, missing values, price checks
│   ├── analysis.py           price statistics, histogram, ranking
│   ├── financial_metrics.py  returns, volatility, drawdown, correlation
│   ├── insights.py           written findings from the numbers
│   └── report.py             combines everything into one result
├── api/analyze.py            Vercel serverless function: GET /api/analyze
├── data/
│   ├── financial_data.csv    sample dataset (451 raw rows)
│   └── generate_sample.py    recreates the sample file
├── assets/images/            put your screenshots here
├── index.html, style.css, script.js
├── main.py                   terminal summary and local web server
├── requirements.txt          numpy
└── vercel.json
```

## Installation
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run the Python code
```bash
python main.py                  # prints cleaning report, metrics table and insights
```

## Open the notebook
```bash
pip install notebook            # only needed to open notebooks
jupyter notebook notebooks/financial_analysis.ipynb
```
Run the cells from top to bottom. The notebook imports the same `src/` modules the API uses.

## Run the website locally
```bash
python main.py serve
```
Open http://localhost:8000. The page calls `/api/analyze`, which runs the Python analysis. Opening `index.html` directly will not work because it needs the API.

## Deploy on Vercel
1. Push the folder to a GitHub repository.
2. Import it at vercel.com/new. No build command or framework preset is needed.
3. Deploy. Vercel installs NumPy from `requirements.txt` and `vercel.json` bundles the `src` and `data` folders with the function.
4. Visit `https://<your-project>.vercel.app/api/analyze` to confirm JSON is returned.

Or with the CLI: `npm i -g vercel`, then `vercel` in this folder.

## Screenshots
Add images to `assets/images/` and link them here:
`![Dashboard](assets/images/dashboard.png)`
