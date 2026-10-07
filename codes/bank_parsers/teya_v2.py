import pandas as pd
import re
import pandas as pd
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Detail",
        "Amount"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.2,
            1
        ],
        "Detail": [
            0.1,
            8
        ],
        "Amount": [
            0.5,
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

    pattern = r'^\d{1,2}\s[A-Za-z]{3,4}$'
    # pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if re.match(pattern, val):
            valid_indices.append(i)
        else:
            continue  # stop when text like "Card payments" appears

    return df.iloc[valid_indices]

def add_balance_column(df):
    df['balance'] = None
    df.at[df.index[0], 'balance'] = df.at[df.index[0], 'Amount']
    df.at[df.index[0], 'Amount'] = None
    return df


def teya_parser(payload):
 
    # data = add_single_line_words_to_json(payload,y_threshold=0.05)
    # extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    # merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.22,not_merge=False)

 
    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)


    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
    
    df_filter = filter_rows_by_date(df)
    
    df_filter = df_filter.iloc[::-1].reset_index(drop=True)
    
    
    add_balance_column(df_filter)
    
    df_filter.rename(columns={
            "Date": "date",
            "Detail": "particulars",
            "Amount":"amt",
            "balance":"balance"
        }, inplace=True)    
    
    return df_filter
