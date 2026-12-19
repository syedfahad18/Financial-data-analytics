import csv
import os

REQUIRED_COLUMNS = ["ticker", "asset", "date", "open", "high", "low", "close", "volume"]


def default_data_path(root):
    """Return the path of the bundled sample dataset."""
    return os.path.join(root, "data", "financial_data.csv")


def load_csv(path):
    """Read the CSV file and return a list of raw rows (all values are strings)."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}")
    with open(path, newline="") as file:
        reader = csv.DictReader(file)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Dataset is missing columns: {missing}")
        return list(reader)
