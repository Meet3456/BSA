import numpy as np
import pandas as pd
import traceback
from requests import get, post
import utils.config_logger as config_logger
from loguru import logger
import utils.config as config
import time
import json

from data_standardization import generalised_postprocess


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

        # hardcoding for COOP3 issue
        if firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} and temp_df.shape[1] == 4 and temp_col_indices == {}:
            temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

        #Condition added to get rid of false positive catches of headers from rows because of matching keywords
        if 0 < len(temp_col_indices) < 3:
            temp_col_indices = {}

        #Not all statements have headers on each page, so finds the headers based on first page header coordinates
        if bool(temp_col_indices) == False:
            try:
                temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
                for key,value in temp_col_indices.items():
                    temp_col_indices[key] = temp_df.columns[value]
            except:
                temp_col_indices = firstpage_col_indices.copy()
        try:
            temp_col_indices['particulars'] = check_particulars_col(temp_df)
            raw_df = raw_df.append(temp_df, ignore_index=True)
            temp_df = standardize_mini(temp_df, temp_col_indices)
            df = df.append(temp_df, ignore_index=True)
        except Exception as e:
            initial_dropped_df = initial_dropped_df.append(temp_df, ignore_index=True)
            print(e)
            traceback.print_exc()
            pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords

    temp_df_read = pd.DataFrame(columns=firstpage_col_coords.keys())
    try:
        # If any page has a single row and it is not recognized by OCR, then appending that row to the dataframe
        for page in result['analyzeResult']['pages']:
            lines = page['lines']

            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]

                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    for key in list(firstpage_col_coords.keys()): 
                        x_min = firstpage_col_coords[key]["xmin"]
                        if abs(x_min - x_min_line) < 0.7:
                            temp_df_read.loc[0, key] = line['content']
                            firstpage_col_coords.pop(key)
                            break

        df = df.append(temp_df_read, ignore_index=True)
    except Exception as e:
        print("Error appending single row in a page", e)
        pass
        
    return df, raw_df, initial_dropped_df

def find_col_indices_2_parallel_optimized(result):
    """
    Version specifically optimized for parallel execution
    """
    # Minimize object creation and memory allocation
    df_records = []
    raw_df_records = []
    initial_dropped_records = []
    
    firstpage_col_indices = {}
    firstpage_col_coords = {}
    
    tables = result['analyzeResult']['tables']
    
    for table_no, table in enumerate(tables):
        if table_no in [1, 2, 3] and len(temp_col_indices) > 3:
            firstpage_col_indices = temp_col_indices.copy()
            firstpage_col_coords = temp_col_coords.copy()

        temp_col_indices = {}
        temp_col_coords = {}
        
        # Use nested dict for temporary storage
        temp_data = {}
        
        for cell in table['cells']:
            row = cell['rowIndex']
            col = cell['columnIndex']
            txt = cell['content']
            
            if row not in temp_data:
                temp_data[row] = {}
            temp_data[row][col] = txt

            if row in [0, 1]: 
                cell_content_lower = txt.lower().strip()
                if cell_content_lower in config.headers_lookup:
                    header_key = config.headers_lookup[cell_content_lower]
                    if header_key not in temp_col_indices:
                        temp_col_indices[header_key] = col
                        temp_col_coords[header_key] = {
                            'xmin': cell['boundingRegions'][0]['polygon'][0], 
                            'xmax': cell['boundingRegions'][0]['polygon'][2]
                        }
                        continue

                headers_generalised = {k:v for k, v in config.headers_lookup_generalised.items() 
                                     if v not in temp_col_indices}
                cell_content_clean = ''.join(txt.split()).lower()
                matched_key = None
                for word in headers_generalised:
                    if word in cell_content_clean:
                        matched_key = headers_generalised[word]
                        break
                
                if (matched_key and 
                    not check_for_conflicting_key(matched_key, temp_col_indices) and 
                    matched_key not in temp_col_indices):
                    temp_col_indices[matched_key] = col
                    temp_col_coords[matched_key] = {
                        'xmin': cell['boundingRegions'][0]['polygon'][0], 
                        'xmax': cell['boundingRegions'][0]['polygon'][2]
                    }
        
        # Only create DataFrame when necessary
        if temp_data:
            temp_df = pd.DataFrame.from_dict(temp_data, orient='index').fillna('')
            
            # Apply hardcoding fixes
            if (firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} 
                and temp_df.shape[1] == 4 and temp_col_indices == {}):
                temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

            if 0 < len(temp_col_indices) < 3:
                temp_col_indices = {}

            if bool(temp_col_indices) == False:
                try:
                    temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
                    for key,value in temp_col_indices.items():
                        temp_col_indices[key] = temp_df.columns[value]
                except:
                    temp_col_indices = firstpage_col_indices.copy()
            
            try:
                temp_col_indices['particulars'] = check_particulars_col(temp_df)
                raw_df_records.append(temp_df.to_dict('records'))
                temp_df = standardize_mini(temp_df, temp_col_indices)
                df_records.append(temp_df.to_dict('records'))
            except Exception as e:
                initial_dropped_records.append(temp_df.to_dict('records'))
                # Suppress traceback in parallel execution
                pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords

    # Handle single row pages
    try:
        temp_df_read_data = {}
        for page in result['analyzeResult']['pages']:
            lines = page['lines']
            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]
                available_coords = firstpage_col_coords.copy()
                
                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    for key in list(available_coords.keys()): 
                        x_min = available_coords[key]["xmin"]
                        if abs(x_min - x_min_line) < 0.7:
                            temp_df_read_data[key] = line['content']
                            available_coords.pop(key)
                            break
        
        if temp_df_read_data:
            df_records.append([temp_df_read_data])
            
    except Exception as e:
        # Suppress error printing in parallel execution
        pass
    
    # Convert records to DataFrames only at the end
    df = pd.DataFrame([record for sublist in df_records for record in sublist]) if df_records else pd.DataFrame()
    raw_df = pd.DataFrame([record for sublist in raw_df_records for record in sublist]) if raw_df_records else pd.DataFrame()
    initial_dropped_df = pd.DataFrame([record for sublist in initial_dropped_records for record in sublist]) if initial_dropped_records else pd.DataFrame()
        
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
    
    # df, raw_df, initial_dropped_df = find_col_indices_2(result)
    df, raw_df, initial_dropped_df = find_col_indices_2_parallel_optimized(result)
    log.success('Dataframe created with the required cols')
    df = impute_nan_particulars(df, raw_df)
    df, drop_dict = generalised_postprocess.generalised_postprocess_main(df, result)
    log.success('Generalised postprocess complete, standardized df obtained')
    
    if get_dropped_df:
        drop_df = get_dropped_rows_df(raw_df, initial_dropped_df, drop_dict)
        return df, drop_df, result

    return df, result