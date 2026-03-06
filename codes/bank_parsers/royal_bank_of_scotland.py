import json
import pandas as pd

from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json





CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Type",
        "Description",
        "in",
        "out",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.5,
            1.2
        ],
        "Type": [
            0.2,
            0.1
        ],
        "Description": [
            0.2,
            2.5
        ],
        "in": [
            5,
            0.2
        ],
        "out": [
            2.5,
            0.2
        ],
        "Balance": [
            0.3,
            0.2
        ]

    }
}


CONFIG_TYPE2 = {
    "headers": [
        "Date",
        "Description",
        "Paid",
        "Withdrawn",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.2,
            1.5
        ],
        "Description": [
            0.1,
            4.5
        ],
        "Paid": [
            0.05,
            1.5
        ],
        "Withdrawn": [
            0.0,
            0.2
        ],
        "Balance": [
            0.05,
            0.5
        ]
    }
}


def merge_continuation_rows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    key_cols = ["date", "type", "credit", "debit", "balance"]
    text_col = "particulars"

    # Treat NaN / empty / whitespace as empty
    def is_empty(s):
        return s.astype(str).str.strip().eq("") | s.isna()

    # Row is continuation if all key cols are empty and particulars has text
    continuation_mask = is_empty(df[text_col]) == False
    for c in key_cols:
        continuation_mask &= is_empty(df[c])

    rows_to_drop = []

    for i in df.index[continuation_mask]:
        prev_i = i - 1
        if prev_i in df.index:
            prev_text = str(df.at[prev_i, text_col]).strip()
            curr_text = str(df.at[i, text_col]).strip()
            df.at[prev_i, text_col] = f"{prev_text} {curr_text}".strip()
            rows_to_drop.append(i)

    return df.drop(index=rows_to_drop).reset_index(drop=True)

def merge_split_rows(df):
    """
    Merge rows where 'Paid', 'Withdrawn', 'Balance' are all empty
    with the next row that has at least one of those values populated.
    """
    # Normalize: treat NaN, None, empty string as "empty"
    def is_empty(val):
        return pd.isna(val) or str(val).strip() == ''

    def row_has_values(row):
        return not (is_empty(row.get('Paid', '')) and 
                    is_empty(row.get('Withdrawn', '')) and 
                    is_empty(row.get('Balance', '')))

    merged_rows = []
    pending_desc_parts = []
    pending_date = None

    for _, row in df.iterrows():
        if not row_has_values(row):
            # This row has no financial values — accumulate description parts
            if pending_date is None and not is_empty(row.get('Date', '')):
                pending_date = row['Date']
            pending_desc_parts.append(str(row.get('Description', '')).strip())
        else:
            # This row has values — merge any pending parts into it
            new_row = row.copy()
            if pending_desc_parts:
                # Prepend accumulated description fragments
                all_parts = pending_desc_parts + [str(new_row.get('Description', '')).strip()]
                new_row['Description'] = ' '.join(p for p in all_parts if p)
                if pending_date is not None and is_empty(new_row.get('Date', '')):
                    new_row['Date'] = pending_date
                pending_desc_parts = []
                pending_date = None
            merged_rows.append(new_row)

    # Handle any trailing pending rows
    if pending_desc_parts:
        merged_rows.append(pd.Series({
            'Date': pending_date or '',
            'Description': ' '.join(pending_desc_parts),
            'Paid': '', 'Withdrawn': '', 'Balance': ''
        }))

    return pd.DataFrame(merged_rows).reset_index(drop=True)

def standardize_date(date_str):
    date_str = str(date_str).strip()
    # Try parsing common formats
    for fmt in ('%d %b %Y', '%b %Y %d', '%d %B %Y', '%B %Y %d'):
        try:
            return pd.to_datetime(date_str, format=fmt).strftime('%d %b %Y')
        except ValueError:
            continue
    return date_str  # return as-is if no format matched

def rboc_parser(payload):



    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    if len(extrated_rows_coordinates):
        Y_THRESHOLD = 0.19
        merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD)
        merged_rows.rename(columns={
            "Date": "date",
            "Type": "type",
            "Description": "particulars",
            "in": "credit",
            "out": "debit",
            "Balance": "balance"
        }, inplace=True)
        merged_rows = merge_continuation_rows(merged_rows)

        merged_rows = merged_rows.drop(columns=['page_no'])
        merged_rows['date'] = merged_rows['date'].apply(standardize_date)


    else:
        print("second method")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=True)
        merged_rows =  process_and_merge(extrated_rows_coordinates,not_merge=True)
        merged_rows = merge_split_rows(merged_rows)
        merged_rows.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "Paid": "credit",
        "Withdrawn": "debit",
        "Balance": "balance"
        }, inplace=True)

    return merged_rows