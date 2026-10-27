import pandas as pd
import re
import pandas as pd
 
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
            0.5,
            1.5
        ],
        "Description": [
            0.1,
            1.9
        ],
        "In": [
            4,
            3
        ],
         "Out": [
            3,
            1.8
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
        "DATE",
        "DESCRIPTION",
        "TYPE",
        "IN",
        "OUT",
        "BALANCE"
    ],
    "description_column": "DESCRIPTION",
    "columns": {
        "DATE": [
            0.5,
            1.5
        ],
        "DESCRIPTION": [
            0.1,
            2.0
        ],
        "TYPE": [
            1,
            1
        ],
        "IN": [
            4,
            3
        ],
         "OUT": [
            3,
            1.8
        ],
        "BALANCE": [
            0.2,
            0.5
        ]
 
    }
}
 
 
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

def checker(data):
        extrated_rows_coordinates_1 = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
        
        
        if len(extrated_rows_coordinates_1)!=0:
            type_of_file =1
        else :
            type_of_file =2
        
        return type_of_file
        
        
def bank_of_scotland_parser(payload):
    data = add_single_line_words_to_json(payload)

    doctype = checker(data)
    
    if doctype ==1:
            # print("Used type 1")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    
        
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.25,not_merge=False)
        df_filter = filter_rows_by_date(df)
        df_filter.rename(columns={
            "Date": "date",
            "Description": "particulars",
            "In": "credit",
            "Out": "debit",
            "Balance": "balance"
            }, inplace=True)
        return df_filter
 
    else:
        # print("used type 2")
        extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE2,data,table_filter=False)
 
        df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.2,not_merge=True)
        
        df.rename(columns = {"DATE": "date",
        "DESCRIPTION": "particulars",
        "IN": "credit",
        "OUT": "debit",
        "BALANCE": "balance"
        }, inplace=True)
 
        return df
 
 
 