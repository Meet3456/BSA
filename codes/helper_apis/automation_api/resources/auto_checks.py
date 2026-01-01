import traceback
from pymongo import MongoClient
from loguru import logger
from fastapi import HTTPException
import pandas as pd
import output_generators.bsa_json_app as bsa_json_app
    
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
            "Unique Account found": unique_account_found, 
            "Account Numbers": sorted(acc_no_set)  # Sorted for consistent output
        }
    except Exception as e:
        logger.error(f"Error in get_account_number_consistency: {e}")
        return {"Unique Account found": None, "Account Numbers": []}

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
            "Overall Average Monthly Credits": overall_average_credits, 
            "Minimum Monthly Turnover Check": overall_average_credits_check
        }
    except Exception as e:
        logger.error(f"Error in get_monthly_average_turnover: {e}")
        return {"Overall Average Monthly Credits": None, "Minimum Monthly Turnover Check": None}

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
            "Overall Average Daily Balance": overall_avg_overdraft_balance, 
            "Minimum Average Daily Balance Check": overdraft_balance_check
        }
    except Exception as e:
        logger.error(f"Error in get_monthly_average_daily_balance: {e}")
        logger.error(traceback.format_exc())
        return {
            "Overall Average Daily Balance": None, 
            "Minimum Average Daily Balance Check": None
        }

def get_negative_days(cumulative_report_docs):
    """
    Calculate maximum negative balance days across all documents in the last 6 months.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing daily balance data
        
    Returns:
        dict: Contains 'Negative Days in Last 6 Months' and 'Negative Days Check'
    """
    try:
        MAX_ALLOWED_NEGATIVE_DAYS = 9
        LOOKBACK_MONTHS = 6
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
            "Negative Days in Last 6 Months": max_negative_days, 
            "Negative Days Check": negative_days_check
        }
    except Exception as e:
        logger.error(f"Error in get_negative_days: {e}")
        return {
            "Negative Days in Last 6 Months": None, 
            "Negative Days Check": None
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
        overdraft_limits = defaultdict(list)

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
                
                overdraft_limits[acc_number].append({
                    "Month": month, 
                    "Overdraft limit": od_limit
                })
        
        return dict(overdraft_limits)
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


def monthly_loan_json(df):
    """
    Generate monthly summary of loan transactions in JSON format.
    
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
    
def get_loans_data(loans_data, transaction_type="credit"):
    """Process loan transactions (credit or debit) and extract company information."""
    message = {"message": "No Loan Transactions found"}
    
    if loans_data == message:
        return loans_data
    
    if not loans_data:
        return message
    
    loans_data_df = pd.DataFrame(loans_data)
    loans_data_df["date"] = pd.to_datetime(loans_data_df["date"])
    loans_data_df = loans_data_df[loans_data_df[transaction_type].notna()]
    
    if loans_data_df.empty:
        return message
    
    return {
        "companies_list": extract_matched_loan_companies(loans_data_df),
        "monthly_summary": monthly_loan_json(loans_data_df)
    }

def get_loans_transactions_info(cumulative_report_docs, transaction_type="credit"):
    """Extract loan transaction information by account number."""
    try:
        loans_info = {}
        
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            data = results[0].get("result", {}).get("data", {})
            loans_data = data.get("Loan Transactions Automation", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")
            
            loans_info[acc_number] = get_loans_data(loans_data, transaction_type)
            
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
    
def get_hmrc_data(hmrc_data, transaction_type="credit"):
    """Process loan transactions (credit or debit) and extract company information."""
    message = {"message": "No HMRC Transactions found"}
    
    if hmrc_data == message:
        return hmrc_data
    
    if not hmrc_data:
        return message
    
    hmrc_data_df = pd.DataFrame(hmrc_data)
    hmrc_data_df["date"] = pd.to_datetime(hmrc_data_df["date"])
    
    return {
        "monthly_summary": monthly_hmrc_json(hmrc_data_df)
    }

def get_hmrc_payments_info(cumulative_report_docs):
    """
    Extract HMRC payment transaction information organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing HMRC transaction data
        
    Returns:
        dict: Account numbers mapped to processed HMRC payment information
    """
    try:
        hmrc_payments_info = {}
        
        for doc in cumulative_report_docs:
            if not doc:
                continue
            
            # Safe navigation to data
            results = doc.get("file_json", {}).get("results", [])
            if not results:
                continue
            
            result_ = results[0]
            data = result_.get("result", {}).get("data", {})
            hmrc_data = data.get("HMRC Transactions Automation", {})
            acc_number = data.get("Basic Information", {}).get("Account Number", "UNKNOWN")

            processed_hmrc_data = get_hmrc_data(hmrc_data)
            hmrc_payments_info[acc_number] = processed_hmrc_data
                
        return hmrc_payments_info
    except Exception as e:
        logger.error(f"Error in get_hmrc_payments_info: {e}")
        return {}
    
def monthly_bounced_txns_json(df_mca_txns):
    try:
        df_mca_txns["month_and_year"] = (
                    df_mca_txns.date.dt.month_name().str.slice(stop=3) + " " + df_mca_txns.date.dt.year.astype(str))
        monthly_mca_json = {}
        for month_year, month_data in df_mca_txns.groupby("month_and_year", sort=False):
            total_transactions = len(month_data)
            monthly_mca_json[month_year] = {
                "total_transactions": total_transactions,
            }
        return monthly_mca_json
    except Exception as e:
        logger.error(f"Error generating monthly MCA balances JSON: {str(e)}")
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
        bounced_transactions_info = {}
        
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
            bounced_data = data.get("Returned Transactions", {})
            
            # Check if no bounced transactions found
            if bounced_data == NO_BOUNCED_TXNS_MESSAGE:
                bounced_transactions_info[acc_number] = bounced_data
            elif bounced_data:  # Only process if data exists
                bounced_data_df = pd.DataFrame(bounced_data)
                bounced_data_df["date"] = pd.to_datetime(bounced_data_df["date"])
                monthly_bounced_data = monthly_bounced_txns_json(bounced_data_df)
                bounced_transactions_info[acc_number] = monthly_bounced_data
            
        return bounced_transactions_info
    except Exception as e:
        logger.error(f"Error in get_bounced_transactions_info: {e}")
        return {}

def get_negative_days_info(cumulative_report_docs):
    """
    Extract monthly negative balance days organized by account number.
    
    Args:
        cumulative_report_docs: List of document dictionaries containing balance data
        
    Returns:
        dict: Account numbers mapped to list of monthly negative days information
    """
    try:
        monthly_negative_days = {}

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
                    "Month": month,
                    "Negative days": negative_days
                })

            monthly_negative_days[acc_number] = negative_days_lst
            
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
                "total_statements": 0,
                "working_statements": 0,
                "all_stmts_reconciled_check": False
            }
        
        total_statements = statements_count.get("total_statements", 0)
        working_statements = statements_count.get("working_statements", 0)
        all_stmts_reconciled_check = (
            total_statements > 0 and total_statements == working_statements
        )
        
        return {
            "total_statements": total_statements,
            "working_statements": working_statements,
            "all_stmts_reconciled_check": all_stmts_reconciled_check
        }
    except Exception as e:
        logger.error(f"Error in get_statements_count: {e}")
        return {
            "total_statements": None,
            "working_statements": None,
            "all_stmts_reconciled_check": None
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

def send_auto_json(ref_id):
    # Simulated function to generate a automated checks response based on ref_id
    log = logger.bind(req_id=ref_id)
    result_json = {}

    transactions_data = fetch_document(ref_id)
    cumulative_report_docs = fetch_cumulative_report(ref_id)

    if not transactions_data or not cumulative_report_docs:
        raise ValueError("No document with ref_id found in db")

    non_true_transactions = transactions_data.get("non_true_transactions", [])
    # Account number consistency
    result_json['Account Number Consistency'] = get_account_number_consistency(non_true_transactions)
    log.success("Account Number Consistency computed successfully")

    # All bank statements reconciled
    result_json['All Statements Reconciled'] = get_statements_count(transactions_data)
    log.success("All Statements Reconciled computed successfully")

    # Starting/Ending balance matches
    result_json['Starting/Ending Balance Matches'] = get_balances_check(transactions_data)
    log.success("Starting/Ending Balance Matches computed successfully")

    # # Company name validation
    result_json['Company Name Validation'] = get_company_name_validation(non_true_transactions)
    log.success("Company Name Validation computed successfully")

    # # Minimum monthly average turnover
    result_json['Minimum Monthly Average Turnover'] = get_monthly_average_turnover(cumulative_report_docs)
    log.success("Minimum Monthly Average Turnover computed successfully")

    # # Minimum average daily balance
    result_json['Minimum Average Daily Balance'] = get_monthly_average_daily_balance(cumulative_report_docs)
    log.success("Minimum Average Daily Balance computed successfully")

    # # Maximum negative days
    result_json['Maximum Negative Days'] = get_negative_days(cumulative_report_docs)
    log.success("Maximum Negative Days computed successfully")

    # # Account Numbers
    result_json["Account Numbers"] = result_json.get("Account Number Consistency", {}).get("Account Numbers", [])
    log.success("Account Numbers computed successfully")

    # # Overdraft Limits
    result_json["Overdraft Limits"] = get_overdraft_limits(cumulative_report_docs)
    log.success("Overdraft Limits computed successfully")

    # # Loans
    result_json["Loans Info"] = get_loans_transactions_info(cumulative_report_docs, transaction_type="credit")
    log.success("Loans Info computed successfully")

    # # Loan Repayments
    result_json["Loans Repayment Info"] = get_loans_transactions_info(cumulative_report_docs, transaction_type="debit")
    log.success("Loans Repayment Info computed successfully")

    # # HMRC Payments
    result_json["HMRC Payments Info"] = get_hmrc_payments_info(cumulative_report_docs)
    log.success("HMRC Payments Info computed successfully")

    # # Bounced Transactions
    result_json["Bounced Transactions Info"] = get_bounced_transactions_info(cumulative_report_docs)
    log.success("Bounced Transactions Info computed successfully")

    # # Negative days
    result_json["Negative Days Info"] = get_negative_days_info(cumulative_report_docs)
    log.success("Negative Days Info computed successfully")

    # # Sanitize response
    result_json = bsa_json_app.sanitize_for_json(result_json)
    log.success('Sanitized JSON generation complete')

    return result_json