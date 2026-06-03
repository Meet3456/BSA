import numpy as np
import pandas as pd
import utils.common_functions as common_functions


def calc_summary_metrics(df):

    results = {}

    #Calculating opening balance
    brought_forward_row = ''.join(df.particulars.iloc[0].lower().split())
    if 'broughtforward' in brought_forward_row or 'b/f' in brought_forward_row or 'startbalance' in brought_forward_row or 'openingbalance' in brought_forward_row:
        results['opening_balance'] = df.balance_plus_overdraft.iloc[0]
    elif np.isnan(df.debit.iloc[0]):
        results['opening_balance'] = round(df.balance_plus_overdraft.iloc[0] - df.credit.iloc[0], 2)
    elif np.isnan(df.credit.iloc[0]):
        results['opening_balance'] = round(df.balance_plus_overdraft.iloc[0] + df.debit.iloc[0], 2)

    #Calculating other metrics
    results['closing_balance'] = df.balance_plus_overdraft.iloc[-1]
    results['avg_balance'] = round(df.balance_plus_overdraft.mean(), 2)
    results['overall_debits'] = round(df.debit.sum(), 2)
    results['overall_credits'] = round(df.credit.sum(), 2)
    results['debit_count'] = df.debit.count()
    results['credit_count'] = df.credit.count()
    
    return results

def calc_summary_metrics_overdraft_adjusted(final_df, basic_information_list):

    # Create overdraft column with default value
    final_df["overdraft"] = None

    # Loop through each month information from basic_information_list
    for month_info in basic_information_list:
        for month_key, info in month_info.items():

            overdraft_limit = info.get("Overdraft Limit")

            statement_start = pd.to_datetime(info.get("Statement Start"), errors="coerce")
            statement_end = pd.to_datetime(info.get("Statement End"), errors="coerce")

            # Add overdraft value to transactions within this statement period
            mask = (
                (final_df["date"] >= statement_start) &
                (final_df["date"] <= statement_end)
            )

            final_df.loc[mask, "overdraft"] = overdraft_limit
    final_df["balance_plus_overdraft"] = final_df["balance"] + final_df["overdraft"]
    final_df["balance_plus_overdraft"] = final_df["balance"] + final_df["overdraft"]

    return final_df

def format_summary_metrics(metrics_dict):

    for key, value in metrics_dict.items():
        if 'count' in key:
            continue
        metrics_dict[key] = common_functions.to_INR(round(value, 2))
    
    return metrics_dict
    

def get_top_3_trans(df, tran_type=''):
    top_trans = df[tran_type].nlargest(3).values
    top_trans_dates = [x.strftime(format='%d %b %Y') for x in df.loc[df[tran_type].nlargest(3).index].date]
    top_trans_lines = []
    for x in range(3):
        try:
            top_trans_lines.append(common_functions.to_INR(top_trans[x]) + " on " + top_trans_dates[x])
        except:
            top_trans_lines.append(None)
    return top_trans_lines


def get_account_summary_full(df,basic_information_list, for_excel=False):
    
    # ACCOUNT SUMMARY METRICS
    df = calc_summary_metrics_overdraft_adjusted(df,basic_information_list)
    summary_metrics = calc_summary_metrics(df)
    if for_excel:
        return summary_metrics

    # Format metrics for display
    summary_metrics_html = format_summary_metrics(summary_metrics)

    # Top-3 transactions without making a full copy of the DataFrame
    top_debits_lines_html = get_top_3_trans(df, 'debit')
    top_credits_lines_html = get_top_3_trans(df, 'credit')

    return summary_metrics_html, top_debits_lines_html, top_credits_lines_html