import pandas as pd
import re

def clean_text(text):
    """Clean text by removing punctuation and converting to lowercase"""
    if not text:
        return ""
    return re.sub(r'[^\w\s]', '', text.lower().strip())

# def find_match(particulars, company_list):
#     """Simple substring matching - check if any company name appears in particulars"""
#     if not particulars:
#         return None
    
#     particulars_clean = clean_text(particulars)
    
#     for company in company_list:
#         company_clean = clean_text(company)
#         if company_clean and company_clean in particulars_clean:
#             return company
    
    
#     return None

def find_match(particulars, company_list):
    """Simple substring matching - check if any company name appears in particulars"""
    if not particulars:
        return None
    
    particulars_words_extra_split = re.split(r'[.\s-]+', particulars.lower())
    particulars_clean = clean_text(particulars)
    particulars_words = particulars_clean.split()  # Split into individual words
    
    for company in company_list:
        company_clean = clean_text(company)
        if not company_clean:
            continue
            
        # Check if company is a single word
        company_words = company_clean.split()
        
        if len(company_words) == 1:
            # For single-word companies, check against individual words in particulars
            if company_clean in particulars_words:
                return company
        else:
            # For multi-word companies, use substring matching as before
            if company_clean in particulars_clean:
                return company

        if company_clean in particulars_words_extra_split:
            return company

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
                
                result_df.at[idx, "matched_company"] = company
                result_df.at[idx, "is_matched"] = company is not None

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
