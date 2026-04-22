import pandas as pd

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Debits",
        "Credits",
        "Balance"
        
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            1,
            1
        ],
        "Description": [
            0,
            2
        ],
        "Debits": [
            0,
            0.5
        ],
         "Credits": [
            0,
            0.7
        ],
        "Balance": [
            0.5,
            0.2
        ]

    }
}

CONFIG_TYPE2={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Debits",
        "Credits",
        "Balance"
        
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            1,
            1.5
        ],
        "Description": [
            0,
            2.5
        ],
        "Debits": [
            0.2,
            0
        ],
         "Credits": [
            0.5,
            0
        ],
        "Balance": [
            0.5,
            1
        ]

    }
}

#Standard- Type 1

import re

def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val) or re.match(pattern2, val):
            valid_indices.append(i)
        else:
            break   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]
def drop_summary_rows(df, desc_col="Description"):
    """
    Drops rows where description contains:
    'Total debits', 'Total credits', 'Closing Balance'
    """

    # List of keywords to remove (case-insensitive)
    unwanted_keywords = [
        "total debits",
        "total credits",
        "closing balance"
    ]

    # Create a regex pattern
    pattern = "|".join(unwanted_keywords)

    # Filter dataframe
    df_cleaned = df[~df[desc_col].str.lower().str.contains(pattern, na=False)]

    return df_cleaned.reset_index(drop=True)


def merge_description_rows(df, desc_col="Description"):
    """
    Merges rows with only description into the previous row.
    """

    merged_rows = []
    
    for idx, row in df.iterrows():
        # Check if current row has only description
        other_cols = df.columns.drop(desc_col)
        is_only_desc = (
            pd.notna(row[desc_col]) and
            all(pd.isna(row[col]) or str(row[col]).strip() == "" for col in other_cols)
        )

        if is_only_desc and len(merged_rows) > 0:
            # Merge with previous row
            merged_rows[-1][desc_col] = (
                str(merged_rows[-1][desc_col]) + " " + str(row[desc_col])
            ).strip()
        else:
            merged_rows.append(row.copy())

    return pd.DataFrame(merged_rows).reset_index(drop=True)

#Digital- Type 2

def fill_date_forward(df, date_col="Date"):
    """
    Fills null/empty date values using the previous valid date.
    """

    # Treat empty strings as NaN
    df[date_col] = df[date_col].replace("", pd.NA)

    # Forward fill
    df[date_col] = df[date_col].ffill()

    return df



def is_valid(val):
    """Check if value is actually present (not NaN or empty string)"""
    return pd.notna(val) and str(val).strip() != ""

def merge_transactions(df, desc_col="Description", debit_col="Debits", credit_col="Credits", balance_col="Balance"):
    merged_rows = []
    temp_desc = ""

    for _, row in df.iterrows():
        desc = str(row.get(desc_col, "")).strip()

        # ✅ Correct check
        has_value = (
            is_valid(row.get(debit_col)) or
            is_valid(row.get(credit_col)) or
            is_valid(row.get(balance_col))
        )

        if not has_value:
            # accumulate description
            temp_desc = (temp_desc + " " + desc).strip()
        else:
            # merge accumulated + current
            full_desc = (temp_desc + " " + desc).strip() if temp_desc else desc

            new_row = row.copy()
            new_row[desc_col] = full_desc

            merged_rows.append(new_row)

            # reset buffer
            temp_desc = ""

    return pd.DataFrame(merged_rows).reset_index(drop=True)

# classification

def get_statement_type(json_data: dict) -> str:
    """
    Returns 'DIGITAL' if the phrase 'The team at Virgin Money'
    appears within the top 40% of the first page.
    Otherwise returns 'STANDARD'.
    """
    try:
        pages = json_data["analyzeResult"]["pages"]
        first_page = pages[0]

        page_height = first_page.get("height", 0)
        top_40_threshold = page_height * 0.40

        filtered_words = []

        for word in first_page.get("words", []):
            polygon = word.get("polygon", [])

            # Ensure polygon has valid coordinates
            if len(polygon) >= 8:
                # Extract all Y coordinates (odd indices)
                y_coords = [polygon[i] for i in range(1, len(polygon), 2)]
                word_top_y = min(y_coords)

                # Keep only words in top 40%
                if word_top_y <= top_40_threshold:
                    filtered_words.append(word.get("content", "").strip())

        # Join filtered words
        text_block = " ".join(filtered_words).lower()

        target_phrase = "the team at virgin money"

        if target_phrase in text_block:
            return "DIGITAL"

    except (KeyError, IndexError):
        pass

    return "STANDARD"




def money_parser(payload):
    
    type=get_statement_type(payload)
    
    if type == "STANDARD":

        data = add_single_line_words_to_json(payload)

        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,y_proximity=0.12)
        
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.18,not_merge=True)
        
        df_date_filter=filter_rows_by_date(df)
        
        df_merge=merge_description_rows(df_date_filter)
        
        df_merge.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "Debits": "debit",
            "Credits": "credit",
            "Balance": "balance"
            }, inplace=True)
        
    elif type == "DIGITAL":
        
        data = add_single_line_words_to_json(payload)

        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=True,header_present=True)
        
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.18,not_merge=True)
        
        df_date_filling=fill_date_forward(df)
        
        df_merge=merge_transactions(df_date_filling)
        
        df_merge.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "Debits": "debit",
            "Credits": "credit",
            "Balance": "balance"
            }, inplace=True)
        
    return df_merge