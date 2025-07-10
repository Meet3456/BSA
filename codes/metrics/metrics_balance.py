import utils.common_functions as common_functions


def get_num_of_months(df):
    #Input dataframe
    return (12 *(df.date.max().year - df.date.min().year) + (df.date.max().month - df.date.min().month)) + 1   

def get_metrics_for_balance(df):
    metrics_for_balance_html = {}
    metrics_for_balance_html['num_months'] = get_num_of_months(df)
    metrics_for_balance_html['max_bal'] = common_functions.to_INR(df.balance.max())
    metrics_for_balance_html['max_bal_date'] = df.date[df.balance.idxmax()  if df.balance.idxmax()==df.balance.idxmax() else df.index[0]].strftime(format='%d %b %Y')
    # metrics_for_balance_html['max_bal_date'] = df.date[df.balance.idxmax()].strftime(format='%d %b %Y')
    metrics_for_balance_html['min_bal'] = common_functions.to_INR(df.balance.min())
    metrics_for_balance_html['min_bal_date'] = df.date[df.balance.idxmin()  if df.balance.idxmin()==df.balance.idxmin() else df.index[0]].strftime(format='%d %b %Y')
    # metrics_for_balance_html['min_bal_date'] = df.date[df.balance.idxmin()].strftime(format='%d %b %Y')
    metrics_for_balance_html['avg_bal'] = common_functions.to_INR(df.balance.mean())
    metrics_for_balance_html['max_deb'] = common_functions.to_INR(df.debit.max())
    metrics_for_balance_html['max_deb_date'] = df.date[df.debit.idxmax() if df.debit.idxmax()==df.debit.idxmax() else df.index[0]].strftime(format='%d %b %Y')
    # metrics_for_balance_html['max_deb_date'] = df.date[df.debit.idxmax()].strftime(format='%d %b %Y')
    metrics_for_balance_html['max_cred'] = common_functions.to_INR(df.credit.max())
    metrics_for_balance_html['max_cred_date'] = df.date[df.credit.idxmax() if df.credit.idxmax()==df.credit.idxmax() else df.index[0]].strftime(format='%d %b %Y')
    # metrics_for_balance_html['max_cred_date'] = df.date[df.credit.idxmax()].strftime(format='%d %b %Y')
    metrics_for_balance_html['pct_change_per_month'] = str(round(df.groupby('g_month_plus_year',sort=False).mean().pct_change().balance.mean() * 100,2)) + '%'

    return metrics_for_balance_html