import json
import pandas as pd
import re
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

CONFIG_TYPE3 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Type",
        "Transaction",
        "Debit",
        "Credit",
        "Balance"
    ],
    "description_column": "Transaction",
    "columns": {
        "Date": [
            0,
            2.1
        ],
        "Type": [
            0,
            0
        ],
        "Transaction": [
            0,
            2.5
        ],
        "Debit": [
            1.2,
            0
        ],
        "Credit": [
            1.5,
            0
        ],
        "Balance":[
            1.2,
            0
        ]
    }
}


# Handles Type 1 file of royal bank of scotland
def merge_rows_type_1(df: pd.DataFrame) -> pd.DataFrame:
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


# Handles Type 2 file of royal bank of scotland
def merge_rows_type_2(df):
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


# Handles type 3 file of royal bank of scotland

def _is_empty(val) -> bool:
    """True when val is NaN, None, or a whitespace-only string."""
    if pd.isna(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False

def _has_value(val) -> bool:
    return not _is_empty(val)

def merge_rows_type_3(df):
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
        if df.loc[idx].str.contains("Closing balance")['Transaction']:
            rows_to_drop.extend((range(idx + 1)))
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
    
    df.drop(columns=['Type'],inplace=True)

    return df


def standardize_date(date_str):
    date_str = str(date_str).strip()
    # Try parsing common formats
    for fmt in ('%d %b %Y', '%b %Y %d', '%d %B %Y', '%B %Y %d'):
        try:
            return pd.to_datetime(date_str, format=fmt).strftime('%d %b %Y')
        except ValueError:
            continue
    return date_str  # return as-is if no format matched

# Final parser function that handles all three types of Royal Bank of Scotland statements
def rboc_parser(payload):

    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    if len(extrated_rows_coordinates):
        print('First method')
        # extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19 ,not_merge=False )
        date_pattern  = r'^(0[1-9]|[12][0-9]|3[01])\s(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s\d{4}$'
        mask_valid_date = merged_rows["Date"].astype(str).str.contains(date_pattern, regex=True, na=False)
        merged_rows= merged_rows[mask_valid_date]
        merged_rows.rename(columns={
            "Date": "date",
            "Type": "type",
            "Description": "particulars",
            "in": "credit",
            "out": "debit",
            "Balance": "balance"
        }, inplace=True)
        merged_rows = merge_rows_type_1(merged_rows)
        merged_rows = merged_rows.drop(columns=['page_no'])
        merged_rows['date'] = merged_rows['date'].apply(standardize_date)
    
    elif not len(extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)) == 0:
        print("second method")
        data = add_single_line_words_to_json(payload)
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.14,not_merge=False)
        merged_rows = merged_rows.fillna("")
        date_pattern = r'^\s*\d{1,2}\s+[A-Za-z]{3}\s*$'
        mask_valid_date = merged_rows["Date"].astype(str).str.contains(date_pattern, regex=True, na=False)
        mask_empty_date = merged_rows["Date"].isna() | merged_rows["Date"].astype(str).str.strip().eq('')
        merged_rows = merged_rows[mask_valid_date | mask_empty_date]

        # Mask used to remove unwanted values ## newly added code
        # Keep rows which are empty or contains values which match money pattern
        merged_rows = merged_rows[merged_rows['Paid'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
        # Keep rows which are empty or contains values which match money pattern
        merged_rows  = merged_rows[merged_rows['Withdrawn'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
        # Keep rows which are empty or contains values which match money pattern
        merged_rows  = merged_rows[merged_rows['Balance'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?(?:\s?OD)?$', x) is not None or x == "")]

        merged_rows = merge_rows_type_2(merged_rows)
        merged_rows.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "Paid": "credit",
        "Withdrawn": "debit",
        "Balance": "balance"
        }, inplace=True)

    elif not len(extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)) == 0:
        print('Third method')
        data = add_single_line_words_to_json(payload ,y_threshold=0.19)
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False,header_present=False)
        extracted_rows = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
        merged_rows = merge_rows_type_3(extracted_rows)
        date_pattern  = r'^(0[1-9]|[12][0-9]|3[01])-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-\d{4}$'
        mask_valid_date = merged_rows["Date"].astype(str).str.contains(date_pattern, regex=True, na=False)
        merged_rows= merged_rows[mask_valid_date]

        merged_rows.rename(columns={
        "Date": "date",
        "Transaction": "particulars",
        "Credit": "credit",
        "Debit": "debit",
        "Balance": "balance"
        }, inplace=True)
        

    return merged_rows