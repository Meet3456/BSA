import numpy as np
import pandas as pd
import re,time

from utils import config
from data_standardization import date_handler
from data_standardization import standardizer_cols
import metrics.metrics_rules_v2 as metrics_rules_v2



def drop_headers_in_rows(df, drop_dict = {}):

    #Dropping rows with headers as values, usually at every new page of bank statement
    header_mask = df['particulars'].str.lower().isin(config.headers['particulars'])
    drop_dict['values same as headers'] = df.loc[header_mask, 'og_indices'].tolist()
    df = df[~header_mask]
    return df, drop_dict


def remove_extreme_date_values(df, drop_dict):

    future_mask = df['date'] > pd.Timestamp("2045-01-01")
    past_mask = df['date'] < pd.Timestamp("1990-01-01")
    drop_dict['large date values'] = df.loc[future_mask, 'og_indices'].tolist()
    drop_dict['small date values'] = df.loc[past_mask, 'og_indices'].tolist()
    valid_date_mask = ~(future_mask | past_mask)
    df = df[valid_date_mask]
    return df, drop_dict


def remove_edge_nat_dates(df, drop_dict):
    
    drop_dict['last row date and bal is nan'] = []
    drop_dict['first row date is nan'] = []
    
    if len(df) == 0:
        return df, drop_dict
    
    date_valid = df['date'].notna()
    balance_valid = df['balance'].notna()
    
    #For last rows: both date and balance must be NaN
    last_row_invalid = ~date_valid & ~balance_valid
    #For first rows: only date must be NaN
    first_row_invalid = ~date_valid
    
    #Find first valid index
    first_valid_indices = np.where(date_valid)[0]
    first_valid_idx = first_valid_indices[0] if len(first_valid_indices) > 0 else len(df)
    
    #Find last valid index  
    last_valid_indices = np.where(date_valid | balance_valid)[0]
    last_valid_idx = last_valid_indices[-1] if len(last_valid_indices) > 0 else -1
    
    #Track dropped indices
    if first_valid_idx > 0:
        drop_dict['first row date is nan'] = df.iloc[:first_valid_idx]['og_indices'].tolist()
    
    if last_valid_idx < len(df) - 1:
        #Check the condition for last rows
        tail_mask = last_row_invalid.iloc[last_valid_idx + 1:]
        if tail_mask.any():
            drop_dict['last row date and bal is nan'] = df.iloc[last_valid_idx + 1:]['og_indices'].tolist()
            
    if first_valid_idx <= last_valid_idx:
        df = df.iloc[first_valid_idx:last_valid_idx + 1].copy()
    else:
        df = df.iloc[0:0].copy()
    
    return df, drop_dict



def remove_rows_with_all_nans(df, drop_dict):
        
    empty_mask = ((df.isna()) | (df == '')).all(axis=1)
    drop_dict['all values nan or empty'] = df.loc[empty_mask, 'og_indices'].tolist()
    df = df[~empty_mask]
    return df, drop_dict

def drop_total_credit_debit_rows(df, drop_dict):
    # Drop rows where particulars colums value is Total debits or Total credits
    total_mask = (df['particulars'].str.strip() == 'Total debits') | \
                 (df['particulars'].str.strip() == 'Total credits')
    drop_dict['total debits/credits rows'] = df.loc[total_mask, 'og_indices'].tolist()
    df = df[~total_mask]
    return df, drop_dict

def indicator_col_postprocess(df):
    #Function is called only when 'indicator' column is present in dataframe (Currently for format axis_2)
    #Creates 'debit' and 'credit' columns from 'amt' and 'indicator' columns, then drops the latter columns
    
    if 'debit' in df.columns and 'credit' in df.columns: #for when indicator column is read because of matched keyword, but is FP (mh_1)
        if (df.debit.isna().all() and df.credit.isna().all()):
            df.drop(columns=['debit','credit'], axis=1)
        else:
            df = df.drop('indicator', axis=1)
            return df
    if 'amt' not in df.columns:
        df = df.drop('indicator', axis=1)
        return df

    amt_not_na_rows = df.amt.notna()
    indicator_na_rows = df.indicator.notna()
    if not np.array_equal(amt_not_na_rows, indicator_na_rows):
        df = df.drop('indicator', axis=1)
        return df

    #Add more markers to the lists whenever encountered in new bank statements
    debit_markers = ['DR', 'DR.', 'Dr', 'Dr.', 'dr', 'dr.']
    credit_markers = ['CR', 'CR.', 'Cr', 'Cr.', 'cr', 'cr.']
    
    debit_mask = df['indicator'].isin(debit_markers)
    df.loc[debit_mask, 'debit'] = df.loc[debit_mask, 'amt']
    
    credit_mask = df['indicator'].isin(credit_markers)
    df.loc[credit_mask, 'credit'] = df.loc[credit_mask, 'amt']
        
    if (all(df.debit.isna()) and all(df.credit.isna())): #meaning indicator column match was a false positive, not depicting debits/credits
        df = df.drop(columns=['indicator'], axis=1)
    else:
        df = df.drop(columns=['amt','indicator'], axis=1)
        
    return df


def amt_col_postprocess(df):
    #Function is called only when 'amt' column is present in dataframe (Currently for kotak_2, kotak_4, unionbank_1)
    #Creates 'debit' and 'credit' columns from 'amt' column, then drops the latter column
    perc_nan_amt = df['amt'].isna().mean()
    # print(f"perc_nan_amt: {perc_nan_amt}")
    if perc_nan_amt > 0.91:
        # print('dropping amt col')
        df = df.drop('amt', axis=1)
        return df
    # print("here")
    if 'debit' in df.columns and 'credit' in df.columns: #for when amt column is read because of matched keyword, but is FP
        df[['debit','credit']] = df[['debit','credit']].replace(',', '', regex=True).apply(pd.to_numeric, errors='coerce')
        
        if (df.debit.isna().all() and df.credit.isna().all()):
            df.drop(columns=['debit','credit'], axis=1)
            
        elif df['amt'].isna().any():
            amt_missing = df['amt'].isna()
            debit_present = df['debit'].notna()
            credit_present = df['credit'].notna()

            retain_debit_mask = amt_missing & debit_present
            retain_credit_mask = amt_missing & credit_present

            df.loc[retain_debit_mask, 'debit'] = df.loc[retain_debit_mask, 'debit']
            df.loc[retain_credit_mask, 'credit'] = df.loc[retain_credit_mask, 'credit']

            amt_present = df['amt'].notna()
            debit_missing = df['debit'].isna()
            credit_missing = df['credit'].isna()

            assign_debit_mask = amt_present & debit_missing & credit_missing
            df.loc[assign_debit_mask, 'debit'] = df.loc[assign_debit_mask, 'amt']
            # display(df)
            
        else:
            df = df.drop('amt', axis=1)
            # display(df)
            return df
    
    #Dropping rows with NaN values in amt column
    df = df.dropna(subset=['balance', 'amt'], how='all')
    # display(df)
    # print("dropped rows with nan amt.")

    #Add more markers to the lists whenever encountered in new bank statements
    debit_markers = ['Dr', 'DR', '-', 'dr']
    credit_markers = ['Cr', 'CR', '+', 'cr']

    debit_pattern = '|'.join([re.escape(marker) for marker in debit_markers])
    credit_pattern = '|'.join([re.escape(marker) for marker in credit_markers])

    #Debit Assignment
    debit_mask = df['amt'].str.contains(debit_pattern, na=False, regex=True)
    df.loc[debit_mask, 'debit'] = df.loc[debit_mask, 'amt']
    
    #Credit Assignment
    credit_mask = df['amt'].str.contains(credit_pattern, na=False, regex=True)
    df.loc[credit_mask, 'credit'] = df.loc[credit_mask, 'amt']
    
    for debit_mark in debit_markers:
        df.loc[df.amt.str.contains(debit_mark, na=False, regex=False), 'debit'] = df.amt
    
    for credit_mark in credit_markers:
        df.loc[df.amt.str.contains(credit_mark, na=False,regex=False), 'credit'] = df.amt
    
    #Conditional added for case when there is either debit marker or credit marker, and the other is default without any marker
    # print("executing here")
    # unassigned_mask = df['debit'].isna() & df['credit'].isna() & df['amt'].notna()
    # print(unassigned_mask)
    # if df.debit.isna().all():
    #     df.loc[unassigned_mask,'debit'] = df.amt
    # elif df.credit.isna().all():
    #     df.loc[unassigned_mask,'credit'] = df.amt
    # else:
    #     #For rows where deb and cred are both NaNs but 'amt' col is not, assigning the 'amt' value to 'debit' as fallback rule.
    #     #This is done as credits usually have markers and debits might not.
    #     df.loc[unassigned_mask, 'debit'] = df.loc[unassigned_mask, 'amt']
    # # display(df)

    df['credit'] = df['credit'].replace(
    to_replace=r'^[+\-]?\s*[£$€]?\s*0+(\.0+)?$', 
    value=np.nan, 
    regex=True
)
    # display(df)

    if df.debit.isna().all():
        df.loc[df.debit.isna() & df.credit.isna(),'debit'] = df.amt
    elif df.credit.isna().all():
        df.loc[df.debit.isna() & df.credit.isna(),'credit'] = df.amt
    # display(df)
    # print("="*50)
       
    df = df.drop('amt', axis=1)
    return df
 


def drop_three_col_nans(df, drop_dict):
    #Dropping all those rows where debit, credit, and balance are all NaNs
    three_col_nan_mask = (df['debit'].isna() & df['credit'].isna() & df['balance'].isna())
    drop_dict['all debit, credit, and balance nan'] = df.loc[three_col_nan_mask, 'og_indices'].tolist()
    df = df[~three_col_nan_mask]
    return df, drop_dict

def drop_four_col_nans(df, drop_dict):
    #Dropping all those rows where debit, credit, and balance are all NaNs
    three_col_nan_mask = (df['debit'].isna() & df['credit'].isna() & df['date'].isna() & df['balance'].isna())
    drop_dict['all debit, credit, and balance nan'] = df.loc[three_col_nan_mask, 'og_indices'].tolist()
    df = df[~three_col_nan_mask]
    return df, drop_dict

# def drop_footer_rows(df, drop_dict):
#     # Dropping footer rows containing keywords like 'Generated on'.
#     footer_keywords = ["Generated on"]
#     footer_mask = df['particulars'].str.contains('|'.join(footer_keywords), case=True, na=False)
#     drop_dict['footer rows'] = df.loc[footer_mask, 'og_indices'].tolist()
#     df = df[~footer_mask]
#     return df, drop_dict

def drop_footer_rows(df, drop_dict):
    footer_keywords = [
        "Generated on", "Produced on", "Printed on", "Created on", "Downloaded on",
        "Issued on", "Prepared on", "Last updated",
        "End of statement", "Statement generated on", "Statement produced on",
        "Registered in England", "Registered in UK",
        "Statement reference",
        "Document reference", "Statement ID", "Statement number", "Printed by",
        "Confidential", "For internal use only", "Barcode",
        "Authorised by the Prudential Regulation Authority", 
        "Regulated by the Financial Conduct Authority",     "we charge interest each day",
    "variable rate",
    "date range applicable",
    "annual percentage rate",
    "interest summary",
    "interest information",
    "transaction summary",
    "summary of charges",
    "fees summary",
    "charges summary",
    "account summary",
    "account overview",
    "statement summary",
    "statement period",
    "this statement covers",
    "statement details",
    "statement information",
    "summary section",
    # "for the period",
    "statement for period",
    "from date to date",
    "how to contact us",
    "contact us",
    "for enquiries",
    "customer service",
    "important information",
    "help and support",
    "contact details",
    "registered in",
    # "registered office",
    "registered number",
    "regulated by the financial conduct authority",
    "authorised by the prudential regulation authority",
    "fca regulated",
    "financial conduct authority",
    "prudential regulation authority",
    "financial services compensation scheme",
    "company no",
    # "companies house",
    "legal information",
    "disclaimer",
    "terms and conditions",
    # "notice",
    "privacy policy",
    "generated on",
    "produced on",
    "printed on",
    "prepared on",
    "created on",
    "issued on",
    "downloaded on",
    "statement generated on",
    "statement produced on",
    "last updated",
    "page no",
    "page number",
    "page x of y",
    "end of statement",
    "continued",
    "overleaf",
    "document reference",
    "statement reference",
    "statement id",
    "statement number",
    "printed by",
    "confidential",
    "for internal use only",
    "do not write below this line",
    "for bank use only",
    # "http://",
    # "https://",
    # "www.",
    # ".com",
    # ".net",
    # "iban",
    # "bic",
    # "swift",
    # "heading",
    # "column",
    # "unlimited",
    "information about our interest rates",
    "Debit Rates 10 JLY 25 - 06 AUG 25",
    "Unauthorised Borrowing 15.10% pa"
    ]
    # pattern = '|'.join([f"(?i){kw}" for kw in footer_keywords])
    pattern = re.compile('|'.join(map(re.escape, footer_keywords)), re.IGNORECASE)
    # footer_mask = df['particulars'].str.contains(pattern, na=False)
    footer_mask = df['particulars'].astype(str).apply(lambda x: bool(pattern.search(x)))
    drop_dict['footer rows'] = df.loc[footer_mask, 'og_indices'].tolist()
    df = df[~footer_mask]
    return df, drop_dict

def drop_footer_rows_manually(df, drop_dict):
    #Dropping rows that contain TASMAX in particulars or 43323863
    try:
        targets = ["TASMAX LTD", "43323863"]
        mask = df['particulars'].isin(targets)
        drop_dict['footer rows manually'] = df.loc[mask, 'og_indices'].tolist()
        df = df[~mask]
        return df, drop_dict
    except Exception as e:
        return df, drop_dict

def drop_two_col_nans(df, drop_dict):
    #Dropping all those rows where debit and credit are both NaNs  
    two_col_nan_mask = (df['debit'].isna() & df['credit'].isna())
    drop_dict['both debit and credit nan'] = df.loc[two_col_nan_mask, 'og_indices'].tolist()
    df = df[~two_col_nan_mask]
    return df, drop_dict


def mark_debit_in_bal(df):
    #Useful when balance goes into negative but doesn't carry a negative sign in the statement.
    #Checks if the statement uses 'Cr' for positive balance, and if yes, adds 'Dr' to negative balance rows
    
    balance_series = df['balance']
    cr_rows = balance_series.str.contains(r'(?i)\bcr\b', na=False, regex=True)
    if cr_rows.sum() > 2: #hard coded value that passes if rows containing "Cr" or "CR" are greater than 5
        rows_without_cr = ~cr_rows
        existing_dr_rows = balance_series.str.contains(r'(?i)\bdr\b', na=False, regex=True)
        rows_needing_dr = rows_without_cr & ~existing_dr_rows & df['balance'].notna()
        if rows_needing_dr.any():
            df.loc[rows_needing_dr, 'balance'] += 'Dr'

    return df

def keep_first_amount(value):
    """
    Keep only the first currency amount (e.g., '€707.00 £603.19' → '€707.00').
    """
    try:
        if isinstance(value, str):
            value = value.replace(' ', '')  # Remove spaces
            match = re.search(r'[€£$]\d[\d,]*(?:\.\d{1,2})?', value)
            if match:
                return match.group(0).strip()
        return value
    except Exception as e:
        print(f"Error in keep_first_amount: {e}")
        return value

def extract_no_from_str1(series):
   result = (series.astype(str)
             .str.replace('DR', '-', regex=False)  
             .str.replace('Dr', '-', regex=False)
             .str.replace('D', '-', regex=False)
             .str.replace(r'^(.+)-$', r'-\1', regex=True)  # moves minus from RHS to LHS
             .str.replace(r'(?<!^)-', '', regex=True) #removes minus signs from string except LHS
             .str.replace(r'^-+', '-', regex=True)  #replaces multiple LHS leading minuses with just one
            #  .str.replace(r"[^-\d]", "", regex=True) #extracting minus sign and numbers
             .str.replace(r"[^-\d.]", "", regex=True) #extracting minus sign and numbers and decimal point
            #  .str.replace(r'(\d{2})$', r'.\1', regex=True)  #adding decimal
             .str.replace(r'(?<!\.)\b(\d+)(\d{2})$', r'\1.\2', regex=True) #adding decimal only if not already present
             )
   return pd.to_numeric(result, errors='coerce')

def extract_no_from_str(series):
    result = (series.astype(str)
              .str.replace('DR', '-', regex=False)
              .str.replace('Dr', '-', regex=False)
              .str.replace('D', '-', regex=False)
              .str.replace(r"[^-\d.,]", "", regex=True)  # Remove non-numeric early (keep commas for now)
              .str.replace(',', '', regex=False)  # Remove commas
              .str.replace(r'^(.+)-$', r'-\1', regex=True)  # Move trailing minus to front
              .str.replace(r'(?<!^)-', '', regex=True)  # Remove internal minuses
              .str.replace(r'^-+', '-', regex=True)  # Consolidate leading minuses
              .str.replace(r'(?<!\.)\b(\d+)(\d{2})$', r'\1.\2', regex=True)  # Add decimal if needed
              )
    return pd.to_numeric(result, errors='coerce')

def drop_extreme_numeric_values(df):
    nan_ratio = df['balance'].isna().mean() > 0.7
    out_of_bounds = ((df['balance'] > 10**9) | (df['balance'] < -10**9)).any()
    if nan_ratio and out_of_bounds:
        df = df.drop(columns=['balance'])

    #Dropping rows where debit, credit or balance values are greater than 10^9
    if 'balance' in df.columns:
        extreme_mask = ((df['credit'] > 10**9) | (df['debit'] > 10**9) | 
                    (df['balance'] > 10**9) | (df['balance'] < -10**9))
    else:
        extreme_mask = ((df['credit'] > 10**9) | (df['debit'] > 10**9))
    df = df[~extreme_mask]
    return df


def find_opening_balance(result):
    try:
        pattern = r'(Opening Balance)(\s*([+\$]?\s*[$0-9,]+\.[0-9]+)\s?(Dr|Cr)?$)'
        match = re.search(pattern, result['analyzeResult']['content'], re.MULTILINE)
        if match:
            return match.group(3).replace('$', '').replace(' ', '').replace(',', '')
        else:
            return 0
    except:
        return 0
    
def create_balance_column(df, result):
    #Creates a balance column if it does not exist, or fills it if all rows of balance column are nan
    if ('balance' not in df.columns) or (df.balance.isna().all()) and (('debit' in df.columns) and ('credit' in df.columns)):
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['balance'] = df.excel_amt.cumsum() + float(find_opening_balance(result))
    return df


def create_debit_credit_cols(df):
    
    if ('balance' in df.columns) and (('debit' not in df.columns) and ('credit' not in df.columns)):
        #Calculating debit and credit values from balance column (current bal - prev bal)
        df['debit_and_credit'] = df.balance - df.balance.shift()

        df['debit'] = np.nan
        df['credit'] = np.nan

        negative_mask = df['debit_and_credit'] < 0
        positive_mask = df['debit_and_credit'] > 0

        df.loc[negative_mask, 'debit'] = df.loc[negative_mask, 'debit_and_credit']
        df.loc[positive_mask, 'credit'] = df.loc[positive_mask, 'debit_and_credit']
        
        #Creating debit and credit columns from temp column 'debit and credit'
        debit_indices = df[df.debit_and_credit < 0].index
        df.loc[debit_indices, 'debit'] = df.loc[debit_indices].debit_and_credit
        credit_indices = df[df.debit_and_credit > 0].index
        df.loc[credit_indices, 'credit'] = df.loc[credit_indices].debit_and_credit
        
        #Dropping rows that are NaN in both debit and credit, and dropping the temp col
        valid_rows = ~(df['debit'].isna() & df['credit'].isna())
        df = df[valid_rows]
        df = df.drop('debit_and_credit', axis=1)

        df.debit = df.debit.abs()
        df.credit = df.credit.abs()
    
    return df


def compute_balance(df):
    # Computes balance column from debit and credit columns if balance is nan
    nan_bal_indices = df[df.balance.isna()].index
    
    if len(nan_bal_indices) == 0:
        return df
    
    # Find the first valid balance index
    first_valid_balance_idx = None
    for idx in df.index:
        if not pd.isna(df.loc[idx, "balance"]):
            first_valid_balance_idx = idx
            break
    
    # If no valid balance found, we can't compute anything
    if first_valid_balance_idx is None:
        print("No valid balance found in the dataframe")
        return df
    
    # Split NaN indices into two groups: before and after first valid balance
    initial_nan_indices = [idx for idx in nan_bal_indices if idx < first_valid_balance_idx]
    subsequent_nan_indices = [idx for idx in nan_bal_indices if idx >= first_valid_balance_idx]
    
    # Handle initial NaN balances (compute in reverse direction)
    if initial_nan_indices:
        # Start from the first valid balance and work backwards
        current_balance = df.loc[first_valid_balance_idx, "balance"]
        
        # Sort initial NaN indices in descending order (work backwards)
        initial_nan_indices.sort(reverse=True)
        
        for idx in initial_nan_indices:
            try:
                # Get the next row's transaction values (the row that came after this one)
                next_idx = df[df.index > idx].index[0]  # Get the immediate next index
                
                credit_val = df.loc[next_idx, "credit"] if not pd.isna(df.loc[next_idx, "credit"]) else 0
                debit_val = df.loc[next_idx, "debit"] if not pd.isna(df.loc[next_idx, "debit"]) else 0
                
                # Reverse calculation: previous_balance = current_balance - next_credit + next_debit
                current_balance = current_balance - credit_val + debit_val
                df.at[idx, "balance"] = current_balance
                
            except Exception as e:
                print(f"Error at index {idx}: {e}")
    
    # Handle subsequent NaN balances (compute in forward direction)
    for idx in subsequent_nan_indices:
        try:
            if idx == 0:  # Skip the first row if balance is NaN
                continue
            
            prev_idx = df[df.index < idx].index[-1]
            
            if not pd.isna(df.loc[prev_idx, "balance"]):
                credit_val = df.loc[idx, "credit"] if not pd.isna(df.loc[idx, "credit"]) else 0
                debit_val = df.loc[idx, "debit"] if not pd.isna(df.loc[idx, "debit"]) else 0
                
                df.at[idx, "balance"] = df.loc[prev_idx, "balance"] + credit_val - debit_val
                
        except Exception as e:
            print(f"Error at index {idx}: {e}")
    
    return df


def swap_debit_credit1(df):
    #Computes amount balance inconsistency, and if swapping debit and credit values for inconsistent rows fixes the
    #inconsistency, then swaps those rows. Helps when OCR has misread debit value into credit column or vice versa
    try:
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df.balance.shift(1) + df.excel_amt),2)
        inconsistent_df = df[df.balance != df.comp_with_bal]
        inconsistent_amt = round(abs(inconsistent_df.comp_with_bal - inconsistent_df.balance),2)
        swappable_indices = inconsistent_df[(inconsistent_df.debit*2 == inconsistent_amt) | (inconsistent_df.credit*2 == inconsistent_amt)].index
        #Swapping debit and credit values where required
        df.loc[swappable_indices,['debit','credit']] = df.loc[swappable_indices,['credit','debit']].values
        #Recomputing col values after swapping debit and credit, to create a column that shows inconsistent amounts
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df.balance.shift(1) + df.excel_amt), 2)
        df['comp_with_bal'] = df.comp_with_bal - df.balance
        df.rename(columns={'comp_with_bal':'inconsistent'}, inplace=True)
    except Exception as e:
        print(e)
        pass
    return df

def swap_debit_credit(df, bank_name=None):
    """
    Computes amount balance inconsistency, and if swapping debit and credit values 
    for inconsistent rows fixes the inconsistency, then swaps those rows. 
    Helps when OCR has misread debit value into credit column or vice versa.
    Drops rows containing 'BROUGHT FORWARD' in particulars.
    """
    try:
        # Drop rows with 'BROUGHT FORWARD' in particulars
        if 'particulars' in df.columns:
            # df = df[~df['particulars'].str.contains('BROUGHT FORWARD', case=False, na=False)].copy()
            if bank_name and bank_name.lower() == 'hsbc uk':
                brought_forward_mask = df['particulars'].str.contains(
                    r'BROUGHT FORWARD|BALANCE CARRIED FORWARD', 
                    case=False, 
                    na=False
                )
                
                for idx in df[brought_forward_mask].index:
                    # Check if this row has no debit/credit values
                    if pd.isna(df.loc[idx, 'debit']) and pd.isna(df.loc[idx, 'credit']):
                        # Check if there's a next row
                        if idx + 1 < len(df):
                            # Transfer date if current row has date and next row doesn't
                            if pd.notna(df.loc[idx, 'date']) and pd.isna(df.loc[idx + 1, 'date']):
                                df.loc[idx + 1, 'date'] = df.loc[idx, 'date']
                            
                            # Transfer additional particulars (everything except BROUGHT FORWARD text)
                            current_particulars = str(df.loc[idx, 'particulars'])
                            # Remove the BROUGHT FORWARD text and clean up
                            cleaned_particulars = re.sub(
                                r'BALANCE\s+BROUGHT\s+FORWARD|BROUGHT\s+FORWARD|BALANCE\s+CARRIED\s+FORWARD',
                                '',
                                current_particulars,
                                flags=re.IGNORECASE
                            ).strip()
                            
                            # If there's additional text, prepend it to next row's particulars
                            if cleaned_particulars:
                                next_particulars = str(df.loc[idx + 1, 'particulars'])
                                if pd.isna(df.loc[idx + 1, 'particulars']) or next_particulars == 'nan':
                                    df.loc[idx + 1, 'particulars'] = cleaned_particulars
                                else:
                                    df.loc[idx + 1, 'particulars'] = f"{cleaned_particulars} {next_particulars}"
            
            mask = (
            df['particulars'].str.contains(r'BROUGHT FORWARD|BALANCE CARRIED FORWARD', case=False, na=False)
            & df['debit'].isna()
            & df['credit'].isna()
            )
            df = df[~mask].copy()
        
        # Reset index after dropping rows
        df = df.reset_index(drop=True)
        
        # Fill NaN values with 0 for calculation
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df['balance'].shift(1).fillna(0) + df['excel_amt']), 2)
        df['balance'] = round(df['balance'], 2)
        
        # Find inconsistent rows
        inconsistent_df = df[df['balance'] != df['comp_with_bal']]
        
        if len(inconsistent_df) > 0:
            inconsistent_amt = round(abs(inconsistent_df['comp_with_bal'] - inconsistent_df['balance']), 2)
            
            # Find swappable rows
            swappable_mask = (
                (inconsistent_df['debit'].fillna(0) * 2 == inconsistent_amt) | 
                (inconsistent_df['credit'].fillna(0) * 2 == inconsistent_amt)
            )
            swappable_indices = inconsistent_df[swappable_mask].index
            
            # Swap debit and credit values where required
            if len(swappable_indices) > 0:
                df.loc[swappable_indices, ['debit', 'credit']] = df.loc[swappable_indices, ['credit', 'debit']].values
        
        # Recompute column values after swapping
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df['balance'].shift(1).fillna(0) + df['excel_amt']), 2)
        df['inconsistent'] = df['comp_with_bal'] - df['balance']
        
    except Exception as e:
        print(f"Error in swap_debit_credit1: {e}")
        pass
    return df

def swap_debit_credit2(df):
    """
    Computes amount balance inconsistency, and if swapping debit and credit values 
    for inconsistent rows fixes the inconsistency, then swaps those rows. 
    Helps when OCR has misread debit value into credit column or vice versa.
    Drops rows containing 'BROUGHT FORWARD' in particulars.
    """
    try:
        # Drop rows with 'BROUGHT FORWARD' in particulars
        if 'particulars' in df.columns:
            # df = df[~df['particulars'].str.contains('BROUGHT FORWARD', case=False, na=False)].copy()
            
            mask = (
            df['particulars'].str.contains(r'BROUGHT FORWARD|BALANCE CARRIED FORWARD', case=False, na=False)
            & df['debit'].isna()
            & df['credit'].isna()
            )
            df = df[~mask].copy()
        
        # Reset index after dropping rows
        df = df.reset_index(drop=True)
        
        # Fill NaN values with 0 for calculation
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df['balance'].shift(1).fillna(0) + df['excel_amt']), 2)
        df['balance'] = round(df['balance'], 2)
        
        # Find inconsistent rows
        inconsistent_df = df[df['balance'] != df['comp_with_bal']]
        
        if len(inconsistent_df) > 0:
            inconsistent_amt = round(abs(inconsistent_df['comp_with_bal'] - inconsistent_df['balance']), 2)
            
            # Find swappable rows
            swappable_mask = (
                (inconsistent_df['debit'].fillna(0) * 2 == inconsistent_amt) | 
                (inconsistent_df['credit'].fillna(0) * 2 == inconsistent_amt)
            )
            swappable_indices = inconsistent_df[swappable_mask].index
            
            # Swap debit and credit values where required
            if len(swappable_indices) > 0:
                df.loc[swappable_indices, ['debit', 'credit']] = df.loc[swappable_indices, ['credit', 'debit']].values
        
        # Recompute column values after swapping
        df['excel_amt'] = df['credit'].fillna(0) - df['debit'].fillna(0)
        df['comp_with_bal'] = round((df['balance'].shift(1).fillna(0) + df['excel_amt']), 2)
        df['inconsistent'] = df['comp_with_bal'] - df['balance']
        
    except Exception as e:
        print(f"Error in swap_debit_credit1: {e}")
        pass
    return df

def choose_not_nan(value1, value2):
    #Helper function for merge_multiline()
    #Returns the value amongst the two which is not NaN and not ''
    if value1 == '':
        value1 = np.nan
    elif value2 == '':
        value2 = np.nan
    try:
        if pd.isnull(value1):
            return value2
    except TypeError:
        return value1
    else:
        return value1
    

def merge_multiline(df):
    """
    HOW IT WORKS:
    
    To check for multiline issues, looks wherever value is missing in the 'balance' column.
    If value in 'balance' column is:
    NaN, that means the balance value is already read in the line above
    '',  that means the balance value is yet to be read and exists in the next line
    Finds out indices of both cases, (adds 1 to the second case so that they have the same fix), adds particulars string
    and for other columns, keeps the one that is not empty or NaN.
    Drops the indices as they've been merged in their adjacent belonging row.
    """
    df = df.reset_index(drop=True)
    nan_indices_to_merge = df[pd.isnull(df.balance)].index
    empty_indices_to_merge = df[df.balance == ''].index + 1
    empty_indices_to_merge = list(filter(lambda x: x < len(df), list(empty_indices_to_merge)))
    indices_to_merge = list(nan_indices_to_merge) + list(empty_indices_to_merge)
    indices_to_merge = sorted(indices_to_merge, reverse=True)

    for idx in indices_to_merge:
        if idx >= 0 and idx < len(df):
            for x in config.headers.keys():
                if x not in df.columns:
                    continue
                if x == 'particulars':
                    prev_p = str(df.iloc[idx-1][x]) if df.iloc[idx-1][x] == df.iloc[idx-1][x] else ""
                    next_p = str(df.iloc[idx][x]) if df.iloc[idx][x] == df.iloc[idx][x] else ""
                    df.at[idx-1, x] = prev_p + ' ' + next_p
                else:
                    df.at[idx-1, x] = choose_not_nan(df.iloc[idx-1][x], df.iloc[idx][x])
    
    df.drop(indices_to_merge, inplace=True)

    df.reset_index(drop = True, inplace=True)
    #For rows where date is NaT, assign the date of the row above it
    date_nan_indices = df[df.date.isna()].index
    for x in date_nan_indices:
        if x!= 0:
            df.loc[x, 'date'] = df.loc[x-1].date
    return df


def merge_multiline_main(df, drop_dict):

    try:
        df = merge_multiline(df)
    except Exception as e:
        nan_balance_mask = df['balance'].isna()
        nan_particulars_mask = df['particulars'].isna() 
        nan_date_mask = df['date'].isna()
        
        # Track all dropped indices before filtering
        drop_dict['multiline exception, balance is nan'] = df.loc[nan_balance_mask, 'og_indices'].tolist()
        drop_dict['multiline exception, particulars is nan'] = df.loc[nan_particulars_mask, 'og_indices'].tolist()
        drop_dict['multiline exception, date is nan'] = df.loc[nan_date_mask, 'og_indices'].tolist()
        
        # Single filtering operation for all conditions
        valid_rows = ~(nan_balance_mask | nan_particulars_mask | nan_date_mask)
        df = df[valid_rows]
        pass
    return df, drop_dict


def drop_total_rows(df, drop_dict):
    #Dropping those rows which have amounts in both debit and credit columns and 'Total' in particulars column
    total_mask = (df['debit'].notna() & 
            df['credit'].notna() & 
            df['particulars'].str.contains('Total', na=False))
    drop_dict['amounts in debit and credit, and "Total" in particulars'] = df.loc[total_mask, 'og_indices'].tolist()
    df = df[~total_mask]
    return df, drop_dict


def convert_zero_amt_to_nan(df):

    #For rows of debit/credit transactions where the opposite is listed as '0' instead of nan, converting it to nan
    debit_zero_mask = (df['credit'] > 0) & (df['debit'] == 0)
    credit_zero_mask = (df['debit'] > 0) & (df['credit'] == 0)
    # Direct assignments using masks
    df.loc[debit_zero_mask, 'debit'] = np.nan
    df.loc[credit_zero_mask, 'credit'] = np.nan
    return df


def create_asc_desc_col(df):
    #Compares date in each row with next row to check if the order is ascending or descending or same, and
    #adds a column in df with those labels
    
    asc_desc_marker_list = []
    comparison_date = pd.to_datetime("1970-01-01")
    
    for idx,x in enumerate(df.date):
    
        if x == comparison_date:
            asc_desc_marker_list.append('same as above')

        if x > comparison_date:
            comparison_date = x
            asc_desc_marker_list.append('asc')
    
        if x < comparison_date:
            comparison_date = x     # added by pratik
            asc_desc_marker_list.append('desc')

    df['asc_desc_marker'] = asc_desc_marker_list
    return df
    
    
def sort_df(df):
    #If the dataframe has subsets of ascending rows and descending rows by date, it is sorted
    #so that the entire df is now in asecnding order

    df = create_asc_desc_col(df)
    
    #If the dataframe does not have subsets of asecnding and descending rows, it gets returned without any changes
    if not (('asc' in df.asc_desc_marker.tolist()) and ('desc' in df.asc_desc_marker.tolist())):
        return df
    
    marker_series = df['asc_desc_marker'].replace('same as above', method='ffill').dropna()
    transitions = (marker_series != marker_series.shift()).sum()
    if transitions > 2:
        df = df.sort_values(by=['date'])
        return df
    
    df = df.reset_index(drop=True)
    first_desc_idx = df[df['asc_desc_marker'] == 'desc'].index[0] #find idx of first occurence of 'desc'
    start_of_desc_idx = None
    
    for x in range(first_desc_idx, 0, -1):
        if df.loc[x].asc_desc_marker == 'asc':
            start_of_desc_idx = x
            break
    
    asc_df = df.loc[:start_of_desc_idx-1]
    desc_df = df.loc[start_of_desc_idx:]
    df = asc_df.append(desc_df[-1:0:-1]) #ascending df + reversed descending df
    df = df.reset_index(drop=True)
    return df


def same_values_debit_credit(df):

    #For the rows that have same values in debit and credit columns (because of OCR reading both columns merged as one),
    #adds/subtracts from prev row balance to find if value should be debit or credit, and makes the other value nan
    df = df.reset_index(drop=True)
    
    #Find rows with same debit/credit values
    same_mask = (df['debit'] == df['credit']) & ~df['debit'].isna()
    same_indices = df[same_mask].index
    
    if len(same_indices) == 0:
        return df  #early exit if no rows to process
    
    #Pre-calculate all possible conditions
    prev_balances = df['balance'].shift(1)
    debit_condition = round(prev_balances - df['debit'], 2) == df['balance']
    credit_condition = round(prev_balances + df['credit'], 2) == df['balance']
    
    #Apply corrections in bulk
    df.loc[same_indices & debit_condition, 'credit'] = np.nan
    df.loc[same_indices & credit_condition, 'debit'] = np.nan
    
    return df


def drop_deb_cred_rows(df, drop_dict):
    #Dropping those rows which have amounts in both debit and credit columns (Eg- Total)
    both_amounts_mask = df['debit'].notna() & df['credit'].notna()
    drop_dict['amounts in both debit and credit (after converting 0 to nans)'] = df.loc[both_amounts_mask, 'og_indices'].tolist()
    df = df[~both_amounts_mask]
    return df, drop_dict


def drop_date_particulars_bal_nan(df, drop_dict):
        #Dropping those rows which have NaNs in date, particulars and balance
        nan_date_mask = df['date'].isna()
        nan_particulars_mask = df['particulars'].isna()
        nan_balance_mask = df['balance'].isna()
        drop_dict['date is nan'] = df.loc[nan_date_mask, 'og_indices'].tolist()
        drop_dict['particulars is nan'] = df.loc[nan_particulars_mask, 'og_indices'].tolist()
        drop_dict['balance is nan'] = df.loc[nan_balance_mask, 'og_indices'].tolist()
        valid_rows = ~(nan_date_mask | nan_particulars_mask | nan_balance_mask)
        df = df[valid_rows]
        return df, drop_dict



def solve_ocr_amt_bal_inconsistency(df):
    """
    If the debit or credit column read by the OCR have a suffix or prefix of digits attached due to wrong OCR tabulation,
    this function finds that suffix or prefix and restores the original value.
    
    Eg - If debit value in column is '12342000' but by tallying with the previous row's balance value, we know that the value
    should be '42000', then '123' will be treated as a wrongfully added prefix and will be removed.
    """
    
    #Both debit and credit values merged into one column with respective + or - signs, for ease of calculation
    df = df.copy()
    df["amt"] = df['credit'].fillna(0) - df['debit'].fillna(0)
    df['shifted_bal'] = df['balance'].shift()
    df['calc_bal'] = (df['shifted_bal'] + df['amt']).round(2)
    
    #The indices where inconsistencies show up
    inconsistent_mask = (df['calc_bal'] != df['balance']) & df['calc_bal'].notna()
    if not inconsistent_mask.any():
        return df
    
    #Process inconsistent rows
    inconsistent_indices = df[inconsistent_mask].index
    for idx in inconsistent_indices:
        try:
            bal_diff = round(df.loc[idx, 'shifted_bal'] - df.loc[idx, 'balance'], 2)
            bal_diff_str = str(abs(bal_diff))  #abs for matching
            row_amt_str = str(abs(df.loc[idx, 'amt']))
            
            #Check if difference string is at start or end of amount string
            if (bal_diff_str in row_amt_str and 
                (row_amt_str.startswith(bal_diff_str) or row_amt_str.endswith(bal_diff_str))):
                
                #Apply the correction with proper sign
                corrected_value = abs(bal_diff)
                if df.loc[idx, 'amt'] < 0:
                    df.loc[idx, 'debit'] = corrected_value
                    df.loc[idx, 'credit'] = np.nan
                else:
                    df.loc[idx, 'credit'] = corrected_value  
                    df.loc[idx, 'debit'] = np.nan
                    
        except:
            continue
    
    return df


def split_rows_with_balance_forward_old(df):
    df = df.copy()
    if "particulars" not in df.columns:
        return df

    parts_norm = df["particulars"].astype(str).str.replace("\xa0", " ", regex=False)

    mask = parts_norm.str.contains(r'(?i)\bBALANCE\W*BROUGHT\W*FORWARD\b.+', regex=True)

    rows_to_insert = []
    for idx in df[mask].index:
        row = df.loc[idx].copy()
        if (not pd.isna(row.get("balance"))) and (
            (not pd.isna(row.get("debit"))) or (not pd.isna(row.get("credit")))
        ):
            text = str(row["particulars"]).replace("\xa0", " ")
            m = re.search(r'(?i)\bBALANCE\W*BROUGHT\W*FORWARD\b\s*(.+)', text)
            if m:
                after_text = re.sub(r"\s+", " ", m.group(1)).strip()
                if after_text:
                    new_row = row.copy()
                    new_row["particulars"] = "BALANCE BROUGHT FORWARD"
                    new_row["debit"] = np.nan
                    new_row["credit"] = np.nan
                    new_row["balance"] = row["balance"]

                    df.loc[idx, "balance"] = np.nan
                    df.loc[idx, "particulars"] = after_text

                    rows_to_insert.append((idx, new_row))

    rows_to_insert.sort(key=lambda x: df.index.get_loc(x[0]))
    offset = 0
    for idx, new_row in rows_to_insert:
        pos = df.index.get_loc(idx) + offset
        upper = df.iloc[:pos]
        lower = df.iloc[pos:]
        df = pd.concat([upper, pd.DataFrame([new_row], columns=df.columns), lower], ignore_index=True)
        offset += 1

    return df

def split_rows_with_balance_forward(df):
    try:
        df = df.copy()
        df = df.reset_index(drop=True)
        if "particulars" not in df.columns:
            return df

        parts_norm = df["particulars"].astype(str).str.replace("\xa0", " ", regex=False)

        mask = parts_norm.str.contains(r'(?i)\bBALANCE\W*BROUGHT\W*FORWARD\b.+', regex=True)
        
        # Also include standalone FORWARD/CARRIED FORWARD patterns
        forward_only_mask = parts_norm.str.contains(r'(?i)^(BALANCE\W*)?CARRIED\W*FORWARD$|^FORWARD$', regex=True)
        mask = mask | forward_only_mask

        print(f"Rows to split for BALANCE BROUGHT FORWARD: {df[mask].index.tolist()}")

        rows_to_insert = []
        for idx in df[mask].index:
            row = df.loc[idx].copy()
            if (not pd.isna(row.get("balance"))) and (
                (not pd.isna(row.get("debit"))) or (not pd.isna(row.get("credit")))
            ):
                print(f"Processing row index {idx} with particulars: {row['particulars']}")
                text = str(row["particulars"]).replace("\xa0", " ")
                m = re.search(r'(?i)\bBALANCE\W*BROUGHT\W*FORWARD\b\s*(.+)', text)
                if m:
                    after_text = re.sub(r"\s+", " ", m.group(1)).strip()
                    if after_text:
                        new_row = row.copy()
                        new_row["particulars"] = "BALANCE BROUGHT FORWARD"
                        new_row["debit"] = np.nan
                        new_row["credit"] = np.nan
                        new_row["balance"] = row["balance"]

                        df.loc[idx, "balance"] = np.nan
                        df.loc[idx, "particulars"] = after_text

                        rows_to_insert.append((idx, new_row))
                else:
                    # Handle standalone FORWARD/CARRIED FORWARD cases
                    new_row = row.copy()
                    new_row["particulars"] = text.strip()
                    new_row["debit"] = np.nan
                    new_row["credit"] = np.nan
                    new_row["balance"] = row["balance"]

                    df.loc[idx, "balance"] = np.nan
                    df.loc[idx, "particulars"] = "###"

                    rows_to_insert.append((idx, new_row))
        
        # display(df)

        rows_to_insert.sort(key=lambda x: df.index.get_loc(x[0]))
        # print(f"rows_to_insert: {rows_to_insert}")
        # print("="*50)
        offset = 0
        for idx, new_row in rows_to_insert:
            pos = df.index.get_loc(idx) + offset
            upper = df.iloc[:pos]
            lower = df.iloc[pos:]
            df = pd.concat([upper, pd.DataFrame([new_row], columns=df.columns), lower], ignore_index=True)
            offset += 1
            # display(df)
            # print("="*50)
        return df
    except Exception as e:
        print(f"Error in split_rows_with_balance_forward: {e}")
        return df

def split_and_reverse_revolut(df):
    try:
        # Ensureing date column is proper datetime
        df['date'] = pd.to_datetime(df['date'], errors='coerce')

        df["month_year"] = df["date"].dt.to_period("M")
    
        corrected_month_dfs = []

        for month_year, month_df in df.groupby("month_year"):
            # creating a copy and working on it
            temp = month_df.copy()
            # checking first date and last date of the month to decide if reversal is needed
            first_valid = temp.date.iloc[0]
            last_valid = temp.date.iloc[-1]

            if pd.notna(first_valid) and pd.notna(last_valid) and first_valid > last_valid:
                print(f"Reversing month: {month_year}")
                temp = temp.iloc[::-1].copy()

            corrected_month_dfs.append(temp)

        # Concatenate in correct chronological order
        df = pd.concat(corrected_month_dfs).reset_index(drop=True)
        # Cleanup helper columns
        df.drop(columns=['year_month'], inplace=True, errors='ignore')
        return df
    except Exception as e:
        print(f"Error in split_and_reverse_revolut: {e}")
        return df

def split_last_row_if_merged(df: pd.DataFrame) -> pd.DataFrame:
    """
    Checks only the last row and splits it if it contains merged data.
    Returns the dataframe with last row split if needed, otherwise returns unchanged.
    
    Args:
        df: DataFrame with columns like 'date', 'type', 'description', 'debit', 'credit', 'balance'
    
    Returns:
        DataFrame with last row split if it was merged
    """
    try:
        if df.empty:
            return df
        
        last_idx = df.index[-1]
        last_row = df.iloc[-1]
        
        # Check if last row has multiple values in credit or balance (indicating merge)
        credit = str(last_row.get('credit', ''))
        balance = str(last_row.get('balance', ''))
        
        # Look for multiple numbers separated by spaces
        credit_values = re.findall(r'\d+(?:,\d{3})*(?:\.\d{2})?', credit)
        balance_values = re.findall(r'\d+(?:,\d{3})*(?:\.\d{2})?', balance)
        
        # If no merge detected, return original dataframe
        if len(credit_values) <= 1 and len(balance_values) <= 1:
            return df
        
        # Split the last row
        description = str(last_row.get('description', ''))
        debit = str(last_row.get('debit', ''))
        debit_values = re.findall(r'\d+(?:,\d{3})*(?:\.\d{2})?', debit)
        
        # Create new rows
        new_rows = []
        
        # Row 1: Transaction (no debit, only credit and balance)
        row1 = last_row.copy()
        row1['debit'] = ''  # First row has no debit
        row1['credit'] = credit_values[0] if credit_values else ''
        row1['balance'] = balance_values[0] if balance_values else ''
        
        # Clean description - keep only first line
        desc_lines = [line.strip() for line in description.split('\n') if line.strip()]
        row1['description'] = desc_lines[0] if desc_lines else description
        new_rows.append(row1)
        
        # Row 2: Totals (has debit and credit)
        row2 = last_row.copy()
        row2['description'] = 'Totals'
        row2['type'] = ''
        row2['debit'] = debit_values[0] if debit_values else ''
        row2['credit'] = credit_values[1] if len(credit_values) > 1 else ''
        row2['balance'] = balance_values[1] if len(balance_values) > 1 else ''
        new_rows.append(row2)
        
        # Row 3: End of Report Ledger Balance (only balance, no debit/credit)
        row3 = last_row.copy()
        row3['description'] = 'End of Report Ledger Balance'
        row3['type'] = ''
        row3['debit'] = ''
        row3['credit'] = ''
        row3['balance'] = balance_values[-1] if balance_values else ''
        new_rows.append(row3)
        
        # Create result dataframe: all rows except last + new split rows
        result_df = pd.concat([df.iloc[:-1], pd.DataFrame(new_rows)], ignore_index=True)
        
        return result_df
    except Exception as e:
        print(f"Error occured in splitting last row, {e}")
        return df
    
def fix_multiline_particulars(df):
    try:
    # make a copy of the current df:
        df = df.copy()

        BALANCE_KEYWORDS = [
            "BALANCE BROUGHT FORWARD",
            "BALANCE CARRIED FORWARD"
        ]

        # Iterate through all the index(rows) of df:
        for idx in df.index:
            # print(f"Processing index: {idx}")

            # Check if the current row is a transaction (any of the one debit or credit is not NaN)
            # debit - true , credit - False = and =  False -> not(False) = True so we enter the if condition  , similarly vice versa
            if not (pd.isna(df.loc[idx, 'debit']) and pd.isna(df.loc[idx, 'credit'])):
                combined_parts = []

                # previous index:
                prev = idx - 1
                # print(f"Checking previous rows starting from index: {prev}")

                # walk bakcwards(upward in df) and if for the given backward row if debit and credit both are Nan , then combine the particular in the current row
                while prev in df.index:
                    # particular value at previous index:
                    prev_particular = str(df.at[prev , "particulars"]).strip()

                    if any(k in prev_particular.upper() for k in BALANCE_KEYWORDS):
                        print(f"Encountered BALANCE BROUGHT/CARRIED FORWARD keyword at index {prev}, stopping merge.")
                        break

                    # If both debit and credit are NaN:
                    # Then add the particulars value to combined_parts list

                    if pd.isna(df.at[prev, 'debit']) and pd.isna(df.at[prev, 'credit']):
                        
                        if prev_particular:
                            combined_parts.append(prev_particular)

                        # move to previous row
                        prev -= 1
                    else:
                        break

                # Merge the collected particulars in reverse order (to maintain original sequence)
                if combined_parts:
                    combined_parts.reverse()

                    # Update the particulars of the current transaction row 
                    # curr particular = Combined particulars reversed + current particulars
                    df.at[idx,'particulars'] = " ".join(
                        combined_parts + [str(df.at[idx, 'particulars']).strip()]
                    )
        return df
    
    except Exception as e:
        print(f"Error in fix_multiline_particulars: {e}")
        return df

def assign_brought_forward_dates(df):
    """
    For rows where 'particulars' contains 'BROUGHT FORWARD' and has a non-empty date,
    assign that date to the next row if the next row's date is empty.
    
    Parameters:
    df : pandas DataFrame with 'date' and 'particulars' columns
    
    Returns:
    pandas DataFrame with updated dates
    """
    try:
        # Create a copy to avoid modifying the original
        df_copy = df.copy()
        
        # Iterate through rows (excluding the last one since it has no next row)
        for i in range(len(df_copy) - 1):
            # Check if current row meets the conditions
            current_particulars = str(df_copy.iloc[i]['particulars'])
            current_date = df_copy.iloc[i]['date']
            next_date = df_copy.iloc[i + 1]['date']
            
            # Check conditions:
            # 1. particulars contains "BROUGHT FORWARD"
            # 2. current date is not empty (not NaT, not NaN, not empty string)
            # 3. next row date is empty (NaT, NaN, or empty string)
            if ('BROUGHT FORWARD' in current_particulars and 
                pd.notna(current_date) and 
                current_date != '' and
                (pd.isna(next_date) or next_date == '' or next_date == 'NaT')):
                
                # Assign current date to next row
                df_copy.at[i + 1, 'date'] = current_date
        
        return df_copy
    except Exception as e:
        print(f"Error in assign_brought_forward_dates: {e}")
        return df

def generalised_postprocess_main(df, bank_name, result=None):
    #Takes as input the outputs from find_col_indices()
    #Runs several processes on the dataframe and makes it into a standardized form.
    if "BANK OF SCOTLAND".upper() in bank_name.strip().upper():
        df = split_last_row_if_merged(df)

    df['og_indices'] = df.index #column to keep track of indices from original (raw) dataframe
    drop_dict = {} #to keep track of dropped rows, along with reason for dropping
    

    df, drop_dict = drop_headers_in_rows(df, drop_dict) #drops rows with headers as values, usually at every new page of bank statement
    df = date_handler.date_handler_main(df, result, bank_name) #parses dates of various types with complex logic
    # display(df)
    df, drop_dict = remove_extreme_date_values(df, drop_dict) #removes extreme dates, usually ocr misreads
    df, drop_dict = remove_edge_nat_dates(df, drop_dict) #removes NaT dates from start and end of statement
    df, drop_dict = remove_rows_with_all_nans(df, drop_dict) #removes all rows that have NaN or '' values in all columns
    df, drop_dict = drop_total_credit_debit_rows(df, drop_dict) #drops rows that have total in particulars and amounts in both debit and credit columns
    # display(df)

    #Creates 'debit' and 'credit' columns using 'amt' and 'indicator' colums
    if 'indicator' in df.columns:
        df = indicator_col_postprocess(df)
    #Creates 'debit' and 'credit' columns using 'amt' column 
    if 'amt' in df.columns:
        df = amt_col_postprocess(df)
    # display(df)

    
    #Dropping all those rows where debit, credit, and balance are all NaNs
    df, drop_dict = drop_three_col_nans(df, drop_dict)

    # Splitting and reversing monthly dataframes for Revolut statements
    if bank_name.strip().upper() in ["Revolut Ltd".upper()]:
        print("Splitting df monthwisr and reversing split montly dataframe if needed for Revolut manually")
        df = split_and_reverse_revolut(df)
 
    # Manual override for Narang HSBC UK statements
    if bank_name.strip().upper() in ["HSBC BANK", "HSBC" , "HSBC Bank plc".upper()]:
        print("reversing dataframe for HSBC, HSBC BANK, and HSBC Bank plc manually")
        df = df.iloc[::-1].copy()

    #Reverses dataframe if start date > end date
    last_valid_idx = df.date.last_valid_index()
    if last_valid_idx is not None and df.date.iloc[0] > df.date.loc[last_valid_idx]:
        df = df.iloc[::-1].copy()

    #Adds 'Dr' marker where it is missing in Balance column
    try:
        df = mark_debit_in_bal(df)
    except Exception as e:
        print(e)
        pass

    if 'debit' in df.columns:
        df['debit'] = df['debit'].apply(keep_first_amount)
    if 'credit' in df.columns:
        df['credit'] = df['credit'].apply(keep_first_amount)
    # display(df)
    
    #Extracts values from and standardizes balance, debit and credit cols
    if 'balance' in df.columns:
        df['balance'] = extract_no_from_str(df['balance'])
    if ('debit' in df.columns) and ('credit' in df.columns):
        df['debit'] = extract_no_from_str(df['debit'])
        df['credit'] = extract_no_from_str(df['credit'])
        df.debit = abs(df.debit)
        df.credit = abs(df.credit)

    if "HSBC UK" in bank_name.strip().upper():
        df = fix_multiline_particulars(df)
    
    df, drop_dict = drop_four_col_nans(df, drop_dict) #calling function for second time, drops dr, cr and bal when all are nans
    # if "HSBC UK" not in bank_name.strip().upper():
    #     if "Lloyds".lower().strip() not in bank_name.lower().strip():
    #         if "Accountscore".lower().strip() not in bank_name.lower().strip():
    #             if "BARCLAYS".lower().strip() not in bank_name.lower().strip():
    #                 if "Money".lower().strip() not in bank_name.lower().strip():
    
    excluded_banks = ["HSBC UK", "Lloyds", "Accountscore", "BARCLAYS", "Money", 'Wise','National Westminster Bank',"NATWEST"]
    
    if not any(bank.strip().lower() in bank_name.strip().lower() for bank in excluded_banks):
        df, drop_dict = drop_footer_rows(df, drop_dict) #drops footer rows with keywords like 'Generated on' etc.
    
    
    df, drop_dict = drop_footer_rows_manually(df, drop_dict)
    df = drop_extreme_numeric_values(df) #drops extreme values from debit, credit and balance cols
    df = create_balance_column(df, result=result) #uses debit and credit columns to create balance column
    df = create_debit_credit_cols(df) #uses balance column to create debit and credit column
    # display(df)

    # if abs(df['date'].nunique() - df['balance'].nunique()) < 9:     # removed after generalizing compute_balance function

    if "HSBC UK" in bank_name.strip().upper():
        df = split_rows_with_balance_forward(df) #splits rows that have balance carried forward in particulars column
    # display(df)

    df = compute_balance(df)
    # display(df)

    if 'National Westminster Bank Plc.'.lower() in bank_name.strip().lower() or 'NatWest'.lower() in bank_name.strip().lower():
        df = assign_brought_forward_dates(df)

    df = swap_debit_credit(df, bank_name) #in case of amt-bal inconsistency, tries swapping dr and cr
    # display(df)
    
    df, drop_dict = merge_multiline_main(df, drop_dict) #tries to merge and solve ocr read inconsistencies
    # display(df)

    df, drop_dict = drop_two_col_nans(df, drop_dict) #drops rows with both dr and cr as nans
    
    df, drop_dict = drop_total_rows(df, drop_dict) #drops rows that show totals
    
    df = convert_zero_amt_to_nan(df) #converts zero amounts in dr or cr cols to nan
    
    # try:
    #     df = sort_df(df)
    # except Exception as e:
    #     print(e)

    df = same_values_debit_credit(df) #fixes same value in both dr and cr cols because of ocr misread
    df, drop_dict = drop_deb_cred_rows(df, drop_dict) #drop rows with amt in both dr and cr columns
    df, drop_dict = drop_date_particulars_bal_nan(df, drop_dict) #drops rows with nans in date, particulars or balance
    
    # df = solve_ocr_amt_bal_inconsistency(df)
    
    #Re-ordering dataframe
    df = df[['date', 'particulars', 'debit', 'credit', 'balance', 'og_indices']]
    # display(df)
    # print("===============================")
    try:
        if "HSBC UK" in bank_name.strip().upper():
            df_fraud = metrics_rules_v2.amount_balance_inconsistency(df)
            df_fraud = df_fraud[2]
            # display(df_fraud)

            # only proceed if exactly 2 rows found
            if len(df_fraud) == 2:
                print("entered 2 rows hsbc inconsistency")
                insert_after_idx = df_fraud.index[0]   # e.g. 524
                inconsistent_amt = df_fraud.iloc[1]['inconsistent_amount']
                reason_type = df_fraud.iloc[1]['reason']
                first_row = df_fraud.iloc[0]

                # Decide debit/credit based on reason
                if reason_type == 'Excess Balance':
                    debit_val = inconsistent_amt
                    credit_val = np.nan
                    new_balance = first_row['balance'] - inconsistent_amt
                elif reason_type == 'Deficit Balance':
                    debit_val = np.nan
                    credit_val = inconsistent_amt
                    new_balance = first_row['balance'] + inconsistent_amt

                # Create new row
                new_row = pd.DataFrame({
                    'date': [first_row['date']],
                    'particulars': ['##'],
                    'debit': [debit_val],
                    'credit': [credit_val],
                    'balance': [new_balance],
                    'og_indices': [-1]  # placeholder
                })

                # display(new_row)

                # Insert new row after the specified index
                df = pd.concat(
                    [df.iloc[:insert_after_idx+1], new_row, df.iloc[insert_after_idx+1:]]
                ).reset_index(drop=True)

            elif len(df_fraud) == 3:
                print("entered 3 rows hsbc inconsistency")
                prev_idx = df_fraud.index[0]   # previous (the good row)
                mid_idx  = df_fraud.index[1]   # row with wrong balance to correct

                 # --- compute expected balance for the middle row using prev row and mid row amounts ---
                prev_balance = df.loc[prev_idx, 'balance']

                # take debit/credit from df_fraud middle row (safer than trusting df)
                mid_debit = df_fraud.iloc[1].get('debit', 0)
                mid_credit = df_fraud.iloc[1].get('credit', 0)

                # treat NaN as 0
                if pd.isna(mid_debit): mid_debit = 0
                if pd.isna(mid_credit): mid_credit = 0

                expected_mid_balance = prev_balance - mid_debit + mid_credit
                print(f"Expected mid balance: {expected_mid_balance}")

                # write corrected balance into original df
                df.loc[mid_idx, 'balance'] = expected_mid_balance
                pass
    except Exception as e:
        print(f"Error inserting HSBC inconsistency row: {e}")
        pass

    #Adding columns to dataframe that helps in computing metrics and creating graphs
    df = standardizer_cols.standardizer_cols_main(df)

    return df, drop_dict


def generalised_postprocess_main_optimize(df, bank_name, result=None):
    #Takes as input the outputs from find_col_indices()
    #Runs several processes on the dataframe and makes it into a standardized form.
    # if "BANK OF SCOTLAND".upper() in bank_name.strip().upper():
    #     df = split_last_row_if_merged(df)
    df['og_indices'] = df.index #column to keep track of indices from original (raw) dataframe
    drop_dict = {} #to keep track of dropped rows, along with reason for dropping
    

    df["date"] = pd.to_datetime(df["date"].str[:10], format="%Y-%m-%d")
    # df = date_handler.date_handler_main(df, result, bank_name) #parses dates of various types with complex logic
    # display(df)
    # df, drop_dict = remove_extreme_date_values(df, drop_dict) #removes extreme dates, usually ocr misreads
    # df, drop_dict = remove_edge_nat_dates(df, drop_dict) #removes NaT dates from start and end of statement
    # df, drop_dict = remove_rows_with_all_nans(df, drop_dict) #removes all rows that have NaN or '' values in all columns
    # df, drop_dict = drop_total_credit_debit_rows(df, drop_dict) #drops rows that have total in particulars and amounts in both debit and credit columns
    # display(df)

    #Creates 'debit' and 'credit' columns using 'amt' and 'indicator' colums
    if 'indicator' in df.columns:
        df = indicator_col_postprocess(df)
    #Creates 'debit' and 'credit' columns using 'amt' column 
    if 'amt' in df.columns:
        df = amt_col_postprocess(df)
    # display(df)

    
    #Dropping all those rows where debit, credit, and balance are all NaNs
    # df, drop_dict = drop_three_col_nans(df, drop_dict)

    #Reverses dataframe if start date > end date

    last_valid_idx = df.date.last_valid_index()
    if last_valid_idx is not None and df.date.iloc[0] > df.date.loc[last_valid_idx]:
        df = df.iloc[::-1].copy()

    #Adds 'Dr' marker where it is missing in Balance column

    try:
        df = mark_debit_in_bal(df)
    except Exception as e:
        print(e)
        pass

    if 'debit' in df.columns:
        df['debit'] = df['debit'].apply(keep_first_amount)
    if 'credit' in df.columns:
        df['credit'] = df['credit'].apply(keep_first_amount)
    # display(df)
    
    #Extracts values from and standardizes balance, debit and credit cols
    if 'balance' in df.columns:
        df['balance'] = extract_no_from_str(df['balance'])
    if ('debit' in df.columns) and ('credit' in df.columns):
        df['debit'] = extract_no_from_str(df['debit'])
        df['credit'] = extract_no_from_str(df['credit'])
        df.debit = abs(df.debit)
        df.credit = abs(df.credit)
    # display(df)


    # df, drop_dict = drop_four_col_nans(df, drop_dict) #calling function for second time, drops dr, cr and bal when all are nans
    
    # df, drop_dict = drop_footer_rows_manually(df, drop_dict)

    # df = drop_extreme_numeric_values(df) #drops extreme values from debit, credit and balance cols
    df = create_balance_column(df, result=result) #uses debit and credit columns to create balance column
    df = create_debit_credit_cols(df) #uses balance column to create debit and credit column
    # display(df)

    # if abs(df['date'].nunique() - df['balance'].nunique()) < 9:     # removed after generalizing compute_balance function

    df = compute_balance(df)
    # display(df)


    # df = swap_debit_credit(df, bank_name) #in case of amt-bal inconsistency, tries swapping dr and cr
    # # display(df)
    
    # df, drop_dict = drop_two_col_nans(df, drop_dict) #drops rows with both dr and cr as nans
    
    # df, drop_dict = drop_total_rows(df, drop_dict) #drops rows that show totals
    
    df = convert_zero_amt_to_nan(df) #converts zero amounts in dr or cr cols to nan

    # df = same_values_debit_credit(df) #fixes same value in both dr and cr cols because of ocr misread
    # df, drop_dict = drop_deb_cred_rows(df, drop_dict) #drop rows with amt in both dr and cr columns
    # df, drop_dict = drop_date_particulars_bal_nan(df, drop_dict) #drops rows with nans in date, particulars or balance
    
    
    #Re-ordering dataframe
    df = df[['date', 'particulars', 'debit', 'credit', 'balance', 'og_indices']]
    # display(df)

    #Adding columns to dataframe that helps in computing metrics and creating graphs
    df = standardizer_cols.standardizer_cols_main(df)

    return df, drop_dict