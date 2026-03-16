import pandas as pd

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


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


def tide_parser(payload):

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.22,not_merge=False)

    merge_df.rename(columns={
        "Date": "date",
        "Details": "particulars",
        "in": "credit",
        "out": "debit",
        "Balance": "balance"
    }, inplace=True)

    return merge_df