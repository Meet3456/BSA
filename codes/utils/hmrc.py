import pandas as pd

def get_hmrc_transactions(df):

    result_df = df[["date", "particulars", "debit", "credit", "balance"]].copy()
    rows_to_process = pd.Series([True] * len(result_df), index=result_df.index)
    
    if rows_to_process.any():
        # Find matches for each credit transaction
        for idx in result_df[rows_to_process].index:
            particulars = result_df.at[idx, "particulars"]
            if "hmrc" in particulars.lower():
                is_matched = True
            else:
                is_matched = False            
            result_df.at[idx, "is_matched"] = is_matched

    result_df = result_df[result_df['is_matched'] == True]
    return result_df