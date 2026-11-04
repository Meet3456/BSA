
import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
import numpy as np

CONFIG_TYPE1= {   
    "row_offset": 1,
    "headers": [
        "Date",
        "Amount",
        "CCY",
        "Source",
        "Reference"
    ],
    "description_column": "Source",
    "columns": {
        "Date": [
            0.2,
            0.8
        ],
        "Amount": [
            0.8,
            0.1
        ],
        "CCY": [
            0.3,
            1.8
        ],
         "Source": [
            0.1,
            1.3
        ],
        "Reference": [
            0.2,
            0.8
        ],
        "Balance": [
            0.2,
            0.8
        ]

    }
}
def balance_extraction(data: dict):
    """
    Extracts opening and closing balance from Azure AI Document Intelligence response.
    Returns: (opening_balance: float, closing_balance: float) or (None, None) if not found.
    """
    analyse_result = data['analyzeResult']
    page = analyse_result['pages'][0]
    lines = page['single_line_words']
    
    for line in lines:
        text = line.get('line_text', '')
        # Matches two decimal numbers followed by a 3-letter currency code at end of line
        # e.g., "... 18684.50 1633.41 GBP"
        match = re.search(r'(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+[A-Z]{3}\s*$', text)
        if match:
            opening_balance = float(match.group(1))
            closing_balance = float(match.group(2))
            return opening_balance, closing_balance
    
    return None, None   
def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}/\d{1,2}/\d{3,4}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val):
            valid_indices.append(i)
        else:
            continue   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]

def atlas_parser(payload):
    data = add_single_line_words_to_json(payload)
    #opening_bal,closing_bal = balance_extraction(data)
    extracted_rows_coordinates=  extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)


    df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.05,not_merge=True)

    filter_df = filter_rows_by_date(df)
    # After rename, before passing to gen_post_process:
    opening_bal, closing_bal = balance_extraction(data)
    print("Opening Balance:", opening_bal)
    print("Closing Balance:", closing_bal)
    filter_df.loc[filter_df.index[0], 'balance'] = opening_bal + float(filter_df['Amount'].iloc[0]) # Adjust opening balance based on the first transaction
    filter_df.loc[filter_df.index[-1], 'balance'] = closing_bal   
    filter_df.rename(columns={
        "Date": "date",
        "Amount": "amt",
        "CCY": "ccy",
        "Source": "particulars",
        "Reference": "reference"
        }, inplace=True)

    return filter_df

