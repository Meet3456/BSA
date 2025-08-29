from loguru import logger
import pandas as pd
import json
import math
import numpy as np
from typing import Dict, List, Any, Union
import holidays

def process_transaction_dict(opening_balance,transactions):
  
    df = pd.DataFrame(transactions)
    df_non_true = df[df['is_matched'] == True]
    total_non_true_credits = round(df_non_true.credit.sum(), 2) # sum of transactions of compzny internal ppl, hence we call them non true and match them with non true transactions keywords and and if the keywords of a transaction match is_matched then those transactions fall under non true.
    no_non_true_credits = df_non_true.credit.count()

    df = df[df['is_matched'] == False] # define transactions of non compNY basically companys external transactions

    balance = opening_balance
    calculated_balances = []

    for _,row in df.iterrows():
        credit = row["credit"] if pd.notnull(row["credit"]) else 0.0
        debit = row["debit"] if pd.notnull(row["debit"]) else 0.0
        balance = round(balance + credit - debit,2)
        calculated_balances.append(balance)

    df["balance"] = calculated_balances

    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df = df.where(pd.notnull(df), None)

    float_cols = df.select_dtypes(include=['float64', 'float32']).columns
    df[float_cols] = df[float_cols].round(2)

    df = df.replace({np.nan: None})

 
    return (df,total_non_true_credits,no_non_true_credits)

def daily_balances_json(df, opening_balance,total_non_true_credits,no_non_true_credits):
    """
    Generates a JSON object with daily open and close balances for each month in the DataFrame.

    Parameters:
    df (pd.DataFrame): Input DataFrame with bank transactions.
                       Requires columns: 'date' (datetime), 'debit' (numeric),
                       'credit' (numeric), 'balance' (numeric).

    Returns:
    dict: A dictionary where keys are month-year strings (e.g., "Aug 2024")
          and values are lists of dictionaries, each representing a day
          with 'date', 'open', and 'close' balances. Returns {} on error.
    """
    try:
        df["date"] = pd.to_datetime(df["date"])
        daily_closing_df = df.groupby("date").last()
        daily_closing_df = daily_closing_df[["balance"]] # Keep only the balance
        min_max_daterange = pd.date_range(daily_closing_df.index[0], daily_closing_df.index[-1], freq="D")
        daily_closing_df = daily_closing_df.reindex(min_max_daterange, method="ffill")
        daily_closing_df = daily_closing_df.reset_index().rename(columns={"index": "date"})

        if daily_closing_df.empty:
            logger.warning("No data after grouping by date. Returning empty JSON.")
            return {}

        # daily_closing_df = daily_closing_df.reset_index()
        min_year = daily_closing_df['date'].min().year
        max_year = daily_closing_df['date'].max().year
        uk_holidays = holidays.UK(years=range(min_year, max_year + 1))

        # Filter out weekends and UK holidays
        daily_closing_df = daily_closing_df[daily_closing_df['date'].dt.dayofweek < 5]
        daily_closing_df = daily_closing_df[~daily_closing_df['date'].dt.date.isin(uk_holidays.keys())] 
      
        daily_closing_df["open"] = daily_closing_df.balance.shift(1)
        daily_closing_df["close"] = daily_closing_df.balance # Use the actual balance for the day as close

        # Create helper column for grouping by month/year
        daily_closing_df["month_and_year"] = (daily_closing_df.date.dt.month_name().str.slice(stop=3) + " " + daily_closing_df.date.dt.year.astype(str))
        daily_closing_df["open"][0] = opening_balance
        daily_balance_json = {}

        for month_year_str, month_data in daily_closing_df.groupby("month_and_year", sort=False):
            output_df = month_data[["date", "open", "close"]].copy()
            output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")
            daily_balance_json[month_year_str] = output_df.to_dict(orient='records')
        
        def sanitize_for_json(obj) -> Union[None, int, float, str, bool, List[Any], Dict[str, Any]]:
            if isinstance(obj, float):
                if math.isnan(obj) or math.isinf(obj):
                    return None
                return obj
            elif isinstance(obj, (np.integer, np.floating)):
                    return sanitize_for_json(obj.item())
            elif isinstance(obj, (list, tuple)):
                    return [sanitize_for_json(item) for item in obj]
            elif isinstance(obj, dict):
                    return {key: sanitize_for_json(value) for key, value in obj.items()}
            return obj

        result = {"total_non_true_credits" : total_non_true_credits,
                "no_non_true_credits" : no_non_true_credits,
            "daily_balance_json" : daily_balance_json}


        return sanitize_for_json(result)


    except Exception as e:
        logger.exception(f"Error generating daily balances JSON: {str(e)}")
        return {}



