import pandas as pd
import re
import json
import sys
import os
import pandas as pd
import pandas as pd
import itertools

import numpy as np
 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
 
 
CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "(GBP)",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.5,
            1.5
        ],
        "Description": [
            0.5,
            3
        ],
        "(GBP)": [
            -1,
            1.5
        ],
        "Balance": [
            0.5,
            0.3
        ]

    }
}

CONFIG_TYPE2 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Amount",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.5,
            1.5
        ],
        "Description": [
            0.5,
            2.2
        ],
        "Amount": [
            0.7,
            0.3
        ],
        "Balance": [
            0.5,
            0.3
        ]

    }
}

def merge_split_monzo_rows(df, date_col="Date", desc_x_col="description_coordinates.x_min"):
    date_start_pattern = re.compile(r"^\d{1,2}/\d{1,2}/\d{2,4}$")

    def clean_text(value):
        if pd.isna(value):
            return ""
        return str(value).strip()

    def first_notna(values):
        for value in values:
            if not pd.isna(value):
                return value
        return np.nan

    def merge_date_values(values):
        parts = [clean_text(value) for value in values if clean_text(value)]
        if not parts:
            return ""

        date_part = next((part for part in parts if date_start_pattern.match(part)), parts[0])
        suffix = next((part for part in parts if part != date_part and not date_start_pattern.match(part)), "")

        if suffix and re.match(r"^\d{1,2}/\d{1,2}/\d{2}$", date_part):
            return f"{date_part}{suffix}"
        return date_part

    def merge_group(group):
        merged = {}
        for col in df.columns:
            values = group[col].tolist()

            if col == date_col:
                merged[col] = merge_date_values(values)
            elif df[col].dtype == "object" or pd.api.types.is_string_dtype(df[col]):
                text_values = [clean_text(value) for value in values if clean_text(value)]
                merged[col] = " ".join(text_values)
            else:
                merged[col] = first_notna(values)
        return merged

    rows = []
    pending = []

    for _, row in df.iterrows():
        date_text = clean_text(row.get(date_col, ""))
        is_date_start = bool(date_start_pattern.match(date_text))
        is_year_suffix = bool(date_text) and not is_date_start

        if is_date_start:
            if pending:
                rows.extend(existing_row.to_dict() for existing_row in pending)
            pending.append(row)
            continue

        if pending:
            pending.append(row)
            if is_year_suffix:
                rows.append(merge_group(pd.DataFrame(pending)))
                pending = []
            continue

        rows.append(row.to_dict())

    if pending:
        rows.extend(existing_row.to_dict() for existing_row in pending)

    return pd.DataFrame(rows, columns=df.columns)


def dataframe_to_nested_json(df):
    rows = []

    for row in df.to_dict(orient="records"):
        nested_row = {}

        for col, value in row.items():
            if pd.isna(value):
                continue

            keys = col.split(".")
            current = nested_row

            for key in keys[:-1]:
                current = current.setdefault(key, {})

            current[keys[-1]] = value

        rows.append(nested_row)

    return rows

def contains_monzo_pot_statement(page: dict) -> bool:
    """
    Check if a page contains 'monzo Pot statement' by joining all line contents.
    The lines 'monzo' and 'Pot statement' appear separately in the JSON,
    so we join them with a space before checking.
    """
    lines = page.get("lines", [])
    combined_text = " ".join(line.get("content", "") for line in lines)
    return "pot statement" in combined_text.lower()
 
 
def filter_pages(data):

 
    pages = data["analyzeResult"]["pages"]
    print(f"Total pages before filtering: {len(pages)}")
 
    # Find the first page index that contains 'monzo Pot statement'
    cutoff_index = None
    for i, page in enumerate(pages):
        if contains_monzo_pot_statement(page):
            cutoff_index = i
            print(
                f"Match found at page index {i} "
                f"(pageNumber {page.get('pageNumber', i + 1)}) — "
                f"removing this page and all pages after it."
            )
            break
 
    if cutoff_index is None:
        print("No match found. Output JSON will be identical to input.")
    else:
        data["analyzeResult"]["pages"] = pages[:cutoff_index]
        print(f"Pages remaining after filtering: {len(data['analyzeResult']['pages'])}")
 
    return data





def is_empty(val):
    return pd.isna(val) or str(val).strip() == ""

def merge_cross_page_descriptions(df):
    df = df.reset_index(drop=True)
    rows_to_drop = []

    for i in range(len(df)):
        curr = df.loc[i]

        # ✅ STRICT CHECK: only description present
        is_only_desc = (
            is_empty(curr["Date"]) and
            not is_empty(curr["Description"]) and
            is_empty(curr["(GBP)"]) and
            is_empty(curr["Balance"])
        )

        if not is_only_desc:
            continue

        curr_page = curr["page_no"]

        # -----------------------------
        # CASE 1: FIRST ROW OF PAGE
        # -----------------------------
        if i > 0 and df.loc[i - 1, "page_no"] != curr_page:
            prev_idx = i - 1

            if not is_empty(df.loc[prev_idx, "Description"]):
                df.loc[prev_idx, "Description"] = (
                    str(df.loc[prev_idx, "Description"]).strip()
                    + " "
                    + str(curr["Description"]).strip()
                )
                rows_to_drop.append(i)

        # -----------------------------
        # CASE 2: LAST ROW OF PAGE
        # -----------------------------
        elif i < len(df) - 1 and df.loc[i + 1, "page_no"] != curr_page:
            next_idx = i + 1

            if not is_empty(df.loc[next_idx, "Description"]):
                df.loc[next_idx, "Description"] = (
                    str(curr["Description"]).strip()
                    + " "
                    + str(df.loc[next_idx, "Description"]).strip()
                )
                rows_to_drop.append(i)

    # ✅ Drop merged rows
    df = df.drop(rows_to_drop).reset_index(drop=True)

    return df




def reorder_fast_by_balance_formula(df):
    work_df = df.copy()
    work_df["date"] = pd.to_datetime(work_df["date"], errors="coerce")

    sort_cols = ["date"]
    if "og_indices" in work_df.columns:
        sort_cols.append("og_indices")

    work_df = work_df.sort_values(sort_cols, kind="stable").reset_index(drop=True)

    result_parts = []
    prev_balance = None

    for _, group in work_df.groupby("date", sort=False, dropna=False):
        remaining = group.copy().reset_index(drop=True)
        chosen_parts = []

        if prev_balance is None and not remaining.empty:
            first_row = remaining.iloc[[0]]
            chosen_parts.append(first_row)
            prev_balance = first_row.iloc[0]["balance"]
            remaining = remaining.iloc[1:].reset_index(drop=True)

        while not remaining.empty:
            if prev_balance is None:
                next_idx = 0
            else:
                errors = (
                    prev_balance
                    + remaining["credit"].fillna(0)
                    - remaining["debit"].fillna(0)
                    - remaining["balance"].fillna(0)
                ).abs()

                next_idx = errors.idxmin()

            next_row = remaining.iloc[[next_idx]]
            chosen_parts.append(next_row)
            prev_balance = next_row.iloc[0]["balance"]
            remaining = remaining.drop(index=next_idx).reset_index(drop=True)

        if chosen_parts:
            result_parts.append(pd.concat(chosen_parts, ignore_index=True))

    return pd.concat(result_parts, ignore_index=True)

def drop_rows_with_non_date_values(df, date_col="date", date_format="%d/%m/%Y"):
    cleaned_df = df.copy()
    date_series = cleaned_df[date_col].astype("string").str.strip()
    valid_dates = pd.to_datetime(date_series, format=date_format, errors="coerce")
    cleaned_df = cleaned_df.loc[valid_dates.notna()].copy()
    cleaned_df[date_col] = date_series.loc[valid_dates.notna()]
    return cleaned_df


def merge_group(g):
    return pd.Series({
        'Date': g['Date'].iloc[0],  # first (non-null) date in the group
        'Description': ' '.join(g['Description'].dropna().astype(str).str.strip()),
        'Amount': g['Amount'].dropna().sum() if g['Amount'].notna().any() else np.nan,
        'Balance': g['Balance'].dropna().iloc[-1] if g['Balance'].notna().any() else np.nan,
        'page_no': g['page_no'].iloc[0]
    })





def monzo_parser(payload):
    payload = filter_pages(payload)
    data = add_single_line_words_to_json(payload,y_threshold=0.03)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    if extrated_rows_coordinates:
        merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.3,not_merge=False)
        merged_rows_cross_page = merge_cross_page_descriptions(merged_rows)

        merged_rows_cross_page.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "(GBP)": "amt",
            "Balance": "balance"
        }, inplace=True)

        df_new = merged_rows_cross_page.drop(columns=['page_no'])
        df_filter = drop_rows_with_non_date_values(df_new)
        df_filter['date'] = pd.to_datetime(df_filter['date'], format='%d/%m/%Y').dt.strftime('%Y-%m-%d')
    else:
        
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2, data, table_filter=False, y_proximity=0.1)
        extrated_rows_coordinates = pd.json_normalize(extrated_rows_coordinates)
        extrated_rows_coordinates = merge_split_monzo_rows(extrated_rows_coordinates)
        extrated_rows_coordinates = dataframe_to_nested_json(extrated_rows_coordinates)
        merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.4,not_merge=False)
        df = merged_rows.replace(r'^\s*$', np.nan, regex=True)
        df = merged_rows.replace(r'^\s*$', np.nan, regex=True)

        # Create a group key: increments every time a new Date appears
        group_key = df['Date'].notna().cumsum()

        # Define how to merge each column when rows are combined

        df_filter = df.groupby(group_key).apply(merge_group).reset_index(drop=True)
        df_filter.rename(columns={
                            "Date": "date",
                            "Description": "particulars",
                            "Amount": "amt",
                            "Balance": "balance"
                            }, inplace=True)
    return df_filter