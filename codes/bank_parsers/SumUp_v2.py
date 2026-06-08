import pandas as pd
import re
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "date",
        "code",
        "type",
        "Reference",
        "Payment",
        "Status",
        "out",
        "Billing",
        "Fee",
        "Available"
    ],
    "description_column": "Type",
    "columns": {
        "date": [
            0,
            2.7
        ],
        "code": [
            3,
            0
        ],
        "type": [
            2.1,
            0
        ],
        "Reference": [
            0,
            1.5
        ],
        "Payment": [
            0,
            0.1
        ],
        "Status":[
            0,
            2.1
        ],
        "out": [
            2.5,
            0
        ],
        "Billing": [
            0,
            2
        ],
        "Fee": [
            0,
            1.5
        ],
        "Available": [
            0,
            0.2
        ],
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


def clean_SumUp(df):
    """
    Read, clean, and merge SumUp CSV.

    Continuation rows are identified by having an empty 'Date' column
    (and typically an empty 'Entry' column as well). Their 'Transaction' and 'reference'
    text is appended to the preceding row's 'Transaction' and 'reference' column.

    Parameters
    ----------
    input_path : str
        Path to the raw CSV (sumup.csv).
    output_path : str or None
        If provided, write the cleaned DataFrame here.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with merged transaction rows.
    """
    

    rows_to_drop = []

    for idx in range(1, len(df)):
        if _is_empty(df.loc[idx, "code"]):
            # Find the preceding non-dropped row
            prev = idx - 1
            while prev in rows_to_drop and prev >= 0:
                prev -= 1

            if prev >= 0:
                # Append Transaction text
                if _has_value(df.loc[idx, "date"]):
                    multi_line_cols = ["date", "Reference" , 'Payment']  # Add other columns here if needed
                    for col in multi_line_cols:
                        if _has_value(df.loc[idx, col]):
                            df.loc[prev, col] = (
                                str(df.loc[prev, col]).strip()
                                + " "
                                + str(df.loc[idx, col]).strip()
                            )

                rows_to_drop.append(idx)

    if rows_to_drop:
        df.drop(rows_to_drop, inplace=True)
        df.reset_index(drop=True, inplace=True)
    
    return df




def SumUp_parser(payload):
    bank_name = 'SumUp'
    data = add_single_line_words_to_json(payload ,y_threshold=0.18)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True,header_present=False)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    cleaned = clean_SumUp(merge_df)
    cleaned.rename(columns={
    "date": "date",
    "code": "particulars",
    "out": "debit",
    "Billing":"credit",
    "Available": "balance"
    }, inplace=True)
    clean_merge_df = cleaned[['date', 'particulars', 'debit', 'credit', 'balance']]
    return clean_merge_df
