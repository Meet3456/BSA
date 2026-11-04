import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Completed",
        "Description",
        "In",
        "Out",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Completed": [
            0.1,
            0.2
        ],
        "Description": [
            0,
            3.2
        ],
        "In": [
            5.5,
            1
        ],
        "Out": [
            2.3,
            0.2
        ],
        "Balance": [
            0.8,
            0.2
        ],
    }
}

def filter_rows(dataframe):
    Date_PATTERN = r'\b\d{2}/\d{2}/\d{4}\b'
    Money_PATTERN =  r'-?\b\d{1,3}(,\d{3})*\.\d{2}\sGBP\b'
    df = dataframe[dataframe['Completed'].astype(str).apply(lambda x: re.match(Date_PATTERN, x) is not None or x == "")]
    df = df[df['Balance'].astype(str).apply(lambda x: re.match(Money_PATTERN, x) is not None or x == "")]
    df = df[df['In'].astype(str).apply(lambda x: re.match(Money_PATTERN, x) is not None or x == "")]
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
            if pd.isna(next_row['Completed']) or str(next_row['Completed']).strip() == '':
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

def omega_parser(payload)-> pd.DataFrame:
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    processed_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.09 ,not_merge=True )
    filtered_rows = filter_rows(processed_rows)
    merged_rows = merge_split_rows(filtered_rows)
    merged_rows.rename(columns={
        "Completed": "date",
        "Description": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
    }, inplace=True)

    return merged_rows
