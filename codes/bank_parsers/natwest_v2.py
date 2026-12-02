import pandas as pd
import re
import numpy as np
from typing import Optional

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "in",
        "out",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            1.5
        ],
        "Description": [
            0.2,
            2.5
        ],
        "in": [
            4.5,
            1
        ],
         "out": [
            3,
            0.5
        ],
        "Balance": [
            0.2,
            0.5
        ]

    }
}

CONFIG_TYPE2 = {   
    "row_offset": 0.2,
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
            3.8
        ],
        "Paid": [
            0,
            1.4
        ],
        "Withdrawn": [
            0.05,
            0.3
        ],
        "Balance": [
            0,
            1
        ]

    }
}

CONFIG_TYPE3 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Transaction",
        "Debit",
        "Credit",
        "Balance"
    ],
    "description_column": "Transaction",
    "columns": {
        "Date": [
            0.2,
            1.5
        ],
        "Transaction": [
            0.2,
            3
        ],
        "Debit": [
            0.5,
            0.2
        ],
        "Credit": [
            0.5,
            0.3
        ],
        "Balance": [
            0,
            1
        ]

    }
}

CONFIG_TYPE4 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Narrative",
        "Debit",
        "Credit",
        "balance"
    ],
    "description_column": "Narrative",
    "columns": {
        "Date": [
            0.2,
            1.5
        ],
        "Narrative": [
            0.1,
            3
        ],
        "Debit": [
            1.5,
            0.2
        ],
        "Credit": [
            1.5,
            0.3
        ],
        "balance": [
            1,
            0.3
        ]

    }
}

CONFIG_TYPE5 = {   
    "row_offset": 0.2,
    "headers": [
        "DATE",
        "DESCRIPTION",
        "IN",
        "OUT",
        "BALANCE"
    ],
    "description_column": "DESCRIPTION",
    "columns": {
        "DATE": [
            0.1,
            1.5
        ],
        "DESCRIPTION": [
            0.2,
            2.7
        ],
        "IN": [
            5,
            1
        ],
         "OUT": [
            2.5,
            0.5
        ],
        "BALANCE": [
            0.2,
            0.3
        ]
    }
}

def merge_continuation_rows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    key_cols = ["Date", "in", "out", "Balance"]
    text_col = "Description"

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


def merge_payment_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge consecutive rows where out/in/Balance are empty into the next
    consecutive row where any of out/in/Balance has a value.
    """
    amount_cols = ["Paid", "Withdrawn", "Balance"]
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
                str(r.get("Description", "")).strip()
                for r in group
                if pd.notna(r.get("Description")) and str(r.get("Description")).strip()
            ]
            target["Description"] = " ".join(payment_parts)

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

def remove_balance_rows(df: pd.DataFrame, narrative_col: str = "Narrative") -> pd.DataFrame:
    """
    Remove rows where the Narrative column matches any balance-related strings.
 
    Args:
        df: Input pandas DataFrame
        narrative_col: Name of the column to check (default: 'Narrative')
 
    Returns:
        Filtered DataFrame with balance rows removed
    """
    balance_keywords = [
        'BALANCE BROUGHT FORWARD',
        'CLOSING BALANCE',
        'BALANCE CARRIED FORWARD',
        'OPENING BALANCE'
    ]
 
    # Build a boolean mask for rows to REMOVE (case-insensitive match)
    mask = df[narrative_col].str.upper().isin(
        [kw.upper() for kw in balance_keywords]
    )
 
    filtered_df = df[~mask].reset_index(drop=True)
 
    print(f"Removed {mask.sum()} row(s). {len(filtered_df)} row(s) remaining.")
    return filtered_df

def merge_empty_date_rows(df: pd.DataFrame, date_col: str = "Date", sep: str = ", ") -> pd.DataFrame:
    """
    Merges rows with empty date values into the previous row.

    For non-date columns, values from empty-date rows are appended
    (joined by `sep`) to the corresponding cell in the previous row.

    Args:
        df:       Input DataFrame.
        date_col: Name of the date column to check for empty values.
        sep:      Separator used when concatenating merged cell values.

    Returns:
        A new DataFrame with empty-date rows merged into their predecessor.
    """
    df = df.copy()

    # Normalise: treat NaN, None, NaT, and blank strings as "empty"
    def is_empty(val):
        if val is None:
            return True
        if pd.isna(val):
            return True
        return str(val).strip() == ""

    result_rows = []

    for _, row in df.iterrows():
        if is_empty(row[date_col]):
            if not result_rows:
                # No previous row to merge into — keep as-is
                result_rows.append(row.to_dict())
                continue
            # Merge into the last accumulated row
            prev = result_rows[-1]
            for col in df.columns:
                if col == date_col:
                    continue  # keep the previous row's date
                prev_val = str(prev[col]) if not is_empty(prev[col]) else ""
                curr_val = str(row[col]) if not is_empty(row[col]) else ""
                if prev_val and curr_val:
                    prev[col] = prev_val + sep + curr_val
                elif curr_val:
                    prev[col] = curr_val
                # else keep prev_val unchanged
        else:
            result_rows.append(row.to_dict())

    return pd.DataFrame(result_rows, columns=df.columns).reset_index(drop=True)

def clean_money_columns(temp: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans string financial columns, converts them to float64, and filters
    out rows where ALL successfully generated '_clean' helper columns are NaN.
    """
  
    df_working = temp.copy() 

    balance_cols_to_check = ['Balance', 'BALANCE']
    money_cols = ['in', 'out', 'Paid', "Withdrawn", "Debit", "Credit", "IN", "OUT", 'Balance', 'BALANCE']
    
    created_clean_cols = []
    
    for col in money_cols:
        if col not in df_working.columns:
            continue  
            
        # Extract numerical decimals
        cleaned = (
            df_working[col]
            .astype('string')
            .str.replace(',', '', regex=False)
            .str.extract(r"(\d+\.\d{2})")[0] 
        )
        
        clean_col_name = f"{col}_clean"
        df_working[clean_col_name] = pd.to_numeric(cleaned, errors='coerce')
        created_clean_cols.append(clean_col_name)

    # Have to check balance col exists or not if erro occurs maybe a new string name should be added in money_cols  and balance_cols
    balance_candidates = [c for c in balance_cols_to_check if c in df_working.columns]
    if not balance_candidates:
        raise ValueError("No balance column found in input DataFrame")
    
    balance_col = balance_candidates
    print(f"Using balance column: {balance_col}")

    # Find rows where ALL successfully generated '_clean' columns are NaN
    all_nan_mask = df_working[created_clean_cols].isnull().all(axis=1)
    valid_rows_mask = ~all_nan_mask

    # Slice and clean up helper columns
    clean_df = df_working[valid_rows_mask].copy()
    clean_df.drop(columns=created_clean_cols, inplace=True, errors='ignore')
    
    return clean_df

def date_completer(df: pd.DataFrame) -> pd.DataFrame:
    
    full_date_pattern = re.compile(
        r'^\d{1,2}\s+[A-Za-z]{3,4}\s+\d{4}$',
        re.IGNORECASE
    )

    day_month_pattern = re.compile(
        r'^\d{1,2}\s+[A-Za-z]{3,4}$',
        re.IGNORECASE
    )

    current_year = None

    for idx in df.index:

        value = df.at[idx, "Date"]

        # Skip NaN
        if pd.isna(value):
            continue

        value = str(value).strip()

        # Skip empty strings
        if not value:
            continue

        # Example: "19 NOV 2025"
        if full_date_pattern.match(value):
            current_year = value.split()[-1]

        # Example: "20 NOV"
        elif day_month_pattern.match(value):
            if current_year is not None:
                df.at[idx, "Date"] = f"{value} {current_year}"

    return df


def fill_missing_balances(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing balance values ("-") by working backwards from the first
    known balance using debit and credit columns.

    Balance format: "6,344.39Dr" (Dr = overdrawn/negative) or "358.67Cr" (Cr = positive)
    Missing balance is represented as "-"

    Args:
        df: DataFrame with columns: date, particulars, debit, credit, balance

    Returns:
        DataFrame with missing balance values filled in (original rows unchanged)
    """
    df = df.copy()

    def parse_balance(val) -> Optional[float]:
        """Convert balance string like '6,344.39Dr' or '358.67Cr' to float. Dr = negative."""
        if pd.isna(val) or str(val).strip() in ("-", ""):
            return None
        val = str(val).strip().replace(",", "")
        match = re.match(r"([\d.]+)(Dr|Cr)?$", val, re.IGNORECASE)
        if not match:
            return None
        amount = float(match.group(1))
        suffix = (match.group(2) or "").upper()
        return -amount if suffix == "DR" else amount

    def format_balance(value: float) -> str:
        """Convert float back to balance string format."""
        abs_val = abs(value)
        formatted = f"{abs_val:,.2f}"
        suffix = "Dr" if value < 0 else "Cr"
        return f"{formatted}{suffix}"

    def parse_amount(val) -> float:
        """Parse debit/credit cell to float, treating empty/NaN as 0."""
        if pd.isna(val) or str(val).strip() in ("", "-"):
            return 0.0
        return float(str(val).strip().replace(",", ""))

    # Find the first row with a valid known balance
    first_known_idx = None
    for i in df.index:
        parsed = parse_balance(df.at[i, "balance"])
        if parsed is not None:
            first_known_idx = i
            break

    if first_known_idx is None:
        raise ValueError("No known balance found in the dataframe to anchor calculations.")

    # Work backwards from the first known balance to fill in missing rows above
    anchor_balance = parse_balance(df.at[first_known_idx, "balance"])
    running_balance = anchor_balance

    rows_to_fill = [i for i in df.index if i < first_known_idx]

    for i in reversed(rows_to_fill):
        debit = parse_amount(df.at[i, "debit"])
        credit = parse_amount(df.at[i, "credit"])
        # Going backwards: undo the effect of this row on the balance
        # balance_before = balance_after + debit - credit
        running_balance = running_balance + debit - credit
        df.at[i, "balance"] = format_balance(running_balance)

    return df

def process_and_sort_statement(df: pd.DataFrame, date_col: str = 'Date') -> pd.DataFrame:
    """
    Fills missing dates, converts them to datetime objects, and chronologically 
    sorts the statement while preserving the exact original sequence for same-day rows.
    """
    # 1. Work on a copy to avoid mutating the original DataFrame out-of-place
    processed_df = df.copy()
    
    # 2. Forward fill the missing date strings
    processed_df[date_col] = (processed_df[date_col].astype(str).replace(['nan', ''], pd.NA).replace(r'^\s*$', pd.NA, regex=True))  
    processed_df[date_col] = processed_df[date_col].ffill()
    
    # 3. Convert string column to actual datetime objects
    processed_df[date_col] = pd.to_datetime(processed_df[date_col], format='%d %b %Y')
    
    # 4. Generate the tie-breaker sequence using the current index positions
    processed_df['original_order'] = processed_df.index
    
    # 5. Sort chronologically and drop the tracking column cleanly
    processed_df = (processed_df
                    .sort_values(by=[date_col, 'original_order'])
                    .drop(columns=['original_order'])
                    .reset_index(drop=True))
    
    return processed_df

def format_dates_for_date_handler(df, date_col="Date"):
    df = df.copy()

    parsed_dates = pd.to_datetime(
        df[date_col],
        errors="coerce",
        dayfirst=True,
    )

    # date_handler_main expects string dates, not Timestamp/date objects.
    df[date_col] = parsed_dates.dt.strftime("%d %b %Y")

    return df

def natwest_parser(payload):
    #data = add_single_line_words_to_json(payload,y_threshold=0.05)
    data = add_single_line_words_to_json(payload)
    if data is not False:
         print('data generation completed')
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    if len(extrated_rows_coordinates):
        TYPE = "TYPE 1"
        print(TYPE)

        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19,not_merge=False)
        final_merge = merge_continuation_rows(merge_df)
        final_merge.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "in": "credit",
        "out": "debit",
        "Balance": "balance"
        }, inplace=True)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False,header_present=True)
    if len(extrated_rows_coordinates):
        data = add_single_line_words_to_json(payload)
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
        TYPE = "TYPE 2"
        print(TYPE)
        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.15,not_merge=False)

        cleaned_df = clean_money_columns(merge_df)

        final_merge = merge_payment_rows(cleaned_df)
        #display(final_merge)
        updated_dates = date_completer(final_merge)
        #display(updated_dates)
        processed_df = process_and_sort_statement(updated_dates,date_col="Date")

        processed_df = format_dates_for_date_handler(processed_df,date_col="Date")




        processed_df.rename(columns={
                "Date": "date",
        "Description": "particulars",
        "Paid": "credit",
        "Withdrawn": "debit",
        "Balance": "balance"
        }, inplace=True)
        final_merge = processed_df.copy()
                


    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=False)
    if len(extrated_rows_coordinates):
        TYPE = "TYPE 3"
        print(TYPE)
        final_merge = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=False)
        final_merge = final_merge[final_merge["Transaction"].str.lower() != "closing balance"]
        final_merge.loc[final_merge["Balance"].str.strip() == "-", "Balance"] = " "
        final_merge = final_merge.iloc[::-1].reset_index(drop=True)
        final_merge.rename(columns={
        "Date": "date",
        "Transaction": "particulars",
        "Credit": "credit",
        "Debit": "debit",
        "Balance": "balance"
        }, inplace=True)



    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE4,data,table_filter=False)
    if len(extrated_rows_coordinates):
        TYPE = "TYPE 4"
        print(TYPE)
        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=True)
        merge_df = remove_balance_rows(merge_df)
        final_merge = merge_empty_date_rows(merge_df)
        final_merge.rename(columns={
        "Date": "date",
        "Narrative": "particulars",
        "Credit": "credit",
        "Debit": "debit",
        "Balance": "balance"
        }, inplace=True)

        final_merge = fill_missing_balances(final_merge)
    
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE5,data,table_filter=False)
    if len(extrated_rows_coordinates):
        TYPE = "TYPE 5"
        print(TYPE)
        final_merge = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=False)
        final_merge= clean_money_columns(final_merge)
        final_merge.rename(columns={
        "DATE": "date",
        "DESCRIPTION": "particulars",
        "IN": "credit",
        "OUT": "debit",
        "BALANCE": "balance"
        }, inplace=True)

    return final_merge


