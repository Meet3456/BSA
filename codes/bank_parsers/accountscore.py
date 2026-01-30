import pandas as pd
import numpy as np

import pandas as pd
import re

import pandas as pd
import re

# Define regex pattern for valid date formats
# Pattern matches: "DD MMM YYYY" or "DD MMM"
# DD: 1-2 digits
# MMM: 3 letter month abbreviation (JAN, FEB, MAR, APR, MAY, JUN, JUL, AUG, SEP, OCT, NOV, DEC)
# YYYY: 4 digits (optional)
DATE_PATTERN = r'^\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}$'

def is_valid_date(val):
    """
    Check if value is valid (NaN, empty, or matches date format).
    
    Valid formats:
    - NaN/null
    - Empty string
    - DD Month YYYY (e.g., "12 June 2025", "24 July 2025", "24 September 2025")
    """
    # Check for NaN
    if pd.isna(val):
        return True
    
    # Convert to string and strip whitespace
    val_str = str(val).strip()
    
    # Check for empty string
    if val_str == '':
        return True
    
    # Check if matches date pattern (case-insensitive for month)
    if re.match(DATE_PATTERN, val_str, re.IGNORECASE):
        return True
    
    return False

def drop_invalid_date_rows(df):
    """
    Drop rows where the date column contains anything other than:
    - NaN
    - Empty string
    - Valid date formats like "11 JUN 2025" or "12 JUN"
    """
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Reset index to work with integer positions
    df = df.reset_index(drop=True)
    
    # Create mask for valid rows
    valid_mask = df['date'].apply(is_valid_date)
    
    # Keep only valid rows
    df_filtered = df[valid_mask].reset_index(drop=True)
    
    # Print info about dropped rows
    dropped_count = len(df) - len(df_filtered)
    if dropped_count > 0:
        print(f"Dropped {dropped_count} rows with invalid date format")
        # invalid_dates = df[~valid_mask]['date'].unique()
        # print(f"Invalid date values found: {invalid_dates}")
    
    return df_filtered

def drop_rows_with_empty_particulars(df):
    """
    Drop rows where the 'particulars' column is empty (NaN, None, or empty string).
    
    Args:
        df: pandas DataFrame
        
    Returns:
        DataFrame with rows dropped where 'particulars' is empty
    """
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Reset index to work with integer positions
    df = df.reset_index(drop=True)
    
    # Check if particulars column exists
    if 'particulars' not in df.columns:
        raise ValueError("Column 'particulars' not found in DataFrame")
    
    # Create mask for non-empty rows
    # This checks for: not NaN, not None, and not empty string (after stripping whitespace)
    non_empty_mask = (
        df['particulars'].notna() & 
        (df['particulars'].astype(str).str.strip() != '')
    )
    
    # Keep only non-empty rows
    df_filtered = df[non_empty_mask].reset_index(drop=True)
    
    # Print info about dropped rows
    dropped_count = len(df) - len(df_filtered)
    if dropped_count > 0:
        print(f"Dropped {dropped_count} rows where 'particulars' was empty")
    
    return df_filtered

import pandas as pd
import re

# Define regex pattern for valid numeric format
# Matches formats like: 6,000.00, 18.00, 162.59, 1,234,567.89
# Optional comma-separated thousands, required decimal with 2 digits
NUMERIC_PATTERN = r'^\d{1,3}(,\d{3})*\.\d{2}$'

def is_valid_numeric(val):
    """
    Check if value is valid (NaN, empty, or matches numeric format).
    
    Valid formats:
    - NaN/null
    - Empty string
    - Numbers like: 6,000.00, 18.00, 162.59
    """
    # Check for NaN
    if pd.isna(val):
        return True
    
    # Convert to string and strip whitespace
    val_str = str(val).strip()
    
    # Check for empty string
    if val_str == '':
        return True
    
    # Check if matches numeric pattern
    if re.match(NUMERIC_PATTERN, val_str):
        return True
    
    return False

def drop_invalid_numeric_rows(df):
    """
    Drop rows where credit, debit, or balance columns contain invalid values.
    
    Valid values are:
    - NaN/empty
    - Numeric format: X,XXX.XX (e.g., 6,000.00, 18.00, 162.59)
    
    Any row with invalid format in credit, debit, OR balance will be dropped.
    """
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Reset index to work with integer positions
    df = df.reset_index(drop=True)
    
    # Check if columns exist
    required_cols = ['credit', 'debit', 'balance']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found in DataFrame")
    
    # Create masks for valid values in each column
    credit_valid = df['credit'].apply(is_valid_numeric)
    debit_valid = df['debit'].apply(is_valid_numeric)
    balance_valid = df['balance'].apply(is_valid_numeric)
    
    # Keep only rows where ALL three columns are valid
    all_valid_mask = credit_valid & debit_valid & balance_valid
    
    # Keep only valid rows
    df_filtered = df[all_valid_mask].reset_index(drop=True)
    
    # Print info about dropped rows
    dropped_count = len(df) - len(df_filtered)
    if dropped_count > 0:
        print(f"Dropped {dropped_count} rows with invalid credit/debit/balance format")
        
        # # Show which rows had issues
        # invalid_rows = df[~all_valid_mask]
        # if len(invalid_rows) > 0:
        #     # print("\nInvalid values found:")
        #     if not credit_valid.all():
        #         invalid_credits = df[~credit_valid]['credit'].unique()
        #         print(f"  Invalid credits: {invalid_credits}")
        #     if not debit_valid.all():
        #         invalid_debits = df[~debit_valid]['debit'].unique()
        #         print(f"  Invalid debits: {invalid_debits}")
        #     if not balance_valid.all():
        #         invalid_balances = df[~balance_valid]['balance'].unique()
        #         print(f"  Invalid balances: {invalid_balances}")
    
    return df_filtered

def merge_empty_rows(df):
    """
    Merge rows where credit, debit, and balance are all empty with the next non-empty row.
    Transfers date and appends particulars to the next valid row.
    """
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Reset index to work with integer positions
    df = df.reset_index(drop=True)
    
    # Helper function to check if a value is empty
    def is_empty(val):
        if pd.isna(val):
            return True
        if isinstance(val, str) and val.strip() == '':
            return True
        return False
    
    # List to track rows to delete
    rows_to_drop = []
    
    # Iterate through rows
    i = 0
    while i < len(df):
        # Check if current row has empty credit, debit, and balance
        credit_empty = is_empty(df.at[i, 'credit'])
        debit_empty = is_empty(df.at[i, 'debit'])
        balance_empty = is_empty(df.at[i, 'balance'])
        
        if credit_empty and debit_empty and balance_empty:
            # Store current row's date and particulars
            current_date = df.at[i, 'date']
            current_particulars = df.at[i, 'particulars'] if not is_empty(df.at[i, 'particulars']) else ''
            
            # Find next row with non-empty credit/debit and balance
            j = i + 1
            found_target = False
            
            while j < len(df):
                next_credit_empty = is_empty(df.at[j, 'credit'])
                next_debit_empty = is_empty(df.at[j, 'debit'])
                next_balance_empty = is_empty(df.at[j, 'balance'])
                
                # Check if next row has either credit or debit filled AND balance filled
                if (not next_credit_empty or not next_debit_empty) and not next_balance_empty:
                    # Transfer date if current row has a date
                    if not is_empty(current_date):
                        df.at[j, 'date'] = current_date
                    
                    # Append particulars
                    if current_particulars:
                        existing_particulars = df.at[j, 'particulars'] if not is_empty(df.at[j, 'particulars']) else ''
                        df.at[j, 'particulars'] = f"{current_particulars} {existing_particulars}".strip()
                    
                    # Mark current row for deletion
                    rows_to_drop.append(i)
                    found_target = True
                    break
                
                j += 1
            
            # If no target found, keep the row as is
            if not found_target:
                print(f"Warning: Row {i} has empty credit/debit/balance but no valid target row found.")
        
        i += 1
    
    # Drop the marked rows
    df = df.drop(rows_to_drop).reset_index(drop=True)
    
    return df

def postprocess_df(df):
    """
    Post-process the DataFrame.
    """
    # display(df.head(300))
    # df = drop_invalid_date_rows(df)
    df = drop_rows_with_empty_particulars(df)
    # df = drop_invalid_numeric_rows(df)
    # display(df)
    # df = merge_empty_rows(df)
    return df