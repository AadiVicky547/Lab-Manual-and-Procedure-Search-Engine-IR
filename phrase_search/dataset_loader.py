"""Load the sample lab documents from their CSV file."""

import csv
from pathlib import Path


EXPECTED_COLUMNS = ("document_id", "title", "subject", "content")


def load_documents(csv_path: str | Path) -> list[dict[str, str]]:
    """Read a CSV file and return its rows as a list of dictionaries."""
    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None or any(
            column not in reader.fieldnames for column in EXPECTED_COLUMNS
        ):
            raise ValueError(
                "CSV must contain these columns: " + ", ".join(EXPECTED_COLUMNS)
            )
        return [
            {column: row[column] or "" for column in EXPECTED_COLUMNS}
            for row in reader
        ]
