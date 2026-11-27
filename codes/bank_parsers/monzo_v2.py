import pandas as pd
import re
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


def filter_rows_by_date(df):
    """
    Keep rows while the Date column is:
    1. A valid date like '1 Dec 2025'
    2. Empty ('', None, NaN)

    Stop when the Date column contains any other text.
    """

    pattern = r'^\d{1,2}\s[A-Za-z]{4}\s\d{2,4}$'
    pattern2 = r'^\d{1,2}\s[A-Za-z]{3}\s\d{2,4}$'
    #adde pattern pattern3 because date here was like 31/12/2025
    pattern3 = r'^\d{1,2}/\d{1,2}/\d{2,4}'
    #added pattern pattern3 because date in TSB was 2026-03-05
    pattern4= r'^\d{2,4}-\d{1,2}-\d{1,2}$'
    valid_indices = []

    for i, val in enumerate(df["Date"]):

        # Handle NaN
        if pd.isna(val):
            valid_indices.append(i)
            continue

        val = str(val).strip()

        # Allow empty OR valid date
        if val == "" or re.match(pattern, val) or re.match(pattern2, val) or re.match(pattern3, val) or re.match(pattern4, val):
            valid_indices.append(i)
        else:
            continue   # stop when text like "Card payments" appears

    return df.iloc[valid_indices]


def convert_date_format(df, col_name):
    df = df.copy()
    
    df[col_name] = pd.to_datetime(df[col_name], format="%d/%m/%Y", errors='coerce')
    df[col_name] = df[col_name].dt.strftime("%Y-%m-%d")
    
    return df


def monzo_parser(payload):
        payload = filter_pages(payload)

        data = add_single_line_words_to_json(payload,y_threshold=0.03)

        extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        if len(extracted_rows_coordinates)>0:
            payload = filter_pages(payload)
            data = add_single_line_words_to_json(payload,y_threshold=0.03)
            extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
            merge_df =  process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False )
            df_filter = filter_rows_by_date(merge_df)
            df_filter = convert_date_format(df_filter,"Date")
            df_filter.columns
            df_filter.rename(columns = {
                'Date':'date',
                'Description':'particulars', 
                '(GBP)':'amt', 
                'Balance':'balance', 
                'page_no':'page_no'
            },inplace=True)
            

        else:
            extracted_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
            merge_df =  process_and_merge(extracted_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False )
            df_filter = filter_rows_by_date(merge_df)
            df_filter = convert_date_format(df_filter,"Date")
            df_filter.rename(columns={
                                        "Date": "date",
                                        "Description": "particulars",
                                        "Amount": "amt",
                                        "Balance": "balance"
                                        }, inplace=True)
            

        return df_filter

    