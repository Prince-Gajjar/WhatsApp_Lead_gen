from __future__ import annotations

import csv
import io
from typing import Iterable

import pandas as pd


EXPECTED_COLUMNS = {
    "name",
    "company",
    "title",
    "location",
    "email",
    "phone",
    "whatsapp_number",
    "has_consent",
    "consent_source",
}


def parse_csv_file(file_bytes: bytes) -> list[dict]:
    text_stream = io.StringIO(file_bytes.decode("utf-8"))
    reader = csv.DictReader(text_stream)
    rows = [dict(row) for row in reader]
    return rows


def parse_excel_file(file_bytes: bytes) -> list[dict]:
    with io.BytesIO(file_bytes) as bio:
        df = pd.read_excel(bio)
    return df.to_dict(orient="records")


def normalize_rows(rows: Iterable[dict]) -> list[dict]:
    normalized: list[dict] = []
    for row in rows:
        norm = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
        normalized.append(norm)
    return normalized
