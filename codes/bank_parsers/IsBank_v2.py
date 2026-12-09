import pandas as pd
import numpy as np


from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
CONFIG_TYPE = {   
    "row_offset": 0.2,
    "headers": [
        "Transaction",
        "Debit",
        "Credit",
        "Balance",
        "Explanation"
    ],
    "description_column": "Balance",
    "columns": {
        "Transaction": [
            0.1,
            0.5
        ],
         "Debit": [
            1,
            1
        ],
        "Credit": [
            1,
            1
        ],
        "Balance": [
            0.5,
            0.5
        ],
        "Explanation": [
            1.2,
            1.3
        ]

    }
}



def clean_money_columns(temp):
    """Convert European-formatted Balance values to numbers and split valid rows."""
    balance_col = "Balance"
    clean_col = f"{balance_col}_clean"
    temp = temp.copy()
    money_cols = ["Debit", "Credit", "Balance"]

    for col in money_cols:
        cleaned = (
            temp[col]
            .astype("string")
            .str.strip()
            .str.replace(".", "", regex=False)   # Remove thousands separators
            .str.replace(",", ".", regex=False)  # Convert decimal separator
        )
        temp[col] = pd.to_numeric(cleaned, errors="coerce")

    valid_rows = temp[balance_col].notna()

    clean_df = temp.loc[valid_rows].copy()

    return clean_df
def remove_footer_rows(df):
    description = (
        df['Explanation']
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


def isbank_parser(payload):

    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE,data,table_filter=False)

    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.24,not_merge=False)

    cleaned_df = clean_money_columns(merge_df)
    cleaned_df = remove_footer_rows(cleaned_df)

    cleaned_df.rename(columns={
        "Transaction": "date",
        "Debit": "debit",
        "Credit": "credit",
        "Balance": "balance",
        "Explanation": "particulars"
        }, inplace=True) 

    return cleaned_df



