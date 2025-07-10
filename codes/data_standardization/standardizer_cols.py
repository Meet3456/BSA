import pandas as pd

import utils.config_keywords as config_keywords



# def check_keywords_in_str(keyword_str, string_to_search_in):
#     """
#     Loops through each keyword in keyword_str and returns True if all keywords are in string_to_search for, False otherwise
#     keyword_str : String of a single keyword or multiple keywords separated with a '+'
#     """
#     for keyword in keyword_str.split('+'):
#         #Making sure short keywords are case-sensitive and longer ones are case-insensitive
#         if len(keyword) < 4:
#             if not keyword in string_to_search_in:
#                 return False
#         else:
#             if not keyword.lower() in string_to_search_in.lower():
#                 return False
            
#         #Checks if the matched keyword is a false positive or not
#         # if keyword_match_false_positive(keyword, string_to_search_in):
#         #     return False
#     return True

    
# def create_category_keywords(string):
#     for key,value in config_keywords.category_keywords.items():
#         for x in value:
#             if check_keywords_in_str(x, string):
#                 return key

# def create_type_keywords(string):
#     for key,value in config_keywords.type_keywords.items():
#         for x in value:
#             if check_keywords_in_str(x, string):
#                 return key

# def negative_keyword_list(df):

#     for key, value in config_keywords.negation_keywords.items():
#         if key in config_keywords.category_keywords:
#             for negation_keyword in value:
#                 df.loc[df[(df.category == key) & (df.particulars.str.contains(negation_keyword, case=False))].index, "category"] = None
#         elif key in config_keywords.type_keywords:
#             for negation_keyword in value:
#                 df.loc[df[(df.type == key) & (df.particulars.str.contains(negation_keyword, case=False))].index, "type"] = None

#     return df


# def keyword_match_false_positive(keyword, particular_str):
#     """
#     Determines if a keyword match within a given string is a false positive.
#     Finds position of 'keyword' in 'particular_str', checks the immediate left and right
#     characters to the match. If either of them is an alphabet, returns False.

#     keyword (str): The keyword to be matched
#     particular_str (str): The string from particulars column in which the keyword match is checked

#     Returns: None if the match is considered a false positive. If not a false positive, returns 'keyword'
#              which means the df row remains unchanged in that case.
#     """
#     #Combining type_keywords and category_keywords from config_keywords.py into one dictionary
#     keyword_dict = config_keywords.type_keywords
#     keyword_dict.update(config_keywords.category_keywords)

#     if keyword == None:
#         return None
    
#     #Looping over a list accessed from the keys in config_keywords.py
#     for x in keyword_dict[keyword]:
#         if len(x) > 3:
#             # print('aa')
#             continue
#         #Finding start and end index of matched keyword in 'particular_str'
#         try:
#             start_idx = particular_str.index(x)
#             end_idx = start_idx + len(x) - 1
#         except: #goes into except block if match is not found in particulars
#             # print('bb')
#             continue #skips to the next word in list if match is not found
    
#         if start_idx != 0:
#             try:
#                 left_char = particular_str[start_idx-1]
#             except IndexError:
#                 left_char = ''
#         else:
#             left_char = ''
        
#         try:
#             right_char = particular_str[end_idx+1]
#         except IndexError:
#             right_char = ''
    
#         if left_char.isalpha() or right_char.isalpha():
#             return None
    
#         return keyword
#     return keyword #this is the original value returned, no change


# def add_cols_to_df(df):
    
#     df['category'] = df.apply(lambda x: create_category_keywords(x.particulars), axis=1)
#     df['type'] = df.apply(lambda x: create_type_keywords(x.particulars), axis=1)
#     df = negative_keyword_list(df)
#     #Changing false positive keyword matches in category and type column to None 
#     df.category = df.apply(lambda x: keyword_match_false_positive(x.category, x.particulars), axis=1)
#     df.type = df.apply(lambda x: keyword_match_false_positive(x.type, x.particulars), axis=1)

#     #Creating columns for easier calculations in other .py files
#     df['g_month_plus_year'] = (df.date.dt.month_name().str.slice(stop=3) + ' ' + (df.date.dt.year).astype(str))
#     df['g_month_plus_year'] = pd.to_datetime(df['g_month_plus_year'], format='%b %Y')
#     df['amt'] = df.apply(lambda x: x.debit if pd.notnull(x['debit']) else x.credit, axis=1)
#     df['tran_size'] = pd.cut(df.amt, bins=[0,2000,10000, float('inf')], labels=['Small','Medium','Large'], include_lowest=True)
#     df['month'] = df.date.dt.month
#     df['day']= df.date.dt.day
#     df['recur_cat'] = '0'

#     return df



import re



def create_regex_patterns_from_dict(keywords_dict):
    
    patterns = {}
    
    for name, keywords in keywords_dict.items():
        if not keywords:  #skips empty keyword lists
            continue
            
        pattern_parts = []
        for keyword in keywords:
            escaped_keyword = re.escape(keyword)
            #Adding word boundaries to prevent partial matching/false positives
            pattern_part = rf'\b{escaped_keyword}\b'
            pattern_parts.append(pattern_part)
        
        #Combine all keywords with OR operator
        if pattern_parts:
            patterns[name] = '|'.join(pattern_parts)
    
    return patterns



def apply_pattern_matching(df, patterns, column_name):
        
    df[column_name] = None
    
    for name, pattern in patterns.items():
        mask = df['particulars'].str.contains(pattern, case=False, na=False, regex=True)
        #Only assign to rows that don't already have a value (FCFS matching)
        df.loc[mask & df[column_name].isna(), column_name] = name
    
    return df

   
def apply_negation_filtering(df, negation_patterns, column_name):
    
    for key, neg_pattern in negation_patterns.items():
        #Only process if this negation key exists in the specified column
        if key in df[column_name].values:
            #Create mask for rows containing negation keywords
            neg_mask = df['particulars'].str.contains(neg_pattern, case=False, na=False, regex=True)
            
            #Remove matches that contain negation keywords
            target_mask = (df[column_name] == key) & neg_mask
            negated_count = target_mask.sum()
            if negated_count > 0:
                df.loc[target_mask, column_name] = None

    return df


def add_supplementary_columns(df):
    
    #Creating columns for easier calculations in other .py files
    df['g_month_plus_year'] = (df.date.dt.month_name().str.slice(stop=3) + ' ' + (df.date.dt.year).astype(str))
    df['g_month_plus_year'] = pd.to_datetime(df['g_month_plus_year'], format='%b %Y')
    df['amt'] = df.apply(lambda x: x.debit if pd.notnull(x['debit']) else x.credit, axis=1)
    df['tran_size'] = pd.cut(df.amt, bins=[0,2000,10000, float('inf')], labels=['Small','Medium','Large'], include_lowest=True)
    df['month'] = df.date.dt.month
    df['day']= df.date.dt.day
    df['recur_cat'] = '0'
    
    return df



def standardizer_cols_main(df):

    #Creating all regex patterns
    category_patterns = create_regex_patterns_from_dict(config_keywords.category_keywords)
    type_patterns = create_regex_patterns_from_dict(config_keywords.type_keywords)
    negation_patterns = create_regex_patterns_from_dict(config_keywords.negation_keywords)

    #Using patterns to match with particulars column
    df = apply_pattern_matching(df, category_patterns, 'category')
    df = apply_pattern_matching(df, type_patterns, 'type')
    
    #Applying negation filtering
    df = apply_negation_filtering(df, negation_patterns, 'category')
    df = apply_negation_filtering(df, negation_patterns, 'type')
    
    df = add_supplementary_columns(df)

    return df