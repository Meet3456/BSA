import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "TRANSACTION",
        "IN",
        "OUT",
        "ACCOUNT"
    ],
    "description_column": "Description",
    "columns": {
        "DATE": [
            0.1,
            2
        ],
         "TRANSACTION": [
            0.1,
            2.7
        ],
        "IN": [
            4,
            0.1
        ],
        "OUT": [
            1.5,
            0.1
        ],
        "ACCOUNT": [
            0.7,
            0.5
        ]

    }
}



CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "TRANSACTION",
        "IN",
        "OUT",
        "BALANCE"
    ],
    "description_column": "Description",
    "columns": {
        "DATE": [
            0,
            0.9
        ],
         "TRANSACTION": [
            0,
            1.1
        ],
        "IN": [
            3,
            0
        ],
        "OUT": [
            1.2,
            0
        ],
        "BALANCE": [
            0.7,
            0
        ]

    }
}

CONFIG_TYPE3 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "TRANSACTION",
        "VALUE",
        "BALANCE"
    ],
    "description_column": "Transaction",
    "columns": {
        "DATE": [
            0.2,
            1.2
        ],

        "TRANSACTION": [
            0.1,
            0.8
        ],

        "VALUE": [
            0.9,
            0.1
        ],
        "BALANCE": [
            0.3,
            0.1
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

    # pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern = r'^\d{2}/\d{2}/\d{4}$'
    valid_indices = []

    for i, val in enumerate(df["DATE"]):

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
            if pd.isna(next_row['DATE']) or str(next_row['DATE']).strip() == '':
                continuation_text = str(next_row['TRANSACTION']).strip()
                # Append the continuation text to the current row's description
                if continuation_text and continuation_text != 'nan':
                    row['TRANSACTION'] = str(row['TRANSACTION']).strip() + ' ' + continuation_text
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
            if pd.isna(next_row['DATE']) or str(next_row['DATE']).strip() == '':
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


def filter_transactions(df):
    return df[
        ~(
            (df["DATE"].isna() | (df["DATE"].astype(str).str.strip() == ""))
            &
            ~df["TRANSACTION"].astype(str).str.strip().str.endswith(")")
        )
    ].reset_index(drop=True)

def convert_date_format(df, col_name):
    df = df.copy()
    
    df[col_name] = pd.to_datetime(df[col_name], format="%d/%m/%Y", errors='coerce')
    df[col_name] = df[col_name].dt.strftime("%Y-%m-%d")
    
    return df
 
def starling_parser(payload):
 
    # data = add_single_line_words_to_json(payload,y_threshold=0.05)
    # extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    # merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.22,not_merge=False)

 
    bank_name = 'starling'

    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)

    if len(extrated_rows_coordinates):
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        drop_rows=filter_transactions(df_filter)
        merge_df1=merge_split_rows(drop_rows)
        merge_df=convert_date_format(merge_df1,col_name="DATE") 

        merge_df.rename(columns={
            "DATE": "date",
            "TRANSACTION": "particulars",
            "IN": "credit",
            "OUT": "debit",
            "ACCOUNT": "balance"
            }, inplace=True)

    elif   len(extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False))>0:
        extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False,header_present=True)
        df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        merge_df = merge_split_rows2(df)
        merge_df = merge_df[merge_df['DATE'].astype(str).apply(lambda x: re.match( r'^(0[1-9]|[12][0-9]|3[01])[- /.](0[1-9]|1[012])[- /.]\d{4}$', x) is not None)]
        merge_df.rename(columns={
                        "DATE": "date",
                        "TRANSACTION": "particulars",
                        "VALUE": "amt",
                        "BALANCE": "balance"
                    }, inplace=True)
        # merge_df = generalised_postprocess.amt_col_postprocess(merge_df)   
        
    else:
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
        df_filter = filter_rows_by_date(df)
        drop_rows=filter_transactions(df_filter)
        merge_df=merge_split_rows(drop_rows)
        merge_df.rename(columns={
            "DATE": "date",
            "TRANSACTION": "particulars",
            "IN": "credit",
            "OUT": "debit",
            "BALANCE": "balance"
            }, inplace=True)      
                

    return merge_df
