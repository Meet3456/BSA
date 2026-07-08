from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
import pandas as pd
import json
import re
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Activity",
        "out",
        "in",
        "Balance",
    ],
    "description_column": "Activity",
    "columns": {
        "Date": [
            0,
            0.5
        ],
        "Activity": [
            0,
            3.2
        ],
        "out": [
            2.5,
            0
        ],
        "in": [
            3,
            0
        ],
        "Balance": [
            0.5,
            0.5
        ],
    }
}

def _is_empty(val) -> bool:
    """True when val is NaN, None, or a whitespace-only string."""
    if pd.isna(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False


def _has_value(val) -> bool:
    return not _is_empty(val)


def merge_split_rows(df:pd.DataFrame)-> pd.DataFrame:
    """
    Read, clean, and merge Clancy group bank statements

    Continuation rows are identified by having an empty 'Date' column
    Their 'Transaction'
    text is appended to the preceding row's 'Transaction' column.

    Parameters
    ----------
    payload -> json received from Azure

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with merged transaction rows.
    """
    pattern = r"^(0[1-9]|[12]\d|3[01])(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\d{2}$"

    rows_to_drop = []

    for idx in range(1, len(df)):
        if _has_value(df.loc[idx,'Date']) and not re.match(pattern , df.loc[idx,'Date']):
            rows_to_drop.append(idx)
        if df.loc[idx].str.contains("TOTAL PAYMENTS/RECEIPTS")['Activity']:
            rows_to_drop.append(idx)
        if idx not in rows_to_drop:
            if _is_empty(df.loc[idx, "Date"]):
                # Find the preceding non-dropped row
                prev = idx - 1
                while prev in rows_to_drop and prev >= 0:
                    prev -= 1
                if prev >= 0:
                    # Append Activity text
                    if _has_value(df.loc[idx,'Date']) and re.match(pattern , df.loc[idx,'Date']):
                        print(df[idx])
                    if  not _has_value(df.loc[idx, "Balance"]):
                        # multi_line_cols = ["Transaction"]  # Add other columns here if needed
                        # for col in multi_line_cols:
                        if _has_value(df.loc[idx, 'Activity']):
                            df.loc[prev, 'Activity'] = (
                                str(df.loc[prev, 'Activity']).strip()
                                + " "
                                + str(df.loc[idx, 'Activity']).strip()
                            )

                        rows_to_drop.append(idx)

    # # Drop rows with
    if rows_to_drop:
        df.drop(rows_to_drop, inplace=True)
        df.reset_index(drop=True, inplace=True)

    # #Drop the rows with empty activity column and unwanted rows

    return df


def clancy_parser(payload):
    data = add_single_line_words_to_json(payload ,y_threshold=0.19)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,header_present=False)
    processed_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    merged_rows = merge_split_rows(processed_df)
    merged_rows.rename(columns={
    "Date": "date",
    "Activity": "particulars",
    "out": "debit",
    "in": "credit",
    "Balance": "balance"
    }, inplace=True)
    return merged_rows
