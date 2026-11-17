import pandas as pd
import re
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


CONFIG_TYPE3 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "Debits",
        "Credits",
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
            5
        ],
        "Debits": [
            0.5,
            0.5
        ],
        "Credits": [
            0.5,
            0.5
        ],
        "Balance": [
            0.5,
            0
        ]

    }
}


def _is_empty(value) -> bool:
    """Return True for NaN/None/empty strings."""
    if pd.isna(value):
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False

def merge_rows_without_date(df: pd.DataFrame, date_col: str = "Date") -> pd.DataFrame:
    """
    Merge rows that have no value in the date column into the nearest preceding row
    that does have a date, without using index-based lookups.

    For the retained row:
      - String columns are concatenated with a space separator.
      - Empty values from the continuation row keep the previous row's value.
    """
    df = df.copy()
    if date_col not in df.columns:
        matching_col = next((col for col in df.columns if col.lower() == "date"), None)
        if matching_col is None:
            raise KeyError(f"Date column '{date_col}' not found in DataFrame columns: {list(df.columns)}")
        date_col = matching_col

    result_rows = []

    for row in df.to_dict(orient="records"):
        date_val = row.get(date_col)
        is_continuation = _is_empty(date_val)

        if is_continuation and result_rows:
            prev_row = result_rows[-1]
            merged = {}
            for col in df.columns:
                prev_val = prev_row.get(col)
                curr_val = row.get(col)

                if col == date_col:
                    merged[col] = prev_val if not _is_empty(prev_val) else curr_val
                elif isinstance(prev_val, str) and isinstance(curr_val, str) and curr_val.strip():
                    merged[col] = f"{prev_val} {curr_val}".strip()
                elif _is_empty(curr_val):
                    merged[col] = prev_val
                elif _is_empty(prev_val):
                    merged[col] = curr_val
                else:
                    merged[col] = prev_val

            result_rows[-1] = merged
        else:
            result_rows.append(row)

    return pd.DataFrame(result_rows, columns=df.columns).reset_index(drop=True)


def drop_bad_rows_t1(df):

    no_description = df[df['particulars'] ==''].index

    date_pattern = '^\s*\d{2}\s+[A-Za-z]{3}\s+\d{2}'
    wrong_dates =df[ df['date'] != '']
    dates_row = wrong_dates[wrong_dates['date'].str.contains(date_pattern, na=False) == False].index

    result = dates_row.union(no_description)
    df.drop(result , inplace=True)
    return df

def drop_bad_rows_t2(df : pd.DataFrame)-> pd.DataFrame: 
    ## Mark rows with empty discription
    no_description = df[df['particulars'] ==''].index
    # remove rows with string in Date row
    date_pattern = '^\s*\d{2}\s+[A-Za-z]{3}\s+\d{2}$'
    wrong_dates =df[ df['date'] != '']
    dates_row = wrong_dates[wrong_dates['date'].str.contains(date_pattern, na=False) == False].index
    # Remove rows with string instead of amount in credit , debit and balance rows 
    money_pattern = r'^\s*(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{2})?\s*(?:OD)?\s*$'
    ans=df[df['debit'] != '']
    debit_rows = ans[ans['debit'].str.contains(money_pattern ,na=True) == False ].index
    ans=df[df['credit'] != '']
    credit_rows = ans[ans['credit'].str.contains(money_pattern ,na=True) == False ].index
    ans=df[df['balance'] != '']
    balance_rows = ans[ans['balance'].str.contains(money_pattern ,na=True) == False ].index
    # Get the indexes of all these rows and merge them together to filter out 
    result = debit_rows.union(credit_rows).union(balance_rows).union(no_description).union(dates_row)
    df.drop(result, inplace=True)
    return df

def drop_bad_rows_t3(df : pd.DataFrame)-> pd.DataFrame: 
    ## Mark rows with empty discription
    no_description = df[df['particulars'] ==''].index
    # remove rows with string in Date row
    date_pattern =  r'\b\d{2}-[A-Z][a-z]{2}-\d{4}\b'
    wrong_dates =df[ df['date'] != '']
    dates_row = wrong_dates[wrong_dates['date'].str.contains(date_pattern, na=False) == False].index
    # Remove rows with string instead of amount in credit , debit and balance rows 
    money_pattern = r'-?\b\d{1,3}(?:\,\d{3})*\.\d{2}\b'
    ans=df[df['debit'] != '']
    debit_rows = ans[ans['debit'].str.contains(money_pattern ,na=True) == False ].index
    ans=df[df['credit'] != '']
    credit_rows = ans[ans['credit'].str.contains(money_pattern ,na=True) == False ].index
    ans=df[df['balance'] != '']
    balance_rows = ans[ans['balance'].str.contains(money_pattern ,na=True) == False ].index
    # Get the indexes of all these rows and merge them together to filter out 
    result = debit_rows.union(credit_rows).union(balance_rows).union(no_description).union(dates_row)
    df.drop(result, inplace=True)
    return df

def clean_extra_dates(df):
    # Pattern splits valid date (group 1) from any trailing text (group 2)
    pattern = r'(?s)^\s*(\d{1,2}[\s/-]+[A-Za-z]{3,9}\.?[\s,/-]+(?:\d{4}|\d{2}))(?!\d)(.*)$'
    extracted = df['date'].astype(str).str.extract(pattern)
    
    # Flag is True when a valid date exists AND there is non-whitespace trailing text
    has_extra = extracted[0].notna() & extracted[1].fillna('').str.strip().ne('')
    
    # Update df['date'] with only the clean date where extra text was found
    df.loc[has_extra, 'date'] = extracted.loc[has_extra, 0]
    
    return df


def lloyds_parser(payload):

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    extracted_rows_coordinates_2 = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)

    if len(extracted_rows_coordinates):
        process_and_merge_1 = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.19,not_merge=False)
        process_and_merge_1.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
        }, inplace=True)
        cleaned_df = drop_bad_rows_t1(process_and_merge_1)
        final_merge_df= merge_rows_without_date(cleaned_df)
        final_merge_df = clean_extra_dates(final_merge_df)


    elif len(extracted_rows_coordinates_2):
        extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        final_merge_df_2 = process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.19,not_merge=True)
        final_merge_df_2.rename(columns={
        "Date": "date",
        "Details": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
        }, inplace=True)
        final_merge_df_2 = final_merge_df_2[~final_merge_df_2['particulars'].fillna('').str.contains(r'STATEMENT\s+(?:OPENING|CLOSING)\s+BALANCE', case=False, regex=True)]
        non_dropped_rows = drop_bad_rows_t2(final_merge_df_2)
        final_merge_df = merge_rows_without_date(non_dropped_rows)

    else:
        extracted_rows_coordinates_3 = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)
        final_merge_df_2 = process_and_merge(extracted_rows_coordinates_3,Y_THRESHOLD=0.19,not_merge=True)
        final_merge_df_2.rename(columns={
        "Date": "date",
        "Details": "particulars",
        "Credits": "credit",
        "Debits": "debit",
        "Balance": "balance"
        }, inplace=True)
        non_dropped_rows = drop_bad_rows_t3(final_merge_df_2)
        final_merge_df = merge_rows_without_date(non_dropped_rows)

    return final_merge_df
    
