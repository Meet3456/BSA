import pandas as pd
import re
from rapidfuzz import fuzz
from utils.config_keywords import default_company_keywords, default_company_keywords_substring
from utils.config_keywords import non_true_exception_keywords

# Company suffix words to ignore during matching
COMPANY_STOPWORDS = {
    "LTD", "LTD.", "LIMITED", "INC", "INC.", "INCORPORATED", 
    "CORP", "CORP.", "CORPORATION", "CO", "CO.", "COMPANY", "CAPITAL",
    "LLC", "PLC", "LP", "LLP", "GROUP", "HOLDINGS", "HOLDING",
    "ENTERPRISES", "PARTNERS", "PARTNERSHIP", "INTERNATIONAL", "INTL", "INTL."
}

def clean_text(text):
    """Clean text by removing punctuation and converting to lowercase"""
    if not text:
        return ""
    return re.sub(r'[^\w\s]', '', text.lower().strip())

def calculate_similarity(text1, text2):
    """Calculate similarity score using fuzzy matching (0-100 scale)"""
    token_score = fuzz.token_set_ratio(text1, text2)
    partial_score = fuzz.partial_ratio(text1, text2)
    ratio_score = fuzz.ratio(text1, text2)
    
    # Weighted average: ratio gets highest weight
    return (token_score * 0.3) + (partial_score * 0.3) + (ratio_score * 0.4)

def find_best_match(search_text, company_list, min_threshold=60):
    """Find the best matching company name above the threshold"""
    cleaned_search = clean_text(search_text)
    if not cleaned_search:
        return None, None

    # Calculate scores for all companies
    scores = [calculate_similarity(cleaned_search, clean_text(company)) for company in company_list]
    
    # Find best match
    best_index = max(range(len(scores)), key=lambda i: scores[i])
    best_score = scores[best_index]
    best_company = company_list[best_index]

    # Reduce score if no common words (penalty for poor matches)
    search_words = set(cleaned_search.split())
    match_words = set(clean_text(best_company).split())
    if len(search_words & match_words) == 0:
        best_score *= 0.5

    # Return match only if above threshold
    if best_score >= min_threshold:
        return best_company, round(best_score, 2)
    return None, None

def expand_keywords_with_tokens(keywords, min_len=3):
    """Expand keyword list by adding individual tokens that meet length and stopword criteria"""
    expanded = []
    seen = set()

    if not keywords:
        return expanded
        
    for kw in keywords:
        kw = kw.upper()
        if not kw:
            continue

        kw_words = kw.split()
        filtered_words = [w for w in kw_words if w.upper() not in COMPANY_STOPWORDS]
        filtered_keyword = ' '.join(filtered_words).strip()

        # Add original keyword
        if filtered_keyword and filtered_keyword not in seen:
            expanded.append(filtered_keyword)
            seen.add(filtered_keyword)
        
        # print("org_expanded",expanded)
        # # Add individual tokens
        # norm = clean_text(kw)
        # if not norm:
        #     continue

        # for tok in norm.split():
        #     tok_upper = tok.upper()
        #     if len(tok) >= min_len and tok_upper not in COMPANY_STOPWORDS:
        #         if tok_upper not in seen:
        #             expanded.append(tok_upper)
        #             seen.add(tok_upper)
        # print("org_individual_expanded",expanded)
    # print("final_expanded",expanded)                
    return expanded

def get_non_true_transactions(df, company_keywords, credit_only=True):
    try:
        """Main function: Find company matches in credit transactions"""
        if "YL" in company_keywords:
            company_keywords.remove("YL")
            company_keywords.append("YouLend")

        # Copy relevant columns
        result_df = df[["date", "particulars", "debit", "credit", "balance"]].copy()
        
        # Expand keyword list
        all_keywords = expand_keywords_with_tokens(company_keywords)

        # Normalize default company keywords
        default_companies = []
        if default_company_keywords:
            default_companies = [comp.strip().lower() for comp in default_company_keywords if comp.strip()]

        if non_true_exception_keywords:
            exception_companies = [comp.strip().lower() for comp in non_true_exception_keywords if comp.strip()]
        
        # Initialize result columns
        result_df["matched_company"] = None
        result_df["similarity_score"] = None
        result_df["is_matched"] = False

        if not company_keywords and not default_company_keywords:
            return result_df

        # Determine which rows to process
        if credit_only:
            rows_to_process = result_df["credit"].notna()
        else:
            rows_to_process = pd.Series([True] * len(result_df), index=result_df.index)
        
        if rows_to_process.any():
            # Find matches for each credit transaction
            for idx in result_df[rows_to_process].index:
                particulars = result_df.at[idx, "particulars"]
                matched_word = next((word for word in default_company_keywords_substring if word.lower() in particulars.lower()), None)
                if matched_word:
                    result_df.at[idx, "matched_company"] = matched_word.strip()
                    result_df.at[idx, "similarity_score"] = 100
                    result_df.at[idx, "is_matched"] = True
                    continue
                particulars_clean = particulars.lower() if particulars else ""
                exc_keyword_matched = False

                # Skip if matches any exception keywords
                for exc_company in exception_companies:
                    if exc_company in particulars_clean:
                        print(f"Detected exception keyword match: {exc_company} in '{particulars}'")
                        exc_keyword_matched = True
                        result_df.at[idx, "matched_company"] = None
                        result_df.at[idx, "similarity_score"] = None
                        result_df.at[idx, "is_matched"] = False
                        break

                if exc_keyword_matched:
                    continue
                    
                # First, check against default companies using substring match
                default_match = None
                # for default_company in default_companies:
                #     if default_company in particulars_clean:
                #         default_match = default_company
                #         break

                particulars_words = particulars_clean.split()  # Split into individual words
                particulars_words_speci_char = re.split(r'[.\-\s]+', particulars_clean)  # Split into individual words using special characters as delimiters
                for default_company in default_companies:
                    default_company_clean = clean_text(default_company)
                    if not default_company_clean:
                        continue
                    
                    # Check if default_company is a single word
                    default_company_words = default_company_clean.split()
                    
                    if len(default_company_words) == 1:
                        # For single-word companies, check against individual words in particulars
                        if default_company_clean in particulars_words:
                            default_match = default_company
                            break

                        elif default_company_clean in particulars_words_speci_char:
                            default_match = default_company
                            break
                    else:
                        # For multi-word companies, use substring matching as before
                        if default_company_clean in particulars_clean:
                            default_match = default_company
                            break



                if default_match:
                    # Exact match found in default companies
                    result_df.at[idx, "matched_company"] = default_match
                    result_df.at[idx, "similarity_score"] = 100
                    result_df.at[idx, "is_matched"] = True
                    continue  # Skip fuzzy matching if default match found

                # No default match, proceed with fuzzy matching
                if all_keywords:
                    company, score = find_best_match(particulars, all_keywords)
                    result_df.at[idx, "matched_company"] = company
                    result_df.at[idx, "similarity_score"] = score
                    result_df.at[idx, "is_matched"] = company is not None
        
        return result_df
    except Exception as e:
        print(f"Error in get_non_true_transactions: {e}")
        result_df = df[["date", "particulars", "debit", "credit", "balance"]].copy()
        result_df["matched_company"] = None
        result_df["similarity_score"] = None
        result_df["is_matched"] = False
        return result_df
