import numpy as np
import pandas as pd
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
from dateutil import parser
from dateutil.parser import ParserError
from loguru import logger

import utils.config as config
import data_standardization.standardizer_cols as standardizer_cols


def azure_ocr_new(data_bytes):
    #Uses new OCR on PDF/bytes and returns a json value
    
    endpoint = config.endpoint
    key = config.apim_key

    if type(data_bytes) == str:                 #For running in Jupyter
        with open(data_bytes, 'rb') as file:
            data_bytes = file.read()

    document_analysis_client = DocumentAnalysisClient(endpoint=endpoint, credential=AzureKeyCredential(key))

    poller = document_analysis_client.begin_analyze_document("prebuilt-layout", data_bytes)

    result = poller.result()
    return result


def check_for_conflicting_key(key, temp_col_indices):
    
    #RULES for headers_generalised
    #Checks if a conflicting key already exists. Returns True if it does.
    #Required because headers_generalised can catch a lot of values from various tables and try to pass them off as columns
    
    if (key == 'date' and temp_col_indices.get('date_merged') != None):
        return True
    if (key == 'particulars' and temp_col_indices.get('particulars_merged') != None):
        return True
    if (key == 'amt' and temp_col_indices.get('debit') != None):
        return True
    if (key == 'amt' and temp_col_indices.get('credit') != None):
        return True
    if (key == 'indicator' and temp_col_indices.get('debit') != None):
        return True
    if (key == 'indicator' and temp_col_indices.get('credit') != None):
        return True
    if (key == 'debit' and temp_col_indices.get('amt') != None):
        return True
    if (key == 'debit' and temp_col_indices.get('indicator') != None):
        return True
    if (key == 'credit' and temp_col_indices.get('amt') != None):
        return True
    if (key == 'credit' and temp_col_indices.get('indicator') != None):
        return True


def find_idx_from_coords(result, firstpage_col_coords, table_no):
    
    #Getting xmin,xmax coordinates of each cell for the first row of table
    row_coords = {}
    checklist = []
    for col_idx, cell in enumerate(result.tables[table_no].cells):
        xmin = cell.bounding_regions[0].polygon[0].x
        xmax = cell.bounding_regions[0].polygon[1].x
        if [xmin,xmax] in checklist:
            break
        elif len(checklist) > 1: #for when the coords of cell in next row are close to being same as first row but not equal
            if (((xmin > checklist[0][0] - 0.01) & (xmin < checklist[0][0] + 0.01)) or 
                ((xmax > checklist[0][1] - 0.01) & (xmax < checklist[0][1] + 0.01))):
                break
        row_coords[col_idx] = {}
        row_coords[col_idx]['xmin'] = xmin
        row_coords[col_idx]['xmax'] = xmax
        checklist.append([xmin,xmax])
    # print('Page no.: ', table_no)
    # print('First page coords:\n', firstpage_col_coords)
    # print('Current page coords:\n', row_coords)
    
    #Picking out the column indices the coordinates of which match with the coordinates of first page required header cols
    threshold = 0
    col_idx = {}
    while len(firstpage_col_coords) != len(col_idx):
        if threshold >= 0.7:
            # print('Warning: Could not find all column headers for this page/table.')
            break
        threshold += 0.15
        for key,value in row_coords.items():
            for key2,value2 in firstpage_col_coords.items():
                if (((value['xmin'] > value2['xmin']-threshold) & (value['xmin'] < value2['xmin']+threshold)) or 
                    ((value['xmax'] > value2['xmax']-threshold) & (value['xmax'] < value2['xmax']+threshold))):
                    if key not in col_idx.values():
                        col_idx[key2] = key
        # print('Matched indices:\n', col_idx, 'Threshold: ', threshold)
    return col_idx


def solve_date_merged(df):
    
    if '#' in df.date_merged[0]:
        df.date_merged = df.date_merged.apply(lambda x: ' '.join(x.split()[1:]))
    df = df.rename(columns = {'date_merged':'date'})
    return df


def standardize_mini(df, col_indices):
    
    df = df[col_indices.values()]
    df.columns = col_indices.keys()
    if 'date_merged' in df.columns:
        df = solve_date_merged(df)
    if 'particulars_merged' in df.columns:
        df = df.rename(columns = {'particulars_merged':'particulars'})
    return df


def find_col_indices(result):
    """
    Reads the input and creates a standardized dataframe from it.
    Input: result is the return value from azure_ocr_new(). It contains the table structure and text OCR'd from the statement PDF.
    Output: df: The standardized dataframe
            raw_df: Raw dataframe. Just values read from OCR arranged in a df.
            initial_dropped_df: Any tables(df) dropped due to exceptions. Later on merges with drop_df in main function.
    
    HOW IT WORKS:
    
    Loop over each table of statement:
        Loop over each cell of table:
            Loop over each header value in config.py:
                Matches header value to cell value.
                If match is found:
                    Store column index in temp_col_indices.
                If match is not found:
                    Loop over each generalised header value in config.py
                Try and find a match. If found, store column index in temp_col_indices
    
        If no column indices are found for current table:
            Finds indices by matching coordinates of first page to current page
            If found:
                Store column index in temp_col_indices
            If match is not found:
                Copies column indices from first page.

        Based on found indices, keeps only the required columns (standardizer_mini()). Concatenates this df to main df.
    Returns main df
    
    """
    
    df = pd.DataFrame()
    raw_df = pd.DataFrame()
    initial_dropped_df = pd.DataFrame()
    firstpage_col_indices = {}
    firstpage_col_coords = {}
    break_header_loop = False
    
    for table_no,table in enumerate(result.tables): #looping over each table (statement carried to next page is read as new table)
        header_row_index = 0
        if table_no == 1:
            firstpage_col_indices = temp_col_indices.copy()
            firstpage_col_coords = temp_col_coords.copy()
        temp_col_indices = {}
        temp_col_coords = {}
        temp_df = pd.DataFrame()
        
        for cell in table.cells: #looping over each cell of the page
            row = cell.row_index
            col = cell.column_index
            txt = cell.content
            temp_df.loc[row, col] = txt
            if (cell.row_index != 0) and (len(temp_col_indices) == 0):
                header_row_index = cell.row_index
            if (cell.row_index == 0) or (cell.row_index == 1): #Enters search for headers only for row 1 and 2
                for key,value in config.headers.items(): #looping over each header key and its list value. eg-('particulars':['narration','description'])
                    if cell.content.lower().strip() in value:
                        temp_col_indices[key] = cell.column_index
                        temp_col_coords[key] = {}
                        temp_col_coords[key]['xmin'] = cell.bounding_regions[0].polygon[0].x
                        temp_col_coords[key]['xmax'] = cell.bounding_regions[0].polygon[1].x
                        break_header_loop = True
                        break
                # print(cell.content, temp_col_indices)
                if break_header_loop:
                    break_header_loop = False
                    continue

                #When a cell is not found in original header list, goes into the generalised headers loop to find a match
                for key,value in config.headers_generalised.items():
                    if check_for_conflicting_key(key, temp_col_indices):
                        continue
                    if temp_col_indices.get(key, None) == None: #only goes inside this block if that header index is not already found
                        for list_item in value: 
                            if list_item in cell.content.lower():
                                temp_col_indices[key] = cell.column_index
                                temp_col_coords[key] = {}
                                temp_col_coords[key]['xmin'] = cell.bounding_regions[0].polygon[0].x
                                temp_col_coords[key]['xmax'] = cell.bounding_regions[0].polygon[1].x
                                # print('|GENERALISED MATCH|', cell.content, temp_col_indices)
            
        # print('Column indices found till now:\n',temp_col_indices)
        # display(temp_df) #df with unchanged col indices

        #Condition added to get rid of false positive catches of headers from rows because of matching keywords
        if 0 < len(temp_col_indices) < 4:
            # print('No. of columns found < 4. Forgetting them as they might be FPs')
            temp_col_indices = {}
            # print('After removing FPs from col indices:\n',temp_col_indices)

        #Not all statements have headers on each page, so finds the headers based on first page header coordinates
        if bool(temp_col_indices) == False:
            # print('No column headers found. Entering find by coordinates.')
            try:
                temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
                for key,value in temp_col_indices.items():
                    temp_col_indices[key] = temp_df.columns[value]
                # print('Indices found from coordinates:\n', temp_col_indices)
            except:
                # print('Could not find column headers from coordinates. Copying from first page.', temp_col_indices)
                temp_col_indices = firstpage_col_indices.copy()
        try:
#             display(temp_df) #df with (possibly) changed col indices
            raw_df = raw_df.append(temp_df, ignore_index=True)
            temp_df = standardize_mini(temp_df, temp_col_indices)
            # display(temp_df)
            df = df.append(temp_df, ignore_index=True)
        except Exception as e:
            initial_dropped_df = initial_dropped_df.append(temp_df, ignore_index=True)
            # print(e)
            # traceback.print_exc()
            pass
        
    return df, raw_df, initial_dropped_df


def impute_nan_particulars(df, raw_df):
    #Imputes nan or empty particulars in df with longest string of that row from raw_df
    nan_particulars_idx = df[(df.particulars.isna()) | (df.particulars == '')].index
    for idx in nan_particulars_idx:
        longest_str_idx = raw_df.loc[idx].str.len().idxmax()
        longest_str = raw_df.loc[idx][longest_str_idx]
        df.loc[idx]['particulars'] = longest_str


def choose_not_nan(value1, value2):
    #Helper function for merge_multiline()
    #Returns the value amongst the two which is not NaN and not ''
    if value1 == '':
        value1 = np.nan
    elif value2 == '':
        value2 = np.nan
    try:
        if pd.isnull(value1):
            return value2
    except TypeError:
        return value1
    else:
        return value1


def merge_multiline(df):
    """
    HOW IT WORKS:
    
    To check for multiline issues, looks wherever value is missing in the 'balance' column.
    If value in 'balance' column is:
    NaN, that means the balance value is already read in the line above
    '',  that means the balance value is yet to be read and exists in the next line
    Finds out indices of both cases, (adds 1 to the second case so that they have the same fix), adds particulars string
    and for other columns, keeps the one that is not empty or NaN.
    Drops the indices as they've been merged in their adjacent belonging row.
    """
    df = df.reset_index(drop=True)
    nan_indices_to_merge = df[pd.isnull(df.balance)].index
    empty_indices_to_merge = df[df.balance == ''].index + 1
    indices_to_merge = list(nan_indices_to_merge) + list(empty_indices_to_merge)
    indices_to_merge = sorted(indices_to_merge)

    for idx in indices_to_merge:
        for x in config.headers.keys():
            if x not in df.columns:
                continue
            if x == 'particulars':
                df.at[idx-1, x] += ' ' + df.iloc[idx][x]
            else:
                df.at[idx-1, x] = choose_not_nan(df.iloc[idx-1][x], df.iloc[idx][x])
    
    df.drop(indices_to_merge, inplace=True)

    #For rows where date is NaT, assign the date of the row above it
    date_nan_indices = df[df.date.isna()].index
    for x in date_nan_indices:
        df.loc[x, 'date'] = df.loc[x-1].date

    return df


def check_date_format(x):
    #If entry in date column is a number (i.e. convertable to int), returns NaN
    try:
        int(x)
        return np.nan
    except:
        return x

def parse_dates(x):
    #Parses dates of all formats of order D-M-Y into datetime format (YYYY-MM-DD) and returns it.
    #Returns string 'Could not parse' when date is not parsable
    
    try:
        return parser.parse(x, dayfirst=True).date() #change for other regions
    except ParserError: #for when there are non-parsable strings in the date column
        try:
            return parser.parse(x, dayfirst=True, fuzzy=True).date()
        except:
            return 'Could not parse' #create log
    except TypeError: #for when there are NaN float values in the date column
        pass


def indicator_col_postprocess(df):
    #Function is called only when 'indicator' column is present in dataframe (Currently for format axis_2)
    #Creates 'debit' and 'credit' columns from 'amt' and 'indicator' columns, then drops the latter columns
    
    if 'debit' in df.columns and 'credit' in df.columns: #for when indicator column is read because of matched keyword, but is FP (mh_1)
        if (df.debit.isna().all() and df.credit.isna().all()):
            df.drop(columns=['debit','credit'], axis=1)
        else:
            df = df.drop('indicator', axis=1)
            return df
    if 'amt' not in df.columns:
        df = df.drop('indicator', axis=1)
        return df

    amt_not_na_rows = df[df.amt.notna()].index
    indicator_na_rows = df[df.indicator.notna()].index
    if not np.array_equal(amt_not_na_rows, indicator_na_rows):
        df = df.drop('indicator', axis=1)
        return df

    #Add more markers to the lists whenever encountered in new bank statements
    debit_markers = ['DR', 'DR.', 'Dr', 'Dr.', 'dr', 'dr.']
    credit_markers = ['CR', 'CR.', 'Cr', 'Cr.', 'cr', 'cr.']
    
    for debit_mark in debit_markers:
        df.loc[df.indicator == debit_mark, 'debit'] = df.amt
        
    for credit_mark in credit_markers:
        df.loc[df.indicator == credit_mark, 'credit'] = df.amt
        
    df = df.drop(columns=['amt','indicator'], axis=1)
    return df


def amt_col_postprocess(df):
    #Function is called only when 'amt' column is present in dataframe (Currently for kotak_2, kotak_4, unionbank_1)
    #Creates 'debit' and 'credit' columns from 'amt' column, then drops the latter column
    
    if 'debit' in df.columns and 'credit' in df.columns: #for when amt column is read because of matched keyword, but is FP
        if (df.debit.isna().all() and df.credit.isna().all()):
            df.drop(columns=['debit','credit'], axis=1)
        else:
            df = df.drop('amt', axis=1)
            return df
    
    #Dropping rows with NaN values in amt column
    df = df[df.amt.notna()]

    #Add more markers to the lists whenever encountered in new bank statements
    debit_markers = ['Dr', 'DR', '-', 'dr']
    credit_markers = ['Cr', 'CR', '+', 'cr']
    
    for debit_mark in debit_markers:
        df.loc[df.amt.str.contains(debit_mark, regex=False), 'debit'] = df.amt
    
    for credit_mark in credit_markers:
        df.loc[df.amt.str.contains(credit_mark, regex=False), 'credit'] = df.amt

    #Conditional added for case when there is either debit marker or credit marker, and the other is default without any marker
    #(fnb bank SA)
    if df.debit.isna().all():
        df.loc[df.debit.isna() & df.credit.isna(),'debit'] = df.amt
    elif df.credit.isna().all():
        df.loc[df.debit.isna() & df.credit.isna(),'credit'] = df.amt

    df = df.drop('amt', axis=1)
    return df


def extract_no_from_str(string):
    #Extracts number with decimal points, from string
    chars_not_to_remove = '.-'
    try:
        cleaned_str = ''.join(x for x in string if x.isdigit() or x in chars_not_to_remove).strip('.,')
        if '-' in cleaned_str:
            cleaned_str = cleaned_str.replace('-','') #removes minus sign from RHS and adds to LHS (for absa bank, south_africa)
            cleaned_str = '-' + cleaned_str
        return cleaned_str
    except:
        return string


def generalised_postprocess(df):
    #Takes as input the outputs from find_col_indices()
    #Runs several processes on the dataframe and makes it into a standardized form.
    # display(df)
    #Creating 'og_indices' column to track indices from raw dataframe
    df['og_indices'] = df.index
    # df.og_indices = df.og_indices.apply(lambda x:[x])
    drop_dict = {}

    #Dropping rows with headers as values, usually at every new page of bank statement
    # drop_dict['same_as_headers'] = []
    for particulars_header in config.headers['particulars']:
        indices_to_drop = df[df.particulars.str.lower() == particulars_header].index
        if indices_to_drop.any():
            drop_dict['values same as headers'] = (df.loc[indices_to_drop].og_indices)
        df = df.drop(indices_to_drop)
    # display(df)
    #
    df.date = df.date.apply(lambda x: check_date_format(x))
    
    #Calling parse_dates() to convert dates to standard format (YYYY-MM-DD) and then converting them to type datetime in pandas
    df.date = df.date.apply(lambda x: parse_dates(x))
    df.date = pd.to_datetime(df.date, format='%Y-%m-%d', errors='coerce')
    
    #Repeatedly removing last row when there is NaT in date column
    drop_dict['last row date and bal is nan'] = []
    while (pd.isnull(df.date.iloc[-1])) & pd.isnull(df.balance.iloc[-1]):
        drop_dict['last row date and bal is nan'].append(df.iloc[-1].og_indices)
        df = df[:-1].copy()
    
    #Repeatedly removing first row when there is NaT in date column
    drop_dict['first row date is nan'] = []
    while (pd.isnull(df.date.iloc[0])):
        drop_dict['first row date is nan'].append(df.iloc[0].og_indices)
        df = df[1:].copy()
    
    #Removing all rows that have NaN or '' values in all columns
    nan_or_empty_row_idx = list(df[((df.isna()) | (df=='')).all(axis=1)].index)
    drop_dict['all values nan or empty'] = df.loc[nan_or_empty_row_idx].og_indices
    df = df.drop(nan_or_empty_row_idx)
    
    #Reverses dataframe if start date > end date (idbi and unionbank)
    if df.date.iloc[0] > df.date.iloc[-1]:
        df = df.iloc[::-1].copy()
    # display(df)
    ## original merge multiline block called here.
    
    #Makes special dataframe with 'indicator' and 'amt' columns more standardized. Creates 'debit' and 'credit' columns, drops special columns.
    if 'indicator' in df.columns:
        df = indicator_col_postprocess(df)
    # return df
    #Makes special dataframe with 'amt' column more standardized. Creates 'debit' and 'credit' columns, drops special column. 
    if 'amt' in df.columns:
        df = amt_col_postprocess(df)
    # display(df)
    #Dropping those rows where debit and credit are both empty strings
    # indices_deb_cred_empty = df[(df.credit == '') & (df.debit == '')].index
    # drop_dict['both debit and credit are empty strings'] = df.loc[indices_deb_cred_empty].og_indices
    # df = df.drop(indices_deb_cred_empty)
    # display(df)
    df['debit'] = df['debit'].apply(lambda x: extract_no_from_str(x))
    df['credit'] = df['credit'].apply(lambda x: extract_no_from_str(x))
    df['balance'] = df['balance'].apply(lambda x: extract_no_from_str(x))
    df[['debit','credit','balance']] = df[['debit','credit','balance']].apply(pd.to_numeric, errors='coerce')
    
    df.debit = abs(df.debit)
    df.credit = abs(df.credit)
    
    # df = create_balance_column(df)
    
    try:
        df, drop_dict_values = merge_multiline(df)
        drop_dict['merged'] = drop_dict_values
    except Exception as e:
        print('Error in multiline', flush=True)
        logger.warning('Error in merge multiline,', e)
        #Dropping nan balance rows
        nan_bal_indices = df[df.balance.isna()].index
        drop_dict['multiline exception, balance is nan'] = df.loc[nan_bal_indices].og_indices
        df = df.drop(nan_bal_indices)
        #Dropping nan particulars rows
        nan_particulars_indices = df[df.particulars.isna()].index
        drop_dict['multiline exception, particulars is nan'] = df.loc[nan_particulars_indices].og_indices
        df = df.drop(nan_particulars_indices)
        #Dropping nan date rows
        nan_date_indices = df[df.date.isna()].index
        drop_dict['multiline exception, date is nan'] = df.loc[nan_date_indices].og_indices        
        df = df.drop(nan_date_indices)
        pass


    #Dropping all those rows where debit and credit are both NaNs
    indices_to_drop = df[df.debit.isna() & df.credit.isna()].index
    drop_dict['both debit and credit are nan'] = df.loc[indices_to_drop].og_indices
    df = df.drop(indices_to_drop)
    
    #Dropping those rows which have amounts in both debit and credit columns and 'Total' in particulars column
    indices_to_drop = df[df.debit.notna() & df.credit.notna() & df.particulars.str.contains('Total')].index
    drop_dict['amounts in debit and credit, and "Total" in particulars'] = df.loc[indices_to_drop].og_indices
    df = df.drop(indices_to_drop)
    
    #For rows of credit transactions where debit is listed as '0' instead of nan, converting it to nan
    deb_indices = df[(df.credit > 0) & (df.debit == 0)].index
    df.loc[deb_indices, 'debit'] = np.nan
    
    #For rows of debit transactions where credit is listed as '0' instead of nan, converting it to nan
    cred_indices = df[(df.debit > 0) & (df.credit == 0)].index
    df.loc[cred_indices, 'credit'] = np.nan
    
    #Dropping those rows which have amounts in both debit and credit columns (Eg- Total)
    indices_to_drop = df[df.debit.notna() & df.credit.notna()].index
    drop_dict['amounts in both debit and credit (after converting 0 to nans)'] = df.loc[indices_to_drop].og_indices
    df = df.drop(indices_to_drop)
    
    ### balance and merge multiline trial 1 -- worked for absa but failed for hsbc

    #Dropping those rows which have NaNs in date, particulars and balance
    nan_date_indices = df[df.date.isna()].index
    nan_particulars_indices = df[df.particulars.isna()].index
    nan_bal_indices = df[df.balance.isna()].index
    drop_dict['date is nan'] = df.loc[nan_date_indices].og_indices
    drop_dict['particulars is nan'] = df.loc[nan_particulars_indices].og_indices
    drop_dict['balance is nan'] = df.loc[nan_bal_indices].og_indices
    df = df.drop(nan_date_indices)
    df = df.drop(nan_particulars_indices)
    df = df.drop(nan_bal_indices)
    
    #Re-ordering dataframe
    df = df[['date', 'particulars', 'debit', 'credit', 'balance', 'og_indices']]
    
    ## original date reversal called here
    
    #Fixing dates that are out of order due to being misread by OCR and then parsed wrongly
    out_of_order_idx = df[df.date > df.date.shift(-1)].index #today > tomorrow
    df.loc[out_of_order_idx, 'date'] = df.shift(1).loc[out_of_order_idx].date #assigning yesterday's date to out of order date

    #Adding columns to dataframe that helps in computing metrics and creating graphs
    df = standardizer_cols.add_cols_to_df(df)

    return df, drop_dict


def get_dropped_rows_df(raw_df, initial_dropped_df, drop_dict):

    #Dropping rows from raw_df which are present in initial_dropped_df, so that the indices match with main df
    if not initial_dropped_df.empty:
        df_all = raw_df.merge(initial_dropped_df.drop_duplicates(), how='left', indicator=True)
        raw_df = df_all[df_all['_merge'] == 'left_only']
        raw_df = raw_df.drop('_merge', axis=1)
    raw_df = raw_df.reset_index(drop=True)
    raw_df['og_indices'] = raw_df.index
    drop_df = pd.DataFrame(columns=['og_indices', 'reason'])

    for key,value in drop_dict.items():
        if type(value) != list:
            drop_dict[key] = value.to_list()
        if drop_dict[key]:
            temp_df = pd.DataFrame({'og_indices':value, 'reason':key})
            drop_df = drop_df.append(temp_df)
    if not drop_df.empty:
        drop_df = pd.merge(drop_df, raw_df, on='og_indices')
    
    initial_dropped_df['og_indices'] = np.nan
    initial_dropped_df['reason'] = 'dropped while standardising due to exception'
    reordered_cols = ['og_indices', 'reason'] + initial_dropped_df.columns[:-2].to_list()
    initial_dropped_df = initial_dropped_df[reordered_cols]

    drop_df = drop_df.append(initial_dropped_df)
    return drop_df


def standardize(source, get_dropped_df=False):

    result = azure_ocr_new(source)
    logger.success('New OCR read complete')
    df, raw_df, initial_dropped_df = find_col_indices(result)
    logger.success('Dataframe created with the required cols')
    impute_nan_particulars(df, raw_df)
    df, drop_dict = generalised_postprocess(df)
    logger.success('Postprocessing done, standardized df obtained')

    if get_dropped_df:
        drop_df = get_dropped_rows_df(raw_df, initial_dropped_df, drop_dict)
        return df, drop_df, result

    return df, result