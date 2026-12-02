import pandas as pd
import numpy as np
import json
import data_standardization.generalised_postprocess as generalised_postprocess
from data_standardization import standardizer_cols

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


def convert_df_to_json(json_bs):
    transactions = json_bs['report']['items'][0]['accounts'][0]['transactions']
    balances = json_bs['report']['items'][0]['accounts'][0]['historical_balances']

    rows = []
    for transaction in transactions:
        date = pd.to_datetime(transaction.get('date'), format='%Y-%m-%d', errors='coerce')
        particulars = transaction.get('original_description', '')
        amount = transaction['amount']
        credit = np.nan
        debit = np.nan
        if amount < 0:
            credit = abs(amount)
        else:
            debit = amount
        balance = np.nan
        rows.append([date, particulars, credit, debit, balance])
        df = pd.DataFrame(rows, columns=["date", "particulars", "credit", "debit", "balance"])

    for balance in balances:
        date = pd.to_datetime(balance.get('date'), format='%Y-%m-%d', errors='coerce')
        bal_amt = balance['current']
        matching_rows = df[df['date'] == date]
        if len(matching_rows)>0:
            last_index = matching_rows.index[-1]
            df.at[last_index, 'balance'] = bal_amt

    # display(df.head(100))
    df = compute_balance(df)
    df = standardizer_cols.standardizer_cols_main(df)
    return df, json_bs