import numpy as np
import pandas as pd
from collections import defaultdict
import traceback
from requests import get, post
#from codes.bank_parsers import Ehoare_v2, Habib_v2, Weatherbys_v2, cardOneMoney_v2, omega_v2
import utils.config_logger as config_logger
from loguru import logger
import utils.config as config
import time
import json
from data_standardization import pdf_trimmer
from data_standardization import no_headers
from data_standardization import generalised_postprocess
from data_standardization import main_2, test_21
from bank_parsers import starling, accountscore, lloyds, bank_of_scotland, barclays
from bank_parsers import (royal_bank_of_scotland_v2, tide_v2,natwest_v2,lloyds_v2,metro_v2,revolut_v2,accountscore_v2,
                          bank_of_scotland_v2,anna_v2,teya_v2,barclays_v2,monzo_v2,money_v2,santander_v2,starling_v2,
                          countingup_v2,TSB_v2,allica_v2,plaid_v2,handelsbanken_v2, hsbcuk_v2,airwallex_v2,wise_v2,SumUp_v2,
                          Coutts_v2,zempler_v2,crown_agents_v2,SBI_UK_v2,Clancy_group_v2,cooperative_v2,Danske_v2,bank_of_ireland_v2,
                          cynergy_v2,atlas_v2,Ehoare_v2, Habib_v2, Weatherbys_v2, cardOneMoney_v2, omega_v2,arbuthnot,IsBank_v2)
import io
from pdf2image import convert_from_bytes
from PIL import Image
import metrics.bse_openai as bse_openai
import re, os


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

    ar = resp_json.get("analyzeResult", {})
    if "tables" in ar:
        ar["tables"] = [
                t for t in ar["tables"]
                if t.get("columnCount", 0) >= 3
                ]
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

def drop_rows_with_single_text_cells(cells):
    # Group cell contents by row
    row_contents = defaultdict(list)
    for cell in cells:
        row_contents[cell["rowIndex"]].append(cell.get("content", ""))

    # Identify row indices that should be kept (more than 1 non-empty/non-NaN cell)
    rows_to_keep = {
        r for r, contents in row_contents.items()
        if sum(bool(c and not pd.isna(c) and str(c).strip() != '') for c in contents) > 1
    }

    # Keep only cells from those rows
    filtered_cells = [cell for cell in cells if cell["rowIndex"] in rows_to_keep]

    return filtered_cells


def find_idx_from_coords1(result, firstpage_col_coords, table_no):
    
    #Getting xmin,xmax coordinates of each cell for the first row of table
    filtered_cells = drop_rows_with_single_text_cells(result['analyzeResult']['tables'][table_no]['cells'])
    row_coords = {}
    checklist = []
    # for col_idx, cell in enumerate(result['analyzeResult']['tables'][table_no]['cells']):
    for col_idx, cell in enumerate(filtered_cells):
        # print('Cell content: ', cell['content'])
        xmin = cell['boundingRegions'][0]['polygon'][0]
        xmax = cell['boundingRegions'][0]['polygon'][2]
        # print(f"xmin: {xmin}, xmax: {xmax}")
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

def find_idx_from_coords(result, firstpage_col_coords, table_no):   # rocking logic written by Gaurav
    print("\nfind_idx_from_coords (LANE-BASED) ")
    try:
        tables = result['analyzeResult']['tables']
        pages  = result['analyzeResult']['pages']
        print(f"tables_present={len(tables)} table_no={table_no} pages_present={len(pages)}")
    except Exception as e:
        print(f"error_reading_tables_or_pages: {e}")
        return {}

    if table_no < 0 or table_no >= len(tables):
        print(f"invalid_table_no={table_no}")
        return {}

    cells = tables[table_no]['cells']
    print(f"total_cells_on_page={len(cells)}")
    print(f"firstpage_col_coords_keys={list(firstpage_col_coords.keys())}")
    print(f"firstpage_col_coords_raw={firstpage_col_coords}")

    page_widths = {}
    try:
        for p in pages:
            page_widths[p['pageNumber']] = float(p['width'])
        print(f"page_widths_cache={page_widths}")
    except Exception as e:
        print(f"page_widths_build_error={e}")

    def norm_x(x, pg):
        pw = float(page_widths.get(pg, 1.0))
        if pw == 0:
            pw = 1.0
        return float(x) / pw

    tpl_vals = [float(v['xmax']) for v in firstpage_col_coords.values()]
    tpl_needs_norm = max(tpl_vals) > 1.5 if tpl_vals else False
    tpl_pw = page_widths.get(1, next(iter(page_widths.values())) if page_widths else 1.0)

    tpl = {}
    for k, v in firstpage_col_coords.items():
        xv = {'xmin': float(v['xmin']), 'xmax': float(v['xmax'])}
        if tpl_needs_norm:
            xv = {'xmin': xv['xmin']/tpl_pw, 'xmax': xv['xmax']/tpl_pw}
        tpl[k] = xv
    print(f"firstpage_col_coords_normed={tpl} tpl_needs_norm={tpl_needs_norm} tpl_pw={tpl_pw}")

    filtered_cells = drop_rows_with_single_text_cells(cells)
    print(f"filtered_cells_after_drop={len(filtered_cells)}")

    row_coords = {}
    checklist = []
    for i, cell in enumerate(filtered_cells):
        try:
            this_col = cell['columnIndex']
            br = cell['boundingRegions'][0]
            poly = br['polygon']
            pg  = br.get('pageNumber', None)
            xmin = norm_x(poly[0], pg); xmax = norm_x(poly[2], pg)
            content = str(cell.get('content', '')).strip().replace("\n", " ")
            print(f"[filtered_scan] i={i} col={this_col} pg={pg} xmin={xmin:.4f} xmax={xmax:.4f} content={content[:80]}")
            if [xmin, xmax] in checklist:
                print(f"[filtered_scan] duplicate_band col={this_col} xmin={xmin:.4f} xmax={xmax:.4f}")
                continue
            if len(checklist) > 1 and ((abs(xmin - checklist[0][0]) < 0.01) or (abs(xmax - checklist[0][1]) < 0.01)):
                print(f"[filtered_scan] near_duplicate col={this_col} xmin={xmin:.4f} xmax={xmax:.4f}")
                continue
            row_coords[this_col] = {'xmin': xmin, 'xmax': xmax}
            checklist.append([xmin, xmax])
        except Exception as e:
            print(f"[filtered_scan] error={e}")

    print(f"row_coords_from_filtered={len(row_coords)} values={row_coords}")

    if len(row_coords) <= 1:
        print("fallback_build_from_all_cells_start")
        by_col = {}
        for j, c in enumerate(cells):
            try:
                col = c['columnIndex']
                br = c['boundingRegions'][0]
                poly = br['polygon']
                pg  = br.get('pageNumber', None)
                x0 = norm_x(poly[0], pg); x2 = norm_x(poly[2], pg)
                by_col.setdefault(col, {'xmins': [], 'xmaxs': []})
                by_col[col]['xmins'].append(x0)
                by_col[col]['xmaxs'].append(x2)
                content = str(c.get('content', '')).strip().replace("\n", " ")
                print(f"[all_scan] j={j} col={col} pg={pg} xmin={x0:.4f} xmax={x2:.4f} content={content[:80]}")
            except Exception as e:
                print(f"[all_scan] error={e}")
        row_coords = {}
        for col, v in by_col.items():
            try:
                if v['xmins'] and v['xmaxs']:
                    mn = sum(v['xmins']) / len(v['xmins'])
                    mx = sum(v['xmaxs']) / len(v['xmaxs'])
                    row_coords[col] = {'xmin': mn, 'xmax': mx}
            except Exception as e:
                print(f"[all_scan_reduce] col={col} error={e}")
        print(f"row_coords_from_all={len(row_coords)} values={row_coords}")
    else:
        print("fallback_not_needed")

    if not row_coords or not tpl:
        print("nothing_to_match row_coords_or_template_missing")
        return {}

    def xcenter(b):
        return 0.5*(float(b['xmin']) + float(b['xmax']))

    tpl_items = sorted(tpl.items(), key=lambda kv: kv[1]['xmin'])
    tpl_keys  = [k for k,_ in tpl_items]
    tpl_bands = [v for _,v in tpl_items]

    tpl_edges = []
    for i in range(len(tpl_bands)-1):
        mid = 0.5*(tpl_bands[i]['xmax'] + tpl_bands[i+1]['xmin'])
        tpl_edges.append(mid)
    print(f"tpl_order={tpl_keys}")
    print(f"tpl_edges={['%.4f'%e for e in tpl_edges]}")

    def which_lane(xc):
        if not tpl_edges:
            return 0
        if xc < tpl_edges[0]:
            return 0
        for i in range(len(tpl_edges)-1):
            if tpl_edges[i] <= xc < tpl_edges[i+1]:
                return i+1
        return len(tpl_edges)

    lane_best = {}
    for this_col, band in row_coords.items():
        xc = xcenter(band)
        lane = which_lane(xc)
        key  = tpl_keys[lane]
        d = abs(xc - xcenter(tpl[key]))
        if key not in lane_best or d < lane_best[key][0]:
            lane_best[key] = (d, this_col)
        print(f"[lane_pick] col={this_col} xc={xc:.4f} -> lane={lane} key={key} dist={d:.4f}")

    col_idx_map = {}
    used_cols = set()
    for key in tpl_keys:
        if key in lane_best:
            col_idx_map[key] = lane_best[key][1]
            used_cols.add(lane_best[key][1])
            print(f"[lane_map] {key} -> {col_idx_map[key]}")
        else:
            print(f"[lane_map] missing lane for {key}")

    print(f"final_col_idx_map_before_order={col_idx_map}")

    ordered_keys = [k for k,_ in tpl_items]
    ordered_map = {}
    missing = []
    for k in ordered_keys:
        if k in col_idx_map:
            ordered_map[k] = col_idx_map[k]
        else:
            missing.append(k)
    for k in col_idx_map:
        if k not in ordered_map:
            ordered_map[k] = col_idx_map[k]

    print(f"ordered_keys={ordered_keys}")
    print(f"ordered_col_idx_map={ordered_map}")
    if missing:
        print(f"warning_missing_headers_not_mapped={missing}")

    print(" find_idx_from_coords END \n")
    return ordered_map
 
 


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


# def find_col_indices(result):
#     """
#     Reads the input and creates a standardized dataframe from it.
#     Input: result is the return value from azure_ocr_new(). It contains the table structure and text OCR'd from the statement PDF.
#     Output: df: The standardized dataframe
#             raw_df: Raw dataframe. Just values read from OCR arranged in a df.
#             initial_dropped_df: Any tables(df) dropped due to exceptions. Later on merges with drop_df in main function.
    
#     HOW IT WORKS:
    
#     Loop over each table of statement:
#         Loop over each cell of table:
#             Loop over each header value in config.py:
#                 Matches header value to cell value.
#                 If match is found:
#                     Store column index in temp_col_indices.
#                 If match is not found:
#                     Loop over each generalised header value in config.py
#                 Try and find a match. If found, store column index in temp_col_indices
    
#         If no column indices are found for current table:
#             Finds indices by matching coordinates of first page to current page
#             If found:
#                 Store column index in temp_col_indices
#             If match is not found:
#                 Copies column indices from first page.

#         Based on found indices, keeps only the required columns (standardizer_mini()). Concatenates this df to main df.
#     Returns main df
    
#     """
    
#     df = pd.DataFrame()
#     raw_df = pd.DataFrame()
#     initial_dropped_df = pd.DataFrame()
#     firstpage_col_indices = {}
#     firstpage_col_coords = {}
#     break_header_loop = False
    
#     for table_no,table in enumerate(result['analyzeResult']['tables']): #looping over each table (statement carried to next page is read as new table)
#         # print('Table no.: ', table_no)
#         header_row_index = 0
#         if table_no in [1, 2, 3] and len(temp_col_indices) > 3:
#             firstpage_col_indices = temp_col_indices.copy()
#             firstpage_col_coords = temp_col_coords.copy()

#         temp_col_indices = {}
#         temp_col_coords = {}
#         temp_df = pd.DataFrame()
        
#         for cell in table['cells']: #looping over each cell of the page
#             row = cell['rowIndex']
#             col = cell['columnIndex']
#             txt = cell['content']

#             temp_df.loc[row, col] = txt
#             if (cell['rowIndex'] != 0) and (len(temp_col_indices) == 0):
#                 header_row_index = cell['rowIndex']
#             if (cell['rowIndex'] == 0) or (cell['rowIndex'] == 1): #Enters search for headers only for row 1 and 2
#                 for key,value in config.headers.items(): #looping over each header key and its list value. eg-('particulars':['narration','description'])
#                     if temp_col_indices.get(key, None) == None:
#                         if cell['content'].lower().strip() in value:
#                             temp_col_indices[key] = cell['columnIndex']
#                             temp_col_coords[key] = {}
#                             temp_col_coords[key]['xmin'] = cell['boundingRegions'][0]['polygon'][0]
#                             temp_col_coords[key]['xmax'] = cell['boundingRegions'][0]['polygon'][2]
#                             break_header_loop = True
#                             break
#                 # print(cell['content'].lower().strip(), temp_col_indices)
#                 if break_header_loop:
#                     break_header_loop = False
#                     continue

#                 #When a cell is not found in original header list, goes into the generalised headers loop to find a match
#                 for key,value in config.headers_generalised.items():
#                     if check_for_conflicting_key(key, temp_col_indices):
#                         # print('Conflicted key found', key, temp_col_indices)
#                         continue
#                     if temp_col_indices.get(key, None) == None: #only goes inside this block if that header index is not already found
#                         for list_item in value:
#                             if list_item in ''.join(cell['content'].split()).lower():
#                                 temp_col_indices[key] = cell['columnIndex']
#                                 temp_col_coords[key] = {}
#                                 temp_col_coords[key]['xmin'] = cell['boundingRegions'][0]['polygon'][0]
#                                 temp_col_coords[key]['xmax'] = cell['boundingRegions'][0]['polygon'][2]
#                                 # print('|GENERALISED MATCH|', cell['content'], temp_col_indices)
            
#         # print('Column indices found till now:\n',temp_col_indices)
#         # pd.set_option('display.max_columns', None)
#         # pd.set_option('display.max_rows', None)
#         # display(temp_df) #df with unchanged col indices

#         # hardcoding for COOP3 issue
#         if firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} and temp_df.shape[1] == 4 and temp_col_indices == {}:
#             temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

#         # hardcoding for NatWest issue
#         # if temp_col_indices == {'date': 0, 'particulars': 1, 'amt': 2, 'balance': 4} and temp_df.shape[1] == 5 and pd.isna(temp_df.loc[0, 3]):
#         #     print('entering here')
#         #     temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 3, 'credit': 2, 'balance': 4}

#         #Condition added to get rid of false positive catches of headers from rows because of matching keywords
#         if 0 < len(temp_col_indices) < 3:
#             # print('No. of columns found < 3. Forgetting them as they might be FPs')
#             temp_col_indices = {}
#             # print('After removing FPs from col indices:\n',temp_col_indices)

#         #Not all statements have headers on each page, so finds the headers based on first page header coordinates
#         if bool(temp_col_indices) == False:
#             # print('No column headers found. Entering find by coordinates.')
#             try:
#                 temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
#                 for key,value in temp_col_indices.items():
#                     temp_col_indices[key] = temp_df.columns[value]
#                 # print('Indices found from coordinates:\n', temp_col_indices)
#             except:
#                 # print('Could not find column headers from coordinates. Copying from first page.', temp_col_indices)
#                 temp_col_indices = firstpage_col_indices.copy()
#         try:
# #             display(temp_df) #df with (possibly) changed col indices
#             # if table_no == 5:
#             #     return temp_df
#             # print(temp_col_indices)
#             temp_col_indices['particulars'] = check_particulars_col(temp_df)
#             raw_df = raw_df.append(temp_df, ignore_index=True)
#             temp_df = standardize_mini(temp_df, temp_col_indices)
#             # display(temp_df)
#             df = df.append(temp_df, ignore_index=True)
#         except Exception as e:
#             initial_dropped_df = initial_dropped_df.append(temp_df, ignore_index=True)
#             print(e)
#             traceback.print_exc()
#             pass

#     if not firstpage_col_coords:
#         firstpage_col_coords = temp_col_coords
#     # print('firstpage_col_coords: ', firstpage_col_coords)

#     temp_df_read = pd.DataFrame(columns=firstpage_col_coords.keys())
#     # display(temp_df_read)

#     try:
#         # If any page has a single row and it is not recognized by OCR, then appending that row to the dataframe
#         for page in result['analyzeResult']['pages']:
#             lines = page['lines']
#             # print(len(lines))

#             if len(lines) in [6, 7]:
#                 last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]

#                 for line in last_page_lines:
#                     x_min_line = line['polygon'][0]
#                     # print('x_min_line: ', x_min_line)
#                     for key in list(firstpage_col_coords.keys()): 
#                         x_min = firstpage_col_coords[key]["xmin"]
#                         # print('key: ', key)
#                         # print('x_min: ', x_min)
#                         if abs(x_min - x_min_line) < 0.7:
#                             # print('diff: ', abs(x_min - x_min_line))
#                             temp_df_read.loc[0, key] = line['content']
#                             firstpage_col_coords.pop(key)
#                             break

#         # display(temp_df_read)
#         df = df.append(temp_df_read, ignore_index=True)
#     except Exception as e:
#         print("Error appending single row in a page", e)
#         pass
        
#     return df, raw_df, initial_dropped_df

def ignore_table(temp_df):
    expected_headers = ["Sortcode", "Account Number", "Sheet Number"]
    first_row = temp_df.iloc[0].tolist()
    return all(item in first_row for item in expected_headers)

def should_ignore_table(df, ignore_tables):
    """
    Check if a dataframe should be ignored based on master ignore list.
    
    Args:
        df: pandas DataFrame to check
        ignore_tables: list of lists, where each inner list contains column names to check
        
    Returns:
        True if table should be ignored, False otherwise
    """
    if df.empty:
        return True
    
    # Get column names (converted to lowercase for comparison)
    df_columns = [str(col).lower().strip() for col in df.columns]
    
    # Get first row values (converted to lowercase for comparison)
    first_row_values = []
    if len(df) > 0:
        first_row_values = [str(val).lower().strip() for val in df.iloc[0].values if pd.notna(val)]
    
    # Combine columns and first row values
    all_possible_headers = set(df_columns + first_row_values)
    
    # Check each ignore list
    for ignore_list in ignore_tables:
        ignore_list_lower = [col.lower().strip() for col in ignore_list]
        # If all columns from this ignore list are present, return True
        if all(col in all_possible_headers for col in ignore_list_lower):
            return True
    
    return False


def find_col_indices_2(result):
    df_records = []
    raw_df_records = []
    initial_dropped_records = []
    firstpage_col_indices = {}
    firstpage_col_coords = {}
    temp_col_indices = {}

    # headers_lookup = {}
    # for key, value_list in config.headers.items():
    #     for header_text in value_list:
    #         headers_lookup[header_text] = key

    # headers_lookup_generalised = {}
    # for key, value_list in config.headers_generalised.items():
    #     for header_text in value_list:
    #         headers_lookup_generalised[header_text] = key
    
    tables = result['analyzeResult']['tables']
    for table_no, table in enumerate(tables):
        if table['boundingRegions'][0]['pageNumber'] == 1:
            #Strictly skipping page 1 because it is either appended twice or appended for calculating basic information only
            continue
        # print('Table no.: ', table_no)
        if table_no in [1, 2, 3, 4, 5, 6] and len(temp_col_indices) > 3:
            firstpage_col_indices = temp_col_indices.copy()
            if len(temp_col_coords) > 3:
                firstpage_col_coords = temp_col_coords.copy()
            # print('firstpage_col_indices: ', firstpage_col_indices)

        temp_col_indices = {}
        temp_col_coords = {}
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
        
        if temp_data:
            temp_df = pd.DataFrame.from_dict(temp_data, orient='index')
            # temp_df = temp_df.sort_index(key=lambda x: x.astype(int))
            temp_df.index = temp_df.index.astype(int)
            temp_df = temp_df.sort_index()
            temp_df = temp_df[sorted(temp_df.columns, key=lambda x: int(x))]   # Sorting columns based on integer values of column names
            # dropping row if only one col is present
            non_empty_count = temp_df.apply(lambda row: row.apply(lambda x: not (pd.isna(x) or x == '')).sum(), axis=1)
            temp_df = temp_df[non_empty_count > 1]

            # print("Raw table")
            # display(temp_df)

            # Check if table should be ignored
            ignore_tables = [
                ['Sortcode', 'Account Number', 'Sheet Number'],  
                ['Sortcode', 'Account Number Sheet Number'],
                ['Sortcode', 'Account', 'Number', 'Sheet Number']
            ]
            
            if should_ignore_table(temp_df, ignore_tables):
                continue
            # print("Raw table")
            # display(temp_df)
            # print("="*50)
            
            if firstpage_col_indices == {'date': 0, 'particulars': 1, 'debit': 2, 'credit': 3, 'balance': 4} and temp_df.shape[1] == 4 and temp_col_indices == {}:
                temp_col_indices = {'date': 0, 'particulars': 1, 'debit': 2, 'balance': 3}

            if 0 < len(temp_col_indices) < 3:
                temp_col_indices = {}

            if bool(temp_col_indices) == False:
                try:
                    temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
                    # for key,value in temp_col_indices.items():
                    #     temp_col_indices[key] = temp_df.columns[value]
                except:
                    temp_col_indices = firstpage_col_indices.copy()

            # print('Final column indices for this table:\n', temp_col_indices)
            try:
                temp_col_indices['particulars'] = check_particulars_col(temp_df)
                raw_df_records.append(temp_df.to_dict('records'))
                temp_df = standardize_mini(temp_df, temp_col_indices)
                # display(temp_df)
                # print("="*50)
                df_records.append(temp_df.to_dict('records'))
            except Exception as e:
                initial_dropped_records.append(temp_df.to_dict('records'))
                pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords

    try:
        temp_df_read_data = {}
        for page in result['analyzeResult']['pages'][-2:]:
            lines = page['lines']
            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]
                
                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    for key in list(firstpage_col_coords.keys()): 
                        x_min = firstpage_col_coords[key]["xmin"]
                        if abs(x_min - x_min_line) < 0.7:
                            temp_df_read_data[key] = line['content']
                            firstpage_col_coords.pop(key)
                            break
        
        if temp_df_read_data:
            df_records.append([temp_df_read_data])
    except Exception as e:
        pass
    
    df = pd.DataFrame([record for sublist in df_records for record in sublist]) if df_records else pd.DataFrame()
    raw_df = pd.DataFrame([record for sublist in raw_df_records for record in sublist]) if raw_df_records else pd.DataFrame()
    initial_dropped_df = pd.DataFrame([record for sublist in initial_dropped_records for record in sublist]) if initial_dropped_records else pd.DataFrame()
        
    return df, raw_df, initial_dropped_df

def _make_empty_grid(r, c, fill=""):
    return [[fill for _ in range(c)] for _ in range(r)]

def _place_cell(grid, r, c, text, rs=1, cs=1, fill_spanned_with_blank=True):
    grid[r][c] = text
    if rs > 1 or cs > 1:
        for rr in range(r, r + rs):
            for cc in range(c, c + cs):
                if rr == r and cc == c:
                    continue
                if fill_spanned_with_blank:
                    grid[rr][cc] = ""

def find_col_indices_3(result, bank_name, fill_spanned_with_blank=True):
    df_records = []
    raw_df_records = []
    initial_dropped_records = []
    firstpage_col_indices = {}
    firstpage_col_coords = {}
    temp_col_indices = {}

    # headers_lookup = {}
    # for key, value_list in config.headers.items():
    #     for header_text in value_list:
    #         headers_lookup[header_text] = key

    # headers_lookup_generalised = {}
    # for key, value_list in config.headers_generalised.items():
    #     for header_text in value_list:
    #         headers_lookup_generalised[header_text] = key
    if result.get("status") != "succeeded":
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    
    ar = result.get("analyzeResult", {})
    tables = ar.get("tables", []) or []
    page_tables = defaultdict(list)
    for table_no, table in enumerate(tables):
        if table['boundingRegions'][0]['pageNumber'] == 1:
            #Strictly skipping page 1 because it is either appended twice or appended for calculating basic information only
            continue

        row_count = table.get("rowCount", 0)
        col_count = table.get("columnCount", 0)
        cells = table.get("cells", []) or []
        page_num = None
        br = table.get("boundingRegions") or []

        if br and "pageNumber" in br[0]:
            page_num = br[0]["pageNumber"]
        if page_num is None and cells:
            fbr = cells[0].get("boundingRegions") or []
            if fbr and "pageNumber" in fbr[0]:
                page_num = fbr[0]["pageNumber"]
        if page_num is None:
            page_num = 1

        grid = _make_empty_grid(row_count, col_count, "")
        cells_sorted = sorted(cells, key=lambda c: (c.get("rowIndex", 0), c.get("columnIndex", 0)))

        # print('Table no.: ', table_no)
        if table_no in [1, 2, 3, 4, 5, 6] and len(temp_col_indices) > 3:
            firstpage_col_indices = temp_col_indices.copy()
            if len(temp_col_coords) > 3:
                firstpage_col_coords = temp_col_coords.copy()
            # print('firstpage_col_indices: ', firstpage_col_indices)

        temp_col_indices = {}
        temp_col_coords = {}
        temp_data = {}
        for cell in cells_sorted:
            row = cell.get("rowIndex", 0)
            col = cell.get("columnIndex", 0)
            rs = max(1, cell.get("rowSpan", 1))
            cs = max(1, cell.get("columnSpan", 1))
            txt = cell.get("content", "") or ""
            # if row not in temp_data:
            #     temp_data[row] = {}
            # temp_data[row][col] = txt
            if "Danske".upper() in bank_name.strip().upper():
                txt = re.sub(r'\s*:unselected:\s*', '', txt).strip()

            # Rare hardcoding for HSBC stmt
            if "HSBC UK" in bank_name.strip().upper():
                if txt == "14 Oct 2024 5:":
                    txt = "14 Oct 2024"

            if row in [0, 1]: 
                cell_content_lower = txt.lower().strip()
                if cell_content_lower == "your hsbc kinetic current account details" or cell_content_lower == "your business current account details":
                    continue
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

            # print(f"Placing cell at row {row}, col {col}: '{txt}' (rs={rs}, cs={cs})")
            _place_cell(grid, row, col, txt, rs, cs, fill_spanned_with_blank)
            # print(f"Placed cell at row {row}, col {col}: '{txt}' (rs={rs}, cs={cs})")
        
        if grid:
            temp_df = pd.DataFrame(grid, columns=[i for i in range(col_count)])
            # print("Raw table")
            # display(temp_df)
            # print("="*50)
            temp_df.index = temp_df.index.astype(int)
            temp_df = temp_df.sort_index()
            temp_df = temp_df[sorted(temp_df.columns, key=lambda x: int(x))]   # Sorting columns based on integer values of column names
            # dropping row if only one col is present
            # display(temp_df)

            if "WEATHERBYS" in bank_name.strip().upper():
                try:
                    print("Imputing current row in the previous row if current row only has one non empty cell in either 2nd or 3rd col and if previous row has both 2nd and 3rd col missing")
                    rows_to_drop = []

                    for i in range(len(temp_df) - 1):
                        if all(pd.isna(temp_df.iloc[i, col]) or temp_df.iloc[i, col] == '' for col in range(len(temp_df.columns))):
                            continue
                        # Check if current row has empty columns 2 and 3
                        if pd.isna(temp_df.iloc[i, 2]) or temp_df.iloc[i, 2] == '':
                            if pd.isna(temp_df.iloc[i, 3]) or temp_df.iloc[i, 3] == '':
                                # Check next row - if only one value in col 2 or 3
                                next_col2 = temp_df.iloc[i + 1, 2]
                                next_col3 = temp_df.iloc[i + 1, 3]
                                
                                col2_empty = pd.isna(next_col2) or next_col2 == ''
                                col3_empty = pd.isna(next_col3) or next_col3 == ''
                                other_cols_empty = all(
                                                    pd.isna(temp_df.iloc[i + 1, col]) or temp_df.iloc[i + 1, col] == ''
                                                    for col in range(len(temp_df.columns)) if col not in [2, 3]
                                                )
                                # If exactly one of them has a value
                                if other_cols_empty and (not col2_empty and col3_empty) or (col2_empty and not col3_empty):
                                    # Move the value to current row
                                    if not col2_empty:
                                        temp_df.iloc[i, 2] = next_col2
                                    else:
                                        temp_df.iloc[i, 3] = next_col3
                                    
                                    # Mark next row for deletion
                                    rows_to_drop.append(i + 1)

                    # Drop the marked rows
                    temp_df = temp_df.drop(rows_to_drop).reset_index(drop=True)
                except Exception as e:
                    print("Error in WEATHERBYS specific processing:", e)
                    pass

            if "AccountScore".upper() in bank_name.strip().upper():
                def fix_row(row):
                    if (
                        (pd.isna(row[1]) or str(row[1]).strip() == '') and
                        (not pd.isna(row[0]) and str(row[0]).strip() != '') and
                        (not pd.isna(row[2]) and str(row[2]).strip() != '') and
                        (not pd.isna(row[3]) and str(row[3]).strip() != '')
                    ):
                        row[1] = row[0]
                        row[0] = '' # or '' if you prefer
                    return row

                try:
                    print("Fixing AccountScore merged date-particulars issue")
                    temp_df = temp_df.apply(fix_row, axis=1)
                except Exception as e:
                    print("Error in AccountScore specific processing:", e)
                    pass

            if "Monzo".upper() in bank_name.strip().upper():
                print("Fixing Monzo split amount issue")
                rows_to_drop = []
                for i in range(len(temp_df) - 1):
                    curr = temp_df.iloc[i]
                    next_row = temp_df.iloc[i + 1]
                    
                    if (
                        pd.notna(curr[2]) and str(curr[2]).strip() != "" and
                        (pd.isna(curr[3]) or str(curr[3]).strip() == "") and
                        (pd.isna(next_row[2]) or str(next_row[2]).strip() == "") and
                        pd.notna(next_row[3]) and str(next_row[3]).strip() != ""
                    ):
                        temp_df.at[i, 3] = next_row[3]      # Move value from next row col3 → current row col3
                        rows_to_drop.append(i + 1)     # Mark next row for deletion

                temp_df = temp_df.drop(rows_to_drop).reset_index(drop=True)

            if "Revolut".upper() in bank_name.strip().upper():
                print("Fixing Revolut split amount issue")
                # Apply logic row-wise
                try:
                    # Loop through each row
                    for i in range(len(temp_df)):
                        col4_val = str(temp_df.at[i, 4]).strip()
                        if col4_val == '' or pd.isna(temp_df.at[i, 4]):
                            print("found row with missing col4:", i)
                            amounts = re.findall(r'£[\d,]+\.\d{2}', str(temp_df.at[i, 3]))
                            if len(amounts) == 2:
                                temp_df.at[i, 3] = amounts[0]
                                temp_df.at[i, 4] = amounts[1]
                except Exception as e:
                    print("Error in Revolut specific processing:", e)
                    pass

            if "Danske".upper() in bank_name.strip().upper():
                try:
                    print("Checking Danske merged date issue")
                    # Regex for date pattern (dd/mm/yyyy)
                    date_pattern = r'\b\d{2}/\d{2}/\d{4}\b'
                    # Loop through rows
                    for i in range(len(temp_df)):
                        cell = str(temp_df.at[i, 0])
                        dates = re.findall(date_pattern, cell)
                        if len(dates) > 1:
                            print("Found multiple dates in Danske row:", i, dates)
                            temp_df.at[i, 0] = dates[0]  # Keep only the first date
                except Exception as e:
                    print("Error in Danske specific processing:", e)
                    pass

                try:
                    print("Checking Danske split amount issue")
                    # Loop through rows
                    for i in range(len(temp_df)):
                        val_col3 = str(temp_df.at[i, 3]).strip()
                        val_col2 = str(temp_df.at[i, 2])

                        # Check if col3 is empty (NaN or '')
                        if val_col3 == '' or pd.isna(temp_df.at[i, 3]):
                            # Find all numeric values with commas/decimals (like 1,234.56)
                            nums = re.findall(r'-?[\d,]+\.\d{2}', val_col2)
                            if len(nums) == 2:
                                print("Found split amount in Danske row:", i, nums)
                                temp_df.at[i, 2] = nums[0]       # keep first value in 2nd col
                                temp_df.at[i, 3] = nums[1]       # move second value to 3rd col
                except Exception as e:
                    print("Error in Danske specific processing for split amount issue:", e)
                    pass
                print("After Danske split amount processing")

                try:
                    print("Checking Danske drop 2nd col issue")
                    if temp_df.shape[1] == 5:
                        # Loop through rows and move values
                        for i in range(len(temp_df)):
                            col3_val = str(temp_df.at[i, 3]).strip()
                            col2_val = str(temp_df.at[i, 2]).strip()

                            # If col3 is empty and col2 is non-empty
                            if (col3_val == '' or pd.isna(temp_df.at[i, 3])) and col2_val != '':
                                temp_df.at[i, 3] = temp_df.at[i, 2]   # Move value
                                temp_df.at[i, 2] = ''                 # Clear old value
                except Exception as e:
                    print("Error in Danske specific processing for dropping 2nd col:", e)
                    pass

            
            if "Wise".upper() in bank_name.strip().upper():
                print("Processing Wise statement - extracting dates from particulars")
                try:
                    if temp_df.shape[1] < 4:
                        print(f"Skipping Wise processing - not a transaction table (has {temp_df.shape[1]} columns)")
                    else:
                        # Remove header row
                        header_keywords = ['incoming', 'outgoing', 'description']
                        if any(keyword in str(temp_df.iloc[0, col]).lower() for col in temp_df.columns for keyword in header_keywords):
                            print("Removing header row")
                            temp_df = temp_df.iloc[1:].reset_index(drop=True)
                        
                        # If there are 5 columns, find and drop the "Download" column
                        if temp_df.shape[1] == 5:
                            print("Detected 5 columns - looking for Download column to drop")
                            for col_idx in temp_df.columns:
                                col_values = temp_df[col_idx].astype(str).str.lower()
                                if col_values.str.contains('download', na=False).any():
                                    print(f"Dropping column {col_idx} (contains 'Download')")
                                    temp_df = temp_df.drop(columns=[col_idx])
                                    break
                            
                            temp_df.columns = range(temp_df.shape[1])
                            print(f"Columns reset. Now have {temp_df.shape[1]} columns")
                        
                        date_pattern = r'\b(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})\b'
                        
                        # Mark date rows
                        date_rows = set()
                        for i in range(len(temp_df)):
                            row_text = str(temp_df.iloc[i, 0])
                            if re.match(r'^\s*\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}', row_text):
                                date_rows.add(i)
                        
                        transactions = []
                        for i in range(len(temp_df)):
                            # Skip if this is a date row
                            if i in date_rows:
                                continue
                            
                            # Check if has amounts
                            has_amounts = (pd.notna(temp_df.iloc[i, 1]) or pd.notna(temp_df.iloc[i, 2]) or pd.notna(temp_df.iloc[i, 3]))
                            
                            if has_amounts:
                                particulars = str(temp_df.iloc[i, 0])
                                credit = temp_df.iloc[i, 1]
                                debit = temp_df.iloc[i, 2]
                                balance = temp_df.iloc[i, 3]
                                extracted_date = ''
                                
                                # Check if date is embedded in particulars
                                date_match = re.search(date_pattern, particulars)
                                if date_match:
                                    extracted_date = date_match.group(1)
                                else:
                                    # Look ahead for date in next few rows
                                    for j in range(i+1, min(i+4, len(temp_df))):
                                        if j in date_rows:
                                            row_text = str(temp_df.iloc[j, 0])
                                            date_match = re.search(date_pattern, row_text)
                                            if date_match:
                                                extracted_date = date_match.group(1)
                                                break
                                
                                transactions.append({
                                    'Date': extracted_date,
                                    0: particulars,
                                    1: credit,
                                    2: debit,
                                    3: balance
                                })
                        
                        temp_df = pd.DataFrame(transactions)
                        
                        temp_col_indices = {
                            'date': 'Date',
                            'particulars': 0,
                            'credit': 1,
                            'debit': 2,
                            'balance': 3
                        }
                        
                        print(f"Wise processing: {len(transactions)} transactions extracted")
                        
                except Exception as e:
                    print(f"Error in Wise specific processing: {e}")
                    traceback.print_exc()
 


            non_empty_count = temp_df.apply(lambda row: row.apply(lambda x: not (pd.isna(x) or x == '')).sum(), axis=1)
            temp_df = temp_df[non_empty_count > 1]

            # Check if table should be ignored
            ignore_tables = [
                ['Sortcode', 'Account Number', 'Sheet Number'],  
                ['Sortcode', 'Account Number Sheet Number'],
                ['Sortcode', 'Account', 'Number', 'Sheet Number'],
                ['Account No', 'Sort Code', 'Page No']
            ]
            
            if should_ignore_table(temp_df, ignore_tables):
                print("Ignoring table based on master ignore list.")
                continue

            if "Monzo".upper() in bank_name.strip().upper():
                print("Checking Monzo Pot statement")
                print(set(temp_df.iloc[:, 1].str.strip()))
                is_pot_stmt = set(temp_df.iloc[:, 1].str.strip()).issubset({"Deposit", "Withdrawal", ""})
                if is_pot_stmt:
                    print("Identified Monzo Pot statement. Dropping the table.")
                    continue

            # Append " OD" to second last column if last column contains "OD" for NatWest statements
            # print("temp_col_indices before coord check:", temp_col_indices)
            
            if "NATWEST" in bank_name.strip().upper() or 'National Westminster Bank'.upper() in bank_name.strip().upper() or 'Royal Bank of Scotland plc'.upper() in bank_name.strip().upper():
                temp_df.iloc[:, -2] = temp_df.apply(
                lambda x: f"{x.iloc[-2]} OD"
                if str(x.iloc[-1]).strip() in ["OD", "OD :unselected:"]
                else x.iloc[-2],
                axis=1
            )
                if temp_col_indices == {'date': 0, 'particulars': 1, 'amt': 2, 'balance': 4}: # hardcoding for NatWest issue when debit and credit headers are merged but columns are separate
                    temp_col_indices = {'date': 0, 'particulars': 1, 'credit': 2, 'debit': 3, 'balance': 4}

            if "HSBC UK" in bank_name.strip().upper():
                if temp_col_indices == {'date': 0, 'particulars': 1, 'debit': 3, 'credit': 4, 'balance': 5}: # hardocoding for HSBC UK issue when particulars col is 3rd but picked as 2nd
                    print("Entering HSBC UK hardcoding")
                    temp_col_indices = {'date': 0, 'particulars': 2, 'debit': 3, 'credit': 4, 'balance': 5}

                if temp_col_indices == {'debit-credit-balance': 3, 'date': 0, 'particulars': 1}: # hardocoding for HSBC UK issue when debit-credit-balance col is merged
                    print("Entering HSBC UK hardcoding for merged debit-credit-balance")
                    temp_col_indices = {'date': 0, 'particulars': 2, 'debit': 3, 'credit': 4, 'balance': 5}

                if temp_col_indices == {'credit-balance': 4, 'date': 0, 'particulars': 1, 'debit': 3}: # hardocoding for HSBC UK issue when credit-balance col is merged
                    print("Entering HSBC UK hardcoding for merged credit-balance")
                    temp_col_indices = {'date': 0, 'particulars': 2, 'debit': 3, 'credit': 4, 'balance': 5}

                if temp_col_indices == {'credit-balance': 4, 'date': 0, 'particulars': 2, 'debit': 3}:
                    print("Entering HSBC UK hardcoding for merged credit-balance with particulars as 3rd col")
                    temp_col_indices = {'date': 0, 'particulars': 2, 'debit': 3, 'credit': 4, 'balance': 5}

                if temp_col_indices == {} and temp_df.shape[1] == 6:
                    print("Entering HSBC UK hardcoding for no headers detected with 6 columns")
                    temp_col_indices = {'date': 0, 'indicator': 1, 'particulars': 2, 'debit': 3, 'credit': 4, 'balance': 5}

                if temp_col_indices == {} and temp_df.shape[1] == 5:
                    print("Entering HSBC UK hardcoding for no headers detected with 5 columns")
                    temp_col_indices = {'date': 0, 'indicator': 1, 'particulars': 2, 'debit': 3, 'balance': 4}

            if bank_name.strip().upper() in ["HSBC".upper(), "HSBC BANK".upper() , "HSBC Bank plc".upper()]:
                print("Entering HSBC, HSBC BANK, and HSBC Bank plc hardcoding")
                temp_col_indices = {'date':4,'particulars':1,'debit':6,'credit':5,'balance':9}

            if "Danske".upper() in bank_name.strip().upper() or "Northern Bank Limited".upper() in bank_name.strip().upper():
                if temp_col_indices == {'date': 0, 'amt': 3, 'balance': 4}:
                    print("Entering Danske hardcoding for non particulars header")
                    temp_col_indices = {'date': 0, 'particulars': 2, 'amt': 3, 'balance': 4}

            # print("temp_col_indices before coord check:", temp_col_indices)
            if 0 < len(temp_col_indices) < 3:
                temp_col_indices = {}

            if bool(temp_col_indices) == False:
                try:
                    temp_col_indices = find_idx_from_coords(result, firstpage_col_coords, table_no)
                    # for key,value in temp_col_indices.items():
                    #     temp_col_indices[key] = temp_df.columns[value]
                except:
                    temp_col_indices = firstpage_col_indices.copy()

            # print('Final column indices for this table:\n', temp_col_indices)
            try:
                # temp_col_indices['particulars'] = check_particulars_col(temp_df)
                raw_df_records.append(temp_df.to_dict('records'))
                temp_df = standardize_mini(temp_df, temp_col_indices)
                # print("Standardized table")
                # display(temp_df)
                # print("="*50)
                df_records.append(temp_df.to_dict('records'))
            except Exception as e:
                initial_dropped_records.append(temp_df.to_dict('records'))
                pass

    if not firstpage_col_coords:
        firstpage_col_coords = temp_col_coords

    try:
        temp_df_read_data = {}
        for page in result['analyzeResult']['pages'][-2:]:
            lines = page['lines']
            if len(lines) in [6, 7]:
                last_page_lines = result["analyzeResult"]["pages"][-1]["lines"]
                
                for line in last_page_lines:
                    x_min_line = line['polygon'][0]
                    for key in list(firstpage_col_coords.keys()): 
                        x_min = firstpage_col_coords[key]["xmin"]
                        if abs(x_min - x_min_line) < 0.7:
                            temp_df_read_data[key] = line['content']
                            firstpage_col_coords.pop(key)
                            break
        
        if temp_df_read_data:
            df_records.append([temp_df_read_data])
    except Exception as e:
        pass
    
    df = pd.DataFrame([record for sublist in df_records for record in sublist]) if df_records else pd.DataFrame()
    raw_df = pd.DataFrame([record for sublist in raw_df_records for record in sublist]) if raw_df_records else pd.DataFrame()
    initial_dropped_df = pd.DataFrame([record for sublist in initial_dropped_records for record in sublist]) if initial_dropped_records else pd.DataFrame()
        
    return df, raw_df, initial_dropped_df

def convert_pdf_to_300dpi_bytes(pdf_bytes):
    """
    Converts PDF bytes to 300 DPI and returns bytes.
    """
    try:
        logger.info("Converting PDF to 300 DPI...")
        
        # Convert PDF bytes to images at 300 DPI
        images = convert_from_bytes(pdf_bytes, dpi=300)
        logger.info(f"Converted {len(images)} pages to 300 DPI images")
        
        # Convert images back to PDF bytes
        output_buffer = io.BytesIO()
        
        if len(images) == 1:
            images[0].save(output_buffer, format='PDF', resolution=300.0)
        else:
            images[0].save(
                output_buffer,
                format='PDF',
                save_all=True,
                append_images=images[1:],
                resolution=300.0
            )
        
        output_buffer.seek(0)
        output_bytes = output_buffer.read()
        
        logger.success(f"Converted PDF to 300 DPI ({len(output_bytes)} bytes)")
        return output_bytes
        
    except Exception as e:
        logger.error(f"Error converting PDF to 300 DPI: {str(e)}")
        logger.warning("Returning original PDF bytes")
        return pdf_bytes


def impute_nan_particulars(df, raw_df):
    try:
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
    except Exception as e:
        print("Error in imputing NaN particulars:", e)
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

def extract_empty_bank_name(azure_json):
 
    KNOWN_BANKS = [
        "teya"
    ]
 
    # Build a lowercase lookup dict  →  canonical name
    bank_lookup = {b.lower(): b for b in KNOWN_BANKS}
 
    # ------------------------------------------------------------------ #
    # 2.  Tunable thresholds                                              #
    # ------------------------------------------------------------------ #
    MIN_HEIGHT_INCHES = 0.25   # words shorter than this are body text
    TOP_FRACTION      = 0.15   # only inspect the top 15 % of the page
    MIN_CONFIDENCE    = 0.80   # ignore low-confidence OCR words
 
    # ------------------------------------------------------------------ #
    # 3.  Navigate to page 1                                              #
    # ------------------------------------------------------------------ #
    pages = azure_json.get("analyzeResult", {}).get("pages", [])
    if not pages:
        return None
 
    page1 = pages[0]                        # index 0 = page number 1
    page_height = page1.get("height", 0)    # in inches (or whatever unit)
    max_y = page_height * TOP_FRACTION      # absolute y cut-off
 
    # ------------------------------------------------------------------ #
    # 4.  Iterate words with all filters                                  #
    # ------------------------------------------------------------------ #
    for word in page1.get("words", []):
        content    = word.get("content", "").strip()
        confidence = word.get("confidence", 0)
        polygon    = word.get("polygon", [])  # [x0,y0, x1,y1, x2,y2, x3,y3]
 
        # --- Filter A: must be in known-bank list -----------------------
        if content.lower() not in bank_lookup:
            continue
 
        # --- Filter B: high OCR confidence ------------------------------
        if confidence < MIN_CONFIDENCE:
            continue
 
        if len(polygon) < 8:
            continue
 
        # Polygon corners (Azure format): top-left, top-right, bottom-right, bottom-left
        y_coords = [polygon[1], polygon[3], polygon[5], polygon[7]]
        x_coords = [polygon[0], polygon[2], polygon[4], polygon[6]]
 
        word_top    = min(y_coords)
        word_bottom = max(y_coords)
        word_height = word_bottom - word_top
 
        word_left   = min(x_coords)
        word_right  = max(x_coords)
        word_width  = word_right - word_left
 
        # --- Filter C: large font (logo-sized) -------------------------
        if word_height < MIN_HEIGHT_INCHES:
            continue
 
        # --- Filter D: near top of page (header zone) ------------------
        if word_top > max_y:
            continue
 
        # All filters passed → return canonical bank name
        return bank_lookup[content.lower()]
 
    return ""  # no bank name found

def identify_file_type(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".json":
        return "JSON"
    else:
        return "PDF"

def standardize(source, start_page=None, end_page=None, req_id="", get_dropped_df=False):


    log = logger.bind(req_id=req_id)

    #Trimming PDF to required pages
    pdf_flag_check = False
    if identify_file_type(source) == "PDF":
        pdf_flag_check = True
        source = pdf_trimmer.trim_pdf_bytes(source, start_page, end_page)
    # with open(f'output_{req_id}.pdf', 'wb') as f:
    #     f.write(source)
    # log.success('PDF trimmed to required pages')

    # result = azure_ocr_new_africa(source)
    # with open("result_ocr.json", "r") as f:
    #     result = json.load(f)
    # log.success('New OCR read complete')

    #Checking if headers are present in the statement
    # is_headers = no_headers.is_headers_present(result)    # commenting out for now, as there are no statements without headers in our current dataset
    is_headers = True                                       # assuming headers are always present for now   
    log.success('Headers detection complete')

    # bank_name = bse_openai.extract_bank_name(result)["bank_name"]
    # log.success('Bank name extracted successfully')

    if is_headers:
        log.info('Headers detected in statement')
        if pdf_flag_check:
            post_url = config.post_url
            apim_key = config.apim_key
            content_type = 'application/pdf'
            s = test_21._session(60)
            op_url = test_21._post_analyze(s, post_url, apim_key, source, content_type)
            payload = test_21._poll(s, op_url, apim_key, 1.2, 240)

        else:
            print("read json")
            with open(source, "r") as f:
                payload = json.load(f)

        if "at Virgin Money".lower() in payload['analyzeResult']['content'].lower():
            bank_name = "Money"
        elif "Counting up".lower() in payload['analyzeResult']['content'][:40].lower().replace("\n", " "):
            bank_name = "Counting up"
        elif "plaid".lower() in payload['analyzeResult']['content'][:40].lower(): 
            bank_name = "plaid" 
        elif "hsbc".lower() in payload['analyzeResult']['content'][:40].lower(): 
            bank_name = "HSBC UK"  
        elif "EQUIFAX".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = "Accountscore"
        elif "card one".lower() in payload['analyzeResult']['content'][:40].lower().replace("\n", " "):
            bank_name = 'card one'  
        elif "Hoare".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = "hoare"
        elif "Revolut".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'Revolut'
        elif "WEATHERBYS".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'WEATHERBYS'
        elif "omega".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'omega'
        elif "HBL BANK UK".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'HBL BANK'
        elif "ATLAS BANKING".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'ATLAS BANKING'
        elif "ARBUTHNOT".lower() in payload['analyzeResult']['content'][:40].lower():
            bank_name = 'ARBUTHNOT'
        elif "ARBUTHNOT".lower() in payload['analyzeResult']['content'][:40].lower():
                    bank_name = 'ARBUTHNOT'
        elif 'i̇şbank' in payload['analyzeResult']['content'][:40].lower():
                bank_name = 'Turkiye Is Bankasi A.S.'

        else:
            bank_name = bse_openai.extract_bank_name(payload)["bank_name"]
        print('Extracted bank name:', bank_name)
        log.success('Bank name extracted successfully')

        if bank_name.strip().lower() == "hsbc plc".lower():
            bank_name = "HSBC UK"
        # if 'National Westminster Bank'.upper() in bank_name.strip().upper() or "HSBC UK" in bank_name.strip().upper() or "Wise".upper() in bank_name.strip().upper():
        if "HSBC UK" in bank_name.strip().upper():
            df=hsbcuk_v2.HSBC_UK_parser(payload)
        elif 'card one'.lower().strip() in bank_name.lower().strip():
            df = cardOneMoney_v2.CardOne_parser(payload)
        elif "NATWEST" in bank_name.strip().upper() or 'National Westminster Bank'.upper() in bank_name.strip().upper():
            df = natwest_v2.natwest_parser(payload)
        elif "ATLAS BANKING".lower().strip() in bank_name.lower().strip():
            df = atlas_v2.atlas_parser(payload)
        elif "Royal Bank of Scotland".lower().strip() in bank_name.lower().strip():
            df = royal_bank_of_scotland_v2.rboc_parser(payload)
        elif "Ulster".lower().strip() in bank_name.lower().strip():
            df = royal_bank_of_scotland_v2.rboc_parser(payload)
        elif ("ClearBank".lower().strip() in bank_name.lower().strip()) or ("PrePay Technologies".lower().strip() in bank_name.lower().strip()):
            df = tide_v2.tide_parser(payload)
        elif "Lloyds".lower().strip() in bank_name.lower().strip():
            df = lloyds_v2.lloyds_parser(payload)
        elif "Revolut".lower().strip() in bank_name.lower().strip():
            df = revolut_v2.revolut_parser(payload)
        elif "Metro".lower().strip() in bank_name.lower().strip() or "ETRO BANK".lower().strip() in bank_name.lower().strip():
            df = metro_v2.metro_parser(payload)
        elif "Accountscore".lower().strip() in bank_name.lower().strip():
            df = accountscore_v2.accountscore_parser(payload)
        elif "Payrnet".lower().strip() in bank_name.lower().strip():
            df = anna_v2.anna_parser(payload)
        elif "BARCLAYS".lower().strip() in bank_name.lower().strip():
            df = barclays_v2.barclays_parser(payload)
        elif "monzo".lower() in payload['analyzeResult']['content'][:40].lower():
            df = monzo_v2.monzo_parser(payload)
        elif "Money".lower().strip() in bank_name.lower().strip():
            df = money_v2.money_parser(payload)
        elif "Santander".lower().strip() in bank_name.lower().strip():
            df = santander_v2.santander_parser(payload)
        elif "Counting up".lower().strip() in bank_name.lower().strip():
            df = countingup_v2.countingup_parser(payload)
        elif "Starling".lower().strip() in bank_name.lower().strip():
            df = starling_v2.starling_parser(payload)   
        elif "TSB".lower().strip() in bank_name.lower().strip():
            df = TSB_v2.TSB_parser(payload)  
        elif "Allica".lower().strip() in bank_name.lower().strip():
            df = allica_v2.allica_parser(payload) 
        elif "Handelsbanken".lower().strip() in bank_name.lower().strip():
            df = handelsbanken_v2.handelsbanken_parser(payload) 
        elif "plaid".lower().strip() in bank_name.lower().strip():
            df = plaid_v2.plaid_parser(payload) 
        elif ("Bank of Scotland".lower().strip() in bank_name.lower().strip()) and ("Royal Bank of Scotland".lower().strip() not in bank_name.lower().strip()):
            df = bank_of_scotland_v2.bank_of_scotland_parser(payload)
        elif "ZEMPLER BANK".lower().strip() in bank_name.lower().strip():
            df = zempler_v2.zempler_parser(payload)
        elif "Wise".lower().strip() in bank_name.lower().strip():
            df = wise_v2.wise_parser(payload)
        elif ("AIRWALLEX".lower().strip() in bank_name.lower().strip()) or ("Banking Circle".lower().strip() in bank_name.lower().strip()):
            df = airwallex_v2.airwallex_parser(payload)
        elif "SumUp".lower().strip() in bank_name.lower().strip():
            df = SumUp_v2.SumUp_parser(payload)
        elif "Coutts".lower().strip() in bank_name.lower().strip():
            df = Coutts_v2.coutts_parser(payload)
        elif "Crown Agents Bank Limited".lower().strip() in bank_name.lower().strip():
            df = crown_agents_v2.crown_agents_parser(payload)
        elif "State Bank of India UK Ltd".lower().strip() in bank_name.lower().strip():
            df = SBI_UK_v2.sbi_uk__parser(payload)
        elif "CLANCY GROUP".lower().strip() in bank_name.lower().strip():
            df = Clancy_group_v2.clancy_parser(payload)
        elif "The Co-operative Bank".lower().strip() in bank_name.lower().strip():
            df = cooperative_v2.cooperative_parser(payload)
        elif "Danske Bank".lower().strip() in bank_name.lower().strip():
            df = Danske_v2.parse_danske(payload)
        elif "Bank of Ireland".lower().strip() in bank_name.lower().strip():
            df = bank_of_ireland_v2.boir_parser(payload)
        elif "Cynergy Bank".lower().strip() in bank_name.lower().strip():
            df = cynergy_v2.cynergy_parser(payload)
        elif 'hoare'.lower().strip() in bank_name.lower().strip():
            df = Ehoare_v2.EHoare_parser(payload)
        elif "Weatherbys".lower().strip() in bank_name.lower().strip():
            df = Weatherbys_v2.weatherbys_parser(payload)
        elif "Omega".lower().strip() in bank_name.lower().strip():
            df = omega_v2.omega_parser(payload)
        elif "HBL BANK".lower().strip() in bank_name.lower().strip():
            df = Habib_v2.habib_parser(payload)
        elif "ARBUTHNOT".lower().strip() in bank_name.lower().strip():
            df = arbuthnot.arbuthnot_parser(payload)
        elif 'Turkiye Is Bankasi A.S.'.lower().strip() in bank_name.lower().strip():
            
            df = IsBank_v2.isbank_parser(payload)
        elif "".lower().strip() in bank_name.lower().strip():
            new_bank_name=extract_empty_bank_name(payload)
            if "teya".lower().strip() in new_bank_name.lower().strip():
                df=teya_v2.teya_parser(payload)
        else:
            ar = payload.get("analyzeResult")
            tables = ar.get("tables")
            header_page, header_table_idx, header_row_idx, header_bottom_y, cols, header_xs = main_2._find_best_header(tables)
            rows = main_2._extract_rows_only_below_header(tables, header_page, header_table_idx, header_row_idx, header_bottom_y, cols, header_xs)
            df = main_2._write_dataframe(rows, cols)

        # df, raw_df, initial_dropped_df = find_col_indices_3(result, bank_name)
        log.success('Dataframe created with the required cols')
        # df = impute_nan_particulars(df, raw_df)
    else:
        log.info('No headers detected in statement')
        # df = no_headers.find_col_indices_no_headers(result)
        # log.success('Dataframe created with the required cols')

    # calling parsers for each bank
    # if "Starling Bank".lower().strip() in bank_name.lower().strip():
    #     df = starling.postprocess_df(df)
    #     log.success('Starling parser executed successfully')
    
    # elif "BARCLAYS".lower().strip() in bank_name.lower().strip():
    #     df = barclays.postprocess_df(df)
    #     log.success('Barclays parser executed successfully')
    

    # if "Accountscore".lower().strip() in bank_name.lower().strip():
    #     df = accountscore.postprocess_df(df)

    # if ("Bank of Scotland".lower().strip() in bank_name.lower().strip()) and ("Royal Bank of Scotland".lower().strip() not in bank_name.lower().strip()):
    #     df = bank_of_scotland.postprocess_df(df)

    df, drop_dict = generalised_postprocess.generalised_postprocess_main(df, bank_name, payload)
    log.success('Generalised postprocess complete, standardized df obtained')
    
    if get_dropped_df:
        pass
        # drop_df = get_dropped_rows_df(raw_df, initial_dropped_df, drop_dict)
        # return df, drop_df, result

    return df, payload,bank_name