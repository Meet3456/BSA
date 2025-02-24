import json
import os
import pandas as pd
import re
import time
from loguru import logger
from pdf2image import convert_from_bytes
from requests import get, post

import config
import standardizer


def extract_statement_period(result, table_no):
    
    #Saving the OCR results before the table starts into a string, so regex can be used on that string to 
    #avoid unintended matches from the table

    result_before_table = ''
    break_value = 0

    # for x in result.content.split('\n'):
    for x in result['analyzeResult']['content'].split('\n'):
        result_before_table += x + ' '
        # if x == result.tables[table_no].cells[0].content:
        if x == result['analyzeResult']['tables'][table_no]['cells'][0]['content']:
            break_value += 1
        # elif x == result.tables[table_no].cells[1].content:
        elif x == result['analyzeResult']['tables'][table_no]['cells'][1]['content']:
            break_value += 1
        if break_value == 2:
            break
            
    #check1 is for this and other similar formats - 29-01-2015 To : 29-01-2015
    #check2 is for this and other similar formats - 1 Jan 2021 to 8 Sep 2021
    #check3 is for this and other similar fomrats - December 21, 2020 - December 21, 2021
    
    check1 = re.compile(r'\d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+ (to|and|-|:| )+ \d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+', re.I)
    check2 = re.compile(r'\d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+ (to|and|-|:| |\| to date :) \d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+', re.I)
    check3 = re.compile(r'[a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+ (to|and|-|:| ) [a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+', re.I)
    
    all_checks = [check1, check2, check3]
    for check in all_checks:
        found = check.search(result_before_table)
        if found is None:
            continue
        period_midpoint = found[3] #period_midpoint is characters such as 'to', 'and', '-', etc.
        try:
            start_date, end_date = found[0].split(period_midpoint)
        except:
            start_date, end_date = found[0].split(' ' + period_midpoint + ' ')
        start_date = standardizer.parse_dates(start_date)
        end_date = standardizer.parse_dates(end_date)
        return start_date, end_date
    
    #recursively calls itself with increment in 'table_no' so that the string 'result_before_table' can be extended to all
    #text before the next occurrence of a table. Useful when a statement has multiple tables such as kotak monthly
    start_date, end_date = None, None
    if (start_date is None) and (end_date is None):
        start_date, end_date = extract_statement_period(result, table_no+1)
    return start_date, end_date


def get_year_month_days(df, result):
    try:
        start_date, end_date = extract_statement_period(result, 0)

        #Conditions for when multiple statements are merged, so period from first page cannot capture true period
        if df.date.min() < start_date:
            start_date = df.date.min().date()
        if df.date.max() > end_date:
            end_date = df.date.max().date()
            
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)# + pd.Timedelta('1 day')
    except Exception as e:
        logger.warning('Could not extract statement period by regex, reverting to calculating from df,', e)
        start_date = df.date.min()
        end_date = df.date.max()# + pd.Timedelta('1 day')
    return ('From '+ start_date.strftime(format='%d %b %Y') + ' to ' + end_date.strftime(format='%d %b %Y'))


def get_account_number(result):
    
    next_line_flag = False
    next_line_flag_counter = 0
    num_check = re.compile(r'(\d|-){8,20}', re.I)
    check1 = re.compile(r'((A/C(Number|No|#)*)|Account (Number|No|#))', re.I)
    check2 = re.compile(r'Account|A/C')
    negation_list = ['enquiries']
    
    # for line in result.content.split('\n'):
    for line in result['analyzeResult']['content'].split('\n'):
        
        if len([x for x in line.lower().split() if x in negation_list]) > 0:
            continue
        
        if next_line_flag:
            next_line_flag_counter += 1
            if next_line_flag_counter == 5:
                next_line_flag = False
                next_line_flag_counter = 0
            account_num_found = num_check.search(line)
            if account_num_found is not None:
                return account_num_found[0]
            
        account_num_keyword_found = check1.search(line)
        if account_num_keyword_found is not None:
            account_num_found = num_check.search(line)
            if account_num_found is not None:
                return account_num_found[0]
            else:
                next_line_flag = True
                continue
                
        account_keyword_found = check2.search(line)
        if account_keyword_found is not None:
            account_num_found = num_check.search(line)
            if account_num_found is not None:
                return account_num_found[0]
            else:
                next_line_flag = True
                
    return None


def get_first_page(source_pdf_bytes, req_id=""):

    if type(source_pdf_bytes) == str:                   #For running in Jupyter
        with open(source_pdf_bytes, 'rb') as file:
            source_pdf_bytes = file.read()

    page1 = convert_from_bytes(source_pdf_bytes)[0]
    page1.save(f'page1_{req_id}.pdf')


def azure_ocr_old(page1_pdf, content_type = 'application/pdf'):
    """
    Uses old OCR on page 1 of PDF. Used for bank name extraction
    Returns two variables: docResults containing table structure. readResults containing text.
    """
    
    with open(page1_pdf, 'rb') as file:
        data_bytes = file.read()

    headers = {
        # Request headers
        'Content-Type': content_type,
        'Ocp-Apim-Subscription-Key': config.apim_key,
    }

    try:
        resp = post(url = config.post_url, data = data_bytes, headers = headers)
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
            resp = get(url = get_url, headers = {"Ocp-Apim-Subscription-Key": config.apim_key})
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

    # return resp_json["analyzeResult"]["readResults"], resp_json["analyzeResult"]["pageResults"]
    return resp_json["analyzeResult"]["pages"], resp_json["analyzeResult"]["tables"]


def get_bank_name(source_pdf_bytes, req_id="", content_type = 'application/pdf'):
    
    get_first_page(source_pdf_bytes, req_id)
    read_results, doc_results = azure_ocr_old(f'page1_{req_id}.pdf', content_type)
    if os.path.exists(f'page1_{req_id}.pdf'):
        os.remove(f'page1_{req_id}.pdf')
    break_value = 0
    for line in read_results[0]['lines']:
        for name in config.bank_names:
            # if name in line['text'].lower():
            if name in line['content'].lower():
                return name
        # if 'bank' in line['text'].lower():
        if 'bank' in line['content'].lower():
            for name in config.bank_names:
                # if name in line['text'].lower():
                if name in line['content'].lower():
                    return name
            
        # if line['text'] == doc_results[0]['tables'][0]['cells'][0]['text']:
        if line['content'] == doc_results[0]['cells'][0]['content']:
            break_value += 1
        # elif line['text'] == doc_results[0]['tables'][0]['cells'][1]['text']:
        elif line['content'] == doc_results[0]['cells'][1]['content']:
            break_value += 1
        if break_value == 2:
            return None
    return None


def get_accountholder_name(bank_name, result):

    if bank_name == 'indusind':
        # return result.content.split('\n')[3]
        return result['analyzeResult']['content'].split('\n')[3]
    elif bank_name == 'citibank':
        # return result.pages[0].lines[0].content
        return result['analyzeResult']['pages'][0]['lines'][0]['content']

    check1 = re.compile(r'(^MRS|^MS|^MR)(\.| |:|-)*(.*)',re.I)
    check2 = re.compile(r'(Name of Customer|Name|NAME)([ :-]*)([a-zA-Z ]*)')
    next_line_prefix_flag = False #for cases where prefix (Mr, Ms) is in one line and the name in the next line
    next_line_name_flag = False #for cases where 'Name' is in a line, and the actual name in the next line
    negation_list = ['Branch', 'Nominee']
    
    # for element in result.content.split('\n'):
    for element in result['analyzeResult']['content'].split('\n'):
        if next_line_prefix_flag:
            if any(x.isdigit() for x in element):
                continue
            return element.strip('. ')
        found = check1.search(element)
        if found is not None:
            if found[3] == '' or found[3] is None:
                next_line_prefix_flag = True
            else:
                return found[3].strip('. ')
            
        found2 = check2.search(element)
        if next_line_name_flag:
            if any(x.isdigit() for x in element):
                continue
            return element.strip('.:- ')
        if found2 is not None:
            if len([x for x in element.split() if x in negation_list]) > 0: #checks if words in 'element' are in negation list
                continue
            if found2[3] == '':
                next_line_name_flag = True
            else:
                return found2[3].strip('.:- ')
                
    if bank_name == 'icici bank':
        # name = result.pages[0].lines[2].content
        name = result['analyzeResult']['pages'][0]['lines'][2]['content']
        if 'account' in name.lower():
            # name = result.pages[0].lines[3].content.split('-')[-1].strip()
            name = result['analyzeResult']['pages'][0]['lines'][3]['content'].split('-')[-1].strip()
        return name

    elif bank_name == 'axis bank':
        # name = result.pages[0].lines[0].content
        name = result['analyzeResult']['pages'][0]['lines'][0]['content']
        if name == 'AXIS BANK':
            # name = result.pages[0].lines[1].content
            name = result['analyzeResult']['pages'][0]['lines'][1]['content']
        if 'statement between' in name.lower():
            # name = result.pages[0].lines[3].content
            name = result['analyzeResult']['pages'][0]['lines'][3]['content']
        return name

    elif bank_name == 'kotak mahindra bank':
        # name = result.pages[0].lines[1].content
        name = result['analyzeResult']['pages'][0]['lines'][1]['content']
        if name.lower() in ('kotak', 'kotak mahindra bank'):
            # name = result.pages[0].lines[3].content
            name = result['analyzeResult']['pages'][0]['lines'][3]['content']
        if 'account' in name.lower():
            # name = result.pages[0].lines[4].content
            name = result['analyzeResult']['pages'][0]['lines'][4]['content']
        return name

    else:
        return None

def bse_extract_all(df, result, source_pdf_bytes, req_id="", content_type='application/pdf'):

    bse_extracted_fields = {}
    bse_extracted_fields['statement_period'] = get_year_month_days(df, result)
    bse_extracted_fields['account_number'] = get_account_number(result)
    bse_extracted_fields['bank_name'] = get_bank_name(source_pdf_bytes, req_id, content_type)
    bse_extracted_fields['accountholder_name'] = get_accountholder_name(bse_extracted_fields['bank_name'], result)
    return bse_extracted_fields
