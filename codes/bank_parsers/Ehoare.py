import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Type",
        "Particulars",
        "Debit",
        "Credit",
        "Balance"
    ],
    "description_column": "Particulars",
    "columns": {
        "Date": [
            0,
            1.1
        ],
        "Type":[
            0,
            0
        ],
        "Particulars": [
            0,
            4
        ],
        "Debit": [
            1,
            0
        ],
        "Credit": [
            1,
            0
        ],
        "Balance": [
            1,
            0
        ],
    }
}


def EHoare_parser(payload):
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.10 ,not_merge=True )
    date_pattern = r'\d{2}\s+[A-Z]{3}\s+\d{2}'
    filtered_rows = merged_rows[merged_rows['Date'].astype(str).apply(lambda x: re.match( date_pattern, x) is not None)]
    final_df = filtered_rows.rename(columns= {
        "Date":'date',
        "Particulars":'particulars',
        "Debit":'debit',
        "Credit":'credit',
        "Balance":'balance'
    })
    return final_df