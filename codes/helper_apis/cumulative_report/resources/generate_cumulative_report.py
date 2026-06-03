import re
import calendar
import time
from typing import Dict, List, Any, Union
import utils.config_logger as config_logger
from loguru import logger
import math
import numpy as np
import pandas as pd
import traceback
from kafka import KafkaProducer
import json
import holidays

# Local module imports
import data_standardization.analyzer_v7 as analyzer_v7
import data_standardization.json_to_df as json_to_df
import data_standardization.standardizer_cols as standardizer_cols
import metrics.bse_openai as bse_openai
import metrics.ai_summary as ai_summary
import metrics.metrics_account_summary as metrics_account_summary
import metrics.metrics_recurring_inflow_outflow_v2 as metrics_recurring_inflow_outflow_v2
import metrics.metrics_rules_v2 as metrics_rules_v2
import utils.bsa_json_app_graph as bsa_json_app_graph
import utils.config as config
import utils.nontrue1 as nontrue1
import utils.mca as mca
import utils.loan as loan
import utils.hmrc as hmrc
import utils.cash_deposits as cash_deposits
import utils.collections as collections
import output_generators.bsa_json_app as bsa_json_app
from collections import defaultdict

MCA_LIST = ["365 Business Finance", "Liberis", "Shopify Capital", "SqCap", "Square Capital", "Stripe Capital", "YouLend"]
LOAN_LIST = [
    "365 Business Finance", "Access Commercial Finance", "Amazon Lending", "Amigo", "Amplifi Capital", "Asto",
    "Bizcap UK","Bizcap", "Bizlend", "Boost Capital", "Capify", "Capital on Tap", "Catalyst",
    "Clear Funder", "Credit 4", "Credit 4 Business", "Crowd2Fund", "Cube Funder", "DSL Business Finance",
    "Elect Capital", "Excel a Rate", "Fair Business Loans", "Fair Finance", "Federal Capital", "Ferratum",
    "Fibr", "Fleximize", "Funding 2 Day", "Funding Circle", "Funding Knight", "Go Business Loans",
    "Got Capital", "Grofast", "In Fund", "Iwoca", "JPM Capital", "Just Cash Flow",
    "Kriya", "Lending Crowd", "LDF", "Liberis", "Lightspeed", "Liquid Finance",
    "Little Business Loans", "Love Finance", "MCL Finance", "Merchant Money", "Mycashline.co.uk", "Nationwide Finance",
    "New Wave Capital", "Newable", "Nucleus Cash Flow", "Out Fund", "Paypal Funding", "Performance Finance",
    "Portman Commercial Finance", "Quick Capital", "Santander Working Capital", "SAPI Group", "Sellers Funding", "Shopify Capital",
    "Sigma Lending", "Simply Business Loans", "Simply Funded", "Skyecap", "Square Capital", "Stripe Capital",
    "Swiftfund", "Swig Capital", "Swish Fund", "Tenley Capital", "Tide Capital", "Time Finance",
    "Ultimate Finance", "Uncapped", "Wayflyer", "Wesleyan Bank", "White Oak", "Yes Growth", "YouLend",
    "You Lend", "FinBiz", "NCO Europe", "Growise", "Edinburgh Alternative Finance Limited", "LSPD Capital",
    "You Lend/ Shopify Capital", "The Buy Back Service", "MyCashline", "Momenta Finance", "Merchant Finance London Limited", "Haogen Technologies",
    "MCL", "NCF Finance", "Morley Capital", "Go Cardless TCLUK", "YL", "Haogen Finance","Creditflex","LendingCrowd","Swishfund","creditflexdisbursement","Fleximise"
]
COLLECTION_LIST = [
    "LCS",
    "Advantis Credit",
    "Akinika Debt Recovery",
    "Apex Credit Management",
    "Bluestone Credit Management",
    "CCS Collect",
    "Commercial Collection Services",
    "Drydensfairfax Solicitors",
    "Fidélité Credit Management",
    "Fredrickson International",
    "Moorcroft",
    "Past Due Credit Solutions",
    "PDCS",
    "Rossendales",
    "Walker Love",
    "Dukes Bailiffs",
    "Debit Recovery Plus",
    "BPO Collections"
]



# month_map = {month: index for index, month in enumerate(calendar.month_abbr) if month}
# def sort_key(item):
#     month_str,year_str = item[0].split()
#     return (year_str, month_map[month_str])

def remove_duplicate_statements(statements):
    """Remove duplicate statements based on Statement Start and End dates"""
    seen = set()
    unique_statements = []
    
    for item in statements:
        # Get the nested dictionary (first value)
        statement = list(item.values())[0]
        
        # Create a unique key from start and end dates
        key = (statement["Statement Start"], statement["Statement End"])
        
        if key not in seen:
            seen.add(key)
            unique_statements.append(item)
    
    return unique_statements

def sort_key(item):
    # Sorting key for transactions by 'Month Year' format (e.g., 'Sep 2024').
    month_year = item[0].split('_')[0]         
    month_str, year_str = month_year.split()
    year = int(year_str)
    month = list(calendar.month_abbr).index(month_str)
    return (year, month)

def final_df_json_analysis(final_df):
    try:
        final_df = final_df[["date", "particulars", "debit", "credit", "balance", "type"]]
        final_df["date"] = final_df["date"].dt.strftime("%d %b %Y")
        final_df = final_df.to_dict(orient="records")

        # logger.info("Non True Transactions JSON generated successfully")
        return final_df
    except Exception as e:
        logger.error(f"Error generating Non True Transactions JSON analysis: {str(e)}")
        return {}

def generate_cumulative_report(ref_id, input_json):
    # generates cumulative report from all transactions in transactions database
    start_time = time.time()
    log = logger.bind(req_id=ref_id)
    log.info("Starting cumulative report generation")
    non_true_transactions = input_json

    combined_df = []
    basic_information_list = []
    overall_credits_list = []
    # sorting transactions monthwise
    print(f"non_true_transactions keys: {non_true_transactions.keys()}")
    sorted_items = sorted(non_true_transactions.items(), key=sort_key)
    print(f"sorted_items keys: {[item[0] for item in sorted_items]}")  
    log.success("Monthwise sorting of transactions completed")

    for month,data in sorted_items:
        # month = "Sep 2024" , data = {"transactions":[{},{},{}],"basic_info":{}}
        # month = "Oct 2024" , data = {"transactions":[{},{},{}],"basic_info":{}}

        transactions = data.get("transactions", [])
        basic_information = data.get("basic_info", {})
        if transactions:
            df = pd.DataFrame(transactions)
            log.info(f"Processing month: {month} with {len(df)} transactions")

            # Example processing: Count transactions
            transaction_count = len(df)
            log.info(f"Month: {month}, Transaction Count: {transaction_count}")

            overall_credits = round(df['credit'].sum())
            overall_credits_list.append(overall_credits)
            combined_df.append(df)
        else:
            log.info(f"No transactions found for month: {month}")

        basic_information_list.append({month: basic_information})
    # concatenating all dataframes into single one
    if combined_df:
        final_df = pd.concat(combined_df, ignore_index=True)
        log.info(f"Total transactions across all months: {len(final_df)}")
        # display(final_df)
    else:
        log.info("No transactions found in any month")
        final_df = pd.DataFrame()
    log.success("Concatenation of dataframe complete")

    basic_information_list = remove_duplicate_statements(basic_information_list)
    log.success("Removal of duplicate statements complete")

    final_df['date'] = pd.to_datetime(final_df['date'], errors='coerce')
    log.success("Conversion of date into datetime completed")

    final_df[["debit", "credit"]] = final_df[["debit", "credit"]].apply(pd.to_numeric, errors="coerce")
    # print(final_df.head(10))

    final_df = final_df.sort_values(by='date', kind='stable').reset_index(drop=True)
    final_df = final_df.drop_duplicates(subset=['date', 'particulars', 'debit', 'credit', 'balance'], keep='first', ignore_index=True)
    log.success("Final sorting and duplicates dropping complete")

    final_df = standardizer_cols.standardizer_cols_main(final_df)
    final_df["excel_amt"] = final_df.apply(lambda x: -x.debit if pd.notnull(x["debit"]) else x.credit, axis=1)
    log.success("Additional columns added")
    
    bsa_json = {}

    # Basic Information
    # retrieve the basic info from the first month available
    basic_info = non_true_transactions[next(iter(non_true_transactions))].get("basic_info", {})
    bsa_json["Basic Information"] = bse_openai.bse_app_extract_all_json_cumulative(final_df, basic_info)
    log.success('Basic Information extraction complete')

    # # AI Summary
    # ai_summary_string = ai_summary.get_gpt_response(final_df, bsa_json["Basic Information"]["Statement Start"],
    #                                                 bsa_json["Basic Information"]["Statement End"])
    # summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
    # summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
    # bsa_json["AI Summary"] = summary_text
    # log.success('AI summary generation complete')

    # Account Summary
    bsa_json["Account Summary"] = bsa_json_app.account_summary_json(final_df, final_df,basic_information_list)
    log.success('Account Summary generation complete')

    # Transactions
    bsa_json["Transactions"] = bsa_json_app.all_transactions_json_analysis(final_df)
    log.success('All Transactions generation complete')

    # Transaction Summary
    bsa_json["Transaction Summary"] = bsa_json_app.transaction_summary_json(final_df)
    log.success('Transaction Summary generation complete')

    # Balance Trends
    bsa_json["Balance Trends"] = bsa_json_app.balance_trends_json(final_df)
    log.success('Balance Trends generation complete')

    # Daily Balances
    bsa_json["Daily balances"] = bsa_json_app.daily_balances_json(final_df, basic_information_list)
    log.success('Daily Balances generation complete')

    # Daily Balances without Non True Txns
    bsa_json["Daily balances without Non True"] = ""

    # Monthly Top 5 Transactions
    bsa_json['Monthly Top5 Transactions'] = bsa_json_app.monthly_top5_json(final_df)
    log.success('Monthly Top 5 generation complete')

    # Inflow, Outflow, Recurring Debits, Recurring Credits
    (recurring_inflow, recurring_outflow) = metrics_recurring_inflow_outflow_v2.metrics_inflow_outflow_recurring_parent_func(final_df, start_time)
    bsa_json["Inflow Transactions"] = bsa_json_app.inflow_json_analysis(recurring_inflow)
    bsa_json["Outflow Transactions"] = bsa_json_app.outflow_json_analysis(recurring_outflow)
    bsa_json["Recurring Credits"] = bsa_json_app.recurring_credits_json(recurring_inflow)
    bsa_json["Recurring Debits"] = bsa_json_app.recurring_debits_json(recurring_outflow)
    log.success('Inflow, Outflow, Recurring Credits, Recurring Debits generation complete')

    # Fraud Analysis
    bsa_json["Fraud Analysis"] = bsa_json_app.fraud_json_analysis(final_df)
    log.success('Fraud Analysis generation complete')

    # Returned Transactions
    bsa_json["Returned Transactions"] = bsa_json_app.get_returned_transactions(final_df)
    log.success('Returned Transactions generation complete')

    bsa_json["final_df_json"] = final_df_json_analysis(final_df)

    # Transfer Transactions
    bsa_json["Transfer Transaction"] = bsa_json_app.get_transfer_transactions(final_df)
    log.success('Transfer transactions generation complete')

    # Non True Transactions
    bsa_json["Non True Transactions"] = bsa_json_app.non_true_transactions_json_analysis(final_df)
    log.success('Non True Transactions generation complete')

    # MCA Transactions
    df_mca_txns = mca.get_mca_transactions(final_df, MCA_LIST)
    bsa_json["MCA Transactions"] = {
        "companies_list": bsa_json_app.extract_matched_mca_companies(df_mca_txns),
        "monthly_summary": bsa_json_app.monthly_mca_balances_json(df_mca_txns)
    }
    log.success('MCA Transactions generation complete')

    # Loan Transactions
    df_loan_txns = loan.get_loan_transactions(final_df, LOAN_LIST)
    bsa_json["Loan Transactions Automation"] = bsa_json_app.get_loan_automation_transactions(df_loan_txns)

    bsa_json["Loan Transactions"] = {
        "companies_list": bsa_json_app.extract_matched_mca_companies(df_loan_txns),
        "monthly_summary": bsa_json_app.monthly_mca_balances_json(df_loan_txns)
    }
    log.success('Loan Transactions generation complete')

    # Collection Transactions
    df_collection_txns = collections.get_collection_transactions(final_df, COLLECTION_LIST)
    bsa_json["Collection Transactions"] = {
        "companies_list": bsa_json_app.extract_matched_mca_companies(df_collection_txns),
        "monthly_summary": bsa_json_app.monthly_mca_balances_json(df_collection_txns)
    }
    log.success('Collection Transactions generation complete')

    # HMRC Transactions
    df_hmrc_txns = hmrc.get_hmrc_transactions(final_df)
    bsa_json["HMRC Transactions Automation"] = bsa_json_app.get_hmrc_automation_transactions(df_hmrc_txns)

    bsa_json["HMRC Transactions"] = {
        "monthly_summary": bsa_json_app.monthly_mca_balances_json(df_hmrc_txns)
    }
    log.success('HMRC Transactions generation complete')

    # Graphs
    bsa_json["Balance Forecast Graph"] = bsa_json_app_graph.balance_forecast_graph(final_df)
    bsa_json["Balance Trends Graph"] = bsa_json_app_graph.balance_trends_graph(final_df)
    bsa_json["Transaction Summary Graph"] = bsa_json_app_graph.transaction_summary_graph(final_df)
    log.success('Graphs generation complete')

    # Overdraft Limit List
    bsa_json["Basic Information Monthwise"] = basic_information_list
    log.success('Overdraft Limits generation complete')

    # Average Monthly Credits
    bsa_json["Average Monthly Credits"] = round(sum(overall_credits_list) / len(overall_credits_list), 2) if overall_credits_list else 0
    log.success('Average Monthly Credits generation complete')

    cash_deposit_perc = cash_deposits.calculate_cash_deposit_ratio(final_df)
    loan_uniform_debits = loan.check_uniform_debits(df_loan_txns)
    returned_txn_count = len(bsa_json["Returned Transactions"]) if bsa_json["Returned Transactions"] != {"message": "No Returned Transactions found"} else 0
    daily_balances = bsa_json["Daily balances"]
    negative_days_cnt = cash_deposits.calculate_negative_days(daily_balances)
    has_one_source = cash_deposits.check_single_revenue_source(final_df)


     # AI Summary
    ai_summary_string = ai_summary.get_gpt_response(final_df, bsa_json["Basic Information"]["Statement Start"],
                                                    bsa_json["Basic Information"]["Statement End"], cash_deposit_perc,
                                                    loan_uniform_debits, returned_txn_count, 
                                                    negative_days_cnt, has_one_source)
    summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
    summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
    bsa_json["AI Summary"] = summary_text
    log.success('AI summary generation complete')

    # Sanitized JSON
    sanitized_bsa_json = bsa_json_app.sanitize_for_json(bsa_json)
    log.success('Sanitized JSON generation complete')
    
    return sanitized_bsa_json
