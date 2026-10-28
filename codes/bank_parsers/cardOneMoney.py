
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates
from bank_parsers.standard_tabel_extractor_with_config.row_splitter import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json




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
            0,
            1.1
        ],
        "Description": [
            0,
            2.3
        ],
        "In": [
            0,
            2
        ],
        "Out": [
            0,
            1
        ],
        "Balance": [
            0,
            0.5
        ],
    }
}

def CardOne_parser(payload):
    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False)
    merged_rows =  process_and_merge(extrated_rows_coordinates,Y_THRESHOLD=0.19 ,not_merge=False )
    merged_rows.rename(columns={
        "Date": "date",
        "Description": "particulars",
        "In": "credit",
        "Out": "debit",
        "Balance": "balance"
    }, inplace=True)
    merged_rows = merged_rows.drop(columns=['page_no'])

    return merged_rows