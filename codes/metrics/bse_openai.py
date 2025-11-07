import openai
import pandas as pd
import re
from dateparser import parse
from datetime import datetime
from dateutil.relativedelta import relativedelta
from loguru import logger

import utils.config as config
import data_standardization.date_handler as date_handler
import data_standardization.period_split as period_split

def check_if_year_in_start_date(start_date):
    # Function to check if the year is present in the start date
    year_in_date_flag = True

    if (((parse(start_date, settings={'REQUIRE_PARTS': ['year', 'month'], 'DATE_ORDER': 'DMY'}) == None) #passes if no year in date DMY
    and (parse(start_date, settings={'REQUIRE_PARTS': ['day', 'month'], 'DATE_ORDER': 'YMD'}) == None)) #passes if no day in date YMD
    and (not start_date.isdigit())): #added condition because dates without spaces eg-'20231124' return False even when they have year present
        year_in_date_flag = False
    else:
        pass #flag stays True

    #Double checks using has_year function
    if year_in_date_flag:
        year_in_date_flag = date_handler.has_year(start_date)
    return year_in_date_flag

def extract_statement_period(result, table_no):
    # Saving the OCR results before the table starts into a string, so regex can be used on that string to
    # avoid unintended matches from the table

    result_before_table = ""
    break_value = 0

    for x in result['analyzeResult']['content'].split("\n"):
        result_before_table += x + " "
        # if x == result['analyzeResult']['tables'][table_no]['cells'][0]['content']:
        #     break_value += 1
        # elif x == result['analyzeResult']['tables'][table_no]['cells'][1]['content']:
        #     break_value += 1
        # if break_value == 2:
        #     break
    # print(f"result_before_table: {result_before_table}")

    # check0 is for this and other similar formats - 3 February 2024 to 2 March 2024
    # check1 is for this and other similar formats - 29-01-2015 To : 29-01-2015
    # check2 is for this and other similar formats - 1 Jan 2021 to 8 Sep 2021
    # check3 is for this and other similar fomrats - December 21, 2020 - December 21, 2021

    check0 = re.compile(r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\s+(?:to|and|–|-|:)\s+\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b", re.I)
    check1 = re.compile(r"\d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+ (to|and|-|:| )+ \d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+", re.I,)
    check2 = re.compile(r"\d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+ (to|and|-|:| |\| to date :) \d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+", re.I,)
    check3 = re.compile(r"[a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+ (to|and|-|:| ) [a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+", re.I,)
    check4 = re.compile(r"\d{1,2} [a-zA-Z]{3,9} ?- ?\d{1,2} [a-zA-Z]{3,9} \d{4}", re.I)
    check5 = re.compile(r"\d{1,2}-[A-Z]{3}-\d{2}\s*(to|and|-|:|To:)\s*\d{1,2}-[A-Z]{3}-\d{2}", re.I)

    all_checks = [check0, check1, check2, check3, check4, check5]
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

        start_date = date_handler.parse_dates(start_date)
        end_date = date_handler.parse_dates(end_date)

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

def extract_statement_period_from_first_page(text):
    try:
        # Regex patterns for different statement formats
        check0 = re.compile(r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\s+(?:to|and|–|-|:)\s+\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b", re.I)
        check1 = re.compile(r"\d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+ (to|and|-|:| )+ \d+(\.| |-|/|,)\d+(\.| |-|/|,)\d+", re.I)
        check2 = re.compile(r"\d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+ (to|and|-|:| |\| to date :) \d+(\.| |-|/|,)[a-z]+(\.| |-|/|,)\d+", re.I)
        check3 = re.compile(r"[a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+ (to|and|-|:| ) [a-z]+(\.| |-|/|,)\d+(\.| |-|/|,| )+\d+", re.I)
        check4 = re.compile(r"\d{1,2} [a-zA-Z]{3,9} ?- ?\d{1,2} [a-zA-Z]{3,9} \d{4}", re.I)
        check5 = re.compile(r"\d{1,2}-[A-Z]{3}-\d{2}\s*(to|and|-|:|To:)\s*\d{1,2}-[A-Z]{3}-\d{2}", re.I)
        check6 = re.compile(r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+(?:to|and|-|–)\s+\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b", re.I)

        all_checks = [check0, check1, check2, check3, check4, check5, check6]

        for check in all_checks:
            found = check.search(text)
            if not found:
                continue
            # print(f"found: {found}")
            matched_text = found.group(0)

            out = period_split.normalize_period(matched_text)
            start_date = out["start_raw"]
            end_date = out["end_raw"]

            print(f"start_date: {start_date}")
            print(f"end_date: {end_date}")

            # Detect if year is present in start date
            try:
                year_in_date_flag = check_if_year_in_start_date(start_date)
            except Exception:
                year_in_date_flag = False
            # print("year_in_date_flag:", year_in_date_flag)

            if not year_in_date_flag:
                end_date_obj = None

                # ➤ Parse end date with fallback formats
                for fmt in ("%d %B %Y", "%d %b %Y"):
                    try:
                        end_date_obj = datetime.strptime(end_date, fmt)
                        break
                    except ValueError:
                        pass

                if end_date_obj is None:
                    continue  # If still not parsed skip to next regex

                # ➤ Append assumed year to start date
                start_try = None
                for fmt in ("%d %B %Y", "%d %b %Y"):
                    try:
                        start_try = datetime.strptime(f"{start_date} {end_date_obj.year}", fmt)
                        break
                    except ValueError:
                        pass

                if start_try is None:
                    continue

                corrected_year = end_date_obj.year - 1 if start_try > end_date_obj else end_date_obj.year
                start_date = f"{start_date} {corrected_year}"

            # Final conversion using your standard date handler
            start_date = date_handler.parse_dates(start_date)
            # print("parsed start_date:", start_date)
            end_date = date_handler.parse_dates(end_date)
            return start_date, end_date

        return None, None

    except Exception as e:
        print(f"[ERROR] extract_statement_period(): {str(e)}")
        return None, None

def find_start_date_manually(series):
    try:
        test_series = series.copy()
        converted_dates = pd.to_datetime(test_series, errors='coerce')
        valid_mask = converted_dates.notna()
        valid_indices = series.index[valid_mask]
        first_valid_idx = valid_indices[0]
        last_valid_idx = valid_indices[-1]

        start_date = series.loc[first_valid_idx]
        end_date = series.loc[last_valid_idx]
        start_date = date_handler.parse_dates(start_date)
        end_date = date_handler.parse_dates(end_date)

        start_date = start_date - relativedelta(days=1) #necessary for statements without year in date
        end_date = end_date - relativedelta(days=1) #necessary for statements without year in date


        return start_date if start_date < end_date else end_date
    except:
        return None


def get_year_month_days(df, result):
    try:
        # Commented out finding statement period by regex because it was not working for page ranges in requests
        # start_date, end_date = extract_statement_period(result, 0)

        #Conditions for when multiple statements are merged, so period from first page cannot capture true period
        # if df.date.min() < start_date:
        start_date = df.date.min().date()
        # if df.date.max() > end_date:
        end_date = df.date.max().date()

        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)  # + pd.Timedelta('1 day')
    except Exception as e:
        logger.warning("Could not extract statement period by regex, reverting to calculating from df,",e,)
        start_date = df.date.min()
        end_date = df.date.max()  # + pd.Timedelta('1 day')
    return ("From " + start_date.strftime(format="%d %b %Y") + " to " + end_date.strftime(format="%d %b %Y"))


def get_personal_details_from_openai(result):
    read_results = result['analyzeResult']['pages']
    text = ' '.join([x['content'] for x in read_results[0]['lines']])
    return text

def extract_information1(text):
    prompt = "Extract the following information from the text. If a specific piece of information is not present, leave that attribute blank:\n"

    attributes = [
        "Bank Name",
        "Account No",
#         "Period",
        "Account Name",
        "Account Address",
        "Overdraft Limit"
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
        elif attribute == "Overdraft Limit":
                prompt += f"- {attribute}: Extract the overdraft limit amount only if the statement explicitly mentions 'Overdraft Limit', 'OD Limit', or 'O/D Limit'. Do not infer from similar terms like 'Credit Limit' or 'Cash Limit'. Output only the numeric value without symbols or commas, and output 0 if not present:\n"

    # Add the text to be analyzed to the prompt
    prompt += f"\n{text}"

    # Make a single API call
    response = openai.Completion.create(
        engine="model_002",
        prompt=prompt,
        temperature=0,
        max_tokens=120,  # Adjust based on need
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

def extract_bank_name(result):
    text = get_personal_details_from_openai(result)
    print("text for bank name extraction:", text)

    if "AccountScore" in text or "Account Score" in text:
        return {"bank_name": "AccountScore"}

    prompt = "Extract the following information from the text. If a specific piece of information is not present, leave that attribute blank:\n"

    # Global statement-reading rules to boost accuracy (kept in same prompt string)
    prompt += (
        "- Read only the statement header/summary blocks that appear BEFORE the transaction table.\n"
        "- Consider the transaction area to start when you see headers like: 'Transactions', 'Transaction Details', "
        "'Statement of Transactions', or a row with columns such as 'Date  Description/Narration  Debit  Credit  Balance'. "
        "Ignore all lines after that for extraction.\n"
        "- Prefer values that appear near labels like 'Account number/Account No/A/c No' and 'Sort code' when present.\n"
    )

    prompt += (
        f"- Bank Name: Include the full legal bank name from the header/summary (e.g., words like 'BANK', 'BANKING', 'BANKING CORPORATION', 'PLC', 'LIMITED'). "
        f"Do not take names from transaction rows, merchant/payee names, or branch names. "
        f"If multiple bank-like names appear, choose the one that appears as the publisher of the statement (often near the logo). "
        f"If a specific piece of information is not present, leave that attribute blank:\n"
    )

    # Force deterministic parsing by the model
    prompt += (
        "\nReturn exactly this line (no extra text):\n"
        "Bank Name: <value or empty>\n"
    )

    # Finally append the text to be analyzed:
    prompt += f"\n{text}\n"
 
    # Make a single API call
    response = openai.Completion.create(
        engine="model_002",
        prompt=prompt,
        temperature=0,
        max_tokens=120,  # Adjust based on need
        n=1,
        top_p=1,
        seed=42
    )
    extracted_info = response.choices[0].text.strip()

    # Process the extracted_info
    # Assuming each attribute is returned in a new line in the format 'Attribute: Value'

    try:
        results = {}
        parts = extracted_info.split(':')
        if len(parts) == 2:
            attr, value = parts
            value = value.strip()
            results["bank_name"] = value
        return results
    except:
        return {"bank_name": ""}

def extract_information(text):
    prompt = "Extract the following information from the text. If a specific piece of information is not present, leave that attribute blank:\n"

    attributes = [
        "Bank Name",
        "Account No",
        # "Period",
        "Account Name",
        "Account Address",
        "Overdraft Limit"
    ]

    # Global statement-reading rules to boost accuracy (kept in same prompt string)
    prompt += (
        "- Read only the statement header/summary blocks that appear BEFORE the transaction table.\n"
        "- Consider the transaction area to start when you see headers like: 'Transactions', 'Transaction Details', "
        "'Statement of Transactions', or a row with columns such as 'Date  Description/Narration  Debit  Credit  Balance'. "
        "Ignore all lines after that for extraction.\n"
        "- Prefer values that appear near labels like 'Account number/Account No/A/c No' and 'Sort code' when present.\n"
    )

    for attribute in attributes:
        if attribute == "Bank Name":
            prompt += (
                f"- {attribute}: Include the full legal bank name from the header/summary (e.g., words like 'BANK', 'BANKING', 'BANKING CORPORATION', 'PLC', 'LIMITED'). "
                f"Do not take names from transaction rows, merchant/payee names, or branch names. "
                f"If multiple bank-like names appear, choose the one that appears as the publisher of the statement (often near the logo). "
                f"If a specific piece of information is not present, leave that attribute blank:\n"
            )
        elif attribute == "Account No":
            prompt += (
                f"- {attribute}: Extract the customer's own account number from the header/summary only. "
                f"Do not include numbers from transaction details. Ignore IFSC, MICR, CIF/Customer ID, phone, PAN, Aadhaar, cheque/reference/UPI IDs. "
                f"Prefer the first valid 9–19 digit sequence (spaces/dashes allowed) appearing before the transaction table. "
                f"If only a masked number is present (e.g., 'XXXX1234') and no full number exists, return the masked one. "
                f"If a specific piece of information is not present, leave that attribute blank\n"
            )
        # elif attribute == "Period":
        #     prompt += (
        #         f"- {attribute}: Look for the time period in 'month year' format from header/summary only "
        #         f"(e.g., 'Statement date/period', 'From–To'), do not include periods from transaction details. "
        #         f"If a specific piece of information is not present, leave that attribute blank:\n"
        #     )
        elif attribute == "Account Name":
            # ★ Hardened rule-set to maximize capture across formats/countries
            prompt += (
                f"- {attribute}: Extract the account holder's name from the header/summary. "
                f"Accept both personal names (e.g., 'Rahul Kumar') and entity names (e.g., 'ABC Traders Pvt Ltd', 'CLUB XS LEISURE LIMITED'). "
                f"Prefer the line that is (a) within the top header block, or (b) within 6 lines above/below the 'Account number/Account No/A/c No' or 'Sort code' labels. "
                f"Valid labels to look around (case-insensitive): 'Account Name', 'Customer Name', 'Account Holder', 'Name of Account Holder', 'Entity Name', 'Proprietor', 'Customer name of staff A/C'. "
                f"Strong entity cues include legal suffixes like 'Ltd', 'Limited', 'LLP', 'Inc', 'LLC', 'GmbH', 'SARL', 'PLC', 'BV', 'Pvt Ltd'. "
                f"EXCLUDE the bank's own name/logo, product headers (e.g., 'M ACCOUNT BUSINESS'), branch names, and any names that appear in transaction rows (beneficiary/payee like 'UPI To/From', 'NEFT/IMPS', 'Stripe', 'Epos Now'). "
                f"EXCLUDE address lines (contain road/street/area/city/postcode patterns like 'Road', 'Street', 'Rd', 'Ave', 'Sector', pin/postcode). "
                f"If multiple candidates exist, choose the earliest valid one in the header or the one closest to the account number/sort code block. "
                f"Do not infer or guess. If a specific piece of information is not present, leave that attribute blank: \n"
            )
        elif attribute == "Account Address":
            prompt += (
                f"- {attribute}: Extract the address associated with the customer's account from the header/summary. "
                f"Do not include return/branch addresses or addresses inside transaction descriptions. "
                f"Flatten multi-line addresses into one line separated by a single space. "
                f"Do not include periods from transaction details. If a specific piece of information is not present, leave that attribute blank:\n"
            )
        elif attribute == "Overdraft Limit":
            prompt += (
                f"- {attribute}: Extract only if the header/summary explicitly mentions 'Overdraft Limit', 'OD Limit', or 'O/D Limit'. "
                f"Do not infer from 'Credit Limit' or 'Cash Limit'. Output only the numeric value without symbols or commas; output 0 if not present:\n"
            )

    # Force deterministic parsing by the model
    prompt += (
        "\nReturn exactly these 5 lines in this order (no extra text):\n"
        "Bank Name: <value or empty>\n"
        "Account No: <value or empty>\n"
        "Account Name: <value or empty>\n"
        "Account Address: <value or empty>\n"
        "Overdraft Limit: <integer or 0>\n"
    )

    # Finally append the text to be analyzed:
    prompt += f"\n{text}\n"
 
    # Make a single API call
    response = openai.Completion.create(
        engine="model_002",
        prompt=prompt,
        temperature=0,
        max_tokens=120,  # Adjust based on need
        n=1,
        top_p=1,
        seed=42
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

    
def bse_extract_all(df, result):
    text = get_personal_details_from_openai(result)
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
        try:
            bse_extracted_fields["overdraft_limit"] = personal_details['overdraft_limit']
        except:
            bse_extracted_fields["overdraft_limit"] = None
    except:
        bse_extracted_fields["accountholder_name"] = None #accountholders name
        bse_extracted_fields["account_number"] = None
        bse_extracted_fields["bank_name"] = None
        bse_extracted_fields["customer_address"] = None
        bse_extracted_fields["overdraft_limit"] = None
    bse_extracted_fields["statement_period"] = get_year_month_days(df, result)
    return bse_extracted_fields

def bse_app_extract_all_json(df, result):
    """
    The extracted fields with the None type are specefically for the json format.
    """
    temp_date_str = get_year_month_days(df,result)
    temp_date_str = temp_date_str.replace('From', '')
    start_date, end_date = [pd.to_datetime(x.strip()) for x in temp_date_str.split('to')]
    
    text = get_personal_details_from_openai(result)
    personal_details = extract_information(text)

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
        try:
            bse_extracted_fields["Overdraft Limit"] = personal_details['overdraft_limit']
        except:
            bse_extracted_fields["Overdraft Limit"] = None
    except:
        bse_extracted_fields["Account Holder's Name"] = None #accountholders name
        bse_extracted_fields["Account Number"] = None
        bse_extracted_fields["Bank Name"] = None
        bse_extracted_fields["Overdraft Limit"] = None
        
    bse_extracted_fields["Statement Start"] = start_date.strftime(format="%d %b %Y")
    bse_extracted_fields["Statement End"] = end_date.strftime(format="%d %b %Y")

    if bse_extracted_fields["Overdraft Limit"]:
        bse_extracted_fields["Overdraft Limit"] = float(re.sub(r"[^\d.]", "",bse_extracted_fields["Overdraft Limit"]))
    # logger.info("Basic bank details extracted successfully")
    return bse_extracted_fields

def bse_app_extract_all_json_cumulative(df, basic_info):
    """
    The extracted fields with the None type are specefically for the json format.
    """
    start_date = df.date.min().date().strftime(format="%d %b %Y")
    end_date = df.date.max().date().strftime(format="%d %b %Y")

    bse_extracted_fields = {}
    try:
        bse_extracted_fields["Account Holder's Name"] = basic_info["Account Holder's Name"]
    except:
        bse_extracted_fields["Account Holder's Name"] = None
    try:
        bse_extracted_fields["Account Number"] = basic_info["Account Number"]
    except:
        bse_extracted_fields["Account Number"] = None
    try:
        bse_extracted_fields["Bank Name"] = basic_info["Bank Name"]
    except:
        bse_extracted_fields["Bank Name"] = None
    try:
        bse_extracted_fields["Overdraft Limit"] = basic_info["Overdraft Limit"]
    except:
        bse_extracted_fields["Overdraft Limit"] = None

    bse_extracted_fields["Statement Start"] = start_date
    bse_extracted_fields["Statement End"] = end_date

    # logger.info("Basic bank details for cumulative response extracted successfully")
    return bse_extracted_fields