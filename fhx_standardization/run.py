"""
Read an Excel file containing FHX labels, standardize them,
and save the results to a new Excel file.

Example:
python run.py \
    --input "path/to/input.xlsx" \
    --output "path/to/output.xlsx" \
    --fhx-col "FHX"

python run.py \
    --input "/Users/janetkang/Desktop/Research/Swaminathan/LLM FHx/data/dev_adjudicated_fhx.xlsx" \
    --output "/Users/janetkang/Desktop/Research/Swaminathan/LLM FHx/data/dev_adjudicated_fhx_standardized.xlsx" \
    --fhx-col "FHx"

You may pass one or multiple FHX columns to standardize.
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from src.fhx_standardization import standardize_fhx_label


# --------------------------------------------------
# Logging setup
# --------------------------------------------------

logger = logging.getLogger("fhx_standardization")
logger.setLevel(logging.INFO)

if not logger.handlers:
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Standardize FHX columns from a Excel file."
    )

    parser.add_argument("--input", required=True, help="Path to input Excel file.")
    parser.add_argument("--output", required=True, help="Path to output Excel file.")

    parser.add_argument(
        "--fhx-col",
        dest="fhx_col",
        nargs="+",
        required=True,
        help="Column name(s) containing FHX labels.",
    )

    return parser.parse_args()


def normalize_cell_value(value: Any) -> Optional[str]:
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text == "":
        return None
    return text


def insert_columns_next_to_input(
    df: pd.DataFrame,
    input_col: str,
    column_data: Dict[str, List[Any]],
) -> pd.DataFrame:
    for col in list(column_data.keys()):
        if col in df.columns:
            df.drop(columns=[col], inplace=True)

    insert_idx = df.columns.get_loc(input_col) + 1

    for offset, (col_name, values) in enumerate(column_data.items()):
        df.insert(insert_idx + offset, col_name, values)

    return df


def standardize_one_column(
    df: pd.DataFrame,
    input_col: str,
) -> pd.DataFrame:

    standardized_col = f"{input_col}_standardized"
    parsed_items_col = f"{input_col}_parsed_items"

    standardized_values: List[Any] = []
    parsed_items_values: List[Any] = []

    logger.info("Processing column '%s'", input_col)

    for idx, raw_value in df[input_col].items():
        text = normalize_cell_value(raw_value)

        if text is None:
            standardized_values.append("None")
            parsed_items_values.append(None)
            continue

        try:
            result = standardize_fhx_label(text)
            standardized_values.append(result["standardized_fhx_list"])
            parsed_items_values.append(
                json.dumps(
                    {
                        "raw_input": result["raw_input"],
                        "standardized_fhx_list": result["standardized_fhx_list"],
                        "parsed_items": result["parsed_items"],
                        "failed_match": result["failed_match"],
                    },
                    ensure_ascii=False,
                )
            )
        except Exception as exc:  # noqa: BLE001 - keep row-level failures isolated
            standardized_values.append(None)
            parsed_items_values.append(json.dumps({"error": str(exc)}, ensure_ascii=False))
            logger.exception("Failed on row index %s, column '%s'", idx, input_col)

    return insert_columns_next_to_input(
        df,
        input_col,
        {
            standardized_col: standardized_values,
            parsed_items_col: parsed_items_values,
        },
    )



def main() -> None:
    args = parse_args()
    logger.info("Reading input Excel: %s", args.input)
    df = pd.read_excel(Path(args.input), keep_default_na=False, na_values=[])

    missing = [c for c in args.fhx_col if c not in df.columns]
    if missing:
        raise ValueError(f"Column(s) not found: {missing}")

    for input_col in args.fhx_col:
        df = standardize_one_column(df, input_col)

    logger.info("Writing output Excel: %s", args.output)
    df.to_excel(Path(args.output), index=False)
    logger.info("Done.")


if __name__ == "__main__":
    main()