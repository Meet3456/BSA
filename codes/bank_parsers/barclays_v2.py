import pandas as pd
import re
import pandas as pd
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "out",
        "in",
        "Balance"
        
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            1,
            0.7
        ],
        "Description": [
            -0.4,
            2.6
        ],
        "out": [
            3,
            0.7
        ],
         "in": [
            4,
            2
        ],
        "Balance": [
            0.5,
            0.5
        ]

    }
}

CONFIG_TYPE2={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "out",
        "in",
        "Balance"
        
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            1,
            0.7
        ],
        "Description": [
            0,
            2.3
        ],
        "out": [
            3,
            0.7
        ],
         "in": [
            4,
            2
        ],
        "Balance": [
            0.5,
            0.5
        ]

    }
}


CONFIG_TYPE3={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Details",
        "Type",
        "Payment",
        "Receipt",
        "Balance"
        
    ],
    "description_column": "Details",
    "columns": {
        "Date": [
            0,
            1.5
        ],
        "Details": [
            2,
            2
        ],
        "Type": [
            0,
            2
        ],
         "Payment": [
            1,
            0
        ],
        "Receipt": [
            0,
            1.2
        ],
        "Balance": [
            1,
            0.2
        ]

    }
}


#TYPE 1 functions starts

import re
def filter_rows_by_datess(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{3}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val):
            valid_indices.append(i)
        else:
            continue   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]

def drop_continued_rows(df, balance_col="Balance"):
    """
    Drops rows where Balance column contains 'continued' (case-insensitive).
    """

    mask = df[balance_col].astype(str).str.contains("Continued", case=False, na=False)

    # Keep only rows that DO NOT contain 'continued'
    df = df[~mask].reset_index(drop=True)

    return df

def merge_description_rows(df):
    """
    Merges multi-line description rows into a single row.
    A new transaction starts when the 'Balance' column has a value.
    
    Args:
        df: DataFrame with columns ['Date', 'Description', 'out', 'in', 'Balance']
    
    Returns:
        DataFrame with merged description rows-
    """
    merged_rows = []
    current_row = None

    for _, row in df.iterrows():
        has_balance = pd.notna(row['Balance']) and str(row['Balance']).strip() != ''

        if has_balance:
            # This row has a balance — it's the anchor row for a transaction
            if current_row is not None:
                merged_rows.append(current_row)
            current_row = row.copy()
        else:
            # This is a continuation description row
            if current_row is not None:
                # Append continuation text to the description
                extra_text = str(row['Description']).strip()
                if extra_text and extra_text != 'nan':
                    current_row['Description'] = str(current_row['Description']).strip() + ' ' + extra_text

    # Don't forget the last row
    if current_row is not None:
        merged_rows.append(current_row)

    return pd.DataFrame(merged_rows).reset_index(drop=True)

def drop_empty_description(df, desc_col="Description"):
    """
    Drops rows where description is empty, null, or just whitespace.
    """

    df[desc_col] = (
        df[desc_col]
        .astype(str)
        .str.strip()
    )

    # Remove rows where description is empty or 'nan'/'none'
    mask = df[desc_col].isin(["", "nan", "None"])

    df = df[~mask].reset_index(drop=True)

    return df

def stray_in_out_rows(df):
    """
    Transfer a value in 'in' or 'out' down to the next row if the current row
    has only that column filled and the next row is missing the same value.
    """
    df = df.copy()

    def is_empty(val):
        if pd.isna(val):
            return True
        s = str(val).strip()
        return s == '' or s.lower() in ('nan', 'none')

    for i in range(len(df) - 1):
        row = df.iloc[i]
        next_idx = i + 1

        # If current row only has out filled and next row has empty out
        if is_empty(row['Date']) and is_empty(row['Description']) and not is_empty(row['out']) and is_empty(row['in']) and is_empty(row['Balance']):
            if is_empty(df.at[next_idx, 'out']):
                df.at[next_idx, 'out'] = row['out']

        # If current row only has in filled and next row has empty in
        if is_empty(row['Date']) and is_empty(row['Description']) and is_empty(row['out']) and not is_empty(row['in']) and is_empty(row['Balance']):
            if is_empty(df.at[next_idx, 'in']):
                df.at[next_idx, 'in'] = row['in']

    return df

#TYPE 1 functions ends


#TYPE 2 functions starts here
def merge_partial_date_rows(df):
    import re
    import pandas as pd

    def is_empty(val):
        if pd.isna(val):
            return True
        s = str(val).strip()
        return s in ('', 'nan', 'NaN', 'None') or bool(re.match(r'^[Pp]age\s*\d+$', s))

    def is_single_alpha(val):
        """True if description is just a single letter like 'R'"""
        if pd.isna(val):
            return False
        return bool(re.match(r'^[a-zA-Z]$', str(val).strip()))

    result = []
    i = 0

    while i < len(df):
        row = df.iloc[i].copy()
        date_val = str(row['Date']).strip()

        # Case 1: partial date like '16/10' — merge with next row '/2025'
        if re.match(r'^\d{2}/\d{2}$', date_val) and i + 1 < len(df):
            next_row = df.iloc[i + 1]
            next_date = str(next_row['Date']).strip()

            if re.match(r'^/?(\d{4})$', next_date):
                year = re.sub(r'\D', '', next_date)
                row['Date'] = date_val + '/' + year

                for col in df.columns:
                    if col == 'Date':
                        continue
                    cur = row[col]
                    nxt = next_row[col]
                    if not is_empty(nxt) and not is_empty(cur):
                        row[col] = str(cur).strip() + ' ' + str(nxt).strip()
                    elif not is_empty(nxt) and is_empty(cur):
                        row[col] = nxt

                i += 2
                result.append(row)
                continue

        # Case 2: next row description is a single alphabet — merge it up into current row
        if i + 1 < len(df):
            next_row = df.iloc[i + 1]
            if is_single_alpha(next_row.get('Description')):
                for col in df.columns:
                    cur = row[col]
                    nxt = next_row[col]
                    if col == 'Description':
                        # Append the single letter to current description
                        if not is_empty(cur):
                            row[col] = str(cur).strip() + str(nxt).strip()
                        else:
                            row[col] = nxt
                    else:
                        if not is_empty(nxt) and not is_empty(cur):
                            row[col] = str(cur).strip() + ' ' + str(nxt).strip()
                        elif not is_empty(nxt) and is_empty(cur):
                            row[col] = nxt

                i += 2
                result.append(row)
                continue

        result.append(row)
        i += 1

    return pd.DataFrame(result).reset_index(drop=True)

def clean_balance(df):
    import re
    df = df.copy()
    df['Balance'] = df['Balance'].apply(
        lambda x: re.sub(r'\s*[Pp]age\s*\d+.*$', '', str(x)).strip() if pd.notna(x) else x
    )
    return df

def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    # pattern = r'^\d{2}/\d{2}/\d{4}$'
    
    pattern= r'^\d{2}\s*/\s*\d{2}\s*/\s*\d{4}$'
    
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val):
            valid_indices.append(i)
        else:
            continue   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]

def merge_empty_date_rows(df):
    import pandas as pd

    def is_empty(val):
        return pd.isna(val) or str(val).strip() in ('', 'nan', 'NaN', 'None')

    result = []
    i = 0

    while i < len(df):
        row = df.iloc[i].copy()

        # If current row has empty date, merge its description into previous row
        if is_empty(row['Date']) and result:
            prev = result[-1]
            if not is_empty(row['Description']):
                prev['Description'] = str(prev['Description']).strip() + ' ' + str(row['Description']).strip()
            i += 1
            continue

        result.append(row)
        i += 1

    return pd.DataFrame(result).reset_index(drop=True)

#Type 2 functions end here
def classify_barclays_statement(payload: dict) -> str:
    """
    Classifies Barclays statement into:
    - transaction_statement
    - summary_statement
    """

    pages = payload.get("analyzeResult", {}).get("pages", [])
    if not pages:
        return "unknown"

    words = pages[0].get("words", [])
    text = " ".join([w.get("content", "") for w in words]).lower()

    # -------------------------
    # 🔥 Strong Signals FIRST
    # -------------------------

    # 1. "At a glance" => ALWAYS summary (even if transactions exist)
    if "at a glance" in text:
        return "Type1"

    # 2. "Your business accounts" => summary overview page
    if "your business accounts" in text:
        return "Type1"

    #3. search critera / search results always present on page 1
    
    if "search criteria" in text or "search results" in text:
        return "Type3"
    # -------------------------
    # Transaction-only signals
    # -------------------------
    if "pending debit card transactions" in text:
        return "Type2"

    if "available balance" in text and "last night" in text:
        return "Type2"


    # -------------------------
    # Fallback scoring
    # -------------------------

    Type1_keywords = [
    "account information",
    "business current account",
    "agreed limits"
    ]
    Type2_keywords = [
        "transactions",
        "available balance",
        "money in",
        "money out",
        "description",
    ]
    Type3_keywords = [
        "Total Receipt Amount / Receipt Count",
        "Opening Ledger",
        'Total Receipt Amount / Receipt Count',
        'Transaction Count'

    ]

    transaction_score = sum(1 for kw in Type2_keywords if kw in text)
    summary_score = sum(1 for kw in Type1_keywords if kw in text)
    type3_score = sum(1 for kw in Type3_keywords if kw in text)

    if summary_score > transaction_score and summary_score > type3_score:
        return "Type1"
    elif transaction_score > summary_score and transaction_score > type3_score:
        return "Type2"
    elif type3_score > summary_score and type3_score > transaction_score:
        return "Type3"

    return "unknown"
 

def barclays_parser(payload):
    
    Type=classify_barclays_statement(payload)
 
    print("inside fucntion",Type)
    if Type=="Type1":
        

        data = add_single_line_words_to_json(payload)

        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,header_present=True,y_proximity=0.13)

        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.18,not_merge=True)
        
        df_date_filter=filter_rows_by_datess(df)
        
        df_filter_continue=drop_continued_rows(df_date_filter)
        
        df_filter_continue=stray_in_out_rows(df_filter_continue)
        
        df_merge=merge_description_rows(df_filter_continue)
        
        df_drop_empty_desc=drop_empty_description(df_merge)
        
        df_drop_empty_desc.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "in": "credit",
            "out": "debit",
            "Balance": "balance"
            }, inplace=True)
        
        return df_drop_empty_desc
    
    elif Type=="Type2":
        
        data = add_single_line_words_to_json(payload)

        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)

        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.20,not_merge=False)
        
        df_filter=merge_partial_date_rows(df)
        
        df_date=clean_balance(df_filter)
        
        df_filter_date=filter_rows_by_date(df_date)
        
        df_filter_empty_date=merge_empty_date_rows(df_filter_date)
        
        df_filter_empty_date.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "in": "credit",
            "out": "debit",
            "Balance": "balance"
            }, inplace=True)
        return df_filter_empty_date

    elif Type=="Type3":
        data = add_single_line_words_to_json(payload)
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False ,  y_proximity=0.13)
        df = process_and_merge(extrated_rows_coordinates,not_merge=False)
        df_filter_empty_date=filter_rows_by_date(df)
        df_filter_empty_date.rename(columns={
            "Date": "date",
            "Details": "particulars",
            "Payment": "debit",
            "Receipt": "credit",
            "Balance": "balance"
            }, inplace=True)
        df_filter_empty_date.drop(columns=['Type','page_no'], inplace=True)
        
        return df_filter_empty_date
 