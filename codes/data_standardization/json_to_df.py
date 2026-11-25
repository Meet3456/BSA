import pandas as pd
import numpy as np
import json,time
import data_standardization.generalised_postprocess as generalised_postprocess
from data_standardization import standardizer_cols

from collections import OrderedDict
from decimal import Decimal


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



def convert_json_to_df(data):
    ss1 = time.time()
    result = reorder(data['data']['categorisedTransactions']['transactions'])
    df = pd.DataFrame(result)
    df = df[
        [
            'postDate',
            'vendorDescription',
            'description',
            'amount',
            'originalRunningBalance',
            'direction',
            'primaryCategoryDescription'
        ]
    ]
    # Keep raw date strings here; generalised_postprocess parses them to datetime.
    df['description'] = (
        df['description'].fillna('') + ' ' +
        df['vendorDescription'].fillna('') + ' ' +
        df['primaryCategoryDescription'].fillna('')
    ).str.strip()

    df.drop(columns=['vendorDescription'], inplace=True)

    df.rename(columns={
    "postDate": "date",
    "description": "particulars",
    "amount": "amt",
    "originalRunningBalance": "balance"
    }, inplace=True)

    direction = df['direction'].astype(str).str.strip().str.casefold()
    df['debit'] = df['amt'].where(direction.eq('debit'))
    df['credit'] = df['amt'].where(direction.eq('credit'))
    df.drop(columns=['amt', 'direction'], inplace=True)
    opening_balance_amt = data['data']['balances'][0]['data']['balances'][-1]['available']
    df = recompute_balance(df,opening_balance_amt)
    print("first time post prosess ",time.time()-ss1)
    s2=time.time()
    # df, drop_dict = generalised_postprocess.generalised_postprocess_main(df, "Accountscore", None)
    df, drop_dict = generalised_postprocess.generalised_postprocess_main_optimize(df, "Accountscore", None)
    print("time post prosess",time.time()-s2)
    return df,data



def d(x):
    """Money as Decimal (avoids float drift)."""
    return Decimal(str(x)).quantize(Decimal("0.01"))


def signed(txn):
    amt = d(txn["amount"])
    return amt if txn["direction"].lower() == "credit" else -amt


def tx_date(txn):
    return txn["postDate"][:10]  # 'YYYY-MM-DD'


def opening_balance(txns):
    """Opening balance = balance after the earliest-date txns, rewound.

    Closing balance of the first day minus the sum of that day's signed
    amounts. The closing balance of a day is the runningBalance of the
    txn that was last in the *source* order for that day, which is
    order-independent in value (checked below).
    """
    first_day = min(tx_date(t) for t in txns)
    day = [t for t in txns if tx_date(t) == first_day]
    # source order is balance-consistent, so the last row of the day (in
    # source order) carries the day's closing balance
    last_src = max(day, key=lambda t: txns.index(t))
    return d(last_src["runningBalance"]) - sum(signed(t) for t in day)


def reorder(txns):
    txns = list(txns)
    bal = opening_balance(txns)

    # group by date, keep dates ascending
    by_day = OrderedDict()
    for t in sorted(txns, key=tx_date):
        by_day.setdefault(tx_date(t), []).append(t)

    out = []
    for day, items in by_day.items():
        # same-day sequence: smallest absolute amount first
        # (stable sort -> ties keep their original relative order)
        items = sorted(items, key=lambda t: abs(d(t["amount"])))
        for t in items:
            bal += signed(t)
            t = dict(t)
            t["originalRunningBalance"] = t["runningBalance"]
            t["runningBalance"] = float(bal)
            out.append(t)

    # reindex
    for i, t in enumerate(out):
        t["sequence"] = i
    return out


def check_chain(txns):
    """Sanity check: every balance == previous balance + signed amount."""
    prev = None
    for t in txns:
        if prev is not None and d(t["runningBalance"]) != prev + signed(t):
            return False
        prev = d(t["runningBalance"])
    return True

def recompute_balance(df, opening_balance=0):
    """
    Recalculate running balance row by row:
      credit present -> balance += credit
      debit present  -> balance -= debit
    opening_balance = balance before the first transaction
    (PDF: 159,313.00 after first credit 7,518.57 -> 151,794.43).
    Rows must stay in statement order (don't sort by date alone,
    since many rows share the same date).
    """
    df = df.copy()
    debit = df["debit"].fillna(0)
    credit = df["credit"].fillna(0)

    balances = []
    bal = opening_balance
    for d, c in zip(debit, credit):
        if c > 0:
            bal += c
        if d > 0:
            bal -= d
        balances.append(round(bal, 2))

    df["balance"] = balances
    return df