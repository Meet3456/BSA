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
        "Out",
        "In",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.1,
            1.9
        ],
        "Details": [
            0.2,
            7.0
        ],
        "Amount": [
            0.5,
            1
        ],
        "Out": [
            1,
            1
        ],
        "In": [
            1,
            1
        ],
        "Balance":[
            0.5,
            1
        ]
    }
}

def countingup_parser(payload):
    date_pattern = '^\s*\d{1,2}\s+[A-Za-z]{3}\s+\d{4}$\s*'
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=True)
    merge_df = merge_df[(merge_df["Date"].str.contains(date_pattern, na=True)) | ((merge_df["Date"]=='') & (merge_df["Details"] != ''))]
    merge_df.rename(columns={
                "Date": "date",
                "Details": "particulars",
                "Out": "debit",
                "In":"credit",
                "Balance": "balance"
                }, 
                inplace=True)

    return merge_df