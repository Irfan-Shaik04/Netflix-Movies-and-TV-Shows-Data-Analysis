"""Clean and explore the Kaggle Netflix titles CSV."""
from __future__ import annotations

import os
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
REQUIRED = {"show_id", "type", "title", "director", "cast", "country", "date_added", "release_year", "rating", "duration", "listed_in", "description"}
CANDIDATES = [
    "netflix_titles.csv", "netflix_titles (1).csv", "data/netflix_titles.csv",
    "data/netflix_titles (1).csv", "archive/netflix_titles.csv", "dataset/netflix_titles.csv",
]


def locate_csv() -> Path:
    """Find the dataset from an env var or common project/download paths."""
    env_path = os.getenv("NETFLIX_DATA_PATH")
    paths = [Path(env_path).expanduser()] if env_path else []
    paths.extend(ROOT / p for p in CANDIDATES)
    paths.extend([Path.cwd() / p for p in CANDIDATES])
    # Common browser/Kaggle extraction folders.
    for base in (ROOT, ROOT / "data", ROOT / "archive", ROOT / "dataset"):
        if base.exists():
            paths.extend(sorted(base.glob("*netflix*title*.csv")))
    seen = set()
    for path in paths:
        key = str(path.resolve())
        if key not in seen and path.is_file():
            seen.add(key)
            return path.resolve()
    searched = "\n".join(f"  - {p}" for p in dict.fromkeys(map(str, paths)))
    raise FileNotFoundError(
        "Could not find netflix_titles.csv. Download it from "
        "https://www.kaggle.com/datasets/shivamb/netflix-shows and place it in the project root or data/. "
        "Or set NETFLIX_DATA_PATH. Checked:\n" + searched
    )


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names and values, preserving rows with partial data."""
    df = df.copy()
    df.columns = [re.sub(r"\s+", "_", str(c).strip().lower()) for c in df.columns]
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing expected columns: {', '.join(sorted(missing))}")
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    df = df.drop_duplicates(subset=["show_id"], keep="first")
    df["type"] = df["type"].str.title()
    df["rating"] = df["rating"].str.upper()
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce", format="mixed")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")
    df["duration_value"] = pd.to_numeric(df["duration"].str.extract(r"(\d+)", expand=False), errors="coerce").astype("Int64")
    df["duration_unit"] = df["duration"].str.extract(r"([A-Za-z]+)", expand=False).str.lower()
    df["year_added"] = df["date_added"].dt.year.astype("Int64")
    return df


def save_charts(df: pd.DataFrame, image_dir: Path) -> None:
    image_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="Set2")

    counts = df["type"].value_counts(dropna=False).rename(index={pd.NA: "Unknown"})
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(x=counts.index.astype(str), y=counts.values, ax=ax)
    ax.set(title="Netflix titles by content type", xlabel="Content type", ylabel="Number of titles")
    for container in ax.containers:
        ax.bar_label(container, fmt="%d")
    fig.tight_layout(); fig.savefig(image_dir / "content_type.png", dpi=160); plt.close(fig)

    yearly = df["year_added"].dropna().astype(int).value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    if not yearly.empty:
        sns.lineplot(x=yearly.index, y=yearly.values, marker="o", ax=ax)
    ax.set(title="Titles added by year", xlabel="Year added to catalog", ylabel="Number of titles")
    fig.tight_layout(); fig.savefig(image_dir / "titles_added_by_year.png", dpi=160); plt.close(fig)

    ratings = df["rating"].fillna("Unknown").value_counts().head(12).sort_values()
    fig, ax = plt.subplots(figsize=(8, 5.5))
    sns.barplot(x=ratings.values, y=ratings.index, ax=ax)
    ax.set(title="Most common content ratings", xlabel="Number of titles", ylabel="Rating")
    fig.tight_layout(); fig.savefig(image_dir / "ratings.png", dpi=160); plt.close(fig)

    countries = (df["country"].dropna().str.split(", ").explode().str.strip().replace("", pd.NA).dropna().value_counts().head(12).sort_values())
    fig, ax = plt.subplots(figsize=(8, 5.5))
    sns.barplot(x=countries.values, y=countries.index, ax=ax)
    ax.set(title="Countries with the most catalog titles", xlabel="Number of titles", ylabel="Country")
    fig.tight_layout(); fig.savefig(image_dir / "top_countries.png", dpi=160); plt.close(fig)


def summarize(df: pd.DataFrame) -> None:
    print(f"Rows after duplicate removal: {len(df):,}")
    print(f"Movies: {(df['type'] == 'Movie').sum():,} | TV Shows: {(df['type'] == 'Tv Show').sum():,}")
    print(f"Release year range: {df['release_year'].min()}–{df['release_year'].max()}")
    print("\nMissing values (top 8):")
    print(df.isna().sum().sort_values(ascending=False).head(8).to_string())
    print("\nTop genres:")
    print(df["listed_in"].dropna().str.split(", ").explode().value_counts().head(10).to_string())
    print("\nDuration unit counts:")
    print(df["duration_unit"].fillna("Unknown").value_counts().to_string())


def main() -> int:
    try:
        source = locate_csv()
        # utf-8-sig handles BOM; replace malformed bytes without aborting a useful analysis.
        raw = pd.read_csv(source, encoding="utf-8-sig", encoding_errors="replace", low_memory=False)
        df = clean_data(raw)
        summarize(df)
        image_dir = ROOT / "images"
        save_charts(df, image_dir)
        output_csv = ROOT / "data" / "cleaned_netflix_titles.csv"
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_csv, index=False)
        print(f"\nSource: {source}\nCleaned CSV: {output_csv}\nCharts: {image_dir}")
        return 0
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as exc:
        print(f"Analysis could not run: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

