import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE = {   
    "row_offset": 0.3,
    "headers": [
        "Description",
        "Incoming",
        "Outgoing",
        "Amount"
    ],
    "description_column": "Description",
    "columns": {
        "Description": [
            0.1,
            6.5
            
        ],
        "Incoming": [
            0.1,
            0.5
        ],
        "Outgoing": [
            0.5,
            0.5
        ],
        "Amount": [
            0.8,
            0.4
        ]

    }
}

def date_from_description1(df)-> pd.DataFrame:
    """
    Extracts 'DD Month YYYY' from Description if followed by 'Transaction' or 'Card Ending'.
    Raises ValueError if any row fails to match, listing row indices and descriptions.
    """
    date_pattern = re.compile(
    r'(\d{1,2}\s+[A-Za-z]+\s+\d{4})'
    r'(?=.*?(?:Transaction\s*:?|Card\s*ending))',
    flags=re.IGNORECASE | re.DOTALL
)

    dates = []
    failed_rows = []
    no_date = None 

    for i, desc in enumerate(df['Description']):
        try:
            match = date_pattern.search(str(desc))
            if match:
                dates.append(match.group(1))
            else :
                dates.append(no_date)
                
        except Exception as e:
            print(f"Error processing row {i}: {e}")
            failed_rows.append((i, desc))
    if failed_rows:
        msg = "Date extraction failed for rows:\n"
        msg += "\n".join([f"Row {i}: {desc}" for i, desc in failed_rows])
        raise ValueError(msg)
    df.insert(0, "Date", dates)
    print(f"Added date column successfully with {len(dates)} entries")
    return df




def clean_money_columns_new(temp):
    """Clean monetary columns while retaining valid leading OCR-spilled amounts."""
    temp = temp.copy()
    incoming_col = 'Incoming'
    outgoing_col = 'Outgoing'
    balance_col = 'Amount'
    money_cols = [incoming_col, outgoing_col, balance_col]

    for col in money_cols:
        raw_str = (
            temp[col]
            .astype('string')
            .str.strip()
            .str.replace(',', '', regex=False)
        )

        # An amount must begin the cell, so "Ref 12.34" remains invalid.
        # Trailing OCR/table-spillover text is allowed, e.g. "522.84 NAME".
        extracted = raw_str.str.extract(
            r'^[£$€]?\s*(-?\d+\.\d{2})(?=\s|$)'
        )[0]
        temp[f'{col}_clean'] = pd.to_numeric(extracted, errors='coerce')
    #Keeps only rows where 'Amount' and at least one of 'Incoming' or 'Outgoing' contain proper decimal numbers. 
    # Non-numeric values become NaN, and invalid rows are dropped.
    valid_rows = (
        temp[f'{balance_col}_clean'].notna()
        & (
            temp[f'{incoming_col}_clean'].notna()
            | temp[f'{outgoing_col}_clean'].notna()
        )
    )

    clean_df = temp.loc[valid_rows].copy()
    for col in money_cols:
        clean_df[col] = clean_df[f'{col}_clean']

    helper_cols = [f'{col}_clean' for col in money_cols]
    clean_df.drop(columns=helper_cols, inplace=True)
    return clean_df







def wise_parser(payload):

    data = add_single_line_words_to_json(payload)

    extrated_rows_coordinates=  extract_by_coordinates(CONFIG_TYPE,data,table_filter=False)

    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.20,not_merge=False)

    df_with_date = date_from_description1(df)

    cleaned_with_date_df = clean_money_columns_new(df_with_date)


    cleaned_with_date_df.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "Incoming": "credit",
            "Outgoing": "debit",
            "Amount": "balance"
            }, inplace=True) 
    
    

    
    reversed_df = cleaned_with_date_df.iloc[::-1].reset_index(drop=True)

    return reversed_df




