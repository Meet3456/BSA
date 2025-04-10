import json
# import openai
import os
import pandas as pd
import re
import time
from dateparser import parse
from datetime import datetime, timedelta
from loguru import logger
from openai import OpenAI
from openai import AzureOpenAI
from pdf2image import convert_from_bytes
from requests import get, post

import config
import standardizer
client = AzureOpenAI(azure_endpoint="https://arya-openai.openai.azure.com/",
    api_version="2024-02-01", #"2023-09-15-preview"
    api_key=config.openapi_key)

def check_if_year_in_start_date(start_date):
    # Function to check if the year is present in the start date
    year_in_date_flag = True

    if (((parse(start_date, settings={'REQUIRE_PARTS': ['year', 'month'], 'DATE_ORDER': 'DMY'}) == None) #passes if no year in date DMY
    and (parse(start_date, settings={'REQUIRE_PARTS': ['day', 'month'], 'DATE_ORDER': 'YMD'}) == None)) #passes if no day in date YMD
    and (not start_date.isdigit())): #added condition because dates without spaces eg-'20231124' return False even when they have year present
        year_in_date_flag = False
    else:
        pass #flag stays True
    return year_in_date_flag

def extract_statement_period(result, table_no):
    # Saving the OCR results before the table starts into a string, so regex can be used on that string to
    # avoid unintended matches from the table

    result_before_table = ""
    break_value = 0

    for x in result['analyzeResult']['content'].split("\n"):
        result_before_table += x + " "
        if x == result['analyzeResult']['tables'][table_no]['cells'][0]['content']:
            break_value += 1
        elif x == result['analyzeResult']['tables'][table_no]['cells'][1]['content']:
            break_value += 1
        if break_value == 2:
            break

    # check1 is for this and other similar formats - 29-01-2015 To : 29-01-2015
    # check2 is for this and other similar formats - 1 Jan 2021 to 8 Sep 2021
    # check3 is for this and other similar fomrats - December 21, 2020 - December 21, 2021

    check1 = re.compile(r"\d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+ (to|and|-|:| )+ \d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+", re.I,)
    check2 = re.compile(r"\d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+ (to|and|-|:| |\| to date :) \d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+", re.I,)
    check3 = re.compile(r"[a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+ (to|and|-|:| ) [a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+", re.I,)
    check4 = re.compile(r"\d{1,2} [a-zA-Z]{3,9} ?- ?\d{1,2} [a-zA-Z]{3,9} \d{4}", re.I)

    all_checks = [check1, check2, check3, check4]
    for check in all_checks:
        found = check.search(result_before_table)
        if found is None:
            continue
        period_midpoint = re.search(r"(to|and| - |:|–)", found.group(0), re.I).group(0) #period_midpoint is characters such as 'to', 'and', '-', etc.
        # period_midpoint = found[3] #period_midpoint is characters such as 'to', 'and', '-', etc.
        start_date, end_date = found[0].split(period_midpoint)

        year_in_date_flag = check_if_year_in_start_date(start_date)

        # Computing the start date year from the end date if the year is not present in the start date
        if year_in_date_flag == False:
            end_date_ = datetime.strptime(end_date, "%d %b %Y")

            # Try assigning the same year to the start date first
            start_date_try = datetime.strptime(f"{start_date} {end_date_.year}", "%d %b %Y")

            # If the start date is after the end date, it must belong to the **previous year**
            if start_date_try > end_date_:
                corrected_year = end_date_.year - 1
            else:
                corrected_year = end_date_.year

            start_date = f"{start_date} {corrected_year}"
        # print("start_date", start_date)
        # print("end_date", end_date)

        start_date = standardizer.parse_dates(start_date)
        end_date = standardizer.parse_dates(end_date)

        if start_date == 'Could not parse' or end_date == 'Could not parse':
            pass
        else:
            return start_date, end_date

    # recursively calls itself with increment in 'table_no' so that the string 'result_before_table' can be extended to all
    # text before the next occurrence of a table. Useful when a statement has multiple tables such as kotak monthly
    start_date, end_date = None, None
    if (start_date is None) and (end_date is None):
        start_date, end_date = extract_statement_period(result, table_no + 1)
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
        end_date = pd.to_datetime(end_date)  # + pd.Timedelta('1 day')
    except Exception as e:
        logger.warning("Could not extract statement period by regex, reverting to calculating from df,",e,)
        start_date = df.date.min()
        end_date = df.date.max()  # + pd.Timedelta('1 day')
    return ("From " + start_date.strftime(format="%d %b %Y") + " to " + end_date.strftime(format="%d %b %Y"))

def get_first_page(source_pdf_bytes, req_id):
    if type(source_pdf_bytes) == str:  # For running in Jupyter
        with open(source_pdf_bytes, "rb") as file:
            source_pdf_bytes = file.read()

    page1 = convert_from_bytes(source_pdf_bytes, first_page=1, last_page=1)[0]
    page1.save(f"page1_{req_id}.pdf")
    print("page1 saved")

def azure_ocr_old(page1_pdf, content_type="application/pdf"):
    """
    Uses old OCR on page 1 of PDF. Used for bank name extraction
    Returns two variables: docResults containing table structure. readResults containing text.
    """

    with open(page1_pdf, "rb") as file:
        data_bytes = file.read()

    headers = {
        # Request headers
        "Content-Type": content_type,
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

    # print("resp_json", resp_json)
    # return resp_json
    return (resp_json["analyzeResult"]["pages"], resp_json["analyzeResult"]["tables"])

def get_personal_details_from_openai(source_pdf_bytes, req_id, content_type="application/pdf"):

    # openai.api_key = config.openapi_key
    # openai.api_base = "https://arya-openai.openai.azure.com/"
    # openai.api_type = "azure"
    # openai.api_version = "2022-12-01"
    # openai.api_version = "2024-02-01"
    # deployment_name = "model_001"

    # client = AzureOpenAI(azure_endpoint="https://arya-openai.openai.azure.com/",
    # api_version="2024-02-01", #"2023-09-15-preview"
    # api_key=config.openapi_key)

    get_first_page(source_pdf_bytes, req_id)
    read_results, doc_results = azure_ocr_old(f"page1_{req_id}.pdf", content_type)
    os.remove(f"page1_{req_id}.pdf")
    text = ' '.join([x['content'] for x in read_results[0]['lines']])

    print("Text extracted from page 1")
    return text, client

def extract_information(text, client):
    prompt = "Extract the following information from the text. If a specific piece of information is not present, leave that attribute blank:\n"

    attributes = [
        "Bank Name",
        "Account No",
#         "Period",
        "Account Name",
        "Account Address",
    ]

    # Add each attribute to the prompt with clear instructions
    for attribute in attributes:
        if attribute == "Bank Name":
            prompt += f"- {attribute}: Include the full bank name, especially if it contains 'BANKING CORPORATION'. If a specific piece of information is not present, leave that attribute blank:\n"
        elif attribute == "Account No":
            prompt += f"- {attribute}: Extract the account number, but do not include from transaction details. If a specific piece of information is not present, leave that attribute blank\n"
#         elif attribute == "Period":
#             prompt += f"- {attribute}: Look for the time period in 'month year' format and Account Statement from, but do not include periods from transaction details.  If a specific piece of information is not present, leave that attribute blank:\n"
        elif attribute == "Account Name":
            prompt += f"- {attribute}: Extract the Account Name or Customer name of staff A/C, but avoid names from transaction details, but do not include periods from transaction details. If a specific piece of information is not present, leave that attribute blank: \n"
        elif attribute == "Account Address":
            prompt += f"- {attribute}: Extract the account's associated address, but do not include any return addresses, but do not include periods from transaction details. If a specific piece of information is not present, leave that attribute blank:\n"
    
    # Add the text to be analyzed to the prompt
    prompt += f"\n{text}"
    # print("Prompt for OpenAI:", prompt)

    # Make a single API call
    response = client.completions.create(
        model="model_002",
        prompt=prompt,
        temperature=0,
        max_tokens=120, # Adjust based on need
        n=1,
        top_p=1,
    )
    extracted_info = response.choices[0].text.strip()
    # print("Extracted information:", extracted_info)

    # Process the extracted_info
    # Assuming each attribute is returned in a new line in the format 'Attribute: Value'
    results = {}
    for line in extracted_info.split('\n'):
        parts = line.split(':')
        if len(parts) == 2:
            attr, value = parts
            attr = attr.strip().lower().replace(" ", "_")  # Convert to lowercase and replace spaces
            value = value.strip()
            if attr in [a.lower().replace(" ", "_") for a in attributes]:  # Adjust the checking mechanism
                results[attr] = value

    return results

def get_ifsc_code(result, bank_name):
    try:
        # Define regular expression pattern to get ifsc code
        check1 = re.compile(r"(?i)\bIFSC\s*:?\s*\b[A-Z]{4}0[A-Z0-9]{6}\b")
        check2 = re.compile(r"(?i)\bIFSC Code\s*:?\s*\b[A-Z]{4}0[A-Z0-9]{6}\b")
        check3 = re.compile(r"(?i)\bIFS Code\s*:?\s*\b[A-Z]{4}0[A-Z0-9]{6}\b")
        check4 = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")
        match = check1.search(result.content, re.DOTALL)
        if match:
            return match.group()[-11:]
        match = check2.search(result.content, re.DOTALL)
        if match:
            return match.group()[-11:]
        match = check3.search(result.content, re.DOTALL)
        if match:
            return match.group()[-11:]
        match = check4.search(result.content)
        if match and bank_name is not None:
            if "axis" in bank_name and match.group().startswith("UTIB"):
                return match.group()
            elif "bank of maharashtra" in bank_name and match.group().startswith(
                "MAHB"
            ):
                return match.group()
            elif "indusind" in bank_name and match.group().startswith("INDB"):
                return match.group()
            elif "sbi" in bank_name and match.group().startswith("SBIN"):
                return match.group()
            elif "punjab national bank" in bank_name and match.group().startswith(
                "PUNB"
            ):
                return match.group()
            elif match.group()[1].lower() == bank_name[1].lower():
                return match.group()
        elif match and bank_name is None:
            return match.group()
        return None
    except:
        return None
    
def bse_extract_all(df, result, source_pdf_bytes, req_id, content_type="application/pdf"):

    
    text, client = get_personal_details_from_openai(source_pdf_bytes, req_id, content_type)
    personal_details = extract_information(text, client)

    bse_extracted_fields = {}
    try:
        try:
            bse_extracted_fields["accountholder_name"] = personal_details['account_name']
        except:
            bse_extracted_fields["accountholder_name"] = None
        try:
            bse_extracted_fields["account_number"] = personal_details['account_no']
        except:
            bse_extracted_fields["account_number"] = None
        try:
            bse_extracted_fields["bank_name"] = personal_details['bank_name']
        except:
            bse_extracted_fields["bank_name"] = None
        try:
            bse_extracted_fields["customer_address"] = personal_details['account_address']
        except:
            bse_extracted_fields["customer_address"] = None
    except:
        bse_extracted_fields["accountholder_name"] = None #accountholders name
        bse_extracted_fields["account_number"] = None
        bse_extracted_fields["bank_name"] = None
        bse_extracted_fields["customer_address"] = None
    bse_extracted_fields["statement_period"] = get_year_month_days(df, result)
    bank_name = bse_extracted_fields["bank_name"]
    bse_extracted_fields["ifsc_code"] = get_ifsc_code(result=result, bank_name=bank_name)
    return bse_extracted_fields

def bse_app_extract_all_json(df, result, source_pdf_bytes, req_id, content_type="application/pdf"):
    """
    The extracted fields with the None type are specefically for the json format.
    """
    temp_date_str = get_year_month_days(df,result)
    temp_date_str = temp_date_str.replace('From', '')
    start_date, end_date = [pd.to_datetime(x.strip()) for x in temp_date_str.split('to')]
    
    text, client = get_personal_details_from_openai(source_pdf_bytes, req_id, content_type)
    personal_details = extract_information(text, client)

    bse_extracted_fields = {}
    try:
        try:
            bse_extracted_fields["Account Holder's Name"] = personal_details['account_name']
        except:
            bse_extracted_fields["Account Holder's Name"] = None
        try:
            bse_extracted_fields["Account Number"] = personal_details['account_no']
        except:
            bse_extracted_fields["Account Number"] = None
        try:
            bse_extracted_fields["Bank Name"] = personal_details['bank_name']
        except:
            bse_extracted_fields["Bank Name"] = None
    except:
        bse_extracted_fields["Account Holder's Name"] = None #accountholders name
        bse_extracted_fields["Account Number"] = None
        bse_extracted_fields["Bank Name"] = None
        
    bank_name = bse_extracted_fields["Bank Name"]
    bse_extracted_fields["ifsCode"] = get_ifsc_code(result=result, bank_name=bank_name)
    bse_extracted_fields["Statement Start"] = start_date.strftime(format="%d %b %Y")
    bse_extracted_fields["Statement End"] = end_date.strftime(format="%d %b %Y")

    logger.info("Basic bank details extracted successfully")
    return bse_extracted_fields