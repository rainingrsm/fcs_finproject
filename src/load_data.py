import csv
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_data():
    rows = []
    with open(ROOT / "data" / "source.csv", "r", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            row["date"] = date.fromisoformat(row["date"])
            row["precipitation"] = float(row["precipitation"])
            row["temp_min"] = float(row["temp_min"])
            row["temp_max"] = float(row["temp_max"])
            rows.append(row)
    return rows
