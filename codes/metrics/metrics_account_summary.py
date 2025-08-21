import numpy as np

import utils.common_functions as common_functions


def calc_summary_metrics(df):

    results = {}

    #Calculating opening balance
    brought_forward_row = ''.join(df.particulars.iloc[0].lower().split())
    if 'broughtforward' in brought_forward_row or 'b/f' in brought_forward_row or 'startbalance' in brought_forward_row or 'openingbalance' in brought_forward_row:
        results['opening_balance'] = df.balance.iloc[0]
    elif np.isnan(df.debit.iloc[0]):
        results['opening_balance'] = round(df.balance.iloc[0] - df.credit.iloc[0], 2)
    elif np.isnan(df.credit.iloc[0]):
        results['opening_balance'] = round(df.balance.iloc[0] + df.debit.iloc[0], 2)

    #Calculating other metrics
    results['closing_balance'] = df.balance.iloc[-1]
    results['avg_balance'] = round(df.balance.mean(), 2)
    results['overall_debits'] = round(df.debit.sum(), 2)
    results['overall_credits'] = round(df.credit.sum(), 2)
    results['debit_count'] = df.debit.count()
    results['credit_count'] = df.credit.count()
    
    return results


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


def get_account_summary_full(df, for_excel=False):
    
    # ACCOUNT SUMMARY METRICS
    summary_metrics = calc_summary_metrics(df)
    if for_excel:
        return summary_metrics

    # Format metrics for display
    summary_metrics_html = format_summary_metrics(summary_metrics)

    # Top-3 transactions without making a full copy of the DataFrame
    top_debits_lines_html = get_top_3_trans(df, 'debit')
    top_credits_lines_html = get_top_3_trans(df, 'credit')

    return summary_metrics_html, top_debits_lines_html, top_credits_lines_html