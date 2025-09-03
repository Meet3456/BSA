import numpy as np
import pandas as pd

import utils.config as config
def is_headers(result):
    """
    Assumes passbooks are the statements without particulars column.
    (Passbooks with particulars column but no balance column can be handled by OG code)
    
    Loops over first 3 rows of the first 5 tables:
        Tries to find a matching keyword for particulars.
        If match for particulars is not found:
            Returns True
        If match for particulars is found:
            Returns False
    """
    is_headers = False #meaning the statement has no column headers
    tables = result['analyzeResult']['tables']
    for table_no,table in enumerate(tables):

        if table_no == 5: #safe to assume that all tables on first page are covered and second page is reached, so breaks
            break
        
        for cell_no, cell in enumerate(table['cells']):

            if cell['rowIndex'] == 3:
                break #breaks and moves on to the next table when 4th row is reached
                
            #Loops over all keyword particulars from config.py
            for x in config.headers['particulars']:
                cell_content = cell['content'].lower().strip()
                if (cell_content == x) and (cell_content != ''):
                    # print(x, cell_content, 'UP')
                    is_headers = True
                    return is_headers
                
            #Loops over all generalised particulars from config.py
            for x in config.headers_generalised['particulars']:
                if x in cell['content'].lower().replace(' ', ''):
                    # print(x, cell.content.lower().replace(' ', ''))
                    is_headers = True
                    return is_headers
            
            #Loops over all generalised date options from config.py. A match indicates headers are present in statement
            for x in config.headers_generalised['date']:
                if x in cell['content'].lower().replace(' ', ''):
                    is_headers = True
                    
    return is_headers


def find_particulars_col(df):
    
    #Creating a new df where each cell is the length of the string in the original df
    df_length = df.applymap(lambda x: len(str(x)))
    #Finds the column with the longest average length
    particulars_col = df_length.mean().idxmax()
    
    return particulars_col


def find_date_col(df):

    #Converts all cols to date, and picks the col with least errors as the date col
    date_col = df.applymap(lambda x: pd.notna(pd.to_datetime(str(x), errors='coerce'))).sum().idxmax()

    return date_col


def extract_no_from_str(string):
    #Extracts number with decimal points, from string
    chars_not_to_remove = '-'
    try:
        cleaned_str = ''.join(x for x in string if x.isdigit() or x in chars_not_to_remove).strip('.,')
        if '-' in cleaned_str:
            cleaned_str = cleaned_str.replace('-','') #removes minus sign from RHS and adds to LHS (for absa bank, south_africa)
            cleaned_str = '-' + cleaned_str
        return cleaned_str[:-2] + '.' + cleaned_str[-2:]
    except:
        return string


def make_df_numeric(df):
    #1. Extracts the digits out of each string
    #2. Converts the df to numeric type, then returns it

    df = df.applymap(extract_no_from_str) #converts alphanum rows to num, and leaves alpha as is
    df = df.apply(pd.to_numeric, errors='coerce') #converts the columns to ints/floats
    return df


def compute_relationships_bw_cols(df):
    
    #Computes relationships between columns, in order to find balance, debit and credit columns
    #The relationship that is looked for is:
    #    col1.diff() == col2, AND col1.diff() == -col2
    #This finds the relationship between balance and debit, and balance and credit columns
    #This relationship is returned as a nested dictionary
    
    relationships = {} #dictionary to hold the relationships between columns
    # STRUCTURE:
    #relationships : {col1 : {col2 : {'debit':match_count, 'credit': match_count}},
    #                        {col3 : {'debit':match_count, 'credit': match_count}},
    #                        {col4 : {'debit':match_count, 'credit': match_count}},
    #                {col2 : {col1 : {'debit':match_count, 'credit': match_count}},
    #                        {col3 : {'debit':match_count, 'credit': match_count}},
    #                        .
    #                        .
    #                        .                                                  }}
    
    for col1 in df.columns:
        col_diff = round(df[col1].diff(),2)
        for col2 in df.columns:
            if col1 == col2:
                continue

            debit_score = (-col_diff == df[col2]).sum()
            credit_score = (col_diff == df[col2]).sum()
            if relationships.get(col1) == None:
                relationships[col1] = {}
            relationships[col1][col2] = {'debit': debit_score, 'credit': credit_score}
            
    return relationships


def find_cols_from_relationships(relationships: dict):
    
    balance_col_key = np.nan
    debit_col_key = np.nan
    credit_col_key = np.nan
    max_debit = 0
    max_credit = 0

    for key,value in relationships.items():
        for key2,value2 in value.items():
            if value2['debit'] > max_debit:
                max_debit = value2['debit']
                debit_col_key = key2
                balance_col_key = key
            if value2['credit'] > max_credit:
                max_credit = value2['credit']
                credit_col_key = key2
                balance_col_key = key
                
    return balance_col_key, debit_col_key, credit_col_key


def find_bal_deb_cred_cols(df):
    
    df = make_df_numeric(df)
    relationships = compute_relationships_bw_cols(df)
    balance_col_key, debit_col_key, credit_col_key = find_cols_from_relationships(relationships)
    return balance_col_key, debit_col_key, credit_col_key


def find_cols_wout_headers(df):
    #Parent function that calls all other functions

    temp_df = df.copy()
    
    #Finding date_col and dropping it from temp_df, for quicker processing of finding other columns
    date_col = find_date_col(temp_df)
    if not pd.isnull(date_col):
        temp_df = temp_df.drop(date_col, axis=1)

    balance_col_key, debit_col_key, credit_col_key = find_bal_deb_cred_cols(temp_df)
    if not pd.isnull([balance_col_key, debit_col_key, credit_col_key]).all():
        temp_df = temp_df.drop([balance_col_key, debit_col_key, credit_col_key], axis=1)

    #Finding particulars col and dropping for quicker processing, as next step loops through all cols to identify them
    particulars_col = find_particulars_col(temp_df)
    # if not pd.isnull(particulars_col):
    #     temp_df = temp_df.drop(particulars_col, axis=1)
    
    
    
    df = df.rename(columns = {particulars_col: 'particulars',
                             date_col: 'date',
                             balance_col_key: 'balance',
                             debit_col_key: 'debit',
                             credit_col_key: 'credit'})
    
    #Filtering the dataframe columns based on the list
    columns_to_keep = ['date', 'particulars', 'debit', 'credit', 'balance']
    df = df[[col for col in df.columns if col in columns_to_keep]]

    return df


def find_col_indices_no_headers(result):
    
    df = pd.DataFrame()
    tables = result['analyzeResult']['tables']
    for table_no,table in enumerate(tables): #looping over each table (statement carried to next page is read as new table)
        temp_col_indices = {}
        temp_df = pd.DataFrame()
        
        for cell in table['cells']: #looping over each cell of the page
            row = cell['rowIndex']
            col = cell['columnIndex']
            txt = cell['content']
            temp_df.loc[row, col] = txt
        
        # display(temp_df)
        temp_df = find_cols_wout_headers(temp_df)
        # display(temp_df)

        df = df.append(temp_df, ignore_index=True)
        
    return df