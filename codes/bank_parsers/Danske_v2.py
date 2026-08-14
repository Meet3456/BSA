import pandas as pd
import re
import glob, os, json

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates


CONFIG_TYPE1={   
    "row_offset": 0.2,
    "headers": [
        "Booked",
        "Text",
        "GBP",
        "balance"
        
    ],
    "description_column": "Text",
    "columns": {
        
        "Booked": [
            0,
            0.5
        ],
        "Text": [
            0,
            3.2
        ],
        "GBP": [
            2,
            1
        ],
         "balance": [
            0.5,
            00.5
        ]


    }
}


def merge_description_rows(df):
    """
    Merges multi-line description rows into a single row.
    A new transaction starts when the 'Booked' (date) column has a value.
    
    Args:
        df: DataFrame with columns ['Booked', 'Text', 'GBP', 'balance']
    
    Returns:
        DataFrame with merged description rows-
    """
    merged_rows = []
    current_row = None

    for _, row in df.iterrows():
        has_date = pd.notna(row['Booked']) and str(row['Booked']).strip() != ''

        if has_date:
            # This row has a balance — it's the anchor row for a transaction
            if current_row is not None:
                merged_rows.append(current_row)
            current_row = row.copy()
        else:
            # This is a continuation description row
            if current_row is not None:
                # Append continuation text to the description
                extra_text = str(row['Text']).strip()
                if extra_text and extra_text != 'nan':
                    current_row['Text'] = str(current_row['Text']).strip() + ' ' + extra_text

    # # Don't forget the last row
    # if current_row is not None:
    #     merged_rows.append(current_row)

    return pd.DataFrame(merged_rows).reset_index(drop=True)



def parse_danske(payload : json)-> pd.DataFrame:
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False ,y_proximity=0.16,)
    df = process_and_merge(extrated_rows_coordinates,not_merge=False)
    df = df[df['GBP'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
    df = df[df['balance'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
    df_merge = merge_description_rows(df)
    df_merge.rename(columns={'Booked': 'date' , 
                   'Text': 'particulars',
                   'GBP': 'amt',
                   'Balance': 'balance'
                   }, inplace=True)
    return df_merge