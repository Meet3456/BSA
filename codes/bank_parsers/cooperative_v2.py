import pandas as pd
import re
import glob, os, json
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Withdrawals",
        "Deposits",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0,
            1.5
        ],
        "Description": [
            0,
            2
        ],
         "Withdrawals": [
            0,
            0.1
        ],
        "Deposits": [
            0.1,
            0.1
        ],
        "Balance": [
            0.0,
            0.5
        ]

    }
}


def filter_rows_by_datess(df):

    pattern = r"\d{2}\s+[A-Za-z]{3}\s+\d{2}"
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Valid date
        if re.fullmatch(pattern, val):
            valid_indices.append(i)

    return df.iloc[valid_indices]


def cooperative_parser(payload : json)-> pd.DataFrame:
    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)

    filter_df=filter_rows_by_datess(merge_df)
    filter_df.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "Withdrawals": "debit",
        "Deposits": "credit",
        "Balance": "balance"
        }, inplace=True)
    return filter_df