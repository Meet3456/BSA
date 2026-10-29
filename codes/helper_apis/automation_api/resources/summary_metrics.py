from datetime import datetime
from typing import List, Dict, Optional, Any
import calendar
from utils.loan import find_match
from pymongo import MongoClient

client=MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)

def refresh_operation_list():
    db = client["bankStatement"]
    collection_operational_keywords = db["operational_costs_keywords_filters"]
    OPERATIONAL_LIST= list(collection_operational_keywords.find({}))
    return OPERATIONAL_LIST

operational_keywords=refresh_operation_list()

# Month mappings
MONTH_TO_NUM = {
    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
}

NUM_TO_MONTH = {v: k for k, v in MONTH_TO_NUM.items()}


def parse_date(date_str: str) -> Optional[datetime]:
    """Convert '07 Aug 2024' format into datetime object"""
    if not date_str:
        return None
    
    parts = date_str.split()
    if len(parts) == 3:
        # Convert to standard format: "Aug 07, 2024"
        try:
            return datetime.strptime(f"{parts[1]} {parts[0]}, {parts[2]}", "%b %d, %Y")
        except ValueError:
            return None
    
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None


def is_within_range(date_str: str, start_str: str, end_str: str) -> bool:
    """Check if date lies within the start/end date range (inclusive)"""
    date = parse_date(date_str)
    start = parse_date(start_str)
    end = parse_date(end_str)
    
    if not all([date, start, end]):
        return False
    
    return start <= date <= end


def get_days_in_month(date_str: str) -> int:
    """Get number of days in month from date string '07 Aug 2024'"""
    parts = date_str.split()
    if len(parts) != 3:
        return 30  # default fallback
    
    year = int(parts[2])
    month_num = MONTH_TO_NUM.get(parts[1])
    
    if month_num:
        return calendar.monthrange(year, month_num)[1]
    return 30


def get_monthly_summary(transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate monthly summary from transaction data"""
    if not transactions:
        return {}
    
    true_credits = 0
    non_true_credits = 0
    credits_sum = 0
    debit_sum = 0
    result_balance = 0
    transaction_count = 0
    
    start_date = transactions[0]['date']
    
    # Calculate opening and ending balances
    first_txn = transactions[0]
    opening_balance = (
        first_txn['balance'] + 
        (first_txn.get('debit') or 0) - 
        (first_txn.get('credit') or 0)
    )
    ending_balance = transactions[-1]['balance']
    
    # Process all transactions
    for txn in transactions:
        credit = txn.get('credit')
        debit = txn.get('debit')
        
        # Count valid credits
        if credit is not None and not isinstance(credit, type(None)):
            try:
                credit_val = float(credit)
                credits_sum += credit_val
                transaction_count += 1
                
                # Categorize based on is_matched or particulars
                is_matched = txn.get('is_matched')
                if is_matched is False:
                    true_credits += credit_val
                elif is_matched is True:
                    non_true_credits += credit_val
                else:
                    # Fallback logic: infer from text
                    particulars = txn.get('particulars', '').lower()
                    keywords = ['int trf', 'self', 'rev', 'reversal', 'charge', 'adj']
                    
                    if any(kw in particulars for kw in keywords):
                        non_true_credits += credit_val
                    else:
                        true_credits += credit_val
            except (ValueError, TypeError):
                pass
        
        # Count valid debits
        if debit is not None:
            try:
                debit_sum += float(debit)
            except (ValueError, TypeError):
                pass
        
        # Sum balances
        balance = txn.get('balance', 0)
        result_balance += float(balance) if balance else 0
    
    # Calculate averages
    days = get_days_in_month(start_date)
    avg_balance = result_balance / days
    avg_monthly_revenue = credits_sum / days
    avg_monthly_true_revenue = true_credits / days
    avg_monthly_non_true_revenue = non_true_credits / days
    avg_monthly_expenses = debit_sum / days
    avg_gross_profit = avg_monthly_revenue - avg_monthly_expenses
    gross_profit = credits_sum - debit_sum
    
    # Extract month-year
    parts = start_date.split()
    start_month_year = f"{parts[1]} {parts[2]}" if len(parts) == 3 else ""
    
    return {
        'trueCredits': true_credits,
        'nonTrueCredits': non_true_credits,
        'creditsSum': credits_sum,
        'debitSum': debit_sum,
        'grossProfit': gross_profit,
        'transactionCount': transaction_count,
        'avgBalance': avg_balance,
        'avgMonthlyRevenue': avg_monthly_revenue,
        'avgMonthlyTrueRevenue': avg_monthly_true_revenue,
        'avgMonthlyNonTrueRevenue': avg_monthly_non_true_revenue,
        'avgMonthlyExpenses': avg_monthly_expenses,
        'avgGrossProfit': avg_gross_profit,
        'openingBalance': opening_balance,
        'endingBalance': ending_balance,
        'startDate': start_date,
        'startMonthYear': start_month_year,
        'negativeDays': 0
    }


def fetch_revenue_stats_and_txn_summary(
    data: List[Dict[str, Any]],
    monthwise_info: List[Dict[str, Any]],
    daily_balances: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Fetch revenue statistics and transaction summary"""
    statements_summary = []
    avg_revenue_sum = 0
    avg_gross_profit_sum = 0
    avg_monthly_expenses_sum = 0
    avg_monthly_non_true_revenue_sum = 0
    avg_monthly_true_revenue_sum = 0
    combined_daily_avg_sum = 0
    combined_true_avg_sum = 0
    
    # Group transactions by monthwise statement ranges
    monthly_group_transactions = []
    
    if monthwise_info:
        for info in monthwise_info:
            month_key = list(info.keys())[0]
            month_data = info[month_key]
            start = month_data['Statement Start']
            end = month_data['Statement End']
            
            txns = [
                txn for txn in data 
                if is_within_range(txn['date'], start, end)
            ]
            
            if txns:
                monthly_group_transactions.append({
                    'txns': txns,
                    'monthData': month_data,
                    'monthKey': month_key
                })
    
    # Remove duplicates (same start date)
    if monthwise_info:
        seen_starts = set()
        unique_monthwise_info = []
        
        for obj in monthwise_info:
            key = list(obj.keys())[0]
            info = obj[key]
            start = info['Statement Start']
            
            if start not in seen_starts:
                seen_starts.add(start)
                unique_monthwise_info.append(obj)
        
        monthwise_info = unique_monthwise_info
    
    # Process each month's transactions
    for group in monthly_group_transactions:
        txns = group['txns']
        month_data = group['monthData']
        
        if not txns:
            continue
        
        summary = get_monthly_summary(txns)
        summary['startDate'] = month_data.get('Statement Start', summary['startDate'])
        summary['endDate'] = month_data.get('Statement End', summary.get('endDate'))
        summary['openingBalance'] = month_data.get('Opening Balance', summary['openingBalance'])
        summary['endingBalance'] = month_data.get('Closing Balance', summary['endingBalance'])
        summary['overdraftLimit'] = float(month_data.get('Overdraft Limit', 0))
        
        # Keep monthly headroom alongside the transaction summary. The transaction
        # balances are the same source used by get_monthly_headrooms, while the
        # statement's overdraft limit comes from Basic Information Monthwise.
        negative_balances = []
        for txn in txns:
            try:
                balance = float(txn.get('balance'))
            except (TypeError, ValueError):
                continue
            if balance < 0:
                negative_balances.append(abs(balance))

        average_overdraft_used = (
            sum(negative_balances) / len(negative_balances)
            if negative_balances else 0.0
        )
        overdraft_limit = summary['overdraftLimit']
        # summary['averageOverdraftUsed'] = round(average_overdraft_used, 2)
        summary['overdraftUtilisation'] = round(
            (average_overdraft_used / overdraft_limit) * 100
            if overdraft_limit > 0 else 0.0,
            2
        )
        if overdraft_limit != 0:
            summary['trueBalance'] = round(overdraft_limit - average_overdraft_used, 2)
        else:
            summary['trueBalance'] = 0.0
        # Filter daily balances for this month
        month_balances = [
            b for b in (daily_balances or [])
            if is_within_range(b['date'], summary['startDate'], summary['endDate'])
        ]
        
        Operational_costs=[]
        for txn in txns:
            raw_debit = txn.get('debit')
            if raw_debit is None or raw_debit == '':
                continue
            try:
                particulars = txn.get('particulars')
                debit = float(raw_debit)
            except (TypeError, ValueError):
                continue
            company= find_match(particulars,operational_keywords)
            
            if company:
                Operational_costs.append(debit)
                
        summary['operationalCost'] = sum(Operational_costs)    
            
        # Collect daily EOD values once for all monthly balance metrics.
        overdraft_days = 0
        dated_closes = []
        for daily_balance in month_balances:
            balance_date = parse_date(daily_balance.get('date'))
            try:
                closing_balance = float(daily_balance.get('close'))
                if closing_balance < 0:
                    overdraft_days += 1
            except (TypeError, ValueError):
                continue
            if balance_date is not None:
                dated_closes.append((balance_date, closing_balance))
            
        summary['overdraftDays'] = overdraft_days

        statement_start = parse_date(summary['startDate'])
        days_in_month = (
            calendar.monthrange(statement_start.year, statement_start.month)[1]
            if statement_start else 0
        )

        # Monthly balance range and timing metrics, based on daily EOD closes.
        if dated_closes:
            lowest_date, lowest_balance = min(dated_closes, key=lambda item: item[1])
            highest_date, highest_balance = max(dated_closes, key=lambda item: item[1])
            days_between_extremes = abs((highest_date - lowest_date).days)
            summary['lowestBalance'] = round(lowest_balance, 2)
            summary['highestBalance'] = round(highest_balance, 2)
            
            averageBalance = round(
                sum(balance for _, balance in dated_closes) / len(dated_closes), 2
            )
            summary['daysBetweenLowestAndHighestBalance'] = days_between_extremes
            days_below_average = sum(
                1 for _, balance in dated_closes
                if balance < averageBalance
            )
            summary['timeTowardsLowestBalance'] = round(
                (days_below_average / days_in_month) * 100,
                2
            )
        else:
            summary['lowestBalance'] = None
            summary['highestBalance'] = None
            summary['daysBetweenLowestAndHighestBalance'] = None
            summary['timeTowardsLowestBalance'] = None
        
        if month_balances:
            total_balance = sum(
                float(b.get('od_balance') or b.get('balance', 0))
                for b in month_balances
            )
            summary['combinedDailyAvg'] = total_balance / len(month_balances)
            
            total_balance_true = sum(
                float(b.get('close_true') or b.get('balance', 0))
                for b in month_balances
            )
            summary['combinedTrueAvg'] = total_balance_true / len(month_balances)
            
            summary['negativeDays'] = sum(
                1 for b in month_balances
                if float(b.get('close') or b.get('balance', 0)) < -abs(summary['overdraftLimit'])
            )
        else:
            summary['negativeDays'] = 0
        
        combined_daily_avg_sum += summary.get('combinedDailyAvg', 0)
        combined_true_avg_sum += summary.get('combinedTrueAvg', 0)
        
        avg_revenue_sum += summary['creditsSum']
        avg_gross_profit_sum += summary['grossProfit']
        avg_monthly_expenses_sum += summary['debitSum']
        avg_monthly_non_true_revenue_sum += summary['nonTrueCredits']
        avg_monthly_true_revenue_sum += summary['trueCredits']
        
        statements_summary.append(summary)
    
    no_of_months = len(statements_summary) or 1
    
    return {
        'statementsSummary': statements_summary,
        'revenueStatistics': {
            'month': {
                'averageMonthlyRevenue': avg_revenue_sum / no_of_months,
                'averageMonthlyTrue_Revenue': avg_monthly_true_revenue_sum / no_of_months,
                'averageMonthlyNon_True_Revenue': avg_monthly_non_true_revenue_sum / no_of_months,
                'averageMonthlyExpenses': avg_monthly_expenses_sum / no_of_months,
                'averageGrossProfit': avg_gross_profit_sum / no_of_months,
            },
            'annual': {
                'averageMonthlyRevenue': (avg_revenue_sum / no_of_months) * 12,
                'averageMonthlyTrue_Revenue': (avg_monthly_true_revenue_sum / no_of_months) * 12,
                'averageMonthlyNon_True_Revenue': (avg_monthly_non_true_revenue_sum / no_of_months) * 12,
                'averageMonthlyExpenses': (avg_monthly_expenses_sum / no_of_months) * 12,
                'averageGrossProfit': (avg_gross_profit_sum / no_of_months) * 12,
            },
            'combinedAverageDailyBalance': combined_daily_avg_sum / no_of_months,
            'combinedAverageDailyTrueBalance': combined_true_avg_sum / no_of_months,
        }
    }


def get_combined_revenue_stats(combined_results_array: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Get combined revenue statistics from multiple result arrays"""
    if not combined_results_array:
        return None
    
    combined = {
        'month': {},
        'annual': {},
        'combinedAverageDailyBalance': 0,
        'combinedAverageDailyTrueBalance': 0,
        'totalNegativeDays': 0,
    }
    count = len(combined_results_array)
    unique_months = set()
    account_non_true_sum = 0
    account_true_sum = 0 
    for res_arr in combined_results_array:
        revenue_stats = res_arr.get('revenueStatistics')
        # for stmt in res_arr.get("statementsSummary", []):
        #     account_non_true_sum += stmt.get("nonTrueCredits", 0)
        #     account_true_sum += stmt.get("trueCredits", 0)
        #     unique_months.add(stmt.get("startMonthYear", 0))
        
        if revenue_stats:
            # Sum monthly stats
            for key, value in revenue_stats.get('month', {}).items():
                combined['month'][key] = combined['month'].get(key, 0) + value
            
            # Sum annual stats
            for key, value in revenue_stats.get('annual', {}).items():
                combined['annual'][key] = combined['annual'].get(key, 0) + value
            
            combined['combinedAverageDailyBalance'] += revenue_stats.get('combinedAverageDailyBalance', 0)
            combined['combinedAverageDailyTrueBalance'] += revenue_stats.get('combinedAverageDailyTrueBalance', 0)
        
        # Sum negative days from statements
        statements = res_arr.get('statementsSummary', [])
        negative_days_sum = sum(float(item.get('negativeDays', 0)) for item in statements)
        combined['totalNegativeDays'] += negative_days_sum
    
    # Calculate averages
    # for key in combined['month']:
    #     combined['month'][key] /= count
    
    # for key in combined['annual']:
    #     combined['annual'][key] /= count
    
    # combined['combinedAverageDailyBalance'] /= count
    # combined['combinedAverageDailyTrueBalance'] /= count

    # combined['month']["averageMonthlyTrue_Revenue"] = account_true_sum/len(unique_months)
    # combined['annual']["averageMonthlyTrue_Revenue"] = account_true_sum/len(unique_months) * 12

    # combined['month']["averageMonthlyNon_True_Revenue"] = account_non_true_sum/len(unique_months)
    # combined['annual']["averageMonthlyNon_True_Revenue"] = (account_non_true_sum/len(unique_months)) * 12
    
    return combined
