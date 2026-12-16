
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path("uploads")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset(path: str) -> pd.DataFrame:
    """
    Load a dataset while supporting both Windows and Linux paths.
    Restrict file access to the uploads directory.
    """
    normalized_path = str(path).replace("\\", "/")

    uploads_dir = DATA_DIR.resolve()
    resolved_path = Path(normalized_path).resolve()

    if not resolved_path.is_relative_to(uploads_dir):
        raise ValueError("Dataset path is outside the uploads directory")

    if not resolved_path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {resolved_path}")

    return pd.read_csv(resolved_path)


def profile_dataframe(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(exclude="number")

    numeric_stats = {}

    for col in numeric.columns:
        series = numeric[col].replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        numeric_stats[col] = {
            "mean": round(float(series.mean()), 3) if len(series) else None,
            "median": round(float(series.median()), 3) if len(series) else None,
            "min": round(float(series.min()), 3) if len(series) else None,
            "max": round(float(series.max()), 3) if len(series) else None,
            "sum": round(float(series.sum()), 3) if len(series) else None,
        }

    categorical_stats = {}

    for col in categorical.columns:
        vals = df[col].dropna().astype(str).value_counts().head(8)

        categorical_stats[col] = [
            {"value": str(k), "count": int(v)}
            for k, v in vals.items()
        ]

    missing = {
        str(k): int(v)
        for k, v in df.isna().sum().items()
    }

    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": [
            {
                "name": str(c),
                "dtype": str(df[c].dtype),
                "missing": int(df[c].isna().sum()),
                "unique": int(df[c].nunique(dropna=True)),
            }
            for c in df.columns
        ],
        "missing_values": missing,
        "numeric_stats": numeric_stats,
        "categorical_stats": categorical_stats,
        "preview": df.head(8).replace({np.nan: None}).to_dict(
            orient="records"
        ),
    }


def chart_data(df: pd.DataFrame) -> dict:
    numeric = list(df.select_dtypes(include="number").columns)
    categorical = list(df.select_dtypes(exclude="number").columns)

    result = {
        "numeric_column": numeric[0] if numeric else None,
        "category_column": categorical[0] if categorical else None,
        "distribution": [],
        "category_breakdown": [],
    }

    if numeric:
        col = numeric[0]
        values = df[col].replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        if not values.empty:
            counts, edges = np.histogram(values, bins=10)

            result["distribution"] = [
                {
                    "range": f"{edges[i]:.2f}–{edges[i + 1]:.2f}",
                    "count": int(counts[i]),
                }
                for i in range(len(counts))
            ]

    if categorical:
        col = categorical[0]

        counts = (
            df[col]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(8)
        )

        result["category_breakdown"] = [
            {"name": str(k), "value": int(v)}
            for k, v in counts.items()
        ]

    return result
