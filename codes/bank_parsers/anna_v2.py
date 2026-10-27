import pandas as pd
import re
import pandas as pd
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Processed",
        "Transaction",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "Transaction",
    "columns": {
        "Processed": [
            0.1,
            0.5
        ],
         "Transaction": [
            0.1,
            1.3
        ],
        "out": [
            2,
            1
        ],
        "in": [
            4,
            3
        ],
        "Balance": [
            0.1,
            0.5
        ]

    }
}




def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{3,4}\s\d{4}$'
    # pattern = r'^\d{2}/\d{2}/\d{4}$'
    valid_indices = []

    for i, val in enumerate(df["Processed"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val):
            valid_indices.append(i)
        else:
            break   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]

def clean_money_columns(temp):
    """
    Extracts valid monetary values from transaction cols - 'Incoming', 'Outgoing','Balance','Amount' columns.
    Keeps only rows where 'Amount' and at least one of 'Incoming' or 'Outgoing' 
    contain proper decimal numbers. Non-numeric values become NaN, and invalid rows are dropped.
    """
    #incoming_col = 'Incoming'
    #outgoing_col = 'Outgoing'
    #amount_col = 'Amount'
    balance_col = 'Balance'
    money_cols = [balance_col]
    for col in money_cols:
        # Convert to numeric, NaN if no match  
        cleaned = (
        temp[col]
        .astype('string')
        .str.replace(',', '', regex=False)
        .str.extract(r"(\d+\.\d{2})")[0] 
        ) 
  


        temp[col + '_clean'] = pd.to_numeric(
        cleaned,
        errors='coerce'
        )
    
    valid_rows = (
    temp[f'{balance_col}_clean'].notna()
    )

    clean_df = temp[valid_rows].copy()
    helper_cols = [
        f'{col}_clean' for col in money_cols
    ]

    clean_df.drop(columns=helper_cols, inplace=True)
    #rejected_df = temp[~valid_rows].copy()
    
    return clean_df


def anna_parser(payload):
 
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.3,not_merge=False) 
    clean_df = clean_money_columns(df)
    df_filter = filter_rows_by_date(clean_df)
    
    df_filter.rename(columns={
        "Processed": "date",
        "Transaction": "particulars",
        "out": "credit",
        "in": "debit",
        "Balance": "balance"
        }, inplace=True)
    
    return df_filter