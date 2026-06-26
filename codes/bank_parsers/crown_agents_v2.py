import pandas as pd
import re
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE = {   
    "row_offset": 0.3,
    "headers": [
        "Value",
        "Date",
        "Type",
        "Reference",
        "Related",
        "Description",
        "Amount",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Value": [
            1,
            1
        ],
        "Date": [
            1,
            1
        ],
        "Type": [
            1,
            1
        ],
        "Reference": [
            1,
            1
        ],
        "Related": [
            1,
            1
        ],
        "Description": [
            1,
            2
        ],
        "Amount": [
            1,
            1
        ],
        "Balance": [
            1,
            1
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

    pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    #adde pattern pattern3 because date here was like 31/12/2025
    pattern3 = r'\d{1,2}/\d{1,2}/\d{2,4}'
    pattern4 = r'\d{1,2}-[A-Za-z]{3,4}-\d{2,4}'#Pattern for date like 31-Dec-2025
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
            break   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]


def merge_split_rows1(df):
    """
    Merges rows that were split across multiple lines back into single rows.
    A split row is identified by having a NaN/empty Date value,
    meaning it's a continuation of the previous row's description.
    
    Args:
        df: DataFrame with columns like Date, Description, out, in, Balance
    
    Returns:
        DataFrame with split rows merged
    """
    merged_rows = []
    i = 0
    
    while i < len(df):
        row = df.iloc[i].copy()
        
        # Check if next row(s) have no date (continuation rows)
        j = i + 1
        while j < len(df):
            next_row = df.iloc[j]
            
            # A continuation row has no Date value
            if pd.isna(next_row['Date']) or str(next_row['Date']).strip() == '':
                # Append the continuation text to the current row's description
                continuation_text = str(next_row['Description']).strip()
                if continuation_text and continuation_text != 'nan':
                    row['Description'] = str(row['Description']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)

def crown_agents_parser(payload):
    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates=  extract_by_coordinates(CONFIG_TYPE,data,table_filter=True)

    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)
    df_filter = filter_rows_by_date(df)
    merge_df=merge_split_rows1(df_filter)                  

    merge_df.rename(columns={'Date': 'date',
                   'Description': 'particulars', 
                   'Amount': 'amt', 
                   'Balance': 'balance'}, inplace=True)
    
    return merge_df