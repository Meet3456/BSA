import pandas as pd

from data_standardization import standardizer_cols


def extract_basic_info(request):

    full_response_from_req = request.full_response
    basic_info = {}

    basic_info["Account Holder's Name"] = full_response_from_req['results'][-1]['result']['data']['Basic Information']['Account Holder\'s Name']
    basic_info["Account Number"] = full_response_from_req['results'][-1]['result']['data']['Basic Information']['Account Number']
    basic_info["Bank Name"] = full_response_from_req['results'][-1]['result']['data']['Basic Information']['Bank Name']
    basic_info["Statement Start"] = request.start_date
    basic_info["Statement End"] = request.end_date
    return basic_info


def extract_transactions(request):

    full_response_from_req = request.full_response
    transactions = pd.DataFrame(full_response_from_req['results'][-1]['result']['data']['Transactions'])
    transactions = transactions.rename({'Date':'date','Particulars':'particulars',
                                        'Debit':'debit','Credit':'credit','Balance':'balance'}, axis=1)
    transactions['date'] = pd.to_datetime(transactions['date'])
    transactions = standardizer_cols.standardizer_cols_main(transactions)
    return transactions


def extract_non_true_transactions(request):

    full_response_from_req = request.full_response
    non_true_transactions = pd.DataFrame(full_response_from_req['results'][-1]['result']['data']['Non True Transactions'])
    non_true_transactions = non_true_transactions.rename({'Date':'date','Particulars':'particulars',
                                                          'Debit':'debit','Credit':'credit','Balance':'balance'}, axis=1)
    non_true_transactions['date'] = pd.to_datetime(non_true_transactions['date'])
    return non_true_transactions



def trim_df_with_dates(df, start_date='', end_date=''):
    #Date format - DD-MM-YYYY

    df['date'] = pd.to_datetime(df['date'])

    #Checking format for start_date
    if start_date == '':
        start_date = df.date.min()
    else:
        try:
            start_date = pd.to_datetime(start_date, format='%d-%m-%Y')
        except:
            print('Start date does not match the format DD-MM-YYYY')

    #Checking format for end_date
    if end_date == '':
        end_date = df.date.max()
    else:
        try:
            end_date = pd.to_datetime(end_date, format='%d-%m-%Y')
        except:
            print('End date does not match the format DD-MM-YYYY')

    #Trimming the dataframe
    df = df[(df.date >= start_date) & (df.date <= end_date)]
    return df