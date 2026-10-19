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
    "description_column": "Reference",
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


def clean_SumUp(df):
    rows_to_drop = []

    for idx in range(1, len(df)):
        if _is_empty(df.loc[idx, "code"]):
            prev = idx - 1
            while prev >= 0 and prev in rows_to_drop:
                prev -= 1

            if prev >= 0:
                # Only merge non-date columns
                merge_cols = ["code", "Reference", "Payment", "Status", "out", "Billing", "Fee", "Available"]

                for col in merge_cols:
                    prev_val = "" if _is_empty(df.loc[prev, col]) else str(df.loc[prev, col]).strip()
                    curr_val = "" if _is_empty(df.loc[idx, col]) else str(df.loc[idx, col]).strip()

                    if curr_val:
                        if prev_val:
                            df.loc[prev, col] = prev_val + " " + curr_val
                        else:
                            df.loc[prev, col] = curr_val

                rows_to_drop.append(idx)

    if rows_to_drop:
        ndf = df.drop(index=rows_to_drop).reset_index(drop=True)

    return ndf

def SumUp_parser(payload):
    pattern = r"\d{2}/\d{2}/\d{4}"
    data = add_single_line_words_to_json(payload ,y_threshold=0.18)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,header_present=False)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    cleaned = clean_SumUp(merge_df)
    cleaned.rename(columns={
    "date": "date",
    "Reference": "particulars",
    "out": "debit",
    "Billing":"credit",
    "Available": "balance"
    }, inplace=True)
    clean_merge_df = cleaned[['date', 'particulars', 'debit', 'credit', 'balance']]
    clean_merge_df['date'] = clean_merge_df['date'].apply(lambda y: y.split(',')[0])
    clean_merge_df = clean_merge_df[clean_merge_df["date"].str.contains(pattern, na=False)]
    return clean_merge_df

