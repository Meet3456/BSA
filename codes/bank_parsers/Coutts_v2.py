from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
import pandas as pd

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Debit",
        "Credit",
        "Balance",
    ],
    "description_column": "Type",
    "columns": {
        "Date": [
            0,
            2.1
        ],
        "Description": [
            0,
            8
        ],
        "Debit": [
            0.5,
            2.5
        ],
        "Credit": [
            0,
            2
        ],
        "Balance": [
            0,
            1.7
        ]
    }
}




def _is_empty(val) -> bool:
    """True when val is NaN, None, or a whitespace-only string."""
    if pd.isna(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False


def _has_value(val) -> bool:
    return not _is_empty(val)


def clean_Coutts(df):
    """
    Read, clean, and merge Coutts CSV.

    Continuation rows are identified by having an  'Date' column.
    First we find rows without dates and then append the following rows till we find a row with date. 
    The text is appended to the preceding row's 'Description' column.
    They are joined with the preceding row, and any non-empty values in the continuation row


    Parameters
    ----------
    input_path : str
        Path to the raw CSV (coutts.csv).
    output_path : str or None
        If provided, write the cleaned DataFrame here.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with merged transaction rows.
    """
    

    rows_to_drop = []

    for idx in range(1, len(df)):
        if _is_empty(df.loc[idx, "Date"]):
            # Find the preceding non-dropped row
            nxt = idx + 1
            while nxt in rows_to_drop and nxt < len(df):
                nxt += 1
                
            # prev = idx - 1
            # while prev in rows_to_drop and prev >= 0:
            #     prev -= 1

            if nxt < len(df):
                # Append Transaction text
                if  not _has_value(df.loc[idx, "Date"]):
                    multi_line_cols = ["Date","Description", "Debit" , 'Credit']  # Add other columns here if needed
                    for col in multi_line_cols:
                        if _has_value(df.loc[idx, col]):
                            df.loc[nxt, col] = (
                                str(df.loc[idx, col]).strip()
                                + " "
                                + str(df.loc[nxt, col]).strip()
                                

                            )


                rows_to_drop.append(idx)

    if rows_to_drop:
        df.drop(rows_to_drop, inplace=True)
        df.reset_index(drop=True, inplace=True)
    

    return df 

def coutts_parser(payload):
    data = add_single_line_words_to_json(payload ,y_threshold=0.2)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=True,header_present=False)
    merge_df = process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.17,not_merge=True)
    clean_merge_df = clean_Coutts(merge_df)
    clean_merge_df.rename(columns={
    "Date": "date",
    "Description": "particulars",
    "Debit": "debit",
    "Credit":"credit",
    "Balance": "balance"
    }, inplace=True)
    return clean_merge_df