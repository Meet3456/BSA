import pandas as pd
import re
import pandas as pd
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Credits",
        "Debits",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            1
        ],
         "Description": [
            0.1,
            5
        ],
        "Credits": [
            0.5,
            0.1
        ],
        "Debits": [
            0.5,
            0.1
        ],
        "Balance": [
            0.5,
            0.1
        ]

    }
}


CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Credits",
        "Debits",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            1
        ],
         "Description": [
            0.1,
            2.5
        ],
        "Credits": [
            0.5,
            0.1
        ],
        "Debits": [
            0.5,
            0.1
        ],
        "Balance": [
            0.5,
            0.1
        ]

    }
}

CONFIG_TYPE3 = {   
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
            1,
            1
        ],
         "Description": [
            1,
            1
        ],
        "In": [
            3,
            3
        ],
        "Out": [
            2,
            2
        ],
        "Balance": [
            0.1,
            0.5
        ]

    }
}
CONFIG_TYPE4 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Narrative",
        "Transaction",
        "Debit",
        "Credit",
        "Balance"
    ],
    "description_column": "Narrative",
    "columns": {
        "Date": [
            0.1,
            1.5
        ],
         "Narrative": [
            0.1,
            3.6
        ],
        "Transaction": [
            .1,
            0.8
        ],
        "Debit": [
            1.5,
            0.3
        ],
        "Credit": [
            1.5,
            0.1
        ],
        "Balance": [
            1,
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

    pattern = r'^\d{1,2}(st|nd|rd|th)\s[A-Za-z]{3,4}$'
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
            break   # stop when text like "Card payments" appears
    df = df.iloc[valid_indices]
    df = df[df['Description'].str.strip() != 'Brought forward balance']
    return df



def merge_split_rows(df):
    merged_rows = []
    i = 0

    def is_bfb(row):
        return 'brought forward balance' in str(row['Description']).lower()

    def is_empty_date(val):
        return pd.isna(val) or str(val).strip() == ''

    while i < len(df):
        row = df.iloc[i].copy()

        # If current row itself is BFB → just add it
        if is_bfb(row):
            merged_rows.append(row)
            i += 1
            continue

        j = i + 1
        bfb_rows_before = []
        bfb_rows_after = []

        while j < len(df):
            next_row = df.iloc[j]

            # ---- HANDLE BFB ----
            if is_bfb(next_row):
                # Decide placement based on whether merging already started
                if j == i + 1:
                    # Comes immediately → BEFORE merge
                    bfb_rows_before.append(next_row.copy())
                else:
                    # Comes after continuation → AFTER merge
                    bfb_rows_after.append(next_row.copy())
                j += 1
                continue

            # ---- NORMAL MERGE ----
            if is_empty_date(next_row['Date']):
                continuation_text = str(next_row['Description']).strip()
                continuation_Credits = str(next_row['Credits']).strip()
                continuation_Debits = str(next_row['Debits']).strip()
                continuation_Balance = str(next_row['Balance']).strip()

                if continuation_text and continuation_text != 'nan':
                    row['Description'] = str(row['Description']).strip() + ' ' + continuation_text

                if continuation_Credits and continuation_Credits != 'nan':
                    row['Credits'] = str(row['Credits']).strip() + ' ' + continuation_Credits

                if continuation_Debits and continuation_Debits != 'nan':
                    row['Debits'] = str(row['Debits']).strip() + ' ' + continuation_Debits

                if continuation_Balance and continuation_Balance != 'nan':
                    row['Balance'] = str(row['Balance']).strip() + ' ' + continuation_Balance

                j += 1
            else:
                break

        # 🔥 Insert in correct order
        merged_rows.extend(bfb_rows_before)
        merged_rows.append(row)
        merged_rows.extend(bfb_rows_after)

        i = j

    return pd.DataFrame(merged_rows).reset_index(drop=True)

def drop_brought_forward_balance(df):
    """
    Remove rows where Description is 'Brought forward balance'
    (case-insensitive, ignores extra spaces)
    """

    mask = df["Description"].astype(str).str.strip().str.lower() != "brought forward balance"
    
    return df[mask].reset_index(drop=True)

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

def convert_date_format(df, col_name):
    df = df.copy()
    
    df[col_name] = pd.to_datetime(df[col_name], format="%d/%m/%Y", errors='coerce')
    df[col_name] = df[col_name].dt.strftime("%Y-%m-%d")
    
    return df
 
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


def remove_footer_rows(df):
    description = (
        df['Description']
        .astype('string')
        .str.strip()
    )

    balance = (
        df['Balance']
        .astype('string')
        .str.strip()
    )

    footer_mask = (
        description.isna() | description.eq('')
    ) & balance.notna() & balance.ne('')
    

    return df.loc[~footer_mask].reset_index(drop=True)

def santander_parser(payload):
    data = add_single_line_words_to_json(payload)

    extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,header_present=True)

    if len(extracted_rows_coordinates):
        df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)

        if not df["Credits"].replace("", pd.NA).isna().all():
            df_filter = filter_rows_by_date(df)
            merge_df = merge_split_rows(df_filter)
            merge_df1 = drop_brought_forward_balance(merge_df)
            #merge_df = convert_date_format(merge_df1,col_name="Date")
            merge_df.rename(columns={
                "Date": "date",
                "Description": "particulars",
                "Credits": "credit",
                "Debits": "debit",
                "Balance": "balance"
            }, inplace=True)
            #display("Used CONFIG_TYPE1")

        else:
            extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False,header_present=True)

            
            df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)
            df_filter = filter_rows_by_date(df)
            merge_df = merge_split_rows(df_filter)
            #merge_df = convert_date_format(merge_df1,col_name="Date")
            merge_df.rename(columns={
                "Date": "date",
                "Description": "particulars",
                "Credits": "credit",
                "Debits": "debit",
                "Balance": "balance"
            }, inplace=True)
            #display("Used CONFIG_TYPE2")

    else:
        extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False,header_present=True)

        if len(extracted_rows_coordinates):
            df = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.4,not_merge=True)

            merge_df1 = merge_split_rows2(df)
            merge_df = convert_date_format(merge_df1,col_name="Date")

            merge_df.rename(columns={
                "Date": "date",
                "Description": "particulars",
                "In": "credit",
                "Out": "debit",
                "Balance": "balance"
            }, inplace=True)
            #display("Used CONFIG_TYPE3")

        else:
            extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE4,data,table_filter=False,header_present=True)

            df = process_and_merge(
                extracted_rows_coordinates,Y_THRESHOLD=0.2,not_merge=False)

            merge_df1 = clean_money_columns(df)
            merge_df = convert_date_format(merge_df1,col_name="Date")

            merge_df.rename(columns={
                "Date": "date",
                "Narrative": "particulars",
                "Transaction": "transaction",
                "Debit": "debit",
                "Credit": "credit",
                "Balance": "balance"
            }, inplace=True)
            #display("Used CONFIG_TYPE4")

    return merge_df