import pandas as pd
import re
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "Description",
        "Credit",
        "Debit",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "DATE": [
            0,
            1.3
        ],
        "Description": [
            0,
            3.5
        ],
        "Credit": [
            0.2,
            1.2
        ],
        "Debit": [
            0,
            1.2
        ],
        "Balance": [
            0.3,
            0.5
        ],
    }
}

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

def habib_parser(payload):
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.14 ,not_merge=False )
    DATE_PATTERN = r'^\d{2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}$'

    df = merged_rows[merged_rows['DATE'].astype(str).apply(lambda x: re.match(DATE_PATTERN, x) is not None or x == "")]
    # df = df[df['BALANCE'].astype(str).apply(lambda x: re.match(r'^-?£?\d{1,3}(,\d{3})*\.\d{2}\sCR$', x) is not None or x == "")]
    merged_rows = merge_split_rows(df)
    merged_rows.rename(columns={
        "DATE": "date",
        "Description": "particulars",
        "Credit": "credit",
        "Debit": "debit",
        "Balance": "balance"
    }, inplace=True)
    return merged_rows
