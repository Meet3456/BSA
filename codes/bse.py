import json
import openai
import os
import pandas as pd
import re
import time
from loguru import logger
from pdf2image import convert_from_bytes
from requests import get, post

import config
import standardizer
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.ai.formrecognizer._models import AnalyzeResult
from typing import Dict, Any, Optional, Tuple, Union, List
from datetime import date

def extract_statement_period(result: AnalyzeResult, table_no: int) -> Tuple[Optional[date], Optional[date]]:
    # Saving the OCR results before the table starts into a string, so regex can be used on that string to
    # avoid unintended matches from the table

    result_before_table = ""
    break_value = 0

    for x in result.content.split("\n"):
        result_before_table += x + " "
        if x == result.tables[table_no].cells[0].content:
            break_value += 1
        elif x == result.tables[table_no].cells[1].content:
            break_value += 1
        if break_value == 2:
            break

    # check1 is for this and other similar formats - 29-01-2015 To : 29-01-2015
    # check2 is for this and other similar formats - 1 Jan 2021 to 8 Sep 2021
    # check3 is for this and other similar fomrats - December 21, 2020 - December 21, 2021

    check1 = re.compile(r"\d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+ (to|and|-|:| )+ \d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+", re.I,)
    check2 = re.compile(r"\d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+ (to|and|-|:| |\| to date :) \d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+", re.I,)
    check3 = re.compile(r"[a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+ (to|and|-|:| ) [a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+", re.I,)

    all_checks = [check1, check2, check3]
    for check in all_checks:
        found = check.search(result_before_table)
        if found is None:
            continue
        period_midpoint = found[
            3
        ]  # period_midpoint is characters such as 'to', 'and', '-', etc.
        start_date, end_date = found[0].split(period_midpoint)

        start_date = standardizer.parse_dates(start_date)
        end_date = standardizer.parse_dates(end_date)
        return start_date, end_date

    # recursively calls itself with increment in 'table_no' so that the string 'result_before_table' can be extended to all
    # text before the next occurrence of a table. Useful when a statement has multiple tables such as kotak monthly
    start_date, end_date = None, None
    if (start_date is None) and (end_date is None):
        start_date, end_date = extract_statement_period(result, table_no + 1)
    return start_date, end_date


def get_year_month_days(df: pd.DataFrame, result: AnalyzeResult) -> str:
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


# def get_account_number(df, result):
#     check1 = re.compile(r"((A/C(Number|No|#)*)|Account (Number|No|#))( |\.|:)*\d{9,20}")
#     check2 = re.compile(r"((A/C(Number|No|#)*)|Account (Number|No|#))( |\.|:)*.*?\d{9,20}")
#     check3 = re.compile(r"\d{9,20}")
#     check4 = re.compile(r"Savings A/c X{6,}\d{4}") #to prevent current a/c no. being read instead of savings
#     check5 = re.compile(r"X{6,}\d{4}") #masked account num, eg-XXXXXXXX1860

#     content = "".join(result.content.split("\n"))
#     first_row_particulars = df.iloc[0].particulars
#     content = content.split(first_row_particulars)[0] #taking only the characters before transaction table to search
    
#     found = check1.search(content)
#     if found is None:
#         found = check2.search(content)
#     if found is not None:
#         account_num = check3.search(found[0])
#     else:
#         found_masked_long = check4.search(content)
#         if found_masked_long is None:
#             account_num = check5.search(content)
#         elif found_masked_long is not None:
#             account_num = check5.search(found_masked_long[0])
#         else:
#             logger.warning("Could not extract account number. Returning the first number found between 9 and 20 digits")
#             print("Warning: Could not extract account number. Returning the first number found between 9 and 20 digits.",flush=True,)
#             account_num = check3.search(content)
#     try:
#         return account_num[0]
#     except:
#         return None


def get_first_page(source_pdf_bytes: Union[bytes, str]) -> None:
    if type(source_pdf_bytes) == str:  # For running in Jupyter
        with open(source_pdf_bytes, "rb") as file:
            source_pdf_bytes = file.read()

    page1 = convert_from_bytes(source_pdf_bytes)[0]
    page1.save("page1.pdf")


def azure_ocr_old(page1_pdf: str, content_type: str = "application/pdf") -> Tuple[List[Any], List[Any]]:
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
    return (resp_json["analyzeResult"]["readResults"], resp_json["analyzeResult"]["pageResults"])


# def get_bank_name(source_pdf_bytes, content_type="application/pdf"):
#     get_first_page(source_pdf_bytes)
#     read_results, doc_results = azure_ocr_old("page1.pdf", content_type)
#     os.remove("page1.pdf")
#     break_value = 0
#     for line in read_results[0]["lines"]:
#         for name in config.bank_names:
#             if name in line["text"].lower():
#                 return name
#         if "bank" in line["text"].lower():
#             for name in config.bank_names:
#                 if name in line["text"].lower():
#                     return name
#         try:
#             if line["text"] == doc_results[0]["tables"][0]["cells"][0]["text"]:
#                 break_value += 1
#             elif line["text"] == doc_results[0]["tables"][0]["cells"][1]["text"]:
#                 break_value += 1
#             if break_value == 2:
#                 return None
#         except:
#             return None
#     return None


# def get_accountholder_name(bank_name, result):
#     if bank_name == "indusind":
#         return result.content.split("\n")[3]
#     elif bank_name == "citibank":
#         return result.pages[0].lines[0].content

#     check1 = re.compile(r"(^MRS|^MS|^MR)(\.| |:|-)*(.*)", re.I)
#     check2 = re.compile(r"(Name of Customer|Name|NAME)([ :-]*)([a-zA-Z ]*)")
#     next_line_prefix_flag = False  # for cases where prefix (Mr, Ms) is in one line and the name in the next line
#     next_line_name_flag = False  # for cases where 'Name' is in a line, and the actual name in the next line
#     negation_list = ["Branch", "Nominee"]

#     for element in result.content.split("\n"):
#         if next_line_prefix_flag:
#             if any(x.isdigit() for x in element):
#                 continue
#             return element.strip(". ")
#         found = check1.search(element)
#         if found is not None:
#             if found[3] == "" or found[3] is None:
#                 next_line_prefix_flag = True
#             else:
#                 return found[3].strip(". ")

#         found2 = check2.search(element)
#         if next_line_name_flag:
#             if any(x.isdigit() for x in element):
#                 continue
#             return element.strip(".:- ")
#         if found2 is not None:
#             if (
#                 len([x for x in element.split() if x in negation_list]) > 0
#             ):  # checks if words in 'element' are in negation list
#                 continue
#             if found2[3] == "":
#                 next_line_name_flag = True
#             else:
#                 return found2[3].strip(".:- ")

#     if bank_name == "icici bank":
#         name = result.pages[0].lines[2].content
#         if "account" in name.lower():
#             name = result.pages[0].lines[3].content.split("-")[-1].strip()
#         return name

#     elif bank_name == "axis bank":
#         name = result.pages[0].lines[0].content
#         if name == "AXIS BANK":
#             name = result.pages[0].lines[1].content
#         if "statement between" in name.lower():
#             name = result.pages[0].lines[3].content
#         return name

#     elif bank_name == "kotak mahindra bank":
#         name = result.pages[0].lines[1].content
#         if name.lower() in ("kotak", "kotak mahindra bank"):
#             name = result.pages[0].lines[3].content
#         if "account" in name.lower():
#             name = result.pages[0].lines[4].content
#         return name

#     else:
#         return None


def get_ifsc_code(result: AnalyzeResult, bank_name: Optional[str]) -> Optional[str]:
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


def get_joint_holders(result: AnalyzeResult) -> Optional[str]:
    try:
        joint_account_holder_regex = re.compile(
            r"(?i)(j[.]?t[.]?|joint) (holder?s?\s*:?\s*-?\s*)(.*)"
        )
        match = joint_account_holder_regex.search(result.content)
        if match:
            pattern = "^[a-zA-Z\s]+$"
            if re.match(pattern, match.group(3)):
                return match.group(3)
            else:
                return None
        return None
    except:
        return None


# def get_customer_address(result, name):
#     try:
#         check1 = r"(?i)(S/O |W/O |C/O )(.+?\d{6}\b)"
#         check2 = r"(?i)^(Customer )?Address(\sof Customer)?:?\s+(.+?)\s+(\d{6})\b"
#         check3 = rf"(?i)({re.escape(name)})(\s+(.+?)\s+\b(\d{{6}})+(.+?)\s+(INDIA)?)"
#         match = re.search(check1, result.content, re.DOTALL)
#         if match:
#             return ",".join(match.group().split("\n"))
#         match = re.search(check2, result.content, re.DOTALL)
#         if match:
#             return ",".join(match.group(3).split("\n"))
#         match = re.search(check3, result.content, re.DOTALL)
#         if match:
#             address = ",".join(match.group(2).split("\n"))
#             return address[1:]
#         else:
#             logger.warning("Could not extract account customer address. Returning None")
#             return None
#     except:
#         return None


def extract_information(text: str) -> Dict[str, str]:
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

    # Make a single API call
    response = openai.Completion.create(
        engine="model_002",
        prompt=prompt,
        temperature=0,
        max_tokens=100,  # Adjust based on need
        n=1,
        top_p=1,
    )
    extracted_info = response.choices[0].text.strip()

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


def get_personal_details_from_openai(source_pdf_bytes: Union[str, bytes], content_type: str = "application/pdf") -> str:

    openai.api_key = config.openapi_key
    openai.api_base = "https://arya-openai.openai.azure.com/"
    openai.api_type = "azure"
    # openai.api_version = "2022-12-01"
    openai.api_version = "2024-02-01"
    # deployment_name = "model_001"

    get_first_page(source_pdf_bytes)
    read_results, doc_results = azure_ocr_old("page1.pdf", content_type)
    os.remove("page1.pdf")
    text = ' '.join([x['text'] for x in read_results[0]['lines']])

    return text


def bse_extract_all(df: pd.DataFrame, result: AnalyzeResult, source_pdf_bytes: Union[bytes, str], content_type : str="application/pdf")-> Dict[str, Any]:

    
    text = get_personal_details_from_openai(source_pdf_bytes, content_type)
    personal_details = extract_information(text)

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
    bse_extracted_fields["joint_holders"] = get_joint_holders(result=result)
    return bse_extracted_fields


def bse_extract_all_json(df: pd.DataFrame, result: AnalyzeResult, source_pdf_bytes: Union[bytes, str], content_type : str="application/pdf")-> Dict[str, Any]:
    """
    The extracted fields with the None type are specefically for the json format.
    """
    temp_date_str = get_year_month_days(df,result)
    temp_date_str = temp_date_str.replace('From', '')
    start_date, end_date = [pd.to_datetime(x.strip()) for x in temp_date_str.split('to')]
    
    text = get_personal_details_from_openai(source_pdf_bytes, content_type)
    personal_details = extract_information(text)

    bse_extracted_fields = {}
    try:
        try:
            bse_extracted_fields["accountHolder"] = personal_details['account_name']
        except:
            bse_extracted_fields["accountHolder"] = None
        try:
            bse_extracted_fields["accountNo"] = personal_details['account_no']
        except:
            bse_extracted_fields["accountNo"] = None
        try:
            bse_extracted_fields["accountDetailsForAccountListPage"] = personal_details['bank_name']
        except:
            bse_extracted_fields["accountDetailsForAccountListPage"] = None
        try:
            bse_extracted_fields["address"] = personal_details['account_address']
        except:
            bse_extracted_fields["address"] = None
    except:
        bse_extracted_fields["accountHolder"] = None #accountholders name
        bse_extracted_fields["accountNo"] = None
        bse_extracted_fields["accountDetailsForAccountListPage"] = None
        bse_extracted_fields["address"] = None
        
    bse_extracted_fields["accountLimit"] = None
    bse_extracted_fields["accountType"] = None
    acc_name = bse_extracted_fields["accountHolder"]
    bse_extracted_fields["availableCashLimit"] = None
    bse_extracted_fields["availableCreditLimit"] = None
    bse_extracted_fields["bank"] = bse_extracted_fields[
        "accountDetailsForAccountListPage"
    ]  # None
    bse_extracted_fields["bankAccountUID"] = None
    bse_extracted_fields["bankAddress"] = None
    bse_extracted_fields["bankCredentialCO"] = None
    bse_extracted_fields["bankTransactionList"] = None
    bse_extracted_fields["branchAddress"] = None
    bse_extracted_fields["cifNumber"] = None
    bse_extracted_fields["client"] = None
    bse_extracted_fields["creditCardNo"] = None
    bse_extracted_fields["creditLimit"] = None
    bse_extracted_fields["crnNo"] = None
    bse_extracted_fields["currentCashAdvance"] = None
    bse_extracted_fields["currentPurchaseCharges"] = None
    bse_extracted_fields["customer"] = None
    bse_extracted_fields["customerID"] = None
    bse_extracted_fields["customerPhoneNo"] = None
    bse_extracted_fields["dueDate"] = None
    bse_extracted_fields["email"] = None
    bse_extracted_fields["fromDate"] = start_date.strftime(format="%d %b %Y")
    bank_name = bse_extracted_fields["bank"]
    bse_extracted_fields["ifsCode"] = get_ifsc_code(result=result, bank_name=bank_name)
    bse_extracted_fields["isValidBankStatement"] = True
    bse_extracted_fields["jointHolderNameList"] = get_joint_holders(result=result)
    bse_extracted_fields["lastPaymentReceived"] = None
    bse_extracted_fields["micrCode"] = None
    bse_extracted_fields["minAmountDue"] = None
    bse_extracted_fields["openingBalance"] = None
    bse_extracted_fields["pan"] = None
    bse_extracted_fields["pointsEarned"] = None
    bse_extracted_fields["prevBalance"] = None
    bse_extracted_fields["relationshipWithBank"] = None
    bse_extracted_fields["standardAccountHolderName"] = None
    bse_extracted_fields["toDate"] = end_date.strftime(format="%d %b %Y")
    bse_extracted_fields["totalAmountDue"] = None
    bse_extracted_fields["uploadBankStatementCO"] = None

    return bse_extracted_fields
