
import json
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
import re


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "in",
        "out",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.1,
            1.5
        ],
        "Details": [
            0.2,
            5.5
        ],
        "in": [
            3.5,
            1
        ],
         "out": [
            2.5,
            0
        ],
        "Balance": [
            0.2,
            0.5
        ]

    }
}



def tide_parser(payload : json):
    date_pattern = r'^\s*\d{1,2}\s+[A-Za-z]{3}\s+\d{4}\b'

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.15,not_merge=False)
    # Code to filter rows added due to no tabe filter
    new_merge_df = merge_df[(merge_df["Date"].str.contains(date_pattern, na=True))]
    # Code for splitting Date getting mixed with unwanted text
    ex = new_merge_df['Date'].astype(str).str.extract(r'^\s*(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})\b\s*(.*)$', expand=True)
    new_merge_df.loc[ex[0].notna(), 'Date'] = ex[0]
    new_merge_df.rename(columns={
        "Date": "date",
        "Details": "particulars",
        "in": "credit",
        "out": "debit",
        "Balance": "balance"
    }, inplace=True)
    return new_merge_df
