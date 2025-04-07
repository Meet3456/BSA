import pandas as pd

import metrics_recurring_inflow_outflow
import standardizer


def trim_df_with_dates(df, start_date='', end_date=''):
    #Date format - DD-MM-YYYY

    #Checking format for start_date
    if start_date == '':
        start_date = df.date.min()
        print(1)
    else:
        try:
            start_date = pd.to_datetime(start_date, format='%d-%m-%Y')
            print(2)
        except ValueError:
            print(3)            
            return 'Start date does not match the format DD-MM-YYYY'

    #Checking format for end_date
    if end_date == '':
        end_date = df.date.max()
        print(4)
    else:
        try:
            end_date = pd.to_datetime(end_date, format='%d-%m-%Y')
            print(5)
        except ValueError:
            print(6)
            return 'End date does not match the format DD-MM-YYYY'

    #Trimming the dataframe
    df = df[(df.date >= start_date) & (df.date <= end_date)]
    print(7)
    return df


def analyze(source, start_date='', end_date='', for_jupyter=True):
    #Main function that calls all the other functions

    df, result = standardizer.standardize(source)
    df = trim_df_with_dates(df, start_date=start_date, end_date=end_date)

    if for_jupyter: #so that recur_cat column gets modified in the df
        temp_var_1, temp_var_2 = metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(df)

    return df, result