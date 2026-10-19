import pandas as pd
import numpy as np
import json

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "Amount",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.1,
            2.0
        ],
        "Details": [
            0.2,
            5.0
        ],
        "Amount": [
            0.5,
            1
        ],
        "Balance": [
            0.5,
            1
        ]
    }
}


def _is_empty(val) -> bool:
    """Check if a value is NaN or an empty/whitespace-only string."""
    if pd.isna(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False


def _has_value(val) -> bool:
    """Opposite of _is_empty — value is present and non-blank."""
    return not _is_empty(val)


def merge_split_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge rows that were split across page boundaries in the Allica Bank PDF extraction.

    When a transaction's Details text is too long, it wraps across a page boundary,
    producing two rows:
      - Row A: Date/Amount/Balance are NaN or empty strings, Details has the first part.
      - Row B: Date is present, Details has the tail-end of the text, Amount/Balance are valid.

    This function detects such pairs using the page_no column (adjacent pages) and merges
    them into a single row by concatenating the Details and keeping Date/Amount/Balance
    from row B.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with columns: Date, Details, Amount, Balance, page_no

    Returns
    -------
    pd.DataFrame
        DataFrame with split rows merged and index reset.
    """
    df = df.copy()
    rows_to_drop = []

    for idx in range(len(df) - 1):
        # Split-row detection criteria:
        # 1. Current row has no Date (NaN or empty string)
        # 2. Current row has partial Details text
        # 3. Current row has no Amount and no Balance
        # 4. Next row has a valid Date
        # 5. The two rows are on the same or adjacent page
        if (
            _is_empty(df.loc[idx, "Date"])
            and _has_value(df.loc[idx, "Details"])
            and _is_empty(df.loc[idx, "Amount"])
            and _is_empty(df.loc[idx, "Balance"])
        ):
            next_idx = idx + 1

            if _has_value(df.loc[next_idx, "Date"]) and abs(
                df.loc[next_idx, "page_no"] - df.loc[idx, "page_no"]
            ) <= 1:
                # Merge: prepend the partial Details from current row to next row
                df.loc[next_idx, "Details"] = (
                    str(df.loc[idx, "Details"]) + str(df.loc[next_idx, "Details"])
                )

                # Mark the empty row for deletion
                rows_to_drop.append(idx)

    if rows_to_drop:
        df.drop(rows_to_drop, inplace=True)
        df.reset_index(drop=True, inplace=True)

    return df

def convert_date_format(df, col_name):
    df = df.copy()
    
    df[col_name] = pd.to_datetime(df[col_name], format="%d/%m/%Y", errors='coerce')
    df[col_name] = df[col_name].dt.strftime("%Y-%m-%d")
    
    return df

def allica_parser(payload):

    data = add_single_line_words_to_json(payload)
    date_pattern = '^\s*\d{1,2}\s+[A-Za-z]{3}\s+\d{4}$\s*'
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)

    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)

    merge_df = merge_split_rows(merge_df)

    merge_df = convert_date_format(merge_df,"Date")
    index_to_drp = merge_df[(merge_df["Date"].str.contains(date_pattern, na=True)) | ((merge_df["Date"].isna()) & (merge_df["Details"] != ''))].index
    merge_df = merge_df.drop(index_to_drp)
    merge_df.rename(columns={
                            "Date": "date",
                            "Details": "particulars",
                            "Amount": "amt",
                            "Balance": "balance"
                            }, inplace=True)

    return merge_df

