import numpy as np

import common_functions

# def get_cat_percents(df):
#     #Calculates percentage values out of 100 for each category (UPI, ATM, IMPS, etc.)
#     totals = {'credit': df['credit'].sum(),
#               'debit': df['debit'].sum()}
#     cat_dict = df.groupby(['category']).sum()[['debit','credit']].to_dict()
    
#     cat_percent_dict = {'debit':{},
#                         'credit':{}}
#     for key,value in cat_dict.items():
#         for subkey, subvalue in value.items():
#             if subvalue == 0:
#                 continue
#             cat_percent_dict[key][subkey] = round(subvalue/totals[key]*100,2)

#     for x in cat_percent_dict:
#         for key,value in cat_percent_dict[x].items():
#             cat_percent_dict[x][key] = str(cat_percent_dict[x][key]) + '%'

#     return cat_percent_dict


# def metrics_for_others(df):
#     #Groups all of the metrics together and outputs a dictionary
#     cat_percent_dict = get_cat_percents(df)
    

#     summary_metrics_dict = {
#         'cat_percent_credit': cat_percent_dict['credit'],
#         'cat_percent_debit': cat_percent_dict['debit'],
        
#         }
#     return summary_metrics_dict


def get_income_percents(df):
    #percent_income_spent: (Sum of all Debits)/(Sum of all Credits)*100
    #percent_income_saved: (100 - percent_income_spent)
    gdf = df.groupby(['month']).sum()
    percent_income_spent = (gdf.debit/gdf.credit*100).mean()
    if np.isinf(percent_income_spent):
        percent_income_spent = gdf.debit.sum()/gdf.credit.sum() * 100

    percent_income_saved = ((gdf.credit-gdf.debit)/gdf.credit*100).mean()
    if np.isinf(percent_income_saved):
        percent_income_saved = (gdf.credit-gdf.debit).sum()/(gdf.credit.sum())*100

    return {'percent_income_spent': percent_income_spent,
            'percent_income_saved': percent_income_saved}


def get_metrics_for_overview(df):

    #For the key, value pairs in focus
    income_percent_dict = get_income_percents(df)
    metrics_overview_focus_html = {
        'percent_income_spent': str(round(income_percent_dict['percent_income_spent'],2)) + '%',
        'percent_income_saved': str(round(income_percent_dict['percent_income_saved'],2)) + '%',
        'total_tran' : df.debit.count() + df.credit.count(),
    }

    #For mab graph
    max_mab_amt = common_functions.to_INR(round(df.groupby(['g_month_plus_year'], sort=False).mean()['balance'].max(),2))
    max_mab_date = str(df.groupby(['g_month_plus_year'], sort=False).mean()['balance'].idxmax().strftime(format='%B %Y'))
    min_mab_amt = common_functions.to_INR(round(df.groupby(['g_month_plus_year'], sort=False).mean()['balance'].min(),2))
    min_mab_date = str(df.groupby(['g_month_plus_year'], sort=False).mean()['balance'].idxmin().strftime(format='%B %Y'))

    metrics_overview_mab_html = {
        'max_mab' : max_mab_amt + ' in ' + max_mab_date,
        'min_mab': min_mab_amt + ' in ' + min_mab_date
    }
    
    #For debit/credit sum plot
    metrics_overview_amount_html = {
        'html_cred_months' : df.groupby(['g_month_plus_year'], sort=False).sum().query('credit > debit').shape[0],
    }
    deb_cred_amt_ratio = round(df.debit.sum()/df.credit.sum(),2)
    metrics_overview_amount_html['deb_cred_amt_ratio'] = deb_cred_amt_ratio
    if deb_cred_amt_ratio <= 1:
        metrics_overview_amount_html['deb_cred_amt_ratio_string'] = f'<div class="row"><div class="col-3">Credit : Debit Amount Ratio</div><div class="col-8">: {deb_cred_amt_ratio} <b>:</b> 1</div></div>'
        metrics_overview_amount_html['deb_cred_amt_ratio_order'] = 'Credit to Debit Ratio'
    else:
        metrics_overview_amount_html['deb_cred_amt_ratio_string'] = f'<div class="row"><div class="col-3">Debit : Credit Amount Ratio</div><div class="col-8">: {deb_cred_amt_ratio} <b>:</b> 1</div></div>'
        metrics_overview_amount_html['deb_cred_amt_ratio_order'] = 'Debit to Credit Ratio'


    #For debit/credit count plot
    max_deb_count = str(df.groupby(['g_month_plus_year']).count().debit.max())
    max_deb_count_date = str(df.groupby(['g_month_plus_year']).count().debit.idxmax().strftime(format='%B %Y'))
    min_deb_count = str(df.groupby(['g_month_plus_year']).count().debit.min())
    min_deb_count_date = str(df.groupby(['g_month_plus_year']).count().debit.idxmin().strftime(format='%B %Y'))
    max_cred_count = str(df.groupby(['g_month_plus_year']).count().credit.max())
    max_cred_count_date = str(df.groupby(['g_month_plus_year']).count().credit.idxmax().strftime(format='%B %Y'))
    min_cred_count = str(df.groupby(['g_month_plus_year']).count().credit.min())
    min_cred_count_date = str(df.groupby(['g_month_plus_year']).count().credit.idxmin().strftime(format='%B %Y'))

    metrics_overview_count_html = {
        'max_deb_count' : max_deb_count + ' in ' + max_deb_count_date,
        'min_deb_count' : min_deb_count + ' in ' + min_deb_count_date,
        'max_cred_count' : max_cred_count + ' in ' + max_cred_count_date,
        'min_cred_count' : min_cred_count + ' in ' + min_cred_count_date,
    }
    deb_cred_count_ratio = round((df.groupby(['g_month_plus_year']).count().debit.sum()/df.groupby(['g_month_plus_year']).count().credit.sum()),2)
    metrics_overview_count_html['deb_cred_count_ratio'] = deb_cred_count_ratio
    if deb_cred_count_ratio <= 1:
        metrics_overview_count_html['deb_cred_count_ratio_string'] = f'<div class="row"><div class="col-3">Credit : Debit Count Ratio</div><div class="col-8">: {deb_cred_count_ratio} <b>:</b> 1</div></div>'
        metrics_overview_count_html['deb_cred_count_ratio_order'] = 'Credit to Debit Ratio'
    else:
        metrics_overview_count_html['deb_cred_count_ratio_string'] = f'<div class="row"><div class="col-3">Debit : Credit Count Ratio</div><div class="col-8">: {deb_cred_count_ratio} <b>:</b> 1</div></div>'
        metrics_overview_count_html['deb_cred_count_ratio_order'] = 'Debit to Credit Ratio'

    return metrics_overview_focus_html, metrics_overview_mab_html, metrics_overview_amount_html, metrics_overview_count_html