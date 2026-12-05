# Netflix Movies and TV Shows: Exploratory Data Analysis

A portfolio-ready exploratory data analysis project using the Netflix titles catalog. It cleans common data-quality issues, summarizes the catalog, and saves reproducible charts.

## Dataset

The project does not include the dataset. Download `netflix_titles.csv` from the [Kaggle Netflix Movies and TV Shows dataset](https://www.kaggle.com/datasets/shivamb/netflix-shows) and place it in the project root or `data/`. Kaggle access may require an account and acceptance of the dataset terms. Check the dataset page for current license and usage terms before redistributing data or derived assets.

The loader also searches common locations including `data/netflix_titles.csv`, `data/netflix_titles (1).csv`, `netflix_titles.csv`, `netflix_titles (1).csv`, `archive/netflix_titles.csv`, and `dataset/netflix_titles.csv`. You can set `NETFLIX_DATA_PATH` to any CSV path.

## Setup

Python 3.9 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

From the project root:

```bash
python analyze_netflix.py
```

Or open `notebooks/netflix_analysis.ipynb` in Jupyter and run all cells. The analysis writes charts to `images/` and a cleaned copy to `data/cleaned_netflix_titles.csv` (the cleaned dataset is ignored by Git).

If the CSV is elsewhere:

```bash
# Windows PowerShell
$env:NETFLIX_DATA_PATH = 'C:\\path\\to\\netflix_titles.csv'
python analyze_netflix.py
```

## Analysis included

- Validates required columns and normalizes column names
- Trims text, standardizes categorical values, parses dates and durations
- Handles blanks and missing fields without dropping otherwise useful titles
- Reports catalog size, missingness, content type, ratings, release years, and countries
- Saves four charts: content type, yearly additions, ratings, and top countries

Figures are exploratory descriptions of this catalog snapshot; they do not establish causes or represent Netflix's current catalog.

## Repository layout

```text
├── analyze_netflix.py
├── data/                  # Put downloaded CSV here; generated clean CSV is ignored
├── images/                # Generated charts
├── notebooks/netflix_analysis.ipynb
├── requirements.txt
├── README.md
└── .gitignore
```

## License and attribution

The analysis code is provided under the MIT License (see `LICENSE`). The dataset remains subject to its source's license and terms. Attribute the Kaggle dataset and do not commit it unless its terms explicitly allow redistribution.
