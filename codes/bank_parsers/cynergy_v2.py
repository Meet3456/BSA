import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

 
CONFIG_TYPE1 =  {   
    "row_offset": 0.2,
    "headers": [
        "Posting",
        "Payment",
        "Paid",
        "out",
        "Balance"
    ],
    "description_column": "Payment",
    "columns": {
        "Posting": [
            0,
            0
        ],
        "Payment": [
            0,
            2
        ],
        "Paid": [
            0.2,
            1
        ],
        "out": [
            -4,
            5.5
        ],
        "Balance":[
            0,
            0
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

    pattern1 = r'^\d{2}[A-Za-z]{3}\d{2}$'
    valid_indices = []

    for i, val in enumerate(df["Posting"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern1, val):
            valid_indices.append(i)
        else:
            continue # stop when text like "Card payments" appears
    return df.iloc[valid_indices]

def clean_balance_page(df):
    df["Balance"] = df["Balance"].apply(
        lambda x: re.sub(r'\s+Page\s+\d+\b', '', str(x), flags=re.IGNORECASE)
        if pd.notna(x) else x
    )
    return df

def cynergy_parser(payload):

    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.15,not_merge=False)
    df_filter_date = filter_rows_by_date(merged_rows)
    df_filter_balance=clean_balance_page(df_filter_date)
    df_filter_balance.rename(columns={
        "Posting": "date",
        "Payment": "particulars",
        "out": "credit",
        "Paid": "debit",
        "Balance": "balance"
        }, inplace=True)


    return df_filter_balance