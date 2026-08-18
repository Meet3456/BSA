import pandas as pd
import re 
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
import json

CONFIG_TYPE1={   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Transaction",
        "out",
        "in",
        "Balance"
    ],
    "description_column": "Transaction",
    "columns": {
        
        "Date": [
            0,
            2.5
        ],
        "Transaction": [
            0,
            2
        ],
        "out": [
            3.2,
            0.5
        ],
         "in": [
            7,
            1
        ],
        'Balance':[
            0.2,
            0.7
        ]


    }
}

def fill_date_forward(df, date_col="Date")->pd.DataFrame:
    """
    Fills null/empty date values using the previous valid date.
    """

    # Treat empty strings as NaN
    df[date_col] = df[date_col].replace("", pd.NA)

    # Forward fill
    df[date_col] = df[date_col].ffill()

    return df


def boir_parser(payload:json)-> pd.DataFrame:
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False )
    df = process_and_merge(extrated_rows_coordinates,not_merge=False)
    # removing rows with unnecessary data in out,in,date,Transaction rows
    # helps remove data gathered due to no table filter
    df = df[df['out'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
    df = df[df['in'].astype(str).apply(lambda x: re.match( r'^-?\d{1,3}(?:\,\d{3})*(?:\.\d{2})?$', x) is not None or x == "")]
    df = df[df['Date'].astype(str).apply( lambda x : re.match(r"^(0?[1-9]|[12][0-9]|3[01])\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})$",x)is not None or x == "")]
    df = df[df['Transaction']!= '']
    df = df[~((df['out']=='')& (df['in']=='')&(df['Balance']==''))]
    df_merged = fill_date_forward(df)
    # Renaming columns
    df_merged.rename(columns={
    "Date": "date",
    "Transaction": "particulars",
    "out": "debit",
    "in": "credit",
    "Balance": "balance"
    }, inplace=True)

    return df_merged