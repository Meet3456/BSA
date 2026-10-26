import pandas as pd
import numpy as np


from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Amount",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            2.5
        ],
        "Description": [
            0.2,
            7.5
        ],
        "Amount": [
            4.5,
            1
        ],
        "Balance": [
            0.2,
            0.5
        ]

    }
}


def merge_incomplete_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merges rows that have missing values in 'Amount' or 'Balance'
    columns with their previous row by concatenating the Description.
    
    Args:
        df: Input DataFrame with columns including 'Amount', 'Balance', 'Description'
    
    Returns:
        Cleaned DataFrame with incomplete rows merged into previous rows
    """
    df = df.copy()
    rows_to_drop = []

    for i in range(1, len(df)):
        amount_missing = pd.isna(df.at[i, 'Amount']) or df.at[i, 'Amount'] == ''
        balance_missing = pd.isna(df.at[i, 'Balance']) or df.at[i, 'Balance'] == ''

        if amount_missing or balance_missing:
            # Find the previous valid row (not already marked for drop)
            prev_idx = i - 1
            while prev_idx in rows_to_drop and prev_idx >= 0:
                prev_idx -= 1

            if prev_idx >= 0:
                # Concatenate description with previous row
                prev_desc = df.at[prev_idx, 'Description']
                curr_desc = df.at[i, 'Description']

                if pd.notna(curr_desc) and str(curr_desc).strip():
                    df.at[prev_idx, 'Description'] = (
                        str(prev_desc) + ' ' + str(curr_desc)
                        if pd.notna(prev_desc) else str(curr_desc)
                    )

                rows_to_drop.append(i)

    df = df.drop(index=rows_to_drop).reset_index(drop=True)
    return df


def accountscore_parser(payload):

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    extrated_rows_coordinates = [d for d in extrated_rows_coordinates if d.get("Description") != ""]

    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.20,not_merge=False)

    merge_df = merge_incomplete_rows(merge_df)

    merge_df.rename(columns={
                            "Date": "date",
                            "Description": "particulars",
                            "Amount": "amt",
                            "Balance": "balance"
                            }, inplace=True)

    return merge_df



