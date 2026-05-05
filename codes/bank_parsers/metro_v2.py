import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Transaction",
        "Amount",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.2,
            1.5
        ],
        "Transaction": [
            0.1,
            2.5
        ],
        "Amount": [
            1,
            0.3
        ],
        "Balance": [
            1,
            0.2
        ]

    }
}

CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Out",
        "In",
        "Balance"
        
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            1.2,
            0.5
        ],
        "Description": [
            0.8,
            1
        ],
        "Out": [
            1,
            2
        ],
         "In": [
            2,
            4
        ],
        "Balance": [
            0,
            1
        ]

    }
}
CONFIG_TYPE3 = {   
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
            0.3,
            1.5
        ],
        "Transaction": [
            0.2,
            2
        ],
        "out": [
            1,
            1.5
        ],
         "in": [
            3,
            3
        ],
        "Balance": [
            0,
            0.5
        ]

    }
}

CONFIG_TYPE4 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "TRANSACTION",
        "OUT",
        "IN",
        "BALANCE"
        
    ],
    "description_column": "Description",
    "columns": {
        "DATE": [
            0.3,
            1.5
        ],
        "TRANSACTION": [
            0.2,
            2.5
        ],
        "OUT": [
            2,
            0
        ],
         "IN": [
            4,
            0
        ],
        "BALANCE": [
            0.5,
            0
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
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val) or re.match(pattern2, val):
            valid_indices.append(i)
        else:
            break   # stop when text like "Card payments" appears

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
                # Append the continuation text to the current row's description
                continuation_text = str(next_row['Transaction']).strip()
                if continuation_text and continuation_text != 'nan':
                    row['Transaction'] = str(row['Transaction']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)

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
            if ((pd.isna(next_row['DATE'])or str(next_row['DATE']).strip() == '')
                and (pd.isna(next_row['BALANCE']) or str(next_row['BALANCE']).strip() == '')):
                
                # Append the continuation text to the current row's description
                continuation_text = str(next_row['TRANSACTION']).strip()
                if continuation_text and continuation_text != 'nan':
                    row['TRANSACTION'] = str(row['TRANSACTION']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)


 
 
def metro_parser(payload):
 
    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    extrated_rows_coordinates2 = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=True)
    extrated_rows_coordinates4 = extract_by_coordinates(CONFIG_TYPE4,data,table_filter=True)
    if len(extrated_rows_coordinates):
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        merge_df=merge_split_rows(df_filter)
        merge_df.rename(columns={
            "Date": "date",
            "Transaction": "particulars",
            "Amount":"amt",
            "Balance": "balance"
        }, inplace=True)
        
    elif len(extrated_rows_coordinates2):
        df = process_and_merge(extrated_rows_coordinates2,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        merge_df=merge_split_rows1(df_filter)
        merge_df.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "In": "credit",
            "Out": "debit",
            "Balance": "balance"
            }, inplace=True)
        
    elif len(extrated_rows_coordinates4):
        df = process_and_merge(extrated_rows_coordinates4,Y_THRESHOLD=0.4,not_merge=True)
        merge_df=merge_split_rows2(df)
        merge_df.rename(columns={
            "DATE": "date",
            "TRANSACTION": "particulars",
            "IN": "credit",
            "OUT": "debit",
            "BALANCE": "balance"
            }, inplace=True)
    
    else:
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=True)
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        merge_df=merge_split_rows(df_filter)
        merge_df.rename(columns={
            "Date": "date",
            "Transaction": "particulars",
            "in": "credit",
            "out": "debit",
            "Balance": "balance"
            }, inplace=True)
    
    return merge_df