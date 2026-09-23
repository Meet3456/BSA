import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
CONFIG_TYPE = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Card",
        "Description",
        "Amount",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            0.6
        ],
        "Card": [
            0.3,
            2.0
        ],
        "Description": [
            0.1,
            3.0
        ],
        "Amount": [
            0.2,
            0.3
        ],
        "Balance": [
            0.3,
            0.5
        ]

    }
}

def convert_date_format(df, col_name):
    df = df.copy()
    
    df[col_name] = pd.to_datetime(df[col_name], format="%d/%m/%Y", errors='coerce')
    df[col_name] = df[col_name].dt.strftime("%Y-%m-%d")
    
    return df

def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    #added pattern pattern3 because date here was like 31/12/2025
    pattern3 = r'\d{1,2}/\d{1,2}/\d{2,4}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val) or re.match(pattern2, val) or re.match(pattern3, val):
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
            if (pd.isna(next_row['Date']) or str(next_row['Date']).strip() == '') :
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

def clean_money_columns(temp):
    """
    Extracts valid monetary values from transaction cols - 'Incoming', 'Outgoing','Balance','Amount' columns.
    Keeps only rows where 'Amount' and at least one of 'Incoming' or 'Outgoing' 
    contain proper decimal numbers. Non-numeric values become NaN, and invalid rows are dropped.
    """
    #incoming_col = 'Incoming'
    #outgoing_col = 'Outgoing'
    amount_col = 'Amount'
    balance_col = 'Balance'
    money_cols = [amount_col, balance_col]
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
    
    &
    
    (
        temp[f'{amount_col}_clean'].notna()
        #temp[f'{incoming_col}_clean'].notna()
        #|
        #temp[f'{outgoing_col}_clean'].notna()
    )
    )

    clean_df = temp[valid_rows].copy()
    helper_cols = [
        f'{col}_clean' for col in money_cols
    ]

    clean_df.drop(columns=helper_cols, inplace=True)
    #rejected_df = temp[~valid_rows].copy()
    
    return clean_df

def date_filler(df):
    """
    Fills missing dates in a DataFrame by propagating the last valid date forward.
    If the first row has a missing date, it will remain NaN.

    Args:
        df: DataFrame with a 'date' column

    Returns:
        DataFrame with missing dates forward-filled.
    """
    df = df.copy()
    df['Date'] = df['Date'].replace('', pd.NA)  # in case blanks are '' not NaN
    df['Date'] = df['Date'].ffill()
    return df

def zempler_parser(payload):
    data = add_single_line_words_to_json(payload)
    extracted_rows_coordinates=  extract_by_coordinates(CONFIG_TYPE,data,table_filter=False,y_proximity=0.15)
    df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.2,not_merge=True)

    merge_df=merge_split_rows1(df)
    #Some rows have missng dates to misalignment
    filled_df = date_filler(merge_df)



    #For removing footer rows 
    cleaned_df = clean_money_columns(filled_df)

    sort_dates = pd.to_datetime(
    cleaned_df['Date'],
    format='%d/%m/%Y',
    dayfirst=True   
    )


    cleaned_df = (
    cleaned_df.assign(_date=sort_dates)
    .groupby('_date', group_keys=False, sort=True)
    .apply(lambda x: x.iloc[::-1])
    .drop(columns='_date')
    .reset_index(drop=True)
    )

    cleaned_df=convert_date_format(cleaned_df,col_name="Date")

    cleaned_df.rename(columns = {"Date": "date",
    "Description": "particulars",
    "Amount": "amt",
    "Balance": "balance"
    }, inplace=True)




    return cleaned_df