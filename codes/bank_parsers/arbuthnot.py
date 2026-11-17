import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Value",
        "Transaction",
        "Out",
        "In",
        "Balance"
    ],
    "description_column": "Transaction",
    "columns": {
        "Date": [
            0,
            1.3
        ],
        "Value": [
            0.3,
            1.2
        ],
        "Transaction": [
            0,
            2.5
        ],
        "Out": [
            2.2,
            0.1
        ],
        "In": [
            4,
            0.1
        ],
        "Balance":[
            1,
            0.1
        ]
    }
}

def _is_empty(val) -> bool:
    """True when val is NaN, None, or a whitespace-only string."""
    if pd.isna(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False

def _has_value(val) -> bool:
    return not _is_empty(val)

def merge_split_rows_type(df):
    """
    Read, clean, and merge Royal Bank of Scotland Type 3 CSV.

    Continuation rows are identified by having an empty 'Type' column
    (and typically an empty 'Entry' column as well). Their 'Transaction'
    text is appended to the preceding row's 'Transaction' column.

    Parameters
    ----------
    dataframe : pd.DataFrame
        DataFrame containing the extracted rows from the PDF.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with merged transaction rows.
    """
    
    rows_to_drop = []
    for idx in range(1, len(df)):
        if _is_empty(df.loc[idx, "Date"]):
            # Find the preceding non-dropped row
            prev = idx - 1
            while prev in rows_to_drop and prev >= 0:
                prev -= 1

            if prev >= 0:
                # Append Transaction text
                if  not _has_value(df.loc[idx, "Date"]):
                    # multi_line_cols = ["Transaction"]  # Add other columns here if needed
                    # for col in multi_line_cols:
                    if _has_value(df.loc[idx, 'Transaction']):
                        df.loc[prev, 'Transaction'] = (
                            str(df.loc[prev, 'Transaction']).strip()
                            + " "
                            + str(df.loc[idx, 'Transaction']).strip()
                        )

                rows_to_drop.append(idx)

    if rows_to_drop:
        df.drop(rows_to_drop, inplace=True)
        df.reset_index(drop=True, inplace=True)
    
    df.drop(columns=['Value'],inplace=True)

    return df

def clean_df(df):
    df = df[df['Date'].astype(str).apply(lambda x: re.match( r'^(0[1-9]|[12][0-9]|3[01])-(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)-\d{2}$', x) is not None or x == "")]
    df = df[df['Balance'].astype(str).apply(lambda x: re.match( r'\b\d+(?:\.\d{1,2})?\b', x) is not None or x == "")]
    df = df[df['In'].astype(str).apply(lambda x: re.match( r'\b\d+(?:\.\d{1,2})?\b', x) is not None or x == "")]
    df = df[df['Balance'].astype(str).apply(lambda x: re.match( r'\b\d+(?:\.\d{1,2})?\b', x) is not None or x == "")]
    df.reset_index(drop=True, inplace=True)
    return df

def arbuthnot_parser(payload):
    data = add_single_line_words_to_json(payload ,y_threshold=0.19)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True,header_present=False)
    extract_rows = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    cleaned_df = clean_df(extract_rows)
    merged_rows = merge_split_rows_type(cleaned_df)
    merged_rows.rename(columns={
        "Date": "date",
        "Transaction": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
    }, inplace=True)
    print("TMS Parser v2 executed successfully.")
    return merged_rows
    