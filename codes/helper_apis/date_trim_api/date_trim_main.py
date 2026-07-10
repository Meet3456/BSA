# Standard library imports
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import re
from utils import config_logger
from loguru import logger
import numpy as np
import pandas as pd

# Local module imports
from output_generators.excel import get_mca_transactions
import metrics.ai_summary as ai_summary
import metrics.metrics_recurring_inflow_outflow_v2 as metrics_recurring_inflow_outflow_v2
import utils.bsa_json_app_graph as bsa_json_app_graph

#Imports specific to this API (for the function below)
# from output_generators.bsa_json_app import producer
from output_generators.bsa_json_app import MCA_LIST
from output_generators.bsa_json_app import extract_matched_mca_companies
from output_generators.bsa_json_app import monthly_mca_balances_json
from output_generators.bsa_json_app import account_summary_json
from output_generators.bsa_json_app import non_true_transactions_json_analysis
from output_generators.bsa_json_app import all_transactions_json_analysis
from output_generators.bsa_json_app import transaction_summary_json
from output_generators.bsa_json_app import balance_trends_json
from output_generators.bsa_json_app import daily_balances_json
from output_generators.bsa_json_app import monthly_top5_json
from output_generators.bsa_json_app import inflow_json_analysis
from output_generators.bsa_json_app import outflow_json_analysis
from output_generators.bsa_json_app import recurring_credits_json
from output_generators.bsa_json_app import recurring_debits_json
from output_generators.bsa_json_app import fraud_json_analysis
from output_generators.bsa_json_app import get_returned_transactions
from output_generators.bsa_json_app import get_transfer_transactions
from output_generators.bsa_json_app import sanitize_for_json

from helper_apis.date_trim_api import helper_functions
import utils.cash_deposits as cash_deposits
import utils.loan as loan

from helper_apis.cumulative_report.resources.generate_cumulative_report import refresh_loan_list



def create_trimmed_json(request):
   # Main function that compiles all information from other functions into a single dictionary to convert and send as json

    req_id = request.req_id
    app_id = request.app_id
    start_date = request.start_date
    end_date = request.end_date

    log = logger.bind(req_id=req_id)
    log.info('Request received for date trimming of dataframe')

    #Extract and trim transactions dataframe
    df = helper_functions.extract_transactions(request)
    df = helper_functions.trim_df_with_dates(df, start_date, end_date)
    log.success('Extracted full dataframe, and trimmed it using start and end dates')

    #Preprocessing transactions dataframe
    df["excel_amt"] = df.apply(lambda x: -x.debit if pd.notnull(x["debit"]) else x.credit, axis=1)
    df[['debit', 'credit', 'balance']] = df[['debit', 'credit', 'balance']].round(2)
    

    trimmed_json = {}

    #Basic Information
    trimmed_json["Basic Information"] = helper_functions.extract_basic_info(request)
    log.success('Extracted basic info for trimmed dataframe')

    #Non True Transactions Extraction and Trimming
    df_non_true_txns = helper_functions.extract_non_true_transactions(request)
    df_non_true_txns = helper_functions.trim_df_with_dates(df_non_true_txns, start_date, end_date)
    trimmed_json["Non True Transactions"] = non_true_transactions_json_analysis(df_non_true_txns)
    log.success('Extracted full non-true dataframe, and trimmed it using start and end dates')

    #MCA Transactions
    df_mca_txns = get_mca_transactions(df, MCA_LIST)
    trimmed_json["MCA Transactions"] = {
        "companies_list": extract_matched_mca_companies(df_mca_txns),
        "monthly_summary": monthly_mca_balances_json(df_mca_txns)
    }
    basic_information_list = request.full_response['results'][-1]['result']['data']["Basic Information Monthwise"]
    account_summary = account_summary_json(df, df_non_true_txns,basic_information_list)    
    trimmed_json["Account Summary"] = account_summary


    # Transactions
    transactions = all_transactions_json_analysis(df)
    trimmed_json["Transactions"] = transactions

    for key,value in account_summary.items():
        if type(value) == np.float64:
            account_summary[key] = float(value)
        elif type(value) == np.int64:
            account_summary[key] = int(value)
        else:
            pass

    # if app_id:
    #     payload1= {
    #         "app_id": app_id,
    #         "req_id": req_id,
    #         "ai_summary": summary_text,
    #         "account_summary": account_summary, 
    #         "transactions": transactions
    #     }
    #     producer.send("test", payload1)

    #Transaction Summary
    trimmed_json["Transaction Summary"] = transaction_summary_json(df)  

    #Balance Trends
    trimmed_json["Balance Trends"] = balance_trends_json(df)          

    #Daily Balances
    trimmed_json["Daily balances"] = daily_balances_json(df_non_true_txns, basic_information_list) 

    #Monthly Top 5 Transactions
    trimmed_json['Monthly Top5 Transactions'] = monthly_top5_json(df)  

    #Inflow, Outflow, Recurring Debits, Recurring Credits
    recurring_inflow, recurring_outflow = metrics_recurring_inflow_outflow_v2.metrics_inflow_outflow_recurring_parent_func(df)
    trimmed_json["Inflow Transactions"] = inflow_json_analysis(recurring_inflow)
    trimmed_json["Outflow Transactions"] = outflow_json_analysis(recurring_outflow)
    trimmed_json["Recurring Credits"] = recurring_credits_json(recurring_inflow)
    trimmed_json["Recurring Debits"] = recurring_debits_json(recurring_outflow)

    #Fraud Analysis
    trimmed_json["Fraud Analysis"] = fraud_json_analysis(df)

    #Returned Transactions
    trimmed_json["Returned Transactions"] = get_returned_transactions(df)

    #Transfers Transactions
    trimmed_json["Transfers Transactions"] = get_transfer_transactions(df)

    if app_id:
        #Graphs
        trimmed_json["Balance Forecast Graph"] = bsa_json_app_graph.balance_forecast_graph(df)
        trimmed_json["Balance Trends Graph"] = bsa_json_app_graph.balance_trends_graph(df)
        trimmed_json["Transaction Summary Graph"] = bsa_json_app_graph.transaction_summary_graph(df)

    # Overdraft Limit List
    trimmed_json["Basic Information Monthwise"] = basic_information_list

    # LOAN_LIST=refresh_loan_list()
    df_loan_txns = loan.get_loan_transactions(df, refresh_loan_list())

    cash_deposit_perc = cash_deposits.calculate_cash_deposit_ratio(df)
    loan_uniform_debits = loan.check_uniform_debits(df_loan_txns)
    returned_txn_count = len(trimmed_json["Returned Transactions"]) if trimmed_json["Returned Transactions"] != {"message": "No Returned Transactions found"} else 0
    daily_balances = trimmed_json["Daily balances"]
    negative_days_cnt = cash_deposits.calculate_negative_days(daily_balances)
    has_one_source = cash_deposits.check_single_revenue_source(df)


    #AI Summary
    ai_summary_string = ai_summary.get_gpt_response(df, trimmed_json["Basic Information"]["Statement Start"], 
                                                    trimmed_json["Basic Information"]["Statement End"],cash_deposit_perc,
                                                    loan_uniform_debits, returned_txn_count, 
                                                    negative_days_cnt, has_one_source)
    summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
    summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
    trimmed_json["AI Summary"] = summary_text

    #Account Summary






    #Sanitized JSON
    sanitized_trimmed_json = sanitize_for_json(trimmed_json)
    log.success('Sanitization of trimmed JSON complete')

    # if app_id:
    #     payload_2 = {
    #         "app_id": app_id, 
    #         "req_id": req_id,
    #         "bsa_json": sanitized_trimmed_json,
    #         "message": "JSON generation completed"
    #     }
    #     producer.send("test", payload_2)

    return sanitized_trimmed_json