import re
import math
import pandas as pd
import traceback
from loguru import logger

def clean_amount(amount_str):
    """
    Standardizes messy OCR currency strings into a float.

    Handles:
      - "1,571,20 D"    -> -1571.20 (Comma as decimal + Debit flag)
      - "1,571 .20"     ->  1571.20 (Space before dot)
      - "1.219.49"      ->  1219.49 (Dot as thousands separator artifact)
      - "- €5 963.95"   -> -5963.95 (Leading minus + spaces)
      - "18,450.46 D"   -> -18450.46 (Debit suffix)
    """
    if not amount_str:
        return None

    # Normalize: strip whitespace, uppercase
    cleaned = amount_str.strip().upper()

    # --- Step A: Detect Polarity (Negative/Debit) ---
    is_negative = False

    # UPDATED REGEX: Added [\W]* at the end
    # This allows for trailing non-word characters (spaces, dots) after the D/DR
    # Matches: "2,786.14 D", "2,786.14 D ", "2,786.14 D."
    if re.search(r"[0-9\s]+(D|DR|OD|DEBIT|DB)[\W]*$", cleaned):
        is_negative = True

    # Check for leading minus sign
    if (
        cleaned.startswith("-") or "\u2212" in cleaned
    ):  # Handle standard and unicode minus
        is_negative = True

    # --- Step B: Remove Noise ---
    # Remove Currency Symbols, Letters, and common OCR noise (keep digits, dots, commas, minus)
    # We remove the D/DR markers we just detected so they don't interfere with parsing
    cleaned = re.sub(r"[A-Z£$€]", "", cleaned).strip()

    # Remove leading minus from string for pure number parsing (we stored the state in is_negative)
    cleaned = cleaned.replace("-", "").replace("\u2212", "").strip()

    # --- Step C: Fix Structural OCR Errors ---

    # 1. Fix space before/after dot/comma: "1, 234 . 56" -> "1,234.56"
    cleaned = re.sub(r"\s+(\.|,)", r"\1", cleaned)
    cleaned = re.sub(r"(\.|,)\s+", r"\1", cleaned)

    # 2. Fix space inside numbers: "5 974.62" -> "5974.62"
    #    (Only remove spaces that are surrounded by digits)
    cleaned = re.sub(r"(?<=\d)\s+(?=\d)", "", cleaned)

    # Remove trailing dots or commas that might be sentence punctuation (e.g., "700.15.")
    cleaned = cleaned.rstrip(".,")

    # --- Step D: Resolve Decimal Separator Ambiguity ---

    # Case: Comma as decimal (Common in Europe or OCR errors like "1,571,20")
    # Heuristic: If it ends with ",xx" (comma + 2 digits) and NO dots are present at the end
    if re.search(r",\d{2}$", cleaned) and not re.search(r"\.\d{2}$", cleaned):
        cleaned = re.sub(r",(\d{2})$", r".\1", cleaned)

    # Case: Multiple dots (OCR artifact "1.219.49") -> Remove all but the last dot
    if cleaned.count(".") > 1:
        parts = cleaned.split(".")
        cleaned = "".join(parts[:-1]) + "." + parts[-1]

    # Remove all remaining commas (they are now just thousands separators)
    cleaned = cleaned.replace(",", "")

    try:
        val = float(cleaned)
        return -val if is_negative else val
    except ValueError:
        return None

def extract_balances(result_ocr):
    """
    Iterates through OCR pages and extracts all Opening and Closing balances found.

    Args:
        result_ocr (dict): The OCR result containing pages and lines.

    Returns:
        tuple: (list_of_opening_balances, list_of_closing_balances)
    """
    opening_balances = []
    closing_balances = []

    try:
        pages = result_ocr.get("analyzeResult", {}).get("pages", [])

        # 1. Amount Regex (Strict):
        #    - Must contain at least one digit (\d).
        #    - Allows optional currency, negatives, spaces, and D/Dr suffixes.
        #    - Does NOT match empty space.
        #    - Matches: "£571.01", "1,571,20 D", "- €5 963.95"
        # amount_re = r"(?:[£$€\-]?\s*)(\d[\d.,\s]*(?:[D|d][R|r]?|[O|o][D|d]?)?)"
        amount_re = (
            r"(?:[£$€\-]?\s*)(\d(?!(?:st|nd|rd|th)\b)[\d.,\s]*(?:[D|d][R|r]?|[O|o][D|d]?)?)"
        )

        # 2. Date Regex (Flexible):
        #    - Matches numeric (01/05/2024) AND textual (1 July 2024) formats.
        #    - Matches: "01/05/2024", "1 Jul 2024", "30 November 2024", "12-31-24"
        date_re = (
            r"\d{1,2}(?:st|nd|rd|th)?[\s\/\-\.]+(?:[A-Za-z]{3,}|\d{1,2})[\s\/\-\.]+\d{2,4}"
        )

        # --- STRATEGY A: Explicit Keywords ---
        # Common headers used by Starling, HSBC, Revolut, Barclays, etc.

        opening_keywords = [
            r"Opening Balance",
            r"Start Balance",
            r"Previous Balance",
            r"Balance b\/f",
            # r"Balance Brought Forward",
            r"Business Account balance",
        ]

        closing_keywords = [
            r"Closing Balance",
            r"End Balance",
            r"New Balance",
            r"Balance c\/f",
            r"Balance at close of business",
            # r"Balance Carried Forward",
        ]

        # Helper to run keyword search
        def search_keyword_balance(keywords, target_text):
            for kw in keywords:
                # Pattern: Keyword + (optional junk like : or . or space) + Amount
                # We use non-greedy .*? to skip noise like "Balance Brought Forward . 18,000"
                pattern = re.compile(rf"{kw}[^0-9\n]*?{amount_re}", re.IGNORECASE)
                match = pattern.search(target_text)
                if match:
                    clean_val = clean_amount(match.group(1))
                    if clean_val is not None:
                        return clean_val
            return None

        # --- PROCESS EACH PAGE ---
        for page in pages:
            # 1. Construct text for the page
            text = ""
            for line in page.get("lines", []):
                content = line.get("content", "")
                # Skip noise headers
                if "rate effective from" in content.lower():
                    continue
                text += content + " "

            # 2. Strategy A: Explicit Keywords
            p_open = search_keyword_balance(opening_keywords, text)
            # print(f"opening match : {p_open}")
            p_close = search_keyword_balance(closing_keywords, text)
            # print(f"closing match : {p_open}")

            # 3. Strategy B: Date-Based (Fallback)
            # Matches "Balance" ... "on/at" ... [Date] ... [Amount]
            balance_date_pattern = re.compile(
                rf"Balance[^0-9\n]*?(?:at|on|of)[^0-9\n]*?({date_re})[^0-9\n]*?{amount_re}",
                re.IGNORECASE,
            )
            date_matches = balance_date_pattern.findall(text)

            # Logic: If strategy A fails, look at date matches
            if p_open is None and date_matches:
                p_open = clean_amount(date_matches[0][1])  # First match is opening

            if p_close is None and date_matches:
                if len(date_matches) > 1:
                    p_close = clean_amount(date_matches[-1][1])  # Last match is closing

            # 4. Append found values to lists
            if p_open is not None:
                opening_balances.append(p_open)
            if p_close is not None:
                closing_balances.append(p_close)

    except Exception as e:
        logger.error(f"Error in extract_balances: {str(e)}")
        # Return whatever we found so far or empty lists
        return opening_balances, closing_balances

    return opening_balances, closing_balances


def match_balance_with_df(df, balances):
    """
    Matches extracted balances against the DataFrame's first and last rows.

    Args:
        df (pd.DataFrame): The transactions dataframe.
        balances (tuple): (opening_balances_list, closing_balances_list)

    Returns:
        tuple: (opening_match_bool, closing_match_bool) -> True/False or None
    """
    opening_match = None
    closing_match = None

    opening_list, closing_list = balances

    if df is None or df.empty:
        return None, None

    try:
        # --- 1. Opening Balance Logic ---
        # Logic: Opening_List[0] +/- First_Txn == First_Row_Running_Balance
        if opening_list and len(opening_list) > 0:
            extracted_opening = opening_list[0]
            first_row = df.iloc[0]
            print(f"first row : {first_row}")

            # Get transaction amounts (handle NaNs just in case)
            debit_amt = (
                float(first_row.get("debit", 0.0))
                if pd.notnull(first_row.get("debit"))
                else 0.0
            )
            print(f"debit amount : {debit_amt}")

            credit_amt = (
                float(first_row.get("credit", 0.0))
                if pd.notnull(first_row.get("credit"))
                else 0.0
            )
            print(f"credit amount : {credit_amt}")

            row_balance = float(first_row.get("balance", 0.0))
            print(f"row_balance : {row_balance}")

            calculated_balance = 0.0

            # Apply Logic:
            # If Debit (Money Out): Opening - Debit = Balance
            # If Credit (Money In): Opening + Credit = Balance
            if debit_amt > 0:
                calculated_balance = extracted_opening - debit_amt
            elif credit_amt > 0:
                calculated_balance = extracted_opening + credit_amt
            else:
                # If both are 0 (unlikely in valid txn), balance should equal opening
                calculated_balance = extracted_opening
            
            print(f"calculated_balance : {calculated_balance}")

            # Check with small tolerance for floating point math
            if math.isclose(calculated_balance, row_balance, abs_tol=0.05):
                opening_match = True
            else:
                # Debug logging if mismatch
                logger.debug(
                    f"Opening Mismatch: Extracted={extracted_opening}, Debit={debit_amt}, Credit={credit_amt}, Calc={calculated_balance}, RowBal={row_balance}"
                )
                opening_match = False
        else:
            opening_match = None  # No opening balance extracted to compare

        # --- 2. Closing Balance Logic ---
        # Logic: Closing_List[-1] == Last_Row_Running_Balance
        if closing_list and len(closing_list) > 0:
            extracted_closing = closing_list[-1]
            print(f"extracted_closing : {extracted_closing}")

            last_row = df.iloc[-1]

            last_row_balance = float(last_row.get("balance", 0.0))
            print(f"last_row_balance : {last_row_balance}")

            if math.isclose(extracted_closing, last_row_balance, abs_tol=0.05):
                closing_match = True
            else:
                logger.debug(
                    f"Closing Mismatch: Extracted={extracted_closing}, DF_Last_Bal={last_row_balance}"
                )
                closing_match = False
        else:
            closing_match = None  # No closing balance extracted to compare

    except Exception as e:
        logger.error(f"Error in match_balance_with_df: {str(e)}")
        logger.error(traceback.format_exc())
        return None, None

    return opening_match, closing_match