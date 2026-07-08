import pandas as pd
import re
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
CONFIG_TYPE = {   
    "row_offset": 0.1,
    "headers": [
        "Date",
        "Details",
        "Payments",
        "Receipts",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.05,
            0.5
        ],
        "Details": [
            0.05,
            5
        ],
        "Payments": [
            0.05,
            0.05
        ],
        "Receipts": [
            0.05,
            0.05
        ],
        "Balance": [
            0.1,
            0.5
         ]
 
    }
}
 
def remove_non_tran_rows(df)->pd.DataFrame:
    """
    remove rows that dont have date as well as balance
    """
    for row in df['Balance']:
        if pd.isna(row) or str(row).strip() == '':
            df.drop(df[df['Balance'] == row].index, inplace=True)
    
    return df.reset_index(drop=True)
 
def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)
 
    Stop when the Date column contains any other text.
    """
 
    pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    #adde pattern pattern3 because date here was like 31/12/2025
    pattern3 = r'\d{1,2}/\d{1,2}/\d{2,4}'
    pattern4 = r'\d{1,2}-[A-Za-z]{3,4}-\d{2,4}'
    valid_indices = []
 
    for i, val in enumerate(df["Date"]):
 
        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue
 
        val = str(val).strip()
 
        # Allow empty OR valid date
        if val == "" or re.match(pattern, val) or re.match(pattern2, val) or re.match(pattern3, val) or re.match(pattern4, val):
            valid_indices.append(i)
        else:
            continue
 
    return df.iloc[valid_indices]
 
def convert_date_format(df):
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce', dayfirst=True).dt.strftime('%Y-%m-%d')
    return df
 
def sbi_uk__parser(payload):
    data = add_single_line_words_to_json(payload)
 
    extrated_rows_coordinates=  extract_by_coordinates(CONFIG_TYPE,data,table_filter=False)
 
    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)
    df_filter = filter_rows_by_date(df)
    cleaned_df = remove_non_tran_rows(df_filter)
    converted_df= convert_date_format(cleaned_df)
    converted_df.rename(columns={'Date': 'date',
                   'Details': 'particulars',
                   'Payments': 'credit',
                   'Receipts':"debit",
                   'Balance': 'balance'}, inplace=True)
    
    return converted_df
 