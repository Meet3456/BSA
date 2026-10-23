import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Transaction",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.2,
            1.7
        ],
        "Transaction": [
            0.1,
            3.7
        ],
        "out": [
            2.3,
            0.3
        ],
        "in": [
            5,
            0.3
        ],
        "Balance": [
            0.3,
            0.3
        ]

    }
}

CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "date",
        "Particulars",
        "Debit",
        "Credit",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "date": [
            1.5,
            0.3
        ],
        "Particulars": [
            0.1,
            3.1
        ],
        "Debit": [
            1.3,
            0.1
        ],
        "Credit": [
            1.3,
            0.1
        ],
        "Balance": [
            1,
            0.1
        ]

    }
}
def filter_rows_by_date2(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{3,4}\s\d{4}$'
    # pattern = r'^\d{2}/\d{2}/\d{4}$'
    valid_indices = []

    for i, val in enumerate(df["date"]):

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

def merge_split_rows(df):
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
                continuation_text = str(next_row['Transaction']).strip()
                # Append the continuation text to the current row's description
                if continuation_text and continuation_text != 'nan':
                    row['Transaction'] = str(row['Transaction']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)


def merge_split_rows2(df):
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
            if pd.isna(next_row['date']) or str(next_row['date']).strip() == '':
                continuation_text = str(next_row['Particulars']).strip()
                # Append the continuation text to the current row's description
                if continuation_text and continuation_text != 'nan':
                    row['Particulars'] = str(row['Particulars']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)

def handelsbanken_parser(payload):
    
    bank_name = 'Handelsbanken'
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE,data,table_filter=False)
    if extrated_rows_coordinates:
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        merge_df=merge_split_rows(df_filter)
        if not pd.to_datetime(merge_df['Date'], format='%d %b %Y').is_monotonic_increasing:
            merge_df=merge_df.iloc[::-1].reset_index(drop=True)
            
        merge_df.rename(columns={
        "Date": "date",
        "Transaction": "particulars",
        "out": "debit",
        "in": "credit",
        "Balance": "balance"
        }, inplace=True)
    else:
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date2(df)
        merge_df=merge_split_rows2(df_filter)
        if not pd.to_datetime(merge_df['date'], format='%d %b %Y').is_monotonic_increasing:
            merge_df=merge_df.iloc[::-1].reset_index(drop=True)
            
        merge_df.rename(columns={
            "date": "date",
            "Particulars": "particulars",
            "Debit": "debit",
            "Credit": "credit",
            "Balance": "balance"
            }, inplace=True)
    
    return merge_df

    
   