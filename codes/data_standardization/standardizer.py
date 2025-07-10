import datetime
import numpy as np
import pandas as pd
import traceback
from dateparser import parse
from dateutil.relativedelta import relativedelta
from dateutil import parser
from dateutil.parser import ParserError
from requests import get, post
import utils.config_logger as config_logger
from loguru import logger
import utils.config as config
import data_standardization.standardizer_cols as standardizer_cols
import re
import time
import json
import metrics.bse_openai as bse_openai

import warnings
warnings.filterwarnings('ignore')

def azure_ocr_new_africa(data_bytes):
    #Uses new OCR on PDF/bytes and returns a json value
    
    endpoint = config.endpoint
    # endpoint = config.post_url
    key = config.apim_key

    if type(data_bytes) == str:
        with open(data_bytes, 'rb') as file:
            data_bytes = file.read()

    headers = {
        # Request headers
        "Content-Type": "application/pdf",
        "Ocp-Apim-Subscription-Key": config.apim_key,
    }

    try:
        resp = post(url=config.post_url, data=data_bytes, headers=headers)
        if resp.status_code != 202:
            print("POST analyze failed:\n%s" % resp.text)
        else:
            get_url = resp.headers["operation-location"]
    except Exception as e:
        print("POST analyze failed:\n%s" % str(e))

    n_tries = 15
    n_try = 0
    wait_sec = 6
    while n_try < n_tries:
        try:
            resp = get(url=get_url, headers={"Ocp-Apim-Subscription-Key": config.apim_key})
            resp_json = json.loads(resp.text)
            if resp.status_code != 200:
                print("GET Layout results failed:\n")
            status = resp_json["status"]
            if status == "succeeded":
                break
            if status == "failed":
                print("Layout Analysis failed:\n%s" % resp_json)
            # Analysis still running. Wait and retry.
            time.sleep(wait_sec)
            n_try += 1
        except Exception as e:
            msg = "GET analyze results failed:\n%s" % str(e)
            print(msg)
    return resp_json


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
    # if (key == 'debit' and temp_col_indices.get('indicator') != None):
    #     return True
    if (key == 'credit' and temp_col_indices.get('amt') != None):
        return True
    # if (key == 'credit' and temp_col_indices.get('indicator') != None):
    #     return True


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


def check_particulars_col(df):
    
    #Creating a new df where each cell is the length of the string in the original df
    df_length = df.applymap(lambda x: len(str(x)))
    #Finds the column with the longest average length
    particulars_col = df_length.mean().idxmax()
    
    return particulars_col


def find_date_col(df):

    #Converts all cols to date, and picks the col with least errors as the date col
    date_col = df.applymap(lambda x: pd.notna(pd.to_datetime(str(x), errors='coerce'))).sum().idxmax()

    return date_col


def standardize_mini(df, col_indices):
    
    df_copy = df.copy() #created to extract date column in case date col is not found from indices
    df = df[col_indices.values()]
    df.columns = col_indices.keys()
    if 'date' not in df.columns:
        df['date'] = df_copy[find_date_col(df_copy)]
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
    
    for table_no,table in enumerate(result['analyzeResult']['tables']): #looping over each table (statement carried to next page is read as new table)
        # print('Table no.: ', table_no)
        header_row_index = 0
        if table_no in [1, 2, 3] and len(temp_col_indices) > 3:
            firstpage_col_indices = temp_col_indices.copy()
            firstpage_col_coords = temp_col_coords.copy()

        temp_col_indices = {}
        temp_col_coords = {}
        temp_df = pd.DataFrame()
        
        for cell in table['cells']: #looping over each cell of the page
            row = cell['rowIndex']
            col = cell['columnIndex']
            txt = cell['content']

            temp_df.loc[row, col] = txt
            if (cell['rowIndex'] != 0) and (len(temp_col_indices) == 0):
                header_row_index = cell['rowIndex']
            if (cell['rowIndex'] == 0) or (cell['rowIndex'] == 1): #Enters search for headers only for row 1 and 2
                for key,value in config.headers.items(): #looping over each header key and its list value. eg-('particulars':['narration','description'])
                    if temp_col_indices.get(key, None) == None:
                        if cell['content'].lower().strip() in value:
                            temp_col_indices[key] = cell['columnIndex']
                            temp_col_coords[key] = {}
                            temp_col_coords[key]['xmin'] = cell['boundingRegions'][0]['polygon'][0]
                            temp_col_coords[key]['xmax'] = cell['boundingRegions'][0]['polygon'][2]
                            break_header_loop = True
                            break
                # print(cell['content'].lower().strip(), temp_col_indices)
                if break_header_loop:
                    break_header_loop = False
                    continue

                #When a cell is not found in original header list, goes into the generalised headers loop to find a match
                for key,value in config.headers_generalised.items():
                    if check_for_conflicting_key(key, temp_col_indices):
                        # print('Conflicted key found', key, temp_col_indices)
                        continue
                    if temp_col_indices.get(key, None) == None: #only goes inside this block if that header index is not already found
                        for list_item in value:
                            if list_item in ''.join(cell['content'].split()).lower():
                                temp_col_indices[key] = cell['columnIndex']
                                temp_col_coords[key] = {}
                                temp_col_coords[key]['xmin'] = cell['boundingRegions'][0]['polygon'][0]
                                temp_col_coords[key]['xmax'] = cell['boundingRegions'][0]['polygon'][2]
                                # print('|GENERALISED MATCH|', cell['content'], temp_col_indices)
            
        # print('Column indices found till now:\n',temp_col_indices)
        # pd.set_option('display.max_columns', None)
        # pd.set_option('display.max_rows', None)
        # display(temp_df) #df with unchanged col indices

        # hardcoding for COOP3 issue
        if firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} and temp_df.shape[1] == 4 and temp_col_indices == {}:
            temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

        # hardcoding for NatWest issue
        # if temp_col_indices == {'date': 0, 'particulars': 1, 'amt': 2, 'balance': 4} and temp_df.shape[1] == 5 and pd.isna(temp_df.loc[0, 3]):
        #     print('entering here')
        #     temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 3, 'credit': 2, 'balance': 4}

        #Condition added to get rid of false positive catches of headers from rows because of matching keywords
        if 0 < len(temp_col_indices) < 3:
            # print('No. of columns found < 3. Forgetting them as they might be FPs')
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
            # if table_no == 5:
            #     return temp_df
            # print(temp_col_indices)
            temp_col_indices['particulars'] = check_particulars_col(temp_df)
            raw_df = raw_df.append(temp_df, ignore_index=True)
            temp_df = standardize_mini(temp_df, temp_col_indices)
            # display(temp_df)
            df = df.append(temp_df, ignore_index=True)
        except Exception as e:
            initial_dropped_df = initial_dropped_df.append(temp_df, ignore_index=True)
            print(e)
            traceback.print_exc()
            pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords
    # print('firstpage_col_coords: ', firstpage_col_coords)

    temp_df_read = pd.DataFrame(columns=firstpage_col_coords.keys())
    # display(temp_df_read)

    try:
        # If any page has a single row and it is not recognized by OCR, then appending that row to the dataframe
        for page in result['analyzeResult']['pages']:
            lines = page['lines']
            # print(len(lines))

            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]

                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    # print('x_min_line: ', x_min_line)
                    for key in list(firstpage_col_coords.keys()): 
                        x_min = firstpage_col_coords[key]["xmin"]
                        # print('key: ', key)
                        # print('x_min: ', x_min)
                        if abs(x_min - x_min_line) < 0.7:
                            # print('diff: ', abs(x_min - x_min_line))
                            temp_df_read.loc[0, key] = line['content']
                            firstpage_col_coords.pop(key)
                            break

        # display(temp_df_read)
        df = df.append(temp_df_read, ignore_index=True)
    except Exception as e:
        print("Error appending single row in a page", e)
        pass
        
    return df, raw_df, initial_dropped_df

def find_col_indices_2(result):    
    df = pd.DataFrame()
    raw_df = pd.DataFrame()
    initial_dropped_df = pd.DataFrame()
    firstpage_col_indices = {}
    firstpage_col_coords = {}
    
    for table_no,table in enumerate(result['analyzeResult']['tables']): #looping over each table (statement carried to next page is read as new table)
        # print('Table no.: ', table_no)
        if table_no in [1, 2, 3] and len(temp_col_indices) > 3:
            firstpage_col_indices = temp_col_indices.copy()
            firstpage_col_coords = temp_col_coords.copy()

        temp_col_indices = {}
        temp_col_coords = {}
        temp_df = pd.DataFrame()
        
        for cell in table['cells']:
            row = cell['rowIndex']
            col = cell['columnIndex']
            txt = cell['content']

            temp_df.loc[row, col] = txt
            if row in [0, 1]: 
                cell_content_lower = txt.lower().strip()
                if cell_content_lower in config.headers_lookup:
                    header_key = config.headers_lookup[cell_content_lower]
                    if header_key not in temp_col_indices:
                        temp_col_indices[header_key] = col
                        temp_col_coords[header_key] = {'xmin': cell['boundingRegions'][0]['polygon'][0], 'xmax': cell['boundingRegions'][0]['polygon'][2]}
                        continue

                headers_generalised = {k:v for k, v in config.headers_lookup_generalised.items() if v not in temp_col_indices}
                cell_content_clean = ''.join(txt.split()).lower()
                matched_key = None
                for word in headers_generalised:
                    if word in cell_content_clean:
                        matched_key = headers_generalised[word]
                        break
                
                if matched_key and not check_for_conflicting_key(matched_key, temp_col_indices) and matched_key not in temp_col_indices:
                    temp_col_indices[matched_key] = col
                    temp_col_coords[matched_key] = {'xmin': cell['boundingRegions'][0]['polygon'][0], 'xmax': cell['boundingRegions'][0]['polygon'][2]}
            
        # print('Column indices found till now:\n',temp_col_indices)
        # pd.set_option('display.max_columns', None)
        # pd.set_option('display.max_rows', None)
        # display(temp_df) #df with unchanged col indices

        # hardcoding for COOP3 issue
        if firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} and temp_df.shape[1] == 4 and temp_col_indices == {}:
            temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

        # hardcoding for NatWest issue
        # if temp_col_indices == {'date': 0, 'particulars': 1, 'amt': 2, 'balance': 4} and temp_df.shape[1] == 5 and pd.isna(temp_df.loc[0, 3]):
        #     print('entering here')
        #     temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 3, 'credit': 2, 'balance': 4}

        #Condition added to get rid of false positive catches of headers from rows because of matching keywords
        if 0 < len(temp_col_indices) < 3:
            # print('No. of columns found < 3. Forgetting them as they might be FPs')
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
            # if table_no == 5:
            #     return temp_df
            # print(temp_col_indices)
            temp_col_indices['particulars'] = check_particulars_col(temp_df)
            raw_df = raw_df.append(temp_df, ignore_index=True)
            temp_df = standardize_mini(temp_df, temp_col_indices)
            # display(temp_df)
            df = df.append(temp_df, ignore_index=True)
        except Exception as e:
            initial_dropped_df = initial_dropped_df.append(temp_df, ignore_index=True)
            print(e)
            traceback.print_exc()
            pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords
    # print('firstpage_col_coords: ', firstpage_col_coords)

    temp_df_read = pd.DataFrame(columns=firstpage_col_coords.keys())
    # display(temp_df_read)

    try:
        # If any page has a single row and it is not recognized by OCR, then appending that row to the dataframe
        for page in result['analyzeResult']['pages']:
            lines = page['lines']
            # print(len(lines))

            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]

                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    # print('x_min_line: ', x_min_line)
                    for key in list(firstpage_col_coords.keys()): 
                        x_min = firstpage_col_coords[key]["xmin"]
                        # print('key: ', key)
                        # print('x_min: ', x_min)
                        if abs(x_min - x_min_line) < 0.7:
                            # print('diff: ', abs(x_min - x_min_line))
                            temp_df_read.loc[0, key] = line['content']
                            firstpage_col_coords.pop(key)
                            break

        # display(temp_df_read)
        df = df.append(temp_df_read, ignore_index=True)
    except Exception as e:
        print("Error appending single row in a page", e)
        pass
        
    return df, raw_df, initial_dropped_df

def impute_nan_particulars(df, raw_df):
    
    # Identify rows with missing/empty particulars
    mask = (df['particulars'].isna()) | (df['particulars'] == '')
    nan_particulars_idx = df[mask].index
    
    if len(nan_particulars_idx) == 0:
        return df  # Early return if nothing to impute
    
    # Get corresponding rows from raw_df in one operation
    raw_subset = raw_df.loc[nan_particulars_idx]
    
    # Find longest string in each row using numpy argmax
    str_lens = raw_subset.applymap(lambda x: len(str(x)))
    longest_strs = raw_subset.to_numpy()[np.arange(len(raw_subset)), str_lens.to_numpy().argmax(axis=1)]
    
    # Update in one operation
    df.loc[nan_particulars_idx, 'particulars'] = longest_strs
    
    return df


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
    empty_indices_to_merge = list(filter(lambda x: x < len(df), list(empty_indices_to_merge)))
    indices_to_merge = list(nan_indices_to_merge) + list(empty_indices_to_merge)
    indices_to_merge = sorted(indices_to_merge, reverse=True)

    for idx in indices_to_merge:
        if idx >= 0 and idx < len(df):
            for x in config.headers.keys():
                if x not in df.columns:
                    continue
                if x == 'particulars':
                    prev_p = str(df.iloc[idx-1][x]) if df.iloc[idx-1][x] == df.iloc[idx-1][x] else ""
                    next_p = str(df.iloc[idx][x]) if df.iloc[idx][x] == df.iloc[idx][x] else ""
                    df.at[idx-1, x] = prev_p + ' ' + next_p
                else:
                    df.at[idx-1, x] = choose_not_nan(df.iloc[idx-1][x], df.iloc[idx][x])
            #print(df.iloc[idx])
        # for x in config.headers.keys():
        #     if x not in df.columns:
        #         continue
        #     if x == 'particulars':
        #         df.at[idx-1, x] += ' ' + df.iloc[idx][x]
        #     else:
        #         df.at[idx-1, x] = choose_not_nan(df.iloc[idx-1][x], df.iloc[idx][x])
    
    df.drop(indices_to_merge, inplace=True)

    df.reset_index(drop = True, inplace=True)
    #For rows where date is NaT, assign the date of the row above it
    date_nan_indices = df[df.date.isna()].index
    for x in date_nan_indices:
        if x!= 0:
            df.loc[x, 'date'] = df.loc[x-1].date
    return df


def check_if_year_in_date(date_series):
    #Uses first 5 valid dates to check if they consist of year. And makes the assumption that all other dates in df
    #will follow suit
    
    first_non_nan_idx = date_series.first_valid_index()
    first_five_dates = []
    
    #Gets first 5 valid dates in a list
    for x in date_series[first_non_nan_idx:]:
        if len(first_five_dates) == 5:
            break
        try:
            parser.parse(x).date()
        except:
            pass
        else:
            first_five_dates.append(x)

            
    year_in_date_flag = True
    
    for x in first_five_dates:
        if (((parse(x, settings={'REQUIRE_PARTS': ['year', 'month'], 'DATE_ORDER': 'DMY'}) == None) #passes if no year in date DMY
        and (parse(x, settings={'REQUIRE_PARTS': ['day', 'month'], 'DATE_ORDER': 'YMD'}) == None)) #passes if no day in date YMD
        and (not x.isdigit())): #added condition because dates without spaces eg-'20231124' return False even when they have year present
            year_in_date_flag = False
        else:
            pass #flag stays True
            
    return year_in_date_flag


def check_date_format(date_series):
    #Creates masks to find out which dates in the date column can be converted into an int. Makes them NaN
     
    is_numeric = date_series.str.isnumeric()
    too_short = date_series.str.len() < 6
    return np.where(is_numeric & too_short, np.nan, date_series)

    
def parse_dates_without_year(x, start_date):
    
    try:
        start_date = datetime.datetime.combine(start_date, datetime.time())
        return parse(x, settings={'RELATIVE_BASE': start_date, 'PREFER_DATES_FROM': 'future'})
    except: #for when there are NaN float values in the date column
        pass

def parse_dates(x, start_date=None, year_in_date_flag=True):
    #Parses dates of all formats of order D-M-Y into datetime format (YYYY-MM-DD) and returns it.
    #Returns string 'Could not parse' when date is not parsable
    
    #tries to check if date is without year
    if year_in_date_flag == False:
        return parse_dates_without_year(x, start_date)
    
    try:
        if '-' in x and not any(c.isalpha() for c in x):
            return parser.parse(x, dayfirst=False).date()
        else:
            return parser.parse(x, dayfirst=True).date() #change for other regions
    except ParserError: #for when there are non-parsable strings in the date column
        try:
            if '-' in x and not any(c.isalpha() for c in x):
                return parser.parse(x, dayfirst=False, fuzzy=True).date()
            else:
                return parser.parse(x, dayfirst=True, fuzzy=True).date()
        except:
            return 'Could not parse' #create log
    except TypeError: #for when there are NaN float values in the date column
        pass

def parse_day(x, start_date=None, year_in_date_flag=True):
    try:
        day_ = parse_dates(x, start_date=None, year_in_date_flag=True)
        day_ = day_.day
        return day_
    except:
        return 'Could not parse'

def parse_month(x, start_date=None, year_in_date_flag=True):
    try:
        month_ = parse_dates(x, start_date=None, year_in_date_flag=True)
        month_ = month_.month
        return month_
    except:
        return 'Could not parse'

def parse_dates_with_format(x, is_day_first=True, start_date=None, year_in_date_flag=True):
    #Parses dates of all formats of order D-M-Y into datetime format (YYYY-MM-DD) and returns it.
    #Returns string 'Could not parse' when date is not parsable
    
    #tries to check if date is without year
    if year_in_date_flag == False:
        return parse_dates_without_year(x, start_date)
    
    try:
        if '-' in x and not any(c.isalpha() for c in x):
            return parser.parse(x, dayfirst=is_day_first).date()
        else:
            return parser.parse(x, dayfirst=is_day_first).date() #change for other regions
    except ParserError: #for when there are non-parsable strings in the date column
        try:
            if '-' in x and not any(c.isalpha() for c in x):
                return parser.parse(x, dayfirst=is_day_first, fuzzy=True).date()
            else:
                return parser.parse(x, dayfirst=is_day_first, fuzzy=True).date()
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

    amt_not_na_rows = df.amt.notna()
    indicator_na_rows = df.indicator.notna()
    if not np.array_equal(amt_not_na_rows, indicator_na_rows):
        df = df.drop('indicator', axis=1)
        return df

    #Add more markers to the lists whenever encountered in new bank statements
    debit_markers = ['DR', 'DR.', 'Dr', 'Dr.', 'dr', 'dr.']
    credit_markers = ['CR', 'CR.', 'Cr', 'Cr.', 'cr', 'cr.']
    
    debit_mask = df['indicator'].isin(debit_markers)
    df.loc[debit_mask, 'debit'] = df.loc[debit_mask, 'amt']
    
    credit_mask = df['indicator'].isin(credit_markers)
    df.loc[credit_mask, 'credit'] = df.loc[credit_mask, 'amt']
        
    if (all(df.debit.isna()) and all(df.credit.isna())): #meaning indicator column match was a false positive, not depicting debits/credits
        df = df.drop(columns=['indicator'], axis=1)
    else:
        df = df.drop(columns=['amt','indicator'], axis=1)
        
    return df


def amt_col_postprocess(df):
    #Function is called only when 'amt' column is present in dataframe (Currently for kotak_2, kotak_4, unionbank_1)
    #Creates 'debit' and 'credit' columns from 'amt' column, then drops the latter column
    perc_nan_amt = df['amt'].isna().mean()
    if perc_nan_amt > 0.9:
        # print('dropping amt col')
        df = df.drop('amt', axis=1)
        return df
    
    if 'debit' in df.columns and 'credit' in df.columns: #for when amt column is read because of matched keyword, but is FP
        df[['debit','credit']] = df[['debit','credit']].apply(pd.to_numeric, errors='coerce')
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

    debit_pattern = '|'.join([re.escape(marker) for marker in debit_markers])
    credit_pattern = '|'.join([re.escape(marker) for marker in credit_markers])

    #Debit Assignment
    debit_mask = df['amt'].str.contains(debit_pattern, na=False, regex=True)
    df.loc[debit_mask, 'debit'] = df.loc[debit_mask, 'amt']
    
    #Credit Assignment
    credit_mask = df['amt'].str.contains(credit_pattern, na=False, regex=True)
    df.loc[credit_mask, 'credit'] = df.loc[credit_mask, 'amt']
    
    for debit_mark in debit_markers:
        df.loc[df.amt.str.contains(debit_mark, na=False, regex=False), 'debit'] = df.amt
    
    for credit_mark in credit_markers:
        df.loc[df.amt.str.contains(credit_mark, na=False,regex=False), 'credit'] = df.amt
    
    #Conditional added for case when there is either debit marker or credit marker, and the other is default without any marker
    unassigned_mask = df['debit'].isna() & df['credit'].isna() & df['amt'].notna()
    if df.debit.isna().all():
        df.loc[unassigned_mask,'debit'] = df.amt
    elif df.credit.isna().all():
        df.loc[unassigned_mask,'credit'] = df.amt
    else:
        #For rows where deb and cred are both NaNs but 'amt' col is not, assigning the 'amt' value to 'debit' as fallback rule.
        #This is done as credits usually have markers and debits might not.
        df.loc[unassigned_mask, 'debit'] = df.loc[unassigned_mask, 'amt']

    df = df.drop('amt', axis=1)
    return df


def mark_debit_in_bal(df):
    #Useful when balance goes into negative but doesn't carry a negative sign in the statement.
    #Checks if the statement uses 'Cr' for positive balance, and if yes, adds 'Dr' to negative balance rows

    balance_series = df['balance']
    cr_rows = balance_series.str.contains(r'(?i)\bcr\b', na=False, regex=True)
    if cr_rows.sum() > 2: #hard coded value that passes if rows containing "Cr" or "CR" are greater than 5
        rows_without_cr = ~cr_rows
        existing_dr_rows = balance_series.str.contains(r'(?i)\bdr\b', na=False, regex=True)
        rows_needing_dr = rows_without_cr & ~existing_dr_rows & df['balance'].notna()
        if rows_needing_dr.any():
            df.loc[rows_needing_dr, 'balance'] += 'Dr'

    return df
    

def extract_no_from_str(series):
   result = (series.astype(str)
             .str.replace('DR', '-', regex=False)  
             .str.replace('Dr', '-', regex=False)
             .str.extract(r'([-]?\d+)', expand=False) #extracting minus sign and numbers
             .str.replace(r'(\d+)-(\d+)', r'-\1\2', regex=True)  #moving internal minus to front
             .str.replace(r'(\d{2})$', r'.\1', regex=True)  #adding decimal
             )
   
   return pd.to_numeric(result, errors='coerce')
    

def find_opening_balance(result):
    try:
        pattern = r'(Opening Balance)(\s*([+\$]?\s*[$0-9,]+\.[0-9]+)\s?(Dr|Cr)?$)'
        match = re.search(pattern, result['analyzeResult']['content'], re.MULTILINE)
        if match:
            return match.group(3).replace('$', '').replace(' ', '').replace(',', '')
        else:
            return 0
    except:
        return 0
    
def create_balance_column(df, result):
    #Creates a balance column if it does not exist, or fills it if all rows of balance column are nan
    if ('balance' not in df.columns) or (df.balance.isna().all()) and (('debit' in df.columns) and ('credit' in df.columns)):
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['balance'] = df.excel_amt.cumsum() + float(find_opening_balance(result))
    return df


def create_debit_credit_cols(df):
    
    if ('balance' in df.columns) and (('debit' not in df.columns) and ('credit' not in df.columns)):
        #Calculating debit and credit values from balance column (current bal - prev bal)
        df['debit_and_credit'] = df.balance - df.balance.shift()

        df['debit'] = np.nan
        df['credit'] = np.nan

        negative_mask = df['debit_and_credit'] < 0
        positive_mask = df['debit_and_credit'] > 0

        df.loc[negative_mask, 'debit'] = df.loc[negative_mask, 'debit_and_credit']
        df.loc[positive_mask, 'credit'] = df.loc[positive_mask, 'debit_and_credit']
        
        #Creating debit and credit columns from temp column 'debit and credit'
        debit_indices = df[df.debit_and_credit < 0].index
        df.loc[debit_indices, 'debit'] = df.loc[debit_indices].debit_and_credit
        credit_indices = df[df.debit_and_credit > 0].index
        df.loc[credit_indices, 'credit'] = df.loc[credit_indices].debit_and_credit
        
        #Dropping rows that are NaN in both debit and credit, and dropping the temp col
        valid_rows = ~(df['debit'].isna() & df['credit'].isna())
        df = df[valid_rows]
        df = df.drop('debit_and_credit', axis=1)

        df.debit = df.debit.abs()
        df.credit = df.credit.abs()
    
    return df


def create_asc_desc_col(df):
    #Compares date in each row with next row to check if the order is ascending or descending or same, and
    #adds a column in df with those labels
    
    dates = df['date']

    # Calculate differences between consecutive dates
    diffs = dates.diff()
    
    # Determine the markers using vectorized operations
    markers = pd.Series('same as above', index=df.index)
    markers.loc[diffs > pd.Timedelta(0)] = 'asc'
    markers.loc[diffs < pd.Timedelta(0)] = 'desc'
    
    # Handle first row (diff will be NaN)
    if len(markers) > 0:
        markers.iloc[0] = 'asc' if len(markers) == 1 else markers.iloc[1]
    
    df['asc_desc_marker'] = markers
    return df
    
    
def sort_df(df):
    #If the dataframe has subsets of ascending rows and descending rows by date, it is sorted
    #so that the entire df is now in asecnding order

    df = create_asc_desc_col(df)
    
    #If the dataframe does not have subsets of asecnding and descending rows, it gets returned without any changes
    markers = df['asc_desc_marker']
    has_both_directions = markers.isin(['asc', 'desc']).nunique() > 1
    if not has_both_directions:
        return df
    
    filled_markers = markers.replace('same as above', method='ffill')
    transitions = (filled_markers != filled_markers.shift()).sum()
    if transitions > 2:
        return df.sort_values(by=['date'])
    
    df = df.reset_index(drop=True)
    first_desc_idx = df[df['asc_desc_marker'] == 'desc'].index[0] #find idx of first occurence of 'desc'

    #Search for the start of descending section
    asc_mask = (markers == 'asc') & (df.index <= first_desc_idx)
    start_of_desc_idx = df[asc_mask].index[-1] if any(asc_mask) else 0
    
    #Split and recombine
    asc_df = df.loc[:start_of_desc_idx]
    desc_df = df.loc[start_of_desc_idx:]
    
    #Reconstruct with descending portion reversed
    sorted_df = pd.concat([asc_df,desc_df.iloc[::-1]]).reset_index(drop=True)
    return sorted_df


def same_values_debit_credit(df):

    #For the rows that have same values in debit and credit columns (because of OCR reading both columns merged as one),
    #adds/subtracts from prev row balance to find if value should be debit or credit, and makes the other value nan
    df = df.reset_index(drop=True)
    
    #Find rows with same debit/credit values
    same_mask = (df['debit'] == df['credit']) & ~df['debit'].isna()
    same_indices = df[same_mask].index
    
    if len(same_indices) == 0:
        return df  #early exit if no rows to process
    
    #Pre-calculate all possible conditions
    prev_balances = df['balance'].shift(1)
    debit_condition = round(prev_balances - df['debit'], 2) == df['balance']
    credit_condition = round(prev_balances + df['credit'], 2) == df['balance']
    
    #Apply corrections in bulk
    df.loc[same_indices & debit_condition, 'credit'] = np.nan
    df.loc[same_indices & credit_condition, 'debit'] = np.nan
    
    return df


def solve_ocr_amt_bal_inconsistency(df):
    """
    If the debit or credit column read by the OCR have a suffix or prefix of digits attached due to wrong OCR tabulation,
    this function finds that suffix or prefix and restores the original value.
    
    Eg - If debit value in column is '12342000' but by tallying with the previous row's balance value, we know that the value
    should be '42000', then '123' will be treated as a wrongfully added prefix and will be removed.
    """
    
    #Both debit and credit values merged into one column with respective + or - signs, for ease of calculation
    df = df.copy()
    df["amt"] = df['credit'].fillna(0) - df['debit'].fillna(0)
    df['shifted_bal'] = df['balance'].shift()
    df['calc_bal'] = (df['shifted_bal'] + df['amt']).round(2)
    
    #The indices where inconsistencies show up
    inconsistent_mask = (df['calc_bal'] != df['balance']) & df['calc_bal'].notna()
    if not inconsistent_mask.any():
        return df
    
    #Process inconsistent rows more efficiently
    inconsistent_indices = df[inconsistent_mask].index
    
    for idx in inconsistent_indices:
        try:
            bal_diff = round(df.loc[idx, 'shifted_bal'] - df.loc[idx, 'balance'], 2)
            bal_diff_str = str(abs(bal_diff))  #abs for matching
            row_amt_str = str(abs(df.loc[idx, 'amt']))
            
            #Check if difference string is at start or end of amount string
            if (bal_diff_str in row_amt_str and 
                (row_amt_str.startswith(bal_diff_str) or row_amt_str.endswith(bal_diff_str))):
                
                #Apply the correction with proper sign
                corrected_value = abs(bal_diff)
                if df.loc[idx, 'amt'] < 0:
                    df.loc[idx, 'debit'] = corrected_value
                    df.loc[idx, 'credit'] = np.nan
                else:
                    df.loc[idx, 'credit'] = corrected_value  
                    df.loc[idx, 'debit'] = np.nan
                    
        except:
            continue
    
    return df
    

def find_is_day_first(x, a, b):
    try:
        return x.find(a) < x.find(b)
    except:
        return False
    
def find_date_format(df, start_date, year_in_date_flag):
    try:
        df_day_sample = df.copy()
        df_day_sample['day'] = df_day_sample.date.apply(lambda x: parse_day(x, start_date, year_in_date_flag))
        df_day_sample['month'] = df_day_sample.date.apply(lambda x: parse_month(x, start_date, year_in_date_flag))

        df_day_sample['day'] = pd.to_numeric(df_day_sample['day'], errors='coerce')
        df_day_sample['month'] = pd.to_numeric(df_day_sample['month'], errors='coerce')
        df_day_sample = df_day_sample.dropna(subset=['day', 'month'])

        df_day_sample['day'] = df_day_sample['day'].astype(int)
        df_day_sample['month'] = df_day_sample['month'].astype(int)

        df_day_sample = df_day_sample[df_day_sample['day']>=12]
        # print(df_day_sample.head())

        df_day_sample['day'] = df_day_sample['day'].astype(str)
        df_day_sample['month'] = df_day_sample['month'].astype(str)
        df_day_sample['is_day_first'] = df_day_sample.apply(lambda p: find_is_day_first(p['date'], p['day'], p['month']), axis=1)
        is_day_first = df_day_sample['is_day_first'].mode()[0]
        return is_day_first
    except:
        return True

def compute_balance(df):
    #Computes balance column from debit and credit columns if balance is nan
    
    nan_mask = df['balance'].isna()
    if not nan_mask.any():
        return df
    
    #Skips the first row if balance is NaN
    first_row_idx = df.index[0]
    if nan_mask.loc[first_row_idx]:
        nan_mask.loc[first_row_idx] = False
    
    prev_balances = df['balance'].ffill()

    debit_adjustments = df['debit'].fillna(0)
    credit_adjustments = df['credit'].fillna(0)

    new_balances = prev_balances - debit_adjustments + credit_adjustments
    df['balance'] = np.where(nan_mask, new_balances, df['balance'])

    return df


def swap_debit_credit(df):
    #Computes amount balance inconsistency, and if swapping debit and credit values for inconsistent rows fixes the
    #inconsistency, then swaps those rows. Helps when OCR has misread debit value into credit column or vice versa
    try:
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df.balance.shift(1) + df.excel_amt),2)
        inconsistent_df = df[df.balance != df.comp_with_bal]
        inconsistent_amt = round(abs(inconsistent_df.comp_with_bal - inconsistent_df.balance),2)
        swappable_indices = inconsistent_df[(inconsistent_df.debit*2 == inconsistent_amt) | (inconsistent_df.credit*2 == inconsistent_amt)].index
        #Swapping debit and credit values where required
        df.loc[swappable_indices,['debit','credit']] = df.loc[swappable_indices,['credit','debit']].values
        #Recomputing col values after swapping debit and credit, to create a column that shows inconsistent amounts
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df.balance.shift(1) + df.excel_amt), 2)
        df['comp_with_bal'] = df.comp_with_bal - df.balance
        df.rename(columns={'comp_with_bal':'inconsistent'}, inplace=True)
    except Exception as e:
        print(e)
        pass
    return df


def remove_edge_nat_dates(df, drop_dict):
    """Ultra-fast vectorized edge removal"""
    
    drop_dict['last row date and bal is nan'] = []
    drop_dict['first row date is nan'] = []
    
    if len(df) == 0:
        return df, drop_dict
    
    # Vectorized approach - find valid ranges
    date_valid = df['date'].notna()
    balance_valid = df['balance'].notna()
    
    # For last rows: both date and balance must be NaN
    last_row_invalid = ~date_valid & ~balance_valid
    # For first rows: only date must be NaN
    first_row_invalid = ~date_valid
    
    # Find first valid index
    first_valid_indices = np.where(date_valid)[0]
    first_valid_idx = first_valid_indices[0] if len(first_valid_indices) > 0 else len(df)
    
    # Find last valid index  
    last_valid_indices = np.where(date_valid | balance_valid)[0]
    last_valid_idx = last_valid_indices[-1] if len(last_valid_indices) > 0 else -1
    
    # Track dropped indices
    if first_valid_idx > 0:
        drop_dict['first row date is nan'] = df.iloc[:first_valid_idx]['og_indices'].tolist()
    
    if last_valid_idx < len(df) - 1:
        # Check the condition for last rows
        tail_mask = last_row_invalid.iloc[last_valid_idx + 1:]
        if tail_mask.any():
            drop_dict['last row date and bal is nan'] = df.iloc[last_valid_idx + 1:]['og_indices'].tolist()
            
    # Single slice operation
    if first_valid_idx <= last_valid_idx:
        df = df.iloc[first_valid_idx:last_valid_idx + 1].copy()
    else:
        df = df.iloc[0:0].copy()
    
    return df, drop_dict

def generalised_postprocess(df, result=None):
    #Takes as input the outputs from find_col_indices()
    #Runs several processes on the dataframe and makes it into a standardized form.
    # display(df)
    
    #Creating 'og_indices' column to track indices from raw dataframe
    df['og_indices'] = df.index
    # df.og_indices = df.og_indices.apply(lambda x:[x])
    drop_dict = {}
    
    #Dropping rows with headers as values, usually at every new page of bank statement
    header_mask = df['particulars'].str.lower().isin(config.headers['particulars'])
    #Add to drop dict
    drop_dict['values same as headers'] = df.loc[header_mask, 'og_indices'].tolist()
    df = df[~header_mask]
    
    df.date = check_date_format(df.date)
    

    #Calling parse_dates() to convert dates to standard format (YYYY-MM-DD) and then converting them to type datetime in pandas
    try:
        start_date = bse_openai.extract_statement_period(result, 0)[0] - relativedelta(days=1) #necessary for statements without year in date
    except:
        start_date = None
    year_in_date_flag = check_if_year_in_date(df.date)

    is_day_first = find_date_format(df, start_date, year_in_date_flag)

    df.date = df.date.apply(lambda x: parse_dates_with_format(x, is_day_first, start_date, year_in_date_flag))

    df.date = pd.to_datetime(df.date, format='%Y-%m-%d', errors='coerce')


    future_mask = df['date'] > pd.Timestamp("2060-01-01")
    past_mask = df['date'] < pd.Timestamp("1990-01-01")
    drop_dict['large date values'] = df.loc[future_mask, 'og_indices'].tolist()
    drop_dict['small date values'] = df.loc[past_mask, 'og_indices'].tolist()
    valid_date_mask = ~(future_mask | past_mask)
    df = df[valid_date_mask]

    df, drop_dict = remove_edge_nat_dates(df, drop_dict)
    
    
    # nan_or_empty_row_idx = list(df[((df.isna()) | (df=='')).all(axis=1)].index)
    # drop_dict['all values nan or empty'] = df.loc[nan_or_empty_row_idx].og_indices
    # df = df.drop(nan_or_empty_row_idx)

    #Removing all rows that have NaN or '' values in all columns
    empty_mask = ((df.isna()) | (df == '')).all(axis=1)
    drop_dict['all values nan or empty'] = df.loc[empty_mask, 'og_indices'].tolist()
    df = df[~empty_mask]
    
    #Makes special dataframe with 'indicator' and 'amt' columns more standardized. Creates 'debit' and 'credit' columns, drops special columns.
    if 'indicator' in df.columns:
        df = indicator_col_postprocess(df)
    # return df
    #Makes special dataframe with 'amt' column more standardized. Creates 'debit' and 'credit' columns, drops special column. 
    # display(df)
    if 'amt' in df.columns:
        df = amt_col_postprocess(df)
    # display(df)

    
    # indices_to_drop = df[df.debit.isna() & df.credit.isna() & df.balance.isna()].index
    # drop_dict['all debit, credit, and balance nan'] = df.loc[indices_to_drop].og_indices
    # df = df.drop(indices_to_drop)

    #Dropping all those rows where debit, credit, and balance are all NaNs
    three_col_nan_mask = (df['debit'].isna() & df['credit'].isna() & df['balance'].isna())
    drop_dict['all debit, credit, and balance nan'] = df.loc[three_col_nan_mask, 'og_indices'].tolist()
    df = df[~three_col_nan_mask]

    #Reverses dataframe if start date > end date (idbi and unionbank)
    if df.date.iloc[0] > df.date.iloc[-1]:
        df = df.iloc[::-1].copy()

    #Dropping those rows where debit and credit are both empty strings
    # indices_deb_cred_empty = df[(df.credit == '') & (df.debit == '')].index
    # drop_dict['both debit and credit are empty strings'] = df.loc[indices_deb_cred_empty].og_indices
    # df = df.drop(indices_deb_cred_empty)
    try:
        df = mark_debit_in_bal(df)
    except Exception as e:
        print(e)
        pass
    # display(df)
    # return df
    if 'balance' in df.columns:
        df['balance'] = extract_no_from_str(df['balance'])
    if ('debit' in df.columns) and ('credit' in df.columns):
        df['debit'] = extract_no_from_str(df['debit'])
        df['credit'] = extract_no_from_str(df['credit'])
        df.debit = abs(df.debit)
        df.credit = abs(df.credit)
    # display(df)

    #Dropping all those rows where debit, credit, date and balance are all NaNs
    three_col_nan_mask = (df['debit'].isna() & df['credit'].isna() & df['balance'].isna())
    drop_dict['all debit, credit, and balance nan'] = df.loc[three_col_nan_mask, 'og_indices'].tolist()
    df = df[~three_col_nan_mask]
    # display(df)

    #Dropping rows where debit, credit or balance values are greater than 10^9
    # df = df[~((df['credit'] > 10**9) | (df['debit'] > 10**9) | (df['balance'] > 10**9) | (df['balance'] < -10**9))]
    # display(df)

    # print('%null: ', df['balance'].isnull().mean() * 100)
    nan_ratio = df['balance'].isna().mean() > 0.7
    out_of_bounds = ((df['balance'] > 10**9) | (df['balance'] < -10**9)).any()
    if nan_ratio and out_of_bounds:
        # print('dropping')
        df = df.drop(columns=['balance'])
    # if df['balance'].isnull().mean() > 0.84:
    #     df = df.drop(columns=['balance'])
    # display(df)

    #Dropping rows where debit, credit or balance values are greater than 10^9
    if 'balance' in df.columns:
        extreme_mask = ((df['credit'] > 10**9) | (df['debit'] > 10**9) | 
                    (df['balance'] > 10**9) | (df['balance'] < -10**9))
    else:
        extreme_mask = ((df['credit'] > 10**9) | (df['debit'] > 10**9))
    df = df[~extreme_mask]
    

    df = create_balance_column(df, result=result) #uses debit and credit columns to create balance column
    # display(df)
    df = create_debit_credit_cols(df) #uses balance column to create debit and credit column
    # display(df)

    if abs(df['date'].nunique() - df['balance'].nunique()) < 3:
        # print('date and balance are unique')
        df = compute_balance(df)

    df = swap_debit_credit(df)
    # if 'The co-operative bank' in result['analyzeResult']['content'] or 'HSBC UK' in result['analyzeResult']['content']:
    #     df = compute_balance(df)
    # else:
    #     df = swap_debit_credit(df)
    # display(df)

    try:
        df = merge_multiline(df)
        # df, drop_dict_values = merge_multiline(df)
        # drop_dict['merged'] = drop_dict_values
    except Exception as e:
        # print('Error in multiline', flush=True)
        logger.warning('Error in merge multiline,', e)
        # Combined mask for all NaN conditions
        nan_balance_mask = df['balance'].isna()
        nan_particulars_mask = df['particulars'].isna() 
        nan_date_mask = df['date'].isna()
        
        # Track all dropped indices before filtering
        drop_dict['multiline exception, balance is nan'] = df.loc[nan_balance_mask, 'og_indices'].tolist()
        drop_dict['multiline exception, particulars is nan'] = df.loc[nan_particulars_mask, 'og_indices'].tolist()
        drop_dict['multiline exception, date is nan'] = df.loc[nan_date_mask, 'og_indices'].tolist()
        
        # Single filtering operation for all conditions
        valid_rows = ~(nan_balance_mask | nan_particulars_mask | nan_date_mask)
        df = df[valid_rows]
        pass

    # display(df)
    #Dropping all those rows where debit and credit are both NaNs
    # indices_to_drop = df[df.debit.isna() & df.credit.isna()].index
    # drop_dict['both debit and credit are nan'] = df.loc[indices_to_drop].og_indices
    # df = df.drop(indices_to_drop)
    
    #Dropping those rows which have amounts in both debit and credit columns and 'Total' in particulars column
    total_mask = (df['debit'].notna() & 
              df['credit'].notna() & 
              df['particulars'].str.contains('Total', na=False))
    drop_dict['amounts in debit and credit, and "Total" in particulars'] = df.loc[total_mask, 'og_indices'].tolist()
    df = df[~total_mask]
    
    #For rows of debit/credit transactions where the opposite is listed as '0' instead of nan, converting it to nan
    debit_zero_mask = (df['credit'] > 0) & (df['debit'] == 0)
    credit_zero_mask = (df['debit'] > 0) & (df['credit'] == 0)
    # Direct assignments using masks
    df.loc[debit_zero_mask, 'debit'] = np.nan
    df.loc[credit_zero_mask, 'credit'] = np.nan
    
    try:
        df = sort_df(df)
    except Exception as e:
        print(e)

    df = same_values_debit_credit(df)

    #Dropping those rows which have amounts in both debit and credit columns (Eg- Total)
    both_amounts_mask = df['debit'].notna() & df['credit'].notna()
    drop_dict['amounts in both debit and credit (after converting 0 to nans)'] = df.loc[both_amounts_mask, 'og_indices'].tolist()
    df = df[~both_amounts_mask]

    #Dropping those rows which have NaNs in date, particulars and balance
    nan_date_mask = df['date'].isna()
    nan_particulars_mask = df['particulars'].isna()
    nan_balance_mask = df['balance'].isna()
    drop_dict['date is nan'] = df.loc[nan_date_mask, 'og_indices'].tolist()
    drop_dict['particulars is nan'] = df.loc[nan_particulars_mask, 'og_indices'].tolist()
    drop_dict['balance is nan'] = df.loc[nan_balance_mask, 'og_indices'].tolist()
    valid_rows = ~(nan_date_mask | nan_particulars_mask | nan_balance_mask)
    df = df[valid_rows]
    
    df = solve_ocr_amt_bal_inconsistency(df)

    #Re-ordering dataframe

    if 'reference' in df.columns:
        df['particulars'] = df['particulars'].fillna('') + ' Ref: ' + df['reference'].fillna('')
    
    df = df[['date', 'particulars', 'debit', 'credit', 'balance', 'og_indices']]
    

    #Adding columns to dataframe that helps in computing metrics and creating graphs
    df = standardizer_cols.standardizer_cols_main(df)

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


def standardize(source, req_id="", get_dropped_df=False):


    log = logger.bind(req_id=req_id)
    result = azure_ocr_new_africa(source) # Commenting out for testing
    # with open("result_600_pages.json", "r") as f:
    #     result = json.load(f)
    log.success('New OCR read complete')
    
    df, raw_df, initial_dropped_df = find_col_indices_2(result)
    log.success('Dataframe created with the required cols')
    df = impute_nan_particulars(df, raw_df)
    df, drop_dict = generalised_postprocess(df, result)
    log.success('Generalised postprocess complete, standardized df obtained')
    
    if get_dropped_df:
        drop_df = get_dropped_rows_df(raw_df, initial_dropped_df, drop_dict)
        return df, drop_df, result

    return df, result