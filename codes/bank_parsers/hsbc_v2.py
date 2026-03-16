import pandas as pd



from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Payment",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0,
            1
        ],
        "Payment": [
            0.3,
            4
        ],
         "out": [
            3,
            0.2
        ],
        "in": [
            3,
            0.1
        ],
        "Balance": [
            0.2,
            0.5
        ]

    }
}

def merge_payment_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge consecutive rows where out/in/Balance are empty into the next
    consecutive row where any of out/in/Balance has a value.
    """
    amount_cols = ["out", "in", "Balance"]
    df = df.copy()

    def is_empty_amount_row(row) -> bool:
        return all(pd.isna(row.get(c)) or str(row.get(c)).strip() == "" for c in amount_cols)

    merged_rows = []
    i, n = 0, len(df)

    while i < n:
        row = df.iloc[i]

        if not is_empty_amount_row(row):
            merged_rows.append(row.copy())
            i += 1
            continue

        # collect consecutive empty-amount rows
        j = i
        empty_group = []
        while j < n and is_empty_amount_row(df.iloc[j]):
            empty_group.append(df.iloc[j])
            j += 1

        # merge with next amount row if present
        if j < n:
            target = df.iloc[j].copy()
            group = empty_group + [df.iloc[j]]

            payment_parts = [
                str(r.get("Payment", "")).strip()
                for r in group
                if pd.notna(r.get("Payment")) and str(r.get("Payment")).strip()
            ]
            target["Payment"] = " ".join(payment_parts)

            # keep first non-empty Date in the merged group
            for r in group:
                d = r.get("Date")
                if pd.notna(d) and str(d).strip():
                    target["Date"] = d
                    break

            merged_rows.append(target)
            i = j + 1
        else:
            # trailing empty rows (no following amount row): keep as-is
            merged_rows.extend([r.copy() for r in empty_group])
            break

    return pd.DataFrame(merged_rows).reset_index(drop=True)

def remove_rows_after_balance_carried_forward(df):
    """
    Remove all rows after the last 'BALANCE CARRIED FORWARD' in the Payment column.
    """
    payment_col = df['Payment']
    
    # Find all indices where 'BALANCE CARRIED FORWARD' appears
    bcf_indices = df.index[payment_col.str.strip().str.upper() == 'BALANCE CARRIED FORWARD'].tolist()
    
    if not bcf_indices:
        print("No 'BALANCE CARRIED FORWARD' found. No rows removed.")
        return df
    
    # Get the last occurrence
    last_bcf_idx = bcf_indices[-1]
    pos = df.index.get_loc(last_bcf_idx)
    
    # Remove all rows after the last 'BALANCE CARRIED FORWARD'
    indices_to_remove = df.index[pos + 1:].tolist()
    
    if not indices_to_remove:
        print("Last 'BALANCE CARRIED FORWARD' is already the last row. No rows removed.")
        return df
    
    df_cleaned = df.drop(index=indices_to_remove).reset_index(drop=True)
    
    return df_cleaned

def remove_rows_between_bcf_and_bbf(df):
    """
    Remove all rows between 'BALANCE CARRIED FORWARD' and 'BALANCE BROUGHT FORWARD'
    in the Payment column (exclusive of both boundary rows).
    """
    payment_col = df['Payment'].str.strip().str.upper()
    
    rows_to_drop = []
    i = 0
    
    while i < len(df):
        if payment_col.iloc[i] == 'BALANCE CARRIED FORWARD':
            # Look ahead for the next 'BALANCE BROUGHT FORWARD'
            j = i + 1
            while j < len(df) and payment_col.iloc[j] != 'BALANCE BROUGHT FORWARD':
                j += 1
            
            # If BBF found, mark rows between BCF and BBF for removal
            if j < len(df) and payment_col.iloc[j] == 'BALANCE BROUGHT FORWARD':
                rows_to_drop.extend(df.index[i + 1:j].tolist())
                i = j  # Jump to BBF row, continue from there
            else:
                i += 1  # No BBF found, move on
        else:
            i += 1
    
    df_cleaned = df.drop(index=rows_to_drop).reset_index(drop=True)
    # print(f"Removed {len(rows_to_drop)} rows between BCF and BBF pairs.")
    
    return df_cleaned

def fix_dates(df: pd.DataFrame, date_col: str = "Date") -> pd.DataFrame:
    """
    Fixes malformed dates in the Date column.
    
    Handles cases like "02 25 Sep" → "02 Sep 25"
    Leaves already correct dates (e.g., "27 Aug 25", "28 Aug 25") untouched.
    
    A correct date format is: DD Mon YY  (e.g., "27 Aug 25")
    A malformed date format is: DD YY Mon (e.g., "02 25 Sep")
    """
    
    MONTHS = {"Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"}
    
    def fix_single_date(val):
        if not isinstance(val, str) or val.strip() == "":
            return val
        
        parts = val.strip().split()
        
        # Only process 3-part date strings
        if len(parts) != 3:
            return val
        
        day, second, third = parts
        
        # Pattern: DD YY Mon (malformed) → DD Mon YY (correct)
        # e.g., "02 25 Sep" → "02 Sep 25"
        if third.capitalize() in MONTHS and second.isdigit() and day.isdigit():
            return f"{day} {third.capitalize()} {second}"
        
        # Already correct: DD Mon YY (e.g., "27 Aug 25")
        return val
    
    df = df.copy()
    df[date_col] = df[date_col].apply(fix_single_date)
    return df

def hsbc_parser(payload):

    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0,not_merge=True)
    df = remove_rows_between_bcf_and_bbf(df)
    df_filter = remove_rows_after_balance_carried_forward(df)
    df_filter["Balance"] = (
        df_filter["Balance"]
        .astype(str)
        .str.strip()
        .str.replace(r"^D\s*([0-9,]+(?:\.[0-9]+)?)$", r"\1 D", regex=True)
    )
    df_filter = df_filter[
        df_filter["Payment"].notna() &
        (df_filter["Payment"].astype(str).str.strip() != "")
    ].copy()

    merge_df = merge_payment_rows(df_filter)
    merge_df = fix_dates(merge_df)

    merge_df.rename(columns={
        "Date": "date",
        "Payment": "particulars",
        "in": "credit",
        "out": "debit",
        "Balance": "balance"
    }, inplace=True)


    return merge_df