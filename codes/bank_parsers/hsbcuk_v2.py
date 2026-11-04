import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1= {   
    "row_offset": 1,
    "headers": [
        "Date",
        "Description",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            2,
            1.7
        ],
        "Description": [
            0.2,
            1.1
        ],
        "out": [
            2.2,
            1.6
        ],
         "in": [
            3.7,
            2.8
        ],
        "Balance": [
            0.5,
            0.6
        ]

    }
}

CONFIG_TYPE2= {   
    "row_offset": 0.4,
    "headers": [
        "Date",
        "type",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "type",
    "columns": {
        "Date": [
            1,
            1.2
        ],
        "type": [
            2.8,
            5.7
        ],
        "out": [
            2.2,
            1.3
        ],
         "in": [
            3.7,
            1.2
        ],
        "Balance": [
            0.5,
            0.7
        ]

    }
}

CONFIG_TYPE3= {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Paid",
        "in",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            2,
            1.7
        ],
        "Description": [
            0.2,
            1.1
        ],
        "Paid": [
            0.3,
            2
        ],
         "in": [
            3.7,
            2.8
        ],
        "Balance": [
            0.5,
            0.6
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
    pattern3 = r'^\d{1,2}/\d{1,2}/\d{2,4}'
    #added pattern pattern3 because date in TSB was 2026-03-05
    pattern4= r'^\d{2,4}-\d{1,2}-\d{1,2}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or val is None or \
            re.match(pattern, val, flags=re.IGNORECASE) or \
            re.match(pattern2, val, flags=re.IGNORECASE) or \
            re.match(pattern3, val) or \
            re.match(pattern4, val):
            valid_indices.append(i)
        else:
              pass# dont include text like "Card payments" appears

    return df.iloc[valid_indices]

def merge_split_rows_t1(df):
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


def merge_split_rows_t2(df):
    ndf = df.copy()
    """
    Merges rows that were split across multiple lines back into single rows.
    A split row is identified by having a NaN/empty Date value,
    meaning it's a continuation of the previous row's description.
    
    Args:
        df: DataFrame with columns like Date, Description, out, in, Balance
    
    Returns:
        DataFrame with split rows merged
    """
    rows_to_drop  = []
    for i in range(1,len(df)):
        prev_row = i-1
        if not( ndf.iloc[i]['out']=='' and ndf.iloc[i]['in']=='' and ndf.iloc[i]['Balance']==''):
            # rows_to_drop.append(prev_row)

            while ndf.iloc[prev_row]['out']=='' and ndf.iloc[prev_row]['in']=='' and ndf.iloc[prev_row]['Balance']=='':
                rows_to_drop.append(prev_row)
                ndf.iloc[i]['type'] = str(ndf.iloc[prev_row]['type']+" " + ndf.iloc[i]['type'])
                ndf.iloc[i]['in'] = str(ndf.iloc[prev_row]['in']+" " + ndf.iloc[i]['in'])
                ndf.iloc[i]['out'] = str(ndf.iloc[prev_row]['out']+" " + ndf.iloc[i]['out'])
                ndf.iloc[i]['Balance'] = str(ndf.iloc[prev_row]['Balance']+" " + ndf.iloc[i]['Balance'])
                ndf.iloc[i]['Date'] = str(ndf.iloc[prev_row]['Date']+" " + ndf.iloc[i]['Date'])
                prev_row -=1

    ndf.drop(rows_to_drop , inplace = True)
    
    return ndf

def merge_split_rows_t3(df):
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


def clear_stmnt_end(df):
    """
    Extract valid statement blocks from a transaction DataFrame.

    A valid block starts at 'BALANCE BROUGHT FORWARD' and ends at
    'BALANCE CARRIED FORWARD'. Any rows outside such a block are treated
    as stray footer text and ignored.
    """
    holding_df = []

    # 'start' marks the first row of the current valid statement block.
    # None means we are currently outside a valid block.
    start = None

    # Use a simple forward scan so each row is checked in order.
    idx = 0
    while idx < len(df):
        val = df['type'].iloc[idx]

        # A new statement block begins here.
        if val == 'BALANCE BROUGHT FORWARD' or val == 'ORWARD':
            # print(f"[Block Start] Found {val} at index {idx}")
            start = idx

        # A statement block ends here.
        elif val == 'BALANCE CARRIED FORWARD':
            if start is not None:
                # print(f"[Block End] Found {val} at index {idx}. Keeping rows {start} to {idx}")
                holding_df.append(df.iloc[start:idx + 1])
                start = None
            else:
                print(f"[Warning] Found {val} at {idx} without a preceding BROUGHT FORWARD. Ignoring.")

        # Rows outside a valid block are stray text or page-footer content.
        else:
            if start is None:
                print(f"[Ignoring] Stray transaction at index {idx}: {val}")

        idx += 1

    # Combine all extracted statement blocks into one cleaned DataFrame.
    return pd.concat(holding_df, ignore_index=True) if holding_df else df.copy()


def HSBC_UK_parser(payload):
    data = add_single_line_words_to_json(payload)
    def checker(data):
        extrated_rows_coordinates_1 = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        extrated_rows_coordinates_2 = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        
        if len(extrated_rows_coordinates_1):
            type_of_file =1
        elif len(extrated_rows_coordinates_2):
            type_of_file =2 
        else :
            type_of_file =3
        
        return type_of_file
        

    doctype = checker(data)
    
    if doctype ==1:
        # print("Used type 1")
        extrated_rows_coordinates_1_tf = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        df = process_and_merge(extrated_rows_coordinates_1_tf,Y_THRESHOLD=0.2,not_merge=False)

        df_filter = filter_rows_by_date(df)
        df_merge =  merge_split_rows_t1(df_filter)
        df_merge.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "out": "credit",
            "in": "debit",
            "Balance": "balance"
            }, inplace=True) 
        
        return df_merge

    elif doctype == 2:
        # print("used type 2")
        extrated_rows_coordinates_2_tf = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        df_tf = process_and_merge(extrated_rows_coordinates_2_tf,Y_THRESHOLD=0.3,not_merge=True)
        df_filter_tf = filter_rows_by_date(df_tf)
        cleaned_data_tf = clear_stmnt_end(df_filter_tf)
        mrg_clean_df = merge_split_rows_t2(cleaned_data_tf)
        mrg_clean_df.rename(columns={
            "Date": "date",
            "type": "particulars",
            "out": "debit",
            "in": "credit",
            "Balance": "balance"
            }, inplace=True)

        return mrg_clean_df
    else : 
        # print("Used type 3 ")
        extrated_rows_coordinates_3_tf = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)

        df_t3 = process_and_merge(extrated_rows_coordinates_3_tf,Y_THRESHOLD=0.3,not_merge=False)
        df_filter = filter_rows_by_date(df_t3)
        merge_df = merge_split_rows_t3(df_filter)
        merge_df.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "Paid": "debit",
            "in": "credit",
            "Balance": "balance"
            }, inplace=True) 
        
        return merge_df