import re
from datetime import datetime
import metrics.bse_openai as bse_openai
import data_standardization.date_handler as date_handler
import data_standardization.period_split as period_split

def extract_statement_period(text):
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
            print(f"found: {found}")
            matched_text = found.group(0)

            # period_midpoint_match = re.search(r"\b(to|and|–|-|:)\b", matched_text, re.I)
            # if not period_midpoint_match:
            #     continue

            # period_midpoint = period_midpoint_match.group(0)
            # # period_midpoint = re.search(r"(to|and| - |:|–)", found.group(0), re.I).group(0)
            # # start_date, end_date = found[0].split(period_midpoint)

            # parts = re.split(rf"\b{re.escape(period_midpoint)}\b", matched_text, maxsplit=1)
            # # parts = re.split(period_midpoint, found.group(0), maxsplit=1)
            # if len(parts) != 2:
            #     continue

            # # start_date = parts[0].strip()
            # # end_date = parts[1].strip()
            # start_date, end_date = [p.strip() for p in parts]

            out = period_split.normalize_period(matched_text)
            start_date = out["start_raw"]
            end_date = out["end_raw"]

            print(f"start_date: {start_date}")
            print(f"end_date: {end_date}")

            # Detect if year is present in start date
            try:
                year_in_date_flag = bse_openai.check_if_year_in_start_date(start_date)
            except Exception:
                year_in_date_flag = False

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
            end_date = date_handler.parse_dates(end_date)

            if isinstance(start_date, str) or isinstance(end_date, str):
                continue

            return f"From {start_date.strftime('%d %b %Y')} to {end_date.strftime('%d %b %Y')}"

        return ""

    except Exception as e:
        print(f"[ERROR] extract_statement_period(): {str(e)}")
        return ""

def extract_overdraft_limit(text):
    """
    Extract overdraft limit value as float from text.
    - Supports variations like: overdraft limit, arranged overdraft limit, OD limit, etc.
    - Cleans values like '20,000.00' and converts to float.
    - Returns None if no valid number found or conversion fails.
    """

    # Normalize common OCR typos: 'Lim it' → 'Limit'
    cleaned_text = re.sub(r"\b[Ll]im\s*it\b", "Limit", text)

    # List of all possible keyword variations (extendable)
    keywords = [
        r"arranged\s*overdraft\s*limit",
        r"overdraft\s*limit",
        r"overdraft",
        r"\bod\s*limit",
        r"o\/d\s*limit",
        r"o\s*\/\s*d\s*limit",
        r"arranged\s*od\s*limit"
    ]

    # Loop over each keyword, try extracting the number after it
    for keyword in keywords:
        pattern = re.compile(
            rf"{keyword}[^0-9]*([\d,]+\.\d{{2}}|\d{{1,3}}(?:,\d{{3}})+)", 
            re.IGNORECASE
        )
        match = pattern.search(cleaned_text)

        if match:
            number_str = match.group(1).strip()  # e.g., '20,000.00'
            try:
                # Remove commas and convert to float
                number_float = float(number_str.replace(",", ""))
                return number_float
            except ValueError:
                return 0.0  # If conversion fails

    return 0.0  # If no number found

def get_date_ranges(result):
    pages = result["analyzeResult"]["pages"]
    date_ranges = {}
    for page in pages:
        lines = page["lines"]
        text = ""
        for line in lines:
            # print("line content:", line["content"].strip())
            if "Rates effective from" in line["content"].strip() or "Rate effective from" in line["content"].strip() or "within ten working days from" in line["content"].strip():
                continue
            text += line["content"] + " "
        
        # print(text)
        extracted_period = extract_statement_period(text)
        overdraft_limit = extract_overdraft_limit(text)
        # print("Extracted Period:", extracted_period)
        # print("Overdraft Limit:", overdraft_limit)

        if extracted_period:
            if extracted_period not in date_ranges or overdraft_limit != 0.0:
                date_ranges[extracted_period] = overdraft_limit
        print("="*50)
    return date_ranges