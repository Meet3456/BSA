import traceback
from pymongo import MongoClient
from loguru import logger
from fastapi import HTTPException
import pandas as pd
import output_generators.bsa_json_app as bsa_json_app
from helper_apis.automation_api.resources.summary_metrics import fetch_revenue_stats_and_txn_summary
from helper_apis.automation_api.resources.summary_metrics import get_combined_revenue_stats

def fetch_document(ref_id):
    #fetches document from transactions database
    log = logger.bind(req_id=ref_id)
    try:
        # connecting with mongodb transactions db
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection_transaction = db["transactions"]
        document = collection_transaction.find_one({"ref_id": ref_id , "reqIds" : "cumulative"})

        # base document validation
        if not document:
            log.error(f"No document found with ref_id: {ref_id}")
            raise HTTPException(status_code=404, detail=f"No document found with ref_id: {ref_id}")

        total_statements = document.get("total_statements", 0)
        working_statements = document.get("working_statements", 0)
        all_balances_check = document.get("all_balances_check", False)
        non_true_transactions = document.get("combined_transactions", {}).get("result", {}).get("data", {}).get("Non True Transactions", [])
        log.success(f"Statements count fetched from db for for ref_id={ref_id}")
        return {"total_statements": total_statements, "working_statements": working_statements, "all_balances_check": all_balances_check, "non_true_transactions": non_true_transactions}
    except Exception as e:
        log.error(f"Error fetching document for ref_id={ref_id}: {e}", exc_info=True)
        traceback.print_exc()
        return {}
    
def fetch_cumulative_report(ref_id):
    #fetches cumulative report document from cumulative_reports database
    log = logger.bind(req_id=ref_id)
    try:
        # connecting with mongodb cumulative_reports db
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection_cumulative_reports = db["applications"]
        documents = list(collection_cumulative_reports.find({"ref_id": ref_id, "reqIds" : "cumulative"}))

        # base document validation
        if not documents:
            log.error(f"No cumulative report document found with ref_id: {ref_id}")
            raise HTTPException(status_code=404, detail=f"No cumulative report document found with ref_id: {ref_id}")

        log.success(f"Cumulative report document fetched from db for ref_id={ref_id}")
        print(f"Total cumulative report documents found: {len(documents)}")
        return documents
    except Exception as e:
        log.error(f"Error fetching cumulative report document for ref_id={ref_id}: {e}", exc_info=True)
        traceback.print_exc()
        return None
    
def get_overdraft_tuples(basic_information_list):
    """
    Extract overdraft limit date ranges into tuples (start_date, end_date, limit).
    """
    od_limit_list = []
    for info in basic_information_list:
        for key, value in info.items():
            try:
                month = key[:-2]
                start_date = pd.to_datetime(value["Statement Start"])
                end_date = pd.to_datetime(value["Statement End"])
                od_limit = float(value["Overdraft Limit"])
                acc_number = value.get("Account Number", "UNKNOWN")
                od_limit_list.append({"Month": month, "Start date": start_date, "End date": end_date, "OD limit": od_limit, "Account Number": acc_number})
            except Exception as e:
                logger.warning(f"Skipping invalid overdraft entry {value} → {e}")
    return od_limit_list

def get_account_details(non_true_transactions):

    try:
        acc_no_set = set()
        account_details = []
        
        for transaction in non_true_transactions:
            if not transaction:  # Skip empty dictionaries
                continue
            
            # Get first value directly without unpacking unused key
            value = list(transaction.values())[0]
            acc_holder_name = value.get("basic_info", {}).get("Account Holder's Name", "UNKNOWN")
            acc_number = value.get("basic_info", {}).get("Account Number", "UNKNOWN")
            sort_code = value.get("basic_info", {}).get("Sort code", "UNKNOWN")
            # Use a tuple for set membership (hashable) while preserving dict output.
            account_key = (acc_number, acc_holder_name, sort_code)
            if account_key not in acc_no_set:
                acc_no_set.add(account_key)
                account_details.append(
                    {
                        "accountNumber": acc_number,
                        "accountName": acc_holder_name,
                        "sortCode": sort_code,
                    }
                )
        
        
        return account_details
    except Exception as e:
        logger.error(f"Error in get_account_details: {e}")
        return []

def get_account_number_consistency(non_true_transactions):
    """
    Check if all transactions belong to a unique account.
    
    Args:
        non_true_transactions: List of transaction dictionaries
        
    Returns:
        dict: Contains 'Unique Account found' (bool) and 'Account Numbers' (list)
    """
    try:
        acc_no_set = set()
        
        for transaction in non_true_transactions:
            if not transaction:  # Skip empty dictionaries
                continue
            
            # Get first value directly without unpacking unused key
            value = list(transaction.values())[0]
            acc_number = value.get("basic_info", {}).get("Account Number", "UNKNOWN")
            acc_no_set.add(acc_number)
        
        unique_account_found = len(acc_no_set) == 1
        return {
            "uniqueAccountFound": unique_account_found, 
            "accountNumbers": sorted(acc_no_set)  # Sorted for consistent output
        }
    except Exception as e:
        logger.error(f"Error in get_account_number_consistency: {e}")
        return {"uniqueAccountfound": None, "accountNumbers": []}

def get_company_name_validation(non_true_transactions):
    """
    Validate if all account holders have company name suffixes.
    
    Args:
        non_true_transactions: List of transaction dictionaries
        
    Returns:
        bool: True if all account holders have company suffixes, None on error
    """
    try:
        company_suffixes = ("ltd", "ltd.", "limited")
        
        for transaction in non_true_transactions:
            if not transaction:  # Skip empty dictionaries
                continue
            
            # Get first value directly
            value = list(transaction.values())[0]
            acc_holder_name = value.get("basic_info", {}).get("Account Holder's Name", "UNKNOWN")
            name = acc_holder_name.strip().lower()
            
            # Early exit if any name is not a company
            if not name.endswith(company_suffixes):
                return False
        
        return True
    except Exception as e:
        logger.error(f"Error in get_company_name_validation: {e}")
        return None

def get_monthly_average_turnover(cumulative_report_docs):
    """
    Calculate overall average monthly credits and check against minimum threshold.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing financial data
        
    Returns:
        dict: Contains 'Overall Average Monthly Credits' and 'Minimum Monthly Turnover Check'
    """
    try:
        MINIMUM_TURNOVER_THRESHOLD = 15000.00
        average_monthly_credits = []
        
        for doc in cumulative_report_docs:
            if not doc:  # Skip empty dictionaries
                continue
            
            # Navigate to average credits with safe chaining
            results = doc.get("file_json", {}).get("results", [])
            if not results:  # Skip if results list is empty
                continue
            
            result_ = results[0]
            average_credits = result_.get("result", {}).get("data", {}).get("Average Monthly Credits", 0)
            average_monthly_credits.append(average_credits)
        
        # Calculate overall average
        if average_monthly_credits:
            overall_average_credits = round(sum(average_monthly_credits) / len(average_monthly_credits), 2)
            overall_average_credits_check = overall_average_credits >= MINIMUM_TURNOVER_THRESHOLD
        else:
            overall_average_credits = 0
            overall_average_credits_check = False
        
        return {
            "overallAverageMonthlyCredits": overall_average_credits, 
            "minimumMonthlyTurnoverCheck": overall_average_credits_check
        }
    except Exception as e:
        logger.error(f"Error in get_monthly_average_turnover: {e}")
        return {"overallAverageMonthlyCredits": None, "minimumMonthlyTurnoverCheck": None}

def get_monthly_average_daily_balance(cumulative_report_docs):
    """
    Calculate overall average daily balance across all documents and check against minimum threshold.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing balance data
        
    Returns:
        dict: Contains 'Overall Average Daily Balance' and 'Minimum Average Daily Balance Check'
    """
    try:
        MINIMUM_BALANCE_THRESHOLD = 1500.00
        combined_avg_balances = []

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            data = results[0].get("result", {}).get("data", {})
            basic_information_list = data.get("Basic Information Monthwise", [])
            daily_balances = data.get("Daily balances", [])

            if not daily_balances:
                continue

            # Convert to DataFrame and parse dates
            daily_balances_df = pd.DataFrame(daily_balances)
            daily_balances_df['date'] = pd.to_datetime(daily_balances_df['date'])
            overdraft_tuples = get_overdraft_tuples(basic_information_list)

            avg_od_balances = []
            for od_info in overdraft_tuples:
                start_date = od_info["Start date"]
                end_date = od_info["End date"]
                
                # Filter balances within date range
                mask = (daily_balances_df['date'] >= start_date) & (daily_balances_df['date'] <= end_date)
                filtered_balances_df = daily_balances_df.loc[mask]
                
                if not filtered_balances_df.empty:
                    avg_od_balance = round(filtered_balances_df['od_balance'].mean(), 2)
                    avg_od_balances.append(avg_od_balance)

            # Calculate combined average for this document
            if avg_od_balances:
                combined_avg_od_balance = round(sum(avg_od_balances) / len(avg_od_balances), 2)
                combined_avg_balances.append(combined_avg_od_balance)

        # Calculate overall average across all documents
        if combined_avg_balances:
            overall_avg_overdraft_balance = float(round(sum(combined_avg_balances) / len(combined_avg_balances), 2))
            overdraft_balance_check = overall_avg_overdraft_balance >= MINIMUM_BALANCE_THRESHOLD
        else:
            overall_avg_overdraft_balance = 0
            overdraft_balance_check = False

        return {
            "overallAverageDailyBalance": overall_avg_overdraft_balance, 
            "minimumAverageDailyBalanceCheck": overdraft_balance_check
        }
    except Exception as e:
        logger.error(f"Error in get_monthly_average_daily_balance: {e}")
        logger.error(traceback.format_exc())
        return {
            "overallAverageDailyBalance": None, 
            "minimumAverageDailyBalanceCheck": None
        }

def get_negative_days(cumulative_report_docs,MAX_ALLOWED_NEGATIVE_DAYS = 9,LOOKBACK_MONTHS = 6):
    """
    Calculate maximum negative balance days across all documents in the last 6 months.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing daily balance data
        
    Returns:
        dict: Contains 'Negative Days in Last 6 Months' and 'Negative Days Check'
    """
    try:
        # MAX_ALLOWED_NEGATIVE_DAYS = 9
        # LOOKBACK_MONTHS = 6
        negative_days_list = []

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            data = results[0].get("result", {}).get("data", {})
            daily_balances = data.get("Daily balances", [])

            if not daily_balances:
                continue

            # Convert to DataFrame and parse dates
            daily_balances_df = pd.DataFrame(daily_balances)
            daily_balances_df['date'] = pd.to_datetime(daily_balances_df['date'])
            
            # Filter to last 6 months
            max_date = daily_balances_df["date"].max()
            cutoff_date = max_date - pd.DateOffset(months=LOOKBACK_MONTHS)
            last_6_months_df = daily_balances_df[daily_balances_df["date"] >= cutoff_date]
            
            # Count negative balance days
            negative_days = last_6_months_df[last_6_months_df['od_balance'] < 0].shape[0]
            negative_days_list.append(negative_days)

        # Get maximum negative days across all documents
        if negative_days_list:
            max_negative_days = max(negative_days_list)
            negative_days_check = max_negative_days <= MAX_ALLOWED_NEGATIVE_DAYS
        else:
            max_negative_days = 0
            negative_days_check = True  # No data means pass by default
        
        return {
            f"negativeDaysinLast{LOOKBACK_MONTHS}Months": max_negative_days, 
            "negativeDaysCheck": negative_days_check
        }
    except Exception as e:
        logger.error(f"Error in get_negative_days: {e}")
        return {
            f"negativeDaysinLast{LOOKBACK_MONTHS}Months": None, 
            "negativeDaysCheck": None
        }

from collections import defaultdict

def get_overdraft_limits(cumulative_report_docs):
    """
    Extract overdraft limits organized by account number across all documents.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing overdraft information
        
    Returns:
        dict: Account numbers mapped to list of monthly overdraft limits
    """
    try:
        overdraft_limits = []

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            data = results[0].get("result", {}).get("data", {})
            basic_information_list = data.get("Basic Information Monthwise", [])

            overdraft_tuples = get_overdraft_tuples(basic_information_list)
            
            for od_info in overdraft_tuples:
                month = od_info["Month"]
                acc_number = od_info.get("Account Number", "UNKNOWN")
                od_limit = od_info.get("OD limit", 0)
                
                overdraft_limits.append({
                    "accountNumber": acc_number,
                    "month": month, 
                    "overdraftLimit": od_limit
                })
        
        return overdraft_limits
    except Exception as e:
        logger.error(f"Error in get_overdraft_limits: {e}")
        return {}
    
def extract_matched_loan_companies(df):
    """
    Extract unique matched loan/MCA companies from DataFrame.
    
    Args:
        df: DataFrame containing loan transaction data with 'matched_company' column
        
    Returns:
        list: Unique company names, excluding NaN values
    """
    if df.empty or "matched_company" not in df.columns:
        return []
    
    return df["matched_company"].dropna().unique().tolist()

def determine_frequency(company_df, statement_months, transaction_type):
    """
    Determine the frequency of loan transactions (weekly, monthly, quarterly, etc.).

    Args:
        company_df: DataFrame with transactions for a specific company
        statement_months: Total months in the statement period
        transaction_type: 'credit' or 'debit'

    Returns:
        str: Frequency description
    """
    try:
        if len(company_df) < 2:
            return "One-time"

        dates = company_df["date"].sort_values().tolist()

        # Calculate intervals between transactions (in days)
        intervals = [(dates[i + 1] - dates[i]).days for i in range(len(dates) - 1)]
        avg_interval = sum(intervals) / len(intervals)

        # Get unique months with transactions
        unique_months = company_df["date"].dt.to_period("M").nunique()

        # Determine frequency based on intervals and distribution
        if avg_interval <= 3:
            if unique_months == 1 and statement_months > 1:
                return f"Daily (in {dates[0].strftime('%b %Y')} only)"
            else :
                return "Daily"

        elif avg_interval <= 10:  # Average <= 10 days
            # Check if truly weekly within a month or across months
            if unique_months == 1 and statement_months > 1:
                return f"Weekly (in {dates[0].strftime('%b %Y')} only)"
            elif unique_months > 1:
                return "Weekly"
            else:
                return "Multiple times (same month)"

        elif avg_interval <= 20:  # 11-20 days
            if unique_months == 1 and statement_months > 1:
                return f"Bi-weekly (in {dates[0].strftime('%b %Y')} only)"
            else:
                return "Bi-weekly"

        elif avg_interval <= 45:  # 21-45 days
            # Monthly frequency
            if unique_months < statement_months / 2:
                return f"Monthly ({unique_months} out of {statement_months} months)"
            else:
                return "Monthly"

        elif avg_interval <= 100:  # 46-100 days
            return f"Bi-monthly ({unique_months} transactions)"

        else:  # > 100 days
            if unique_months <= 2:
                return "Quarterly or less frequent"
            else:
                return f"Irregular ({unique_months} transactions over {statement_months} months)"

    except Exception as e:
        logger.error(f"Error determining frequency: {e}")
        return "Unknown"

def latest_3months_average_amount(df,transaction_type):
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Use debit as transaction amount
    # If your transaction amount can be in debit or credit, see note below
    df["transaction_amount"] = df[transaction_type]

    # Find latest transaction date in the data
    latest_date = df["date"].max()

    # Get start date for last 3 months
    start_date = latest_date - pd.DateOffset(months=3)

    # Filter transactions from last 3 months
    last_3_months_df = df[
        (df["date"] > start_date) &
        (df["date"] <= latest_date)
    ]

    # Calculate average transaction amount
    average_transaction_amount = last_3_months_df["transaction_amount"].mean()

    return average_transaction_amount

def get_company_wise_loan_analysis(df, transaction_type="credit"):
    """
    Analyze loan transactions company-wise with latest transaction and frequency.

    Args:
        df: DataFrame containing loan transaction data with columns:
            date, matched_company, credit/debit
        transaction_type: 'credit' or 'debit'

    Returns:
        dict: Company names as keys with latest transaction amount and frequency
    """
    try:
        if df.empty or "matched_company" not in df.columns:
            print("DataFrame is empty or 'matched_company' column missing inside get_company_wise_loan_analysis")
            return {}

        df_filtered = df[df["matched_company"].notna()].copy()
        print(f"length of filtered df inside get_company_wise_loan_analysis: {len(df_filtered)}")

        if len(df_filtered)==0:
            print("No matched companies found in the filtered DataFrame inside get_company_wise_loan_analysis")
            return {}

        matched_company_wise_analysis = []

        # getting the overall statemnet date range
        statement_start = df_filtered["date"].min()
        statement_end = df_filtered["date"].max()
        statement_months = (
            (statement_end.year - statement_start.year) * 12
            + (statement_end.month - statement_start.month)
            + 1
        )

        for company in df_filtered["matched_company"].unique():
            company_df = df_filtered[
                df_filtered["matched_company"] == company
            ].sort_values("date")

            # get the Latest transaction
            average_amount_last_3_months = latest_3months_average_amount(company_df,transaction_type)
            latest_transaction = company_df.iloc[-1]
            latest_date = latest_transaction["date"]
            latest_amount = latest_transaction[transaction_type]

            # Calculate frequency
            frequency = determine_frequency(
                company_df, statement_months, transaction_type
            )

            # Company name as key
            matched_company_wise_analysis.append({
                "companyName": company,
                "latestTransactionDate": latest_date.strftime("%d %b %Y"),
                "latestTransactionAmount": round(float(latest_amount), 2),
                "averageAmountLast3Months": round(float(average_amount_last_3_months), 2),
                "frequency": frequency,
            })

        return matched_company_wise_analysis

    except Exception as e:
        logger.error(f"Error in get_company_wise_loan_analysis: {e}")
        traceback.print_exc()
        return {}

def get_loans_data(loans_data, transaction_type="credit"):
    """Process loan transactions (credit or debit) and extract company information."""
    print("Inside get_loans_data function")
    message = {"message": "No Loan Transactions found"}
    
    if loans_data == message:
        print("No Loan Transactions found")
        return None
    
    if not loans_data:
        return None
    
    loans_data_df = pd.DataFrame(loans_data)
    loans_data_df["date"] = pd.to_datetime(loans_data_df["date"])
    loans_data_df = loans_data_df[loans_data_df[transaction_type].notna()]
    # print(f"Loans df : {loans_data_df}")
    
    if loans_data_df.empty:
        print("Loans data DataFrame is empty after filtering")
        return None
    
    return get_company_wise_loan_analysis(loans_data_df, transaction_type)

def get_loans_transactions_info(cumulative_report_docs, transaction_type="credit"):
    """Extract loan transaction information by account number."""
    try:
        loans_info = []
        print(f"Transaction type for loans info: {transaction_type}")
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            data = results[0].get("result", {}).get("data", {})
            loans_data = data.get("Loan Transactions Automation", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            loans_info_data = get_loans_data(loans_data, transaction_type)
            loans_info.append({"accountNumber": acc_number, "loansData": loans_info_data})
            
        return loans_info
    except Exception as e:
        logger.error(f"Error in get_loans_transactions_info: {e}")
        return {}
    
def monthly_hmrc_json(df):
    """
    Generate monthly summary of hmrc transactions in JSON format.
    
    Args:
        df: DataFrame containing loan transaction data with required columns:
            date, particulars, credit, debit, balance
        
    Returns:
        dict: Monthly summaries with transactions, totals for credit/debit
    """
    try:
        if df.empty:
            return {}
        
        # Create month_year column for grouping
        df = df.copy()  # Avoid SettingWithCopyWarning
        df["month_and_year"] = (
            df["date"].dt.month_name().str.slice(stop=3) + " " + df["date"].dt.year.astype(str)
        )
        
        monthly_loan_json_result = {}
        
        for month_year, month_data in df.groupby("month_and_year", sort=False):
            # Prepare transaction records
            output_df = month_data[["date", "particulars", "credit", "debit", "balance"]].copy()
            output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")
            monthly_records = output_df.to_dict(orient='records')
            
            # Calculate totals
            total_transactions = len(month_data)
            total_credit = round(month_data["credit"].sum(skipna=True), 2)
            total_debit = round(month_data["debit"].sum(skipna=True), 2)
            
            monthly_loan_json_result[month_year] = {
                "transactions": monthly_records,
                "total_transactions": total_transactions,
                "total_credit": total_credit,
                "total_debit": total_debit
            }
        
        return monthly_loan_json_result
    except Exception as e:
        logger.error(f"Error generating monthly loan transactions JSON: {e}")
        return {}
    
def get_hmrc_data(total_txns):
    """Process loan transactions (credit or debit) and extract company information."""
    total_txns = pd.DataFrame(total_txns)
    result_df = total_txns[["date", "particulars", "debit", "credit", "balance"]].copy()
    result_df["date"] = pd.to_datetime(result_df["date"])
    result_df["month_and_year"] = (result_df.date.dt.month_name().str.slice(stop=3) + " " + result_df.date.dt.year.astype(str))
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

    # Create dictionary with month_and_year as keys and True/False as values
    hmrc_dict = result_df.groupby("month_and_year",sort=False)["is_matched"].any().to_dict()

    # Convert to list of dictionaries
    hmrc_list = [{"month": month, "isPresent": is_present} for month, is_present in hmrc_dict.items()]

    return hmrc_list

def get_bounced_data(final_df):
    final_df = pd.DataFrame(final_df)
    result_df = final_df[["date", "particulars", "debit", "credit", "balance", "type"]].copy()
    result_df["date"] = pd.to_datetime(result_df["date"])
    result_df["month_and_year"] = (result_df.date.dt.month_name().str.slice(stop=3) + " " + result_df.date.dt.year.astype(str))

    returned_dict = result_df.groupby("month_and_year",sort=False).apply(lambda x: (x["type"].str.lower() == "returned transaction").sum()).to_dict()

    # Convert to list of dictionaries
    returned_list = [{"month": month, "bouncedCount": bounced_count} for month, bounced_count in returned_dict.items()]

    return returned_list

def get_hmrc_payments_info(cumulative_report_docs):
    """
    Extract HMRC payment transaction information organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing HMRC transaction data
        
    Returns:
        dict: Account numbers mapped to processed HMRC payment information
    """
    try:
        hmrc_payments_info = []
        
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            total_txns = data.get("Non True Transactions", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")

            processed_hmrc_data = get_hmrc_data(total_txns)
            hmrc_payments_info.append({"accountNumber": acc_number, "hmrcPaymentsData": processed_hmrc_data})
                
        return hmrc_payments_info
    except Exception as e:
        logger.error(f"Error in get_hmrc_payments_info: {e}")
        traceback.print_exc()
        return {}

def get_bounced_transactions_info(cumulative_report_docs):
    """
    Extract bounced/returned transactions information organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing transaction data
        
    Returns:
        dict: Account numbers mapped to bounced transaction data (monthly breakdown or message)
    """
    try:
        NO_BOUNCED_TXNS_MESSAGE = {"message": "No Returned Transactions found"}
        bounced_transactions_info = []
        
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            final_df = data.get("final_df_json", {})
            monthly_bounced_data = get_bounced_data(final_df)

            bounced_transactions_info.append({"accountNumber": acc_number, "bouncedTransactionsData": monthly_bounced_data})
            
        return bounced_transactions_info
    except Exception as e:
        traceback.print_exc()
        logger.error(f"Error in get_bounced_transactions_info: {e}")
        return {}


def get_AI_Summary(cumulative_report_docs):
    """
    Extract bounced/returned transactions information organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing transaction data
        
    Returns:
        dict: Account numbers mapped to bounced transaction data (monthly breakdown or message)
    """
    try:
        AI_Summary_info = []
        
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            ai_summary = data.get("AI Summary", {})

            AI_Summary_info.append({"accountNumber": acc_number, "aiSummary": ai_summary})
            
        return AI_Summary_info
    except Exception as e:
        logger.error(f"Error in get_bounced_transactions_info: {e}")
        return {}



def passing_daily_balances(cumulative_report_docs):

    all_daily_balances = []
    try:

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            daily_balances = data.get("Daily balances", [])
            all_daily_balances.append({
                "accountNumber": acc_number,
                "dailyBalances": daily_balances
            })
        return all_daily_balances
        
    except Exception as e:
        logger.error(f"Error in passing_daily_balances: {e}")
        return []



def get_negative_days_info(cumulative_report_docs):
    """
    Extract monthly negative balance days organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing balance data
        
    Returns:
        dict: Account numbers mapped to list of monthly negative days information
    """
    try:
        monthly_negative_days = []

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            basic_information_list = data.get("Basic Information Monthwise", [])
            daily_balances = data.get("Daily balances", [])
            
            if not daily_balances:
                continue
            
            # Convert to DataFrame and parse dates
            daily_balances_df = pd.DataFrame(daily_balances)
            daily_balances_df['date'] = pd.to_datetime(daily_balances_df['date'])
            
            overdraft_tuples = get_overdraft_tuples(basic_information_list)
            negative_days_lst = []
            
            for od_info in overdraft_tuples:
                month = od_info["Month"]
                start_date = od_info["Start date"]
                end_date = od_info["End date"]
                
                # Filter balances within date range
                mask = (daily_balances_df['date'] >= start_date) & (daily_balances_df['date'] <= end_date)
                filtered_balances_df = daily_balances_df.loc[mask]
                
                # Count negative balance days
                negative_days = (filtered_balances_df['od_balance'] < 0).sum()
                
                negative_days_lst.append({
                    "month": month,
                    "negativeDays": negative_days
                })

            monthly_negative_days.append({
                "accountNumber": acc_number,
                "monthlyNegativeDays": negative_days_lst
            })
            
        return monthly_negative_days
    except Exception as e:
        logger.error(f"Error in get_negative_days_info: {e}")
        return {}
    
def get_statements_count(statements_count):
    """
    Process statement counts and check if all statements are reconciled.
    
    Args:
        statements_count: Dictionary containing total_statements and working_statements counts
        
    Returns:
        dict: Contains total_statements, working_statements, and all_stmts_reconciled_check
    """
    try:
        if not statements_count:
            return {
                "totalStatements": 0,
                "workingStatements": 0,
                "allStmtsReconciled_check": False
            }
        
        total_statements = statements_count.get("total_statements", 0)
        working_statements = statements_count.get("working_statements", 0)
        all_stmts_reconciled_check = (
            total_statements > 0 and total_statements == working_statements
        )
        
        return {
            "totalStatements": total_statements,
            "workingStatements": working_statements,
            "allStmtsReconciledCheck": all_stmts_reconciled_check
        }
    except Exception as e:
        logger.error(f"Error in get_statements_count: {e}")
        return {
            "totalStatements": None,
            "workingStatements": None,
            "allStmtsReconciledCheck": None
        }
    
def get_balances_check(statements_count):
    """
    Process statement counts and check if all statements are reconciled.
    
    Args:
        statements_count: Dictionary containing total_statements and working_statements counts
        
    Returns:
        dict: Contains total_statements, working_statements, and all_stmts_reconciled_check
    """
    try:
        if not statements_count:
            return False
        
        all_balances_check = statements_count.get("all_balances_check", False)
        if all_balances_check is None:
            all_balances_check = "No opening/closing balances found in statement"
        print(f"all_balances_check: {all_balances_check}")
        
        return all_balances_check
    except Exception as e:
        logger.error(f"Error in get_balances_check: {e}")
        return False
    
def get_summary_metrics(cumulative_report_docs):
    try:
        metrics_data = []

        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            basic_information_list = data.get("Basic Information Monthwise", [])
            daily_balances = data.get("Daily balances", [])
            non_true_transactions = data.get("Non True Transactions", [])
            metrics = fetch_revenue_stats_and_txn_summary(non_true_transactions, basic_information_list, daily_balances)
            metrics_data.append({"accountNumber": acc_number, "metrics": metrics})

        return metrics_data
    except Exception as e:
        logger.error(f"Error in get_summary_metrics: {e}")
        return {}
    
def get_combined_metrics(metrics_data):
    try:
        values_list = []
        for item in metrics_data:
            values_list.append(item['metrics'])
        # values_list = list(metrics_data.values())
        print(f"Values list for combined metrics: {values_list}")
        combined_metrics = get_combined_revenue_stats(values_list)
        return combined_metrics
    except Exception as e:
        logger.error(f"Error in get_combined_metrics: {e}")
        return {}


def send_auto_json(ref_id):
    # Simulated function to generate a automated checks response based on ref_id
    log = logger.bind(req_id=ref_id)
    result_json = {}

    transactions_data = fetch_document(ref_id)
    cumulative_report_docs = fetch_cumulative_report(ref_id)

    if not transactions_data or not cumulative_report_docs:
        raise ValueError("No document with ref_id found in db")

    non_true_transactions = transactions_data.get("non_true_transactions", [])
    # Account details 
    result_json['accountDetails'] = get_account_details(non_true_transactions)
    log.success("Account details computed successfully")

    # Account number consistency
    result_json['accountNumberConsistency'] = get_account_number_consistency(non_true_transactions)
    log.success("Account Number Consistency computed successfully")

    # All bank statements reconciled
    result_json['allStatementsReconciled'] = get_statements_count(transactions_data)
    log.success("All Statements Reconciled computed successfully")

    # Starting/Ending balance matches
    result_json['startingEndingBalanceMatches'] = get_balances_check(transactions_data)
    log.success("Starting/Ending Balance Matches computed successfully")

    # # Company name validation
    result_json['companyNameValidation'] = get_company_name_validation(non_true_transactions)
    log.success("Company Name Validation computed successfully")

    # # Minimum monthly average turnover
    result_json['minimumMonthlyAverageTurnover'] = get_monthly_average_turnover(cumulative_report_docs)
    log.success("Minimum Monthly Average Turnover computed successfully")

    # # Minimum average daily balance
    result_json['minimumAverageDailyBalance'] = get_monthly_average_daily_balance(cumulative_report_docs)
    log.success("Minimum Average Daily Balance computed successfully")

    # # Maximum negative days
    result_json['maximumNegativeDays'] = get_negative_days(cumulative_report_docs)
    log.success("Maximum Negative Days computed successfully")

    # # Maximum negative days
    result_json['maximumNegativeDays15Days'] = get_negative_days(cumulative_report_docs,MAX_ALLOWED_NEGATIVE_DAYS = 15,LOOKBACK_MONTHS = 3)
    log.success("Maximum Negative Days in 3 month max 15 days computed successfully")

    # # Account Numbers
    result_json["accountNumbers"] = result_json.get("accountNumberConsistency", {}).get("accountNumbers", [])
    log.success("Account Numbers computed successfully")

    # # Overdraft Limits
    result_json["overdraftLimits"] = get_overdraft_limits(cumulative_report_docs)
    log.success("Overdraft Limits computed successfully")

    # # Loans
    result_json["loansInfo"] = get_loans_transactions_info(cumulative_report_docs, transaction_type="credit")
    log.success("Loans Info computed successfully")

    # # Loan Repayments
    result_json["loansRepaymentInfo"] = get_loans_transactions_info(cumulative_report_docs, transaction_type="debit")
    log.success("Loans Repayment Info computed successfully")

    # # HMRC Payments
    result_json["hmrcPaymentsInfo"] = get_hmrc_payments_info(cumulative_report_docs)
    log.success("HMRC Payments Info computed successfully")

    # # Bounced Transactions
    result_json["bouncedTransactionsInfo"] = get_bounced_transactions_info(cumulative_report_docs)
    log.success("Bounced Transactions Info computed successfully")

    # # Negative days
    result_json["negativeDaysInfo"] = get_negative_days_info(cumulative_report_docs)
    log.success("Negative Days Info computed successfully")

    # # AI Summary
    result_json["aiSummaryInfo"] = get_AI_Summary(cumulative_report_docs)
    log.success("AI Summary computed successfully")

    # # daily balances
    result_json['allDailyBalances'] = passing_daily_balances(cumulative_report_docs)
    log.success("Daily Balances computed successfully")

    # # Summary Metrics
    metrics_data = get_summary_metrics(cumulative_report_docs)
    result_json["metricsData"] = metrics_data

    # # Combined metrics
    if len(cumulative_report_docs) > 1:
        combined_metrics = get_combined_metrics(metrics_data)
    else:
        combined_metrics = None
    result_json["combinedMetrics"] = combined_metrics
    log.success("Combined Metrics computed successfully")

    # # Sanitize response
    result_json = bsa_json_app.sanitize_for_json(result_json)
    log.success('Sanitized JSON generation complete')

    return result_json

