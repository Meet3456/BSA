import pandas as pd
import re

def get_particular_words(particulars, case_sensitive=False):
    if not particulars:
        return []

    text = str(particulars).strip()

    if not case_sensitive:
        text = text.lower()

    # Split on spaces, dots, and hyphens
    # return [word for word in re.split(r'[\s.,-]+', text) if word]
    return [word for word in re.split(r'[^\w]+', text) if word]


def normalize_keyword_config(keyword_item):
    if isinstance(keyword_item, dict):
        keyword = keyword_item.get("keyword", "")
        match_types = keyword_item.get("types") or ["word_to_word"]
        case_sensitive = keyword_item.get("caseSensitive", False)
    else:
        keyword = keyword_item
        match_types = ["word_to_word"]
        case_sensitive = False

    return keyword, match_types, case_sensitive


def words_match_exact(keyword_words, particulars_words):
    """
    Match keyword words as a continuous phrase.

    Example:
    keyword_words = ["loan", "etc"]
    particulars_words = ["abc", "loan", "etc", "payment"]
    returns True
    """
    if not keyword_words:
        return False

    keyword_length = len(keyword_words)

    for index in range(len(particulars_words) - keyword_length + 1):
        if particulars_words[index:index + keyword_length] == keyword_words:
            return True

    return False


def keyword_matches_word(keyword, word, match_type):
    if match_type == "starts_with":
        return word.startswith(keyword)

    if match_type == "ends_with":
        return word.endswith(keyword)

    # if match_type == "anywhere":
    #     return keyword in word

    return False

def clean_text(text):
    """Clean text by removing punctuation and converting to lowercase"""
    if not text:
        return ""
    return re.sub(r'[^\w\s]', '', text.lower().strip())


def find_match(particulars, company_list):
    if not particulars:
        return None

    for company_item in company_list:
        keyword, match_types, case_sensitive = normalize_keyword_config(company_item)

        if not keyword:
            continue

        keyword_text = str(keyword).strip()

        if not case_sensitive:
            keyword_text = keyword_text.lower()

        keyword_clean = clean_text(keyword_text) if not case_sensitive else keyword_text
        keyword_words = get_particular_words(keyword, case_sensitive=case_sensitive)
        particulars_words = get_particular_words(particulars, case_sensitive=case_sensitive)

        if not keyword_clean or not keyword_words:
            continue

        for match_type in match_types:
            if match_type in ["word_to_word"]:
                if words_match_exact(keyword_words, particulars_words):
                    return keyword
                continue
            
            elif match_type == "anywhere":
                if case_sensitive:
                    if keyword in particulars:
                        return keyword
                else:
                    if keyword.lower() in particulars.lower():
                        return keyword
                    
                continue

            for word in particulars_words:
                if keyword_matches_word(keyword_clean, word, match_type):
                    return keyword

    return None


def get_loan_transactions(df, company_keywords, debit_only=False):
    """Main function: Find company matches in credit transactions"""
    # Copy relevant columns
    result_df = df[["date", "particulars", "debit", "credit", "balance"]].copy()
    
    # Initialize result columns
    result_df["matched_company"] = None
    result_df["is_matched"] = False

    try:
        # Determine which rows to process
        if debit_only:
            rows_to_process = result_df["debit"].notna()
        else:
            rows_to_process = pd.Series([True] * len(result_df), index=result_df.index)
        
        if rows_to_process.any():
            # Find matches for each credit transaction
            for idx in result_df[rows_to_process].index:
                particulars = result_df.at[idx, "particulars"]
                company = find_match(particulars, company_keywords)
                
                if company is not None:

                    # Find the object corresponding to the matched keyword
                    matched_obj = next(
                        (
                            obj for obj in company_keywords
                            if obj.get("keyword") == company
                        ),
                        None
                    )
                    if matched_obj:
                        parent = matched_obj.get("parent")
                        matched_company = parent if parent else company
                    else:
                        matched_company = company

                    result_df.at[idx, "matched_company"] = matched_company
                    result_df.at[idx, "is_matched"] = True

        result_df = result_df[result_df['is_matched'] == True]
        return result_df
    except Exception as e:
        print(f"Error getting while calculating loan transactions {e}")
        return result_df
    
def check_uniform_debits(df_loan_txns):
    try:
        """
        Check if all debit transaction amounts are the same.
        
        Parameters:
        df_loan_txns: DataFrame with 'debit' column
        
        Returns:
        bool: True if all debit values are identical, False otherwise
        """
        # Filter for debit transactions only
        debits = df_loan_txns[df_loan_txns['debit'].notna()]['debit']
        
        # Check if there's only 1 unique value
        return debits.nunique() == 1
    except Exception as e:
        print(f"Error while checking uniform debits {e}")
        return True
