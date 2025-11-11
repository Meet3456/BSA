import pandas as pd
import re
from rapidfuzz import fuzz

# Company suffix words to ignore during matching
COMPANY_STOPWORDS = {
    "LTD", "LTD.", "LIMITED", "INC", "INC.", "INCORPORATED", 
    "CORP", "CORP.", "CORPORATION", "CO", "CO.", "COMPANY", "CAPITAL",
    "LLC", "PLC", "LP", "LLP", "GROUP", "HOLDINGS", "HOLDING",
    "ENTERPRISES", "PARTNERS", "PARTNERSHIP", "INTERNATIONAL", "INTL", "INTL.",
    # "365", 
    "BUSINESS", 
    "FINANCE"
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
    # print(f"Token: {token_score}, Partial: {partial_score}, Ratio: {ratio_score}")
    
    # Weighted average: ratio gets highest weight
    return (token_score * 0.2) + (partial_score * 0.8) + (ratio_score * 0)

def find_best_match(search_text, company_list, min_threshold=75):
    """Find the best matching company name above the threshold"""
    cleaned_search = clean_text(search_text)
    if not cleaned_search:
        return None, None

    # Calculate scores for all companies
    scores = [calculate_similarity(cleaned_search, clean_text(company)) for company in company_list]
    # print(f"Scores for '{search_text}': {scores}")
    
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
    # print(f"Best score for '{search_text}' is {best_score} with company '{best_company}'")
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

        # Add individual tokens
        norm = clean_text(kw)
        if not norm:
            continue

        for tok in norm.split():
            tok_upper = tok.upper()
            if len(tok) >= min_len and tok_upper not in COMPANY_STOPWORDS:
                if tok_upper not in seen:
                    expanded.append(tok_upper)
                    seen.add(tok_upper)
                    
    return expanded

def get_mca_transactions(df, company_keywords, credit_only=False):
    """Main function: Find company matches in credit transactions"""
    # Copy relevant columns
    result_df = df[["date", "particulars", "debit", "credit", "balance"]].copy()
    
    # Expand keyword list
    all_keywords = expand_keywords_with_tokens(company_keywords)
    # all_keywords = company_keywords
    
    # Initialize result columns
    result_df["matched_company"] = None
    result_df["similarity_score"] = None
    result_df["is_matched"] = False

    # Determine which rows to process
    if credit_only:
        rows_to_process = result_df["credit"].notna()
    else:
        rows_to_process = pd.Series([True] * len(result_df), index=result_df.index)
    
    if rows_to_process.any():
        # Find matches for each credit transaction
        for idx in result_df[rows_to_process].index:
            particulars = result_df.at[idx, "particulars"]
            company, score = find_best_match(particulars, all_keywords)
            
            result_df.at[idx, "matched_company"] = company
            result_df.at[idx, "similarity_score"] = score
            result_df.at[idx, "is_matched"] = company is not None

    result_df = result_df[result_df['is_matched'] == True]
    return result_df
