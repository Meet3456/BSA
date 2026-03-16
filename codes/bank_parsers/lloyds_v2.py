import pandas as pd



from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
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
            0.2,
            1.5
        ],
        "Description": [
            0.5,
            2
        ],
        "In": [
            5,
            2
        ],
        "Out": [
            3,
            1.0
        ],
        "Balance": [
            0.3,
            0.7
        ]

    }
}

CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "In",
        "Out",
        "Balance"
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0.2,
            1.5
        ],
        "Details": [
            0.2,
            6
        ],
        "In": [
            5,
            3
        ],
        "Out": [
            1.5,
            1.5
        ],
        "Balance": [
            0.4,
            1.2
        ]

    }
}


def merge_rows_without_date(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merges rows that have no value in the 'Date' column into the previous row.
    
    For the previous row:
      - String columns: concatenate with a space separator
      - Numeric columns: keep the previous row's value (continuation row has NaN)
    
    Args:
        df: Input DataFrame with a 'Date' column
    
    Returns:
        New DataFrame with continuation rows merged into their preceding row
    """
    df = df.copy()
    result_rows = []

    for _, row in df.iterrows():
        # Check if Date is missing/NaN/empty
        date_val = row.get("Date", None)
        is_continuation = pd.isna(date_val) or str(date_val).strip() == ""

        if is_continuation and result_rows:
            prev_row = result_rows[-1]
            merged = {}
            for col in df.columns:
                prev_val = prev_row[col]
                curr_val = row[col]
                
                # Both non-null strings → concatenate
                if (
                    isinstance(prev_val, str)
                    and isinstance(curr_val, str)
                    and curr_val.strip()
                ):
                    merged[col] = f"{prev_val} {curr_val}".strip()
                # Current is null/empty → keep previous
                elif pd.isna(curr_val) or str(curr_val).strip() == "":
                    merged[col] = prev_val
                # Previous is null/empty → use current
                elif pd.isna(prev_val) or str(prev_val).strip() == "":
                    merged[col] = curr_val
                else:
                    merged[col] = prev_val  # Default: keep previous

            result_rows[-1] = merged  # Replace last row with merged version
        else:
            result_rows.append(row.to_dict())

    return pd.DataFrame(result_rows, columns=df.columns).reset_index(drop=True)


def remove_rows_after_closing_balance(df: pd.DataFrame, column: str = "Details") -> pd.DataFrame:
    """
    Remove all rows after (and optionally including) the 'STATEMENT CLOSING BALANCE' 
    row in the specified column.
    
    Args:
        df: Input DataFrame
        column: Column name to search in (default: "particulars")
        keep_closing_balance: Whether to keep the closing balance row itself
    
    Returns:
        Trimmed DataFrame
    """
    # Find the index position of the STATEMENT CLOSING BALANCE row
    mask = df[column].astype(str).str.strip().str.upper() == "STATEMENT CLOSING BALANCE"
    matching_indices = df.index[mask]
    
    if matching_indices.empty:
        print("Warning: 'STATEMENT CLOSING BALANCE' row not found. Returning original DataFrame.")
        return df
    
    # Take the first occurrence
    closing_balance_pos = df.index.get_loc(matching_indices[0])
    
    # Keep rows up to and including the closing balance row
    return df.iloc[:closing_balance_pos + 1].reset_index(drop=True)



def lloyds_parser(payload):

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    if len(extrated_rows_coordinates):
        final_merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19,not_merge=False)
        final_merge_df.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
        }, inplace=True)


    else:
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=True)
        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19,not_merge=True)
        final_merge_df = merge_rows_without_date(merge_df)
        final_merge_df = remove_rows_after_closing_balance(final_merge_df)


        final_merge_df.rename(columns={
        "Date": "date",
        "Details": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
        }, inplace=True)


    return final_merge_df