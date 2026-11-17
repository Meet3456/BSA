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
        "Description",
        "In",
        "Out",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.5,
            1.5
        ],
        "Description": [
            0.1,
            1.9
        ],
        "In": [
            4,
            3
        ],
         "Out": [
            3,
            1.8
        ],
        "Balance": [
            0.2,
            0.5
        ]

    }
}
CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "DESCRIPTION",
        "TYPE",
        "IN",
        "OUT",
        "BALANCE"
    ],
    "description_column": "DESCRIPTION",
    "columns": {
        "DATE": [
            0.5,
            1.5
        ],
        "DESCRIPTION": [
            0.1,
            2.0
        ],
        "TYPE": [
            1,
            1
        ],
        "IN": [
            4,
            3
        ],
         "OUT": [
            3,
            1.8
        ],
        "BALANCE": [
            0.2,
            0.5
        ]
 
    }
}
CONFIG_TYPE3= {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Type",
        "Details",
        "In",
        "Out",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.5,
            1.3
        ],
        "Type": [
            0.1,
            0.8
        ],
        "Details": [
            0.2,
            6.0
        ],
        "In": [
            4,
            3.5
        ],
         "Out": [
            2.5,
            1.8
        ],
        "Balance": [
            0.2,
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
def drop_rows_with_non_date_values(df, date_col, date_format):
    cleaned_df = df.copy()
    # Replace non-breaking spaces and collapse multiple spaces into one
    date_series = (
        cleaned_df[date_col]
        .astype("string")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    valid_dates = pd.to_datetime(date_series, format=date_format, errors="coerce")
    cleaned_df = cleaned_df.loc[valid_dates.notna()].copy()
    cleaned_df[date_col] = date_series.loc[valid_dates.notna()]
    return cleaned_df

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
                continuation_text = str(next_row['Details']).strip()
                if continuation_text and continuation_text != 'nan':
                    row['Details'] = str(row['Details']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)
def checker(data):
        extrated_rows_coordinates_1 = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        
        
        if len(extrated_rows_coordinates_1)!=0:
            type_of_file =1
        else :
            type_of_file =2
        
        return type_of_file

def bank_of_scotland_parser(payload):
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates_1 = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    extrated_rows_coordinates_2 = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
    extracted_rows_coordinates_3 = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)

    
    if len(extrated_rows_coordinates_1)!=0:
        #print("Used type 1")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    
        
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)
        df_filter = filter_rows_by_date(df)
        df_filter.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "In": "credit",
            "Out": "debit",
            "Balance": "balance"
            }, inplace=True)
        return df_filter
    
    elif len(extrated_rows_coordinates_2)!=0:
        #print("used type 2")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
 
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=True)
        
        df.rename(columns = {"DATE": "date",
        "DESCRIPTION": "particulars",
        "IN": "credit",
        "OUT": "debit",
        "BALANCE": "balance"
        }, inplace=True)
 
        return df

    elif len(extracted_rows_coordinates_3)!=0:
        #print("used type 3")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)
 
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=True)
        df = merge_split_rows1(df)
        df = clean_money_columns(df)
        # Make sure date_col matches your exact column name (e.g., "Date" or "date")
        df = drop_rows_with_non_date_values(df, date_col="Date", date_format="%d %b %y")
        df.rename(columns = {"Date": "date",
        "Type":"type",
        "Details": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
        }, inplace=True)
        return df
 
 
 