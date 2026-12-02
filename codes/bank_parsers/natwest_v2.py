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
            0.2,
            3.5
        ],
        "Paid": [
            0,
            1
        ],
        "Withdrawn": [
            0,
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
    amount_cols = ["Paid", "Withdrawn"]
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




def natwest_parser(payload):
    data = add_single_line_words_to_json(payload,y_threshold=0.05)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True)
    if len(extrated_rows_coordinates):

        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19,not_merge=False)
        final_merge = merge_continuation_rows(merge_df)
        final_merge.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "in": "credit",
        "out": "debit",
        "Balance": "balance"
        }, inplace=True)

    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=True,header_present=True)
    if len(extrated_rows_coordinates):
        merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.16,not_merge=True)
        final_merge = merge_payment_rows(merge_df)

        final_merge.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "Paid": "credit",
        "Withdrawn": "debit",
        "Balance": "balance"
        }, inplace=True)


    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE3,data,table_filter=True)
    if len(extrated_rows_coordinates):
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



    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE4,data,table_filter=True)
    if len(extrated_rows_coordinates):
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
    
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE5,data,table_filter=True)
    if len(extrated_rows_coordinates):
        final_merge = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=False)
        final_merge.rename(columns={
        "DATE": "date",
        "DESCRIPTION": "particulars",
        "IN": "credit",
        "OUT": "debit",
        "BALANCE": "balance"
        }, inplace=True)

    return final_merge


