import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
CONFIG_TYPE = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "Credit",
        "Debit",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.2,
            1.7
        ],
        "Details": [
            0.2,
            4.6
        ],
        "Credit": [
            1.2,
            0.7
        ],
        "Debit": [
            1.8,
            1.8
        ],
        "Balance": [
            0.8,
            0.5
        ]

    }
}

def airwallex_parser(payload):
    data = add_single_line_words_to_json(payload)

    extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE,data,table_filter=False)

    df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.3,not_merge=False)

    df.rename(columns = {"Date": "date",
    "Details": "particulars",
    "Credit": "credit",
    "Debit":"debit",
    "Balance": "balance"
    }, inplace=True)

    return df 

