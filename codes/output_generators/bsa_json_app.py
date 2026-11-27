# Standard library imports
import re
import calendar
from typing import Dict, List, Any, Union
import utils.config_logger as config_logger
import utils.match_balances as match_balances
from loguru import logger
import math
import numpy as np
import pandas as pd
import traceback
from kafka import KafkaProducer
from pymongo import MongoClient
import json
import holidays

# Local module imports
import data_standardization.analyzer_v7 as analyzer_v7
import data_standardization.extract_date_ranges as extract_date_ranges
import data_standardization.json_to_df as json_to_df
import data_standardization.standardizer_cols as standardizer_cols
import metrics.bse_openai as bse_openai
# from output_generators.excel import get_non_true_transactions
# from output_generators.excel import get_mca_transactions
import output_generators.rangewise_seperation as rangewise_seperation
import metrics.ai_summary as ai_summary
import metrics.metrics_account_summary as metrics_account_summary
import metrics.metrics_recurring_inflow_outflow_v2 as metrics_recurring_inflow_outflow_v2
import metrics.metrics_rules_v2 as metrics_rules_v2
import utils.bsa_json_app_graph as bsa_json_app_graph
import utils.config as config
import utils.nontrue1 as nontrue1
import utils.mca as mca

# producer = KafkaProducer(
#     bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVER,
#     # bootstrap_servers='localhost:9092',
#     # bootstrap_servers='34.147.184.105:9092',
#     max_request_size=10 * 1024 * 1024,
#     value_serializer=lambda v: json.dumps(v).encode('utf-8')
# )
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

MCA_LIST = ["365 Business Finance", "Liberis", "Shopify Capital", "SqCap", "Square Capital", "Stripe Capital"]


def apply_overdraft_limit_from_non_true_transactions(basic_info, req_id):
    """Use the CAIS credit limit saved for this request, when one is available."""
    if not req_id:
        return basic_info

    client = None
    try:
        client = MongoClient("mongodb://localhost:27017/")
        document = client["bankStatement"]["non_true_transactions"].find_one(
            {"ref_id": req_id},
            {"overdraft_data.credit_limit": 1},
        )
        credit_limit = (document or {}).get("overdraft_data", {}).get("credit_limit")

        # Do not overwrite an extracted limit when CAIS did not provide one.
        if credit_limit is not None:
            basic_info["Overdraft Limit"] = credit_limit
            logger.info(f"Overdraft Limit updated from non_true_transactions for req_id: {req_id}")
    except Exception as e:
        # The report must still be generated if the credit-limit lookup is unavailable.
        logger.warning(f"Unable to fetch overdraft limit for req_id {req_id}: {e}")
    finally:
        if client is not None:
            client.close()

    return basic_info


def account_summary_json(df, df_non_true_txns,basic_information_list):
    """
    Generate an account summary JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing account data.

    Returns:
        Dict[str, Any]: A JSON object containing summary metrics, top debit lines, and top credit lines.
    """
    try:
        # Get the summary metrics and top debit/credit lines using the 'get_account_summary_full' function
        summary_metrics = (metrics_account_summary.get_account_summary_full(df,basic_information_list, for_excel=True))
        deb_cred_amt_ratio = round(df.debit.sum() / df.credit.sum(), 2)

        account_summary = {}
        account_summary['Opening Balance'] = summary_metrics['opening_balance']
        account_summary['Closing Balance'] = summary_metrics['closing_balance']
        account_summary['Average Balance'] = summary_metrics['avg_balance']
        account_summary['Overall Debits'] = summary_metrics['overall_debits']
        account_summary['Overall Credits'] = summary_metrics['overall_credits']
        account_summary['No. of Debit Txns'] = summary_metrics['debit_count']
        account_summary['No. of Credit Txns'] = summary_metrics['credit_count']
        account_summary['Debit:Credit Ratio'] = deb_cred_amt_ratio
        account_summary['Total Non True Credits'] = round(
            df_non_true_txns[df_non_true_txns['is_matched'] == True].credit.sum(), 2)
        account_summary['No. of Non True Credits'] = df_non_true_txns[
            df_non_true_txns['is_matched'] == True].credit.count()

        # logger.info(f"Account Summary JSON generated successfully")
        return account_summary
    except Exception as e:
        logger.error(f"Error generating account summary JSON: {str(e)}")
        traceback.print_exc()
        return {}


def transaction_summary_json(df):
    try:
        grouped = df.groupby("g_month_plus_year").agg(
            {'debit': ['count', 'sum', 'max'], 'credit': ['count', 'sum', 'max']})

        debit_count = grouped[('debit', 'count')]
        debit_sum = grouped[('debit', 'sum')]
        credit_count = grouped[('credit', 'count')]
        credit_sum = grouped[('credit', 'sum')]
        highest_deb = grouped[('debit', 'max')]
        highest_cred = grouped[('credit', 'max')]

        temp_df = pd.DataFrame(index=range(8), columns=debit_count.index)
        temp_df.iloc[0] = debit_count.values
        temp_df.iloc[1] = debit_sum.values
        temp_df.iloc[2] = credit_count.values
        temp_df.iloc[3] = credit_sum.values
        temp_df.iloc[4] = highest_deb.values
        temp_df.iloc[5] = highest_cred.values

        temp_df.columns = temp_df.columns.strftime("%b %Y")
        temp_df["Total"] = temp_df.sum(axis=1)
        temp_df.loc[6] = temp_df.loc[1] / temp_df.loc[3].replace(0, np.nan)
        temp_df.iloc[0:7] = temp_df.iloc[0:7].astype(float).round(2)
        temp_df = temp_df.replace([np.nan, np.inf, -np.inf], None)
        temp_df.loc[7] = (temp_df.loc[3] > temp_df.loc[1]).map({True: "Yes", False: "No"})
        temp_df['Month'] = ["Total No. of Debit Transactions", "Total Amt. of Debit Transactions",
                            "Total No. of Credit Transactions",
                            "Total Amt. of Credit Transactions", "Max Debit Amount", "Max Credit Amount",
                            "Debit:Credit Ratio", "Positivity (Credit > Debit)"]
        temp_df = temp_df.set_index('Month')
        result_dict = temp_df.to_dict()

        # logger.info("Transaction summary JSON generated successfully")
        return result_dict
    except Exception as e:
        logger.error(f"Error generating transaction summary JSON: {str(e)}")
        return {}


def balance_trends_json(df):
    try:
        first_df = df.groupby("g_month_plus_year").first()
        opening_bal = first_df.balance - first_df.excel_amt
        closing_bal = df.groupby("g_month_plus_year").last().balance
        highest_bal = df.groupby("g_month_plus_year")["balance"].max()
        lowest_bal = df.groupby("g_month_plus_year")["balance"].min()
        avg_bal = df.groupby("g_month_plus_year").mean().balance

        temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
        temp_df = temp_df.append([opening_bal, closing_bal, highest_bal, lowest_bal, avg_bal])
        temp_df = temp_df.reset_index(drop=True)

        temp_df.columns = temp_df.columns.strftime("%b %Y")
        temp_df.loc[5] = ((temp_df.loc[1] - temp_df.loc[0]) / temp_df.loc[0]) * 100

        temp_df.index = ['Opening Balance', 'Closing Balance', 'Highest Balance', 'Lowest Balance', 'Average Balance',
                         'Monthly Percent Change ']
        temp_df = temp_df.round(2)

        # logger.info("Balance trends JSON generated successfully")
        return temp_df.to_dict()
    except Exception as e:
        logger.error(f"Error generating balance trends: {str(e)}")
        return {}
    
def get_overdraft_tuples(basic_information_list):
    """
    Extract overdraft limit date ranges into tuples (start_date, end_date, limit).
    """
    od_limit_list = []
    for info in basic_information_list:
        for _, value in info.items():
            try:
                start_date = pd.to_datetime(value["Statement Start"])
                end_date = pd.to_datetime(value["Statement End"])
                od_limit = float(value["Overdraft Limit"])
                od_limit_list.append((start_date, end_date, od_limit))
            except Exception as e:
                logger.warning(f"Skipping invalid overdraft entry {value} → {e}")
    return od_limit_list

def get_true_balance(df):
    df["credit_true"] = df["credit"]
    df.loc[df['is_matched'] == True, 'credit_true'] = 0
    df["balance_true"] = 0.0
    try:
        if not df.loc[0, 'is_matched']:
            df.loc[0, "balance_true"] = df.loc[0, "balance"]
        else:
            df.loc[0, "balance_true"] = df.loc[0, "balance"] - (df.loc[0, "credit"] if pd.notna(df.loc[0, "credit"]) else 0)
            
        for i in range(1, len(df)):
            debit = df.loc[i, 'debit'] if pd.notna(df.loc[i, 'debit']) else 0
            credit = df.loc[i, 'credit_true'] if pd.notna(df.loc[i, 'credit_true']) else 0
            df.loc[i, 'balance_true'] = df.loc[i-1, 'balance_true'] - debit + credit
        return df
    except Exception as e:
        print(f"Error in get_true_balance: {e}")
        traceback.print_exc()
        return df


def daily_balances_json(df, basic_information_list):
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
        overdraft_tuples = get_overdraft_tuples(basic_information_list)
        if not overdraft_tuples:
            logger.warning("No overdraft tuples found. Overdraft limit will remain 0.")
        # Get the last balance for each day with transactions
        df = get_true_balance(df)
        daily_closing_df = df.groupby("date").last()
        daily_closing_df = daily_closing_df[["balance", "balance_true"]]  # Keep only the balance
        min_max_daterange = pd.date_range(daily_closing_df.index[0], daily_closing_df.index[-1], freq="D")
        daily_closing_df = daily_closing_df.reindex(min_max_daterange, method="ffill")
        daily_closing_df = daily_closing_df.reset_index().rename(columns={"index": "date"})

        if daily_closing_df.empty:
            logger.warning("No data after grouping by date. Returning empty JSON.")
            return {}

        # daily_closing_df = daily_closing_df.reset_index()
        # Create UK holidays calendar with years from the data range
        min_year = daily_closing_df['date'].min().year
        max_year = daily_closing_df['date'].max().year
        uk_holidays = holidays.UK(years=range(min_year, max_year + 1))

        # Filter out weekends and UK holidays
        daily_closing_df = daily_closing_df[daily_closing_df['date'].dt.dayofweek < 5]
        daily_closing_df = daily_closing_df[~daily_closing_df['date'].dt.date.isin(uk_holidays.keys())] 

        # Calculate open and close balances
        daily_closing_df["open"] = daily_closing_df.balance.shift(1)
        daily_closing_df["close"] = daily_closing_df.balance  # Use the actual balance for the day as close
        daily_closing_df["close_true"] = daily_closing_df.balance_true

        daily_closing_df['overdraft_limit'] = 0.0

        for start, end, limit in overdraft_tuples:
            mask = (daily_closing_df['date'] >= start) & (daily_closing_df['date'] <= end)
            daily_closing_df.loc[mask, 'overdraft_limit'] = limit

        daily_closing_df['od_balance'] = daily_closing_df['overdraft_limit'] + daily_closing_df['close'] 
        daily_closing_df[['od_balance', 'close_true']] = daily_closing_df[['od_balance', 'close_true']].round(2)
        daily_closing_df = daily_closing_df[['date', 'open', 'close', 'close_true', 'od_balance']]
        # print(daily_closing_df.head())

        daily_closing_df["date"] = daily_closing_df["date"].dt.strftime("%d %b %Y")
        daily_closing_df = daily_closing_df.replace({np.nan: None})
        daily_balance_json = daily_closing_df.to_dict(orient='records')

        # with open("daily_balance_json_mjj.json", "w") as f:
        #     json.dump(daily_balance_json, f)

        # # Create helper column for grouping by month/year
        # daily_closing_df["month_and_year"] = (daily_closing_df.date.dt.month_name().str.slice(
        #     stop=3) + " " + daily_closing_df.date.dt.year.astype(str))

        # daily_balance_json = {}
        # # Group by month and generate the JSON structure
        # for month_year_str, month_data in daily_closing_df.groupby("month_and_year", sort=False):
        #     output_df = month_data[["date", "open", "close"]].copy()
        #     output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")
        #     # output_df.fillna("", inplace=True)
        #     daily_balance_json[month_year_str] = output_df.to_dict(orient='records')

        # logger.info("Daily balances JSON generated successfully")
        return daily_balance_json

    except Exception as e:
        logger.exception(f"Error generating daily balances JSON: {str(e)}")
        return {}


def monthly_top5_json(df):
    try:
        # Group by month and year, and get top 5 credits and debits
        top5_cred = df.groupby(df["date"].dt.to_period("M"))["credit"].nlargest(5).reset_index(level=0, drop=True)
        top5_deb = df.groupby(df["date"].dt.to_period("M"))["debit"].nlargest(5).reset_index(level=0, drop=True)

        # Join back with original dataframe to get corresponding rows
        cred_df = df.loc[top5_cred.index].copy()
        deb_df = df.loc[top5_deb.index].copy()

        # Add type column
        cred_df["type"] = "Cr"
        deb_df["type"] = "Dr"

        # Combine credit and debit dataframes
        combined_df = pd.concat([cred_df, deb_df])

        # Format date and sort
        combined_df["Formatted Date"] = combined_df["date"].dt.strftime("%d %b %Y")
        combined_df = combined_df.sort_values(by="date")

        # Select and rename columns
        final_df = combined_df[["Formatted Date", "particulars", "amt", "type"]]
        final_df.columns = ["Date", "Particulars", "Amount", "Type"]

        output = {}
        # Add to json
        for group, group_df in final_df.groupby(combined_df["date"].dt.to_period("M")):
            output[group.strftime("%B %Y")] = group_df[["Date", "Particulars", "Amount", "Type"]].to_dict(
                orient='records')

        # logger.info("Monthly top 5 JSON generated successfully")
        return output
    except Exception as e:
        logger.error(f"Error generating monthly top 5 transactions: {str(e)}")
        return {}


def inflow_json_analysis(recurring_inflow):
    """
    Generate inflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing inflow analysis data.
    """
    try:
        inflow_json = {}
        for key in recurring_inflow[1].keys():
            if key in ['no_flow', 'total']:
                continue
            df_inflow = recurring_inflow[1][key]
            df_inflow["date"] = df_inflow["date"].dt.strftime("%d %b %Y")
            json_df_inflow = df_inflow.to_dict(orient='records')
            inflow_json[key] = json_df_inflow

        if not inflow_json:
            inflow_json['message'] = "This statement period does not contain more inflow transactions"

            # logger.info("Inflow JSON generated successfully")
        return inflow_json
    except Exception as e:
        logger.error(f"Error generating inflow JSON analysis: {str(e)}")
        traceback.print_exc()
        return {}


def outflow_json_analysis(recurring_outflow):
    """
    Generate outflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing inflow analysis data.
    """
    try:
        outflow_json = {}
        for key in recurring_outflow[1].keys():
            if key in ['no_flow', 'total']:
                continue
            df_outflow = recurring_outflow[1][key]
            df_outflow["date"] = df_outflow["date"].dt.strftime("%d %b %Y")
            json_df_outflow = df_outflow.to_dict(orient='records')
            outflow_json[key] = json_df_outflow

        if not outflow_json:
            outflow_json['message'] = "This statement period does not contain more outflow transactions"

        # logger.info("Outflow JSON generated successfully")
        return outflow_json
    except Exception as e:
        logger.error(f"Error generating outfloW JSON analysis: {str(e)}")
        traceback.print_exc()
        return {}


def recurring_credits_json(recurring_inflow):
    """
    Generate outflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing inflow analysis data.
    """
    try:
        recurring_credit_json = {}
        for key in recurring_inflow[0].keys():
            if key in ('total', 'Average', 'No. of transactions', 'no_recurring'):
                continue
            df_recurring_credit = recurring_inflow[0][key]
            df_recurring_credit["date"] = df_recurring_credit["date"].dt.strftime("%d %b %Y")
            json_df_recurring_credit = df_recurring_credit.to_dict(orient='records')
            recurring_credit_json[key] = json_df_recurring_credit

        if not recurring_credit_json:
            recurring_credit_json[
                'message'] = "This statement period does not contain any recurring credit transactions"

        # logger.info("Recurring credit JSON generated successfully")
        return recurring_credit_json
    except Exception as e:
        logger.error(f"Error generating recurring credit JSON analysis: {str(e)}")
        return {}


def recurring_debits_json(recurring_outflow):
    """
    Generate outflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing inflow analysis data.
    """
    try:
        recurring_debit_json = {}
        for key in recurring_outflow[0].keys():
            if key in ('total', 'Average', 'No. of transactions', 'no_recurring'):
                continue
            df_recurring_debit = recurring_outflow[0][key]
            df_recurring_debit["date"] = df_recurring_debit["date"].dt.strftime("%d %b %Y")
            json_df_recurring_debit = df_recurring_debit.to_dict(orient='records')
            recurring_debit_json[key] = json_df_recurring_debit

        if not recurring_debit_json:
            recurring_debit_json['message'] = "This statement period does not contain any recurring debit transactions"

        # logger.info("Recurring debit JSON generated successfully")
        return recurring_debit_json
    except Exception as e:
        logger.error(f"Error generating recurring debit JSON analysis: {str(e)}")
        return {}


def fraud_json_analysis(df):
    try:
        all_metrics = metrics_rules_v2.metrics_rules_parent_func(df)

        fraud_json = {}
        for name, data in all_metrics.items():
            if data[0] == 'Detected':
                df_fraud = data[2]
                df_fraud["date"] = df_fraud["date"].dt.strftime("%d %b %Y")
                json_df_fraud = df_fraud.to_dict(orient='records')
                fraud_json[name] = json_df_fraud

        if not fraud_json:
            fraud_json['message'] = "This statement period does not contain any anomalies"

        # logger.info("Fraud analysis JSON generated successfully")
        return fraud_json
    except Exception as e:
        logger.error(f"Error generating fraud JSON analysis: {str(e)}")
        return {}


def all_transactions_json_analysis(df):
    try:
        df_all_transactions = df.copy()
        all_transaction_json = {}

        if df_all_transactions.empty:
            all_transaction_json['message'] = "No transactions found in given statement period"
            return all_transaction_json

        df_all_transactions = df_all_transactions.rename(
            columns={
                "balance": "Balance",
                "particulars": "Particulars",
                "date": "Date",
                "debit": "Debit",
                "credit": "Credit"
            }
        )

        df_all_transactions = df_all_transactions[["Date", "Particulars", "Debit", "Credit", "Balance"]]
        df_all_transactions["Date"] = df_all_transactions["Date"].dt.strftime("%d %b %Y")

        all_transaction_json = df_all_transactions.to_dict(orient='records')

        # logger.info("All transactions JSON generated successfully")
        return all_transaction_json
    except Exception as e:
        logger.error(f"Error generating all transactions JSON analysis: {str(e)}")
        return {}
    
def non_true_transactions_json_analysis(df_non_true_txns):
    try:
        df_non_true_txns = df_non_true_txns[["date", "particulars", "debit", "credit", "balance", "matched_company", "similarity_score", "is_matched"]]
        df_non_true_txns["date"] = df_non_true_txns["date"].dt.strftime("%d %b %Y")
        non_true_transactions_json = df_non_true_txns.to_dict(orient="records")

        # logger.info("Non True Transactions JSON generated successfully")
        return non_true_transactions_json
    except Exception as e:
        logger.error(f"Error generating Non True Transactions JSON analysis: {str(e)}")
        return {}


def non_true_transactions_json_analysis_monthwise(df_non_true_txns, basic_info):
    try:
        # Create helper column for grouping by month/year
        df_non_true_txns["month_and_year"] = (df_non_true_txns.date.dt.month_name().str.slice(stop=3) + " " + df_non_true_txns.date.dt.year.astype(str))

        non_true_transactions_json = {}
        # Group by month and generate the JSON structure
        for month_year_str, month_data in df_non_true_txns.groupby("month_and_year", sort=False):
            output_df = month_data.copy()
            basic_info_monthwise = basic_info.copy()
            fraud_analysis = fraud_json_analysis(output_df)

            output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")

            basic_info_monthwise["Total Credits"] = round(output_df.credit.sum(), 2)
            basic_info_monthwise["Total Debits"] = round(output_df.debit.sum(), 2)

            if np.isnan(output_df.debit.iloc[0]):
                basic_info_monthwise["Opening Balance"] = round(output_df.balance.iloc[0] - output_df.credit.iloc[0], 2)
            elif np.isnan(output_df.credit.iloc[0]):
                basic_info_monthwise["Opening Balance"] = round(output_df.balance.iloc[0] + output_df.debit.iloc[0], 2)
            basic_info_monthwise["Closing Balance"] = output_df.balance.iloc[-1]
            
            basic_info_monthwise["Statement Start"] = output_df.date.iloc[0]
            basic_info_monthwise["Statement End"] = output_df.date.iloc[-1]

            non_true_transactions_json[month_year_str] = {"transactions": output_df.to_dict(orient='records'), "basic_info": basic_info_monthwise, "fraud_analysis": fraud_analysis} 

        # logger.info("Non True Transactions JSON generated successfully")
        return non_true_transactions_json
    except Exception as e:
        logger.error(f"Error generating Non True Transactions JSON analysis: {str(e)}")
        return {}


def monthly_mca_balances_json(df_mca_txns):
    try:
        df_mca_txns["month_and_year"] = (
                    df_mca_txns.date.dt.month_name().str.slice(stop=3) + " " + df_mca_txns.date.dt.year.astype(str))
        monthly_mca_json = {}
        for month_year, month_data in df_mca_txns.groupby("month_and_year", sort=False):
            output_df = month_data[["date", "particulars", "credit", "debit", "balance"]].copy()
            output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")
            monthly_records = output_df.to_dict(orient='records')
            total_transactions = len(month_data)
            total_credit = month_data["credit"].sum(skipna=True)
            total_debit = month_data["debit"].sum(skipna=True)
            monthly_mca_json[month_year] = {
                "transactions": monthly_records,
                "total_transactions": total_transactions,
                "total_credit": total_credit,
                "total_debit": total_debit
            }
        return monthly_mca_json
    except Exception as e:
        logger.error(f"Error generating monthly MCA balances JSON: {str(e)}")
        return {}


def get_returned_transactions(df: pd.DataFrame) -> dict:
    """
    Filter DataFrame for Returned Transaction type and return as dict with only specific columns.
    """
    try:
        # Check if required columns exist
        required_columns = ["type", "date", "particulars", "debit", "credit", "balance"]
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            logger.warning(f"Columns {missing_cols} not found in DataFrame for Returned Transactions")
            return {"message": f"Required columns {missing_cols} not found in DataFrame"}
 
        # Filter for returned transactions
        returned_df = df[df["type"].str.lower() == "returned transaction"].copy()
        if returned_df.empty:
            logger.info("No Returned Transactions found")
            return {"message": "No Returned Transactions found"}
 
        # Select only required columns
        result_df = returned_df[["date", "particulars", "debit", "credit", "balance"]].copy()
        
        # Convert date column to string format
        if "date" in result_df.columns:
            result_df["date"] = result_df["date"].dt.strftime("%d %b %Y")
        
        logger.success("Returned Transactions filtered successfully")
        return result_df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error filtering Returned Transactions: {str(e)}")
        traceback.print_exc()
        return {}
    
def get_loan_automation_transactions(df: pd.DataFrame) -> dict:
    """
    Filter DataFrame for Loan Transaction type and return as dict with only specific columns.
    """
    try:
        # Filter for returned transactions
        loan_df = df.copy()
        if loan_df.empty:
            logger.info("No Loan Transactions found")
            return {"message": "No Loan Transactions found"}
        
        # Convert date column to string format
        loan_df["date"] = loan_df["date"].dt.strftime("%d %b %Y")
        
        logger.success("Returned Transactions filtered successfully")
        return loan_df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error filtering Returned Transactions: {str(e)}")
        traceback.print_exc()
        return {}
    
def get_hmrc_automation_transactions(df: pd.DataFrame) -> dict:
    """
    Filter DataFrame for Loan Transaction type and return as dict with only specific columns.
    """
    try:
        # Filter for returned transactions
        hmrc_df = df.copy()
        if hmrc_df.empty:
            logger.info("No HMRC Transactions found")
            return {"message": "No HMRC Transactions found"}
        
        # Convert date column to string format
        hmrc_df["date"] = hmrc_df["date"].dt.strftime("%d %b %Y")
        
        logger.success("HMRC Transactions filtered successfully")
        return hmrc_df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error filtering HMRC Transactions: {str(e)}")
        traceback.print_exc()
        return {}
 
 
def get_transfer_transactions(df: pd.DataFrame) -> dict:
    """
    Filter DataFrame for Transfer Transaction type and return as dict with only specific columns.
    """
    try:
        # Check if required columns exist
        required_columns = ["type", "date", "particulars", "debit", "credit", "balance"]
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            logger.warning(f"Columns {missing_cols} not found in DataFrame for Transfer Transactions")
            return {"message": f"Required columns {missing_cols} not found in DataFrame"}
 
        # Filter for transfer transactions
        transfer_df = df[df["type"].str.lower() == "transfer transaction"].copy()
        if transfer_df.empty:
            logger.info("No Transfer Transactions found")
            return {"message": "No Transfer Transactions found"}
 
        # Select only required columns
        result_df = transfer_df[["date", "particulars", "debit", "credit", "balance"]].copy()
        
        # Convert date column to string format
        if "date" in result_df.columns:
            result_df["date"] = result_df["date"].dt.strftime("%d %b %Y")
        
        logger.success("Transfer Transactions filtered successfully")
        return result_df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error filtering Transfer Transactions: {str(e)}")
        traceback.print_exc()
        return {}


def extract_matched_mca_companies(df_mca_txns):
    """Return list of unique matched MCA companies from df."""
    return df_mca_txns["matched_company"].dropna().unique().tolist()


def sanitize_for_json(obj: Any) -> Union[None, int, float, str, bool, List[Any], Dict[str, Any]]:
    """
    Sanitize a Python object for JSON serialization.

    This function recursively processes a Python object to ensure all its components
    are JSON-serializable. It handles various data types including NumPy arrays and scalars,
    replacing non-JSON-compatible values (like NaN or infinity) with None.

    Args:
        obj (Any): The Python object to sanitize. Can be of any type.

    Returns:
        Union[None, int, float, str, bool, List[Any], Dict[str, Any]]:
            A JSON-serializable version of the input object.

    Behavior:
    - Replaces NaN and infinity float values with None.
    - Converts NumPy integers and floats to Python native types.
    - Recursively processes lists, tuples, and NumPy arrays.
    - Ensures dictionary keys are strings.
    - Calls .toJSON() method if available on objects.
    - Falls back to .to_dict() method if available.
    - Converts any other types to strings.

    Examples:
    >>> sanitize_for_json(float('nan'))
    None
    >>> sanitize_for_json(np.array([1, 2, 3]))
    [1, 2, 3]
    >>> sanitize_for_json({'a': 1, 'b': float('inf')})
    {'a': 1, 'b': None}

    Note:
    This function may not preserve the exact structure of complex objects.
    It's designed for general use and may need adjustments for specific data types.
    """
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


def send_bsa_json_app(source_pdf, start_time="", non_true_txn_keywords=[], start_page=None, end_page=None, req_id="", start_date="", end_date="", app_id="",ref_id="",customer_name="",doc_type=""):
    # Main function that compiles all information from other functions into a single dictionary to convert and send as json
    print("customer_name,doc_type ",customer_name,doc_type)
    log = logger.bind(req_id=req_id)
    log.info('Entering Analyzer')

    if doc_type == "json":
        df, result_ocr = json_to_df.convert_json_to_df(source_pdf)
        print("rows",len(df))
    elif isinstance(source_pdf, dict):
        df, result_ocr = json_to_df.convert_df_to_json(source_pdf)
    else:
        df, result_ocr,bank_name = analyzer_v7.analyze(
            source_pdf, start_page, end_page, start_date=start_date, end_date=end_date, req_id=req_id, for_jupyter=False
        )
    log.success('Analyzer Completed')

    df["excel_amt"] = df.apply(lambda x: -x.debit if pd.notnull(x["debit"]) else x.credit, axis=1)
    df[['debit', 'credit', 'balance']] = df[['debit', 'credit', 'balance']].round(2)
    log.success('Mild preprocessing in send_bsa_json_app( ) completed')

    bsa_json = {}

    # Basic Information
    if doc_type == "json":
        basic_info = {}
        basic_info["Account Holder's Name"] = customer_name
        basic_info["Account Number"] = source_pdf['data']['customerAccounts'][0]['accountNumber']
        basic_info["Bank Name"] = source_pdf['data']['customerAccounts'][0]['bankName']
        basic_info["Statement Start"] = df.date.min().date().strftime(format="%d %b %Y")
        basic_info["Statement End"] = df.date.max().date().strftime(format="%d %b %Y")
        basic_info["Overdraft Limit"] = 0
        basic_info["Sort code"] = source_pdf['data']['customerAccounts'][0]['sortCode']
        print("==============================================")
        print("basic_info",basic_info)
        print("==============================================")

    elif isinstance(source_pdf, dict):
        basic_info = {}
        basic_info["Account Holder's Name"] = source_pdf['report']['items'][0]['accounts'][0]['name']
        basic_info["Account Number"] = source_pdf['report']['items'][0]['accounts'][0]['mask']
        basic_info["Bank Name"] = source_pdf['report']['items'][0]['institution_name']
        basic_info["Statement Start"] = df.date.min().date().strftime(format="%d %b %Y")
        basic_info["Statement End"] = df.date.max().date().strftime(format="%d %b %Y")
        # bsa_json["Basic Information"] = basic_info
    else:
        basic_info = bse_openai.bse_app_extract_all_json(df, result_ocr,bank_name)
        # bsa_json["Basic Information"] = basic_info
    log.success('Basic Information extraction using openai complete')
    print("req_id",req_id)
    basic_info = apply_overdraft_limit_from_non_true_transactions(basic_info, ref_id)

    # match = re.match(r'^xxxx xxxx xxxx (\d+)$', basic_info['Account Number'])
    match = re.match(r'^(?:xxxx xxxx xxxx |\*{4} )(\d+)$', basic_info['Account Number']) 
    if match :
        basic_info['Account Number'] = match.group(1)
    # overdraft_limit = {}
    # try:
    #     overdraft_limit["Statement Start"] = bsa_json["Basic Information"]['Statement Start']
    #     overdraft_limit["Statement End"] = bsa_json["Basic Information"]['Statement End']
    #     overdraft_limit["Overdraft Limit"] = bsa_json["Basic Information"]['Overdraft Limit']
    # except Exception as e:
    #     overdraft_limit = {}

    # bsa_json["Overdraft Limit"] = overdraft_limit

    # Non True Transactions Generation
    df_non_true_txns = nontrue1.get_non_true_transactions(df, non_true_txn_keywords)
    log.success('Non True Transactions DF generation complete')

    # Date ranges identification
    # date_ranges = extract_date_ranges.get_date_ranges(result_ocr)
    date_ranges = {}
    log.success('Non True Transactions DF generation complete')
    print(f"date_ranges: {date_ranges}")

    balances = match_balances.extract_balances(result_ocr)
    print(f"length of balances : {len(balances)}")
    print(f"opening balance list : {balances[0]}")
    print(f"closing balance list : {balances[1]}")

    matches_balance = match_balances.match_balance_with_df(df_non_true_txns, balances) # (True, True)

    print("basic_info",basic_info)
    # Non True Transactions rangewise
    bsa_json["Non True Transactions"] = rangewise_seperation.non_true_transactions_json_analysis_rangewise(df_non_true_txns, basic_info, date_ranges)
    # bsa_json["Non True Transactions"] = non_true_transactions_json_analysis_rangewise(df_non_true_txns, basic_info, date_ranges)
    log.success('Non True Transactions JSON conversion complete')

    logger.info(f"Balance Matching Result: {matches_balance}")

    # 8. Assign Verification Results to JSON
    bsa_json["Opening balance match"] = matches_balance[0]
    bsa_json["Closing balance match"] = matches_balance[1]

    print(f"Opening balance match: ", matches_balance[0])
    print(f"Closing balance match: ", matches_balance[1])

    # # MCA Transactions
    # df_mca_txns = mca.get_mca_transactions(df, MCA_LIST)
    # bsa_json["MCA Transactions"] = {
    #     "companies_list": extract_matched_mca_companies(df_mca_txns),
    #     "monthly_summary": monthly_mca_balances_json(df_mca_txns)
    # }
    # log.success('MCA Transactions JSON conversion complete')

    # AI Summary
    # ai_summary_string = ai_summary.get_gpt_response(df, bsa_json["Basic Information"]["Statement Start"],
    #                                                 bsa_json["Basic Information"]["Statement End"])
    # summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
    # summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
    # bsa_json["AI Summary"] = summary_text
    # log.success('AI summary generation complete')

    # # Account Summary
    # account_summary = account_summary_json(df, df_non_true_txns)
    # bsa_json["Account Summary"] = account_summary
    # log.success('Account Summary generation complete')

    # # Transactions
    # transactions = all_transactions_json_analysis(df)
    # bsa_json["Transactions"] = transactions
    # log.success('All Transactions generation complete')

    # for key, value in account_summary.items():
    #     if type(value) == np.float64:
    #         account_summary[key] = float(value)
    #     elif type(value) == np.int64:
    #         account_summary[key] = int(value)
    #     else:
    #         pass

    # if app_id:
    #     payload1 = {
    #         "app_id": app_id,
    #         "req_id": req_id,
    #         "ai_summary": summary_text,
    #         "account_summary": account_summary,
    #         "transactions": transactions
    #     }
    #     producer.send("test", payload1)

    # Transaction Summary
    # bsa_json["Transaction Summary"] = transaction_summary_json(df)
    # log.success('Transaction Summary generation complete')

    # # Balance Trends
    # bsa_json["Balance Trends"] = balance_trends_json(df)
    # log.success('Balance Trends generation complete')

    # # Daily Balances
    # bsa_json["Daily balances"] = daily_balances_json(df)
    # log.success('Daily Balances generation complete')

    # # Monthly Top 5 Transactions
    # bsa_json['Monthly Top5 Transactions'] = monthly_top5_json(df)
    # log.success('Monthly Top 5 generation complete')

    # Inflow, Outflow, Recurring Debits, Recurring Credits
    # recurring_inflow, recurring_outflow = metrics_recurring_inflow_outflow_v2.metrics_inflow_outflow_recurring_parent_func(
    #     df, start_time)
    # bsa_json["Inflow Transactions"] = inflow_json_analysis(recurring_inflow)
    # log.success('Inflow generation complete')
    # bsa_json["Outflow Transactions"] = outflow_json_analysis(recurring_outflow)
    # log.success('Outflow generation complete')
    # bsa_json["Recurring Credits"] = recurring_credits_json(recurring_inflow)
    # log.success('Recurring Credits generation complete')
    # bsa_json["Recurring Debits"] = recurring_debits_json(recurring_outflow)
    # log.success('Recurring Debits generation complete')

    # Fraud Analysis
    # bsa_json["Fraud Analysis"] = fraud_json_analysis(df)
    # log.success('Fraud Analysis generation complete')

    # bsa_json["Returned Transactions"] = get_returned_transactions(df)
    # log.success('Returned Transactions generation complete')
    # bsa_json["Transfer Transaction"] = get_transfer_transactions(df)
    # log.success('Transfer transactions generation complete')

    # if app_id:
    #     # Graphs
    #     bsa_json["Balance Forecast Graph"] = bsa_json_app_graph.balance_forecast_graph(df)
    #     log.success('Balance Forecast Graph generation complete')
    #     bsa_json["Balance Trends Graph"] = bsa_json_app_graph.balance_trends_graph(df)
    #     log.success('Balance Trends Graph generation complete')
    #     bsa_json["Transaction Summary Graph"] = bsa_json_app_graph.transaction_summary_graph(df)
    #     log.success('Transaction Summary Graph generation complete')
    #     log.success('Graphs generation complete')

    # Sanitized JSON
    sanitized_bsa_json = sanitize_for_json(bsa_json)
    log.success('Sanitized JSON generation complete')

    # if app_id:
    #     payload_2 = {
    #         "app_id": app_id,
    #         "req_id": req_id,
    #         "bsa_json": sanitized_bsa_json,
    #         "message": "JSON generation completed"
    #     }
    #     producer.send("test", payload_2)

    return {"sanitized_bsa_json": sanitized_bsa_json}

def get_combined_transactions(final_results):
    # Combines 'Non True Transactions' from all results into a single dictionary.
    combined_nontrue_transactions_json = {"Non True Transactions": []}
    opening_balances_check = []
    closing_balances_check = []

    for individual_result in final_results:
        transactions = individual_result.get("result", {}).get("data", {}).get("Non True Transactions", {})

        opening_balance_check = individual_result.get("result", {}).get("data", {}).get("Opening balance match", False)
        closing_balance_check = individual_result.get("result", {}).get("data", {}).get("Closing balance match", False)

        opening_balances_check.append(opening_balance_check)
        closing_balances_check.append(closing_balance_check)
        # print("transactions:", transactions.keys())
        # append each period separately
        for period, details in transactions.items():
            combined_nontrue_transactions_json["Non True Transactions"].append({period: details})
        # combined_nontrue_transactions_json["Non True Transactions"].append(transactions)

    print(f"opening_balances_check: {opening_balances_check}")
    print(f"closing_balances_check: {closing_balances_check}")
    combined_balances = opening_balances_check + closing_balances_check
    if any(x is None for x in combined_balances):
        all_balances_check = None
    else:
        all_balances_check = all(combined_balances)
    print(f"all_balances_check: {all_balances_check}")
    combined_nontrue_transactions_json["all_balances_check"] = all_balances_check

    return combined_nontrue_transactions_json

# def send_bsa_json_app_cumulative(df_list, start_time, non_true_txn_keywords, basic_info, overdraft_limit_list, req_id="", app_id=""):
#     # Function for generating cumulative report from all individual reports

#     log = logger.bind(req_id=req_id)
#     df = pd.concat(df_list, ignore_index=True)

#     df = df.sort_values(by='date', kind='stable').reset_index(drop=True)
#     df = df.drop_duplicates(subset=['date', 'particulars', 'debit', 'credit', 'balance'], keep='first')
#     # print("printing head \n", df.head(10))
#     # print("printing tail \n", df.tail(10))
#     # print("printing shape \n", df.shape)

#     bsa_json = {}

#     df_non_true_txns = nontrue1.get_non_true_transactions(df, non_true_txn_keywords)
#     # print("df_non_true_txns: ", df_non_true_txns)

#     # Table info
#     bsa_json["Basic Information"] = bse_openai.bse_app_extract_all_json_cumulative(df, basic_info)
#     bsa_json["Overdraft Limits"] = overdraft_limit_list
#     print('overdraft_limit_list: ', overdraft_limit_list)

#     ai_summary_string = ai_summary.get_gpt_response(df, bsa_json["Basic Information"]["Statement Start"],
#                                                     bsa_json["Basic Information"]["Statement End"])
#     summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
#     summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
#     bsa_json["AI Summary"] = summary_text

#     bsa_json["Account Summary"] = account_summary_json(df, df_non_true_txns)
#     bsa_json["Transaction Summary"] = transaction_summary_json(df)
#     bsa_json["Balance Trends"] = balance_trends_json(df)
#     bsa_json["Daily balances"] = daily_balances_json(df)
#     bsa_json['Monthly Top5 Transactions'] = monthly_top5_json(df)

#     (recurring_inflow,
#      recurring_outflow) = metrics_recurring_inflow_outflow_v2.metrics_inflow_outflow_recurring_parent_func(df,
#                                                                                                            start_time)

#     bsa_json["Inflow Transactions"] = inflow_json_analysis(recurring_inflow)
#     bsa_json["Outflow Transactions"] = outflow_json_analysis(recurring_outflow)
#     bsa_json["Recurring Credits"] = recurring_credits_json(recurring_inflow)
#     bsa_json["Recurring Debits"] = recurring_debits_json(recurring_outflow)
#     bsa_json["Fraud Analysis"] = fraud_json_analysis(df)
#     bsa_json["Returned Transactions"] = get_returned_transactions(df)
#     bsa_json["Transfer Transaction"] = get_transfer_transactions(df)
#     bsa_json["Transactions"] = all_transactions_json_analysis(df)
#     bsa_json["Non True Transactions"] = non_true_transactions_json_analysis(df_non_true_txns)
#     df_mca_txns = mca.get_mca_transactions(df, MCA_LIST)
#     bsa_json["MCA Transactions"] = {
#         "companies_list": extract_matched_mca_companies(df_mca_txns),
#         "monthly_summary": monthly_mca_balances_json(df_mca_txns)
#     }

#     # if app_id:
#         # Graph info
#     bsa_json["Balance Forecast Graph"] = bsa_json_app_graph.balance_forecast_graph(df)
#     bsa_json["Balance Trends Graph"] = bsa_json_app_graph.balance_trends_graph(df)
#     bsa_json["Transaction Summary Graph"] = bsa_json_app_graph.transaction_summary_graph(df)

#     sanitized_bsa_json = sanitize_for_json(bsa_json)
#     log.success('Cumulative Report generation complete')
#     return sanitized_bsa_json


# def send_bsa_json_app_cumulative_combined(cumulative_prev_json, cumulative_latest_json, start_time, app_id, req_id=""):
#     try:
#         log = logger.bind(req_id=req_id)
#         transaction_prev = cumulative_prev_json['result']['data'].get("Transactions", [])
#         transaction_latest = cumulative_latest_json['result']['data'].get("Transactions", [])

#         # now convert transaction_prev and tranaction_latest to individual dataframes
#         df_prev = pd.DataFrame(transaction_prev)
#         df_latest = pd.DataFrame(transaction_latest)

#         # print("df_prev:", df_prev.head(10))
#         # print("=" * 100)
#         # print("df_latest:", df_latest.head(10))
#         df_list = [df_prev, df_latest]
#         # log = logger.bind(req_id=req_id)
#         df = pd.concat(df_list, ignore_index=True)
#         # convert date column to datetime

#         # rename Date column to date
#         df = df.rename(columns={'Date': 'date', 'Particulars': 'particulars', 'Debit': 'debit', 'Credit': 'credit',
#                                 'Balance': 'balance'})
#         df['date'] = pd.to_datetime(df['date'], errors='coerce')
#         # print("df:", df.head(10))

#         df = df.sort_values(by='date', kind='stable').reset_index(drop=True)
#         df = df.drop_duplicates(subset=['date', 'particulars', 'debit', 'credit', 'balance'], keep='first')

#         df = standardizer_cols.standardizer_cols_main(df)
#         df["excel_amt"] = df.apply(lambda x: -x.debit if pd.notnull(x["debit"]) else x.credit, axis=1)
#         # print("printing head \n", df.head(10))
#         # print("printing tail \n", df.tail(10))
#         # print("printing shape \n", df.shape)

#         bsa_json = {}

#         non_true_transaction_prev = cumulative_prev_json['result']['data'].get("Non True Transactions", [])
#         non_true_transaction_latest = cumulative_latest_json['result']['data'].get("Non True Transactions", [])
#         # now convert non_true_transaction_prev and non_true_transaction_latest to individual dataframes
#         df_non_true_prev = pd.DataFrame(non_true_transaction_prev)
#         df_non_true_latest = pd.DataFrame(non_true_transaction_latest)
#         df_non_true_txns = pd.concat([df_non_true_prev, df_non_true_latest], ignore_index=True)

#         df_non_true_txns = df_non_true_txns.rename(
#             columns={'Date': 'date', 'Particulars': 'particulars', 'Debit': 'debit', 'Credit': 'credit',
#                      'Balance': 'balance'})
#         df_non_true_txns['date'] = pd.to_datetime(df_non_true_txns['date'], errors='coerce')
#         # print("df_non_true_txns: ", df_non_true_txns.head(10))

#         df_non_true_txns = df_non_true_txns.sort_values(by='date', kind='stable').reset_index(drop=True)
#         df_non_true_txns = df_non_true_txns.drop_duplicates(
#             subset=['date', 'particulars', 'debit', 'credit', 'balance'], keep='first')

#         # df_non_true_txns = get_non_true_transactions(df, non_true_txn_keywords)
#         # print("df_non_true_txns: ", df_non_true_txns)

#         basic_info = cumulative_latest_json['result']['data'].get("Basic Information", {})

#         # Table info
#         bsa_json["Basic Information"] = bse_openai.bse_app_extract_all_json_cumulative(df, basic_info)

#         overdraft_limit_prev = cumulative_prev_json['result']['data'].get("Overdraft Limits", [])
#         overdraft_limit_latest = cumulative_latest_json['result']['data'].get("Overdraft Limits", [])
#         overdraft_limit_list = overdraft_limit_prev + overdraft_limit_latest
#         print("overdraft_limit_list: ", overdraft_limit_list)

#         bsa_json["Overdraft Limits"] = overdraft_limit_list

#         ai_summary_string = ai_summary.get_gpt_response(df, bsa_json["Basic Information"]["Statement Start"],
#                                                         bsa_json["Basic Information"]["Statement End"])
#         summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
#         summary_text = [f"{segment.strip()}." for segment in summary_segments if segment.strip()]
#         bsa_json["AI Summary"] = summary_text

#         bsa_json["Account Summary"] = account_summary_json(df, df_non_true_txns)
#         bsa_json["Transaction Summary"] = transaction_summary_json(df)
#         bsa_json["Balance Trends"] = balance_trends_json(df)
#         bsa_json["Daily balances"] = daily_balances_json(df)
#         bsa_json['Monthly Top5 Transactions'] = monthly_top5_json(df)

#         (recurring_inflow,
#          recurring_outflow) = metrics_recurring_inflow_outflow_v2.metrics_inflow_outflow_recurring_parent_func(df,
#                                                                                                                start_time)

#         bsa_json["Inflow Transactions"] = inflow_json_analysis(recurring_inflow)
#         bsa_json["Outflow Transactions"] = outflow_json_analysis(recurring_outflow)
#         bsa_json["Recurring Credits"] = recurring_credits_json(recurring_inflow)
#         bsa_json["Recurring Debits"] = recurring_debits_json(recurring_outflow)
#         bsa_json["Fraud Analysis"] = fraud_json_analysis(df)
#         bsa_json["Returned Transactions"] = get_returned_transactions(df)
#         bsa_json["Transfer Transaction"] = get_transfer_transactions(df)
#         bsa_json["Transactions"] = all_transactions_json_analysis(df)
#         bsa_json["Non True Transactions"] = non_true_transactions_json_analysis(df_non_true_txns)
#         df_mca_txns = mca.get_mca_transactions(df, MCA_LIST)
#         bsa_json["MCA Transactions"] = {
#             "companies_list": extract_matched_mca_companies(df_mca_txns),
#             "monthly_summary": monthly_mca_balances_json(df_mca_txns)
#         }

#         # if app_id:
#             # Graph info
#         bsa_json["Balance Forecast Graph"] = bsa_json_app_graph.balance_forecast_graph(df)
#         bsa_json["Balance Trends Graph"] = bsa_json_app_graph.balance_trends_graph(df)
#         bsa_json["Transaction Summary Graph"] = bsa_json_app_graph.transaction_summary_graph(df)

#         sanitized_bsa_json = sanitize_for_json(bsa_json)
#         log.success('Cumulative Report generation complete')
#         return sanitized_bsa_json
#     except Exception as e:
#         log.error(f"Error in send_bsa_json_app_cumulative_combined: {str(e)}")
#         traceback.print_exc()
#         return {}
