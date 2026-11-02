import pandas as pd
import re
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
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
            0.2,
            1.5
        ],
        "Description": [
            0.3,
            3
        ],
        "out": [
            2,
            0.3
        ],
        "in": [
            5,
            0.3
        ],

         "Balance": [
            0.5,
            0.3
        ]

    }
}


def filter_rows_by_date_2(data):
    df = data.reset_index(drop=True).copy()

    date_patterns = (
        r'^\d{1,2}\s[A-Za-z]{3}\s\d{4}$',
        r'^\d{1,2}\s[A-Za-z]{4}\s\d{4}$',
    )
    valid_indices = []
    for index, row in df.iterrows():
        date = str(row["Date"]).strip()
        description = str(row["Description"]).strip()

        valid_date = any(re.match(pattern, date) for pattern in date_patterns)

        if valid_date or (date in ("", "nan", "None") and description not in ("", "nan", "None")):
            valid_indices.append(index)
        # if date == "Card payments":
        #     break	
    df = df.iloc[valid_indices].reset_index(drop=True)
    df = df[df['in'].astype(str).apply(lambda x: re.match(r'^-?[$£€]?\d{1,3}(?:[\s,]?\d{3})*(?:\.\d{2})?$', x) is not None or re.match(r'^\$\d{1,3}( \d{3})*\.\d{2}$', x) is not None or x == "")]
    df = df[df['out'].astype(str).apply(lambda x: re.match(r'^-?[$£€]?\d{1,3}(?:[\s,]?\d{3})*(?:\.\d{2})?$', x) is not None or re.match(r'^\$\d{1,3}( \d{3})*\.\d{2}$', x) is not None or x == "")]
    df = df[df['Balance'].astype(str).apply(lambda x: re.match(r'^-?[$£€]?\d{1,3}(?:[\s,]?\d{3})*(?:\.\d{2})?$', x) is not None or re.match(r'^-?[£€]?\d{1,3}(?:[\s,]?\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]

    df.drop(df[df['Description']=='There were no transactions during'].index , inplace=True)
    return df 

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
                continuation_text = str(next_row['Description']).strip()
                if continuation_text and continuation_text != 'nan':
                    row['Description'] = str(row['Description']).strip() + ' ' + continuation_text
                j += 1
            else:
                break
        
        merged_rows.append(row)
        i = j
    
    return pd.DataFrame(merged_rows).reset_index(drop=True)

def arrange_records(merge_df):
    is_ascending = pd.Series(pd.to_datetime(merge_df['Date']).unique()[:3]).is_monotonic_increasing
    merge_df['Parsed_Date'] = pd.to_datetime(merge_df['Date'], errors='coerce')

    # 3. Create a helper column capturing the original order/index
    merge_df['original_order'] = merge_df.index

    # 4. SORT: Dates go Forward (True), but same-day records go Backward (False)
    df_sorted = merge_df.sort_values(
        by=['Parsed_Date', 'original_order'], 
        ascending=[True, is_ascending]
    ).reset_index(drop=True)

    # 5. Clean up the helper columns
    df_sorted = df_sorted.drop(columns=['Parsed_Date', 'original_order'])
    return df_sorted

def revolut_parser(payload)-> pd.DataFrame:
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    df_filter = filter_rows_by_date_2(df)
    merge_df=merge_split_rows(df_filter)
    # Arranging Dates for Splitted statements
    merge_df  = arrange_records(merge_df)
    # Removing rows without balance for removing Reverted Transactions
    merge_df = merge_df[merge_df['Balance']!='']
    merge_df.rename(columns={
    "Date": "date",
    "Description": "particulars",
    "in": "credit",
    "out": "debit",
    "Balance": "balance"
    }, inplace=True)
    
    return merge_df
