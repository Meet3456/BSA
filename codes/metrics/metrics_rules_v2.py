import difflib
import numpy as np
import pandas as pd

def big_debit_after_salary(df, percent=0.7, day=7):
    try:
        # Pre-filter salary incoming records
        salary_incoming = df[(df["type"] == "salary") & (df["credit"] > 0)]
        
        if salary_incoming.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit", "balance", "category", "type"])
        
        # DataFrame is always sorted, so use it directly
        
        flag = "Not Detected"
        days = []
        records = []
        
        # Use vectorized operations where possible
        salary_dates = salary_incoming["date"].values
        salary_amounts = salary_incoming["credit"].values
        
        for salary_date, salary_amount in zip(salary_dates, salary_amounts):
            # Calculate date range once
            end_date = salary_date + pd.DateOffset(days=day)
            
            # Use boolean indexing for filtering
            date_mask = (df["date"] >= salary_date) & (df["date"] <= end_date)
            temp_df = df[date_mask]
            
            if temp_df.empty:
                continue
                
            # Vectorized comparison - check if any debit exceeds threshold
            threshold = salary_amount * percent
            exceeds_threshold = temp_df["debit"] > threshold
            
            if exceeds_threshold.any():
                flag = "Detected"
                # Get the first occurrence efficiently
                first_exceed_idx = temp_df.index[exceeds_threshold].min()
                first_exceed_row = temp_df.loc[first_exceed_idx]
                
                days.append(first_exceed_row["date"].strftime("%d %b %Y"))
                records.append(
                    first_exceed_row[["date", "particulars", "debit", "balance", "category", "type"]]
                )
        
        records_df = pd.DataFrame(records)
        return flag, days, records_df
        
    except Exception:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit", "balance", "category", "type"])

def equal_credit_debit(df, particulars_match=0.7):
    try:
        # Early return for empty dataframe
        if df.empty or len(df) < 2:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit", "credit", "balance"])
        
        def is_similar(a, b):
            if pd.isnull(a) or pd.isnull(b):
                return False
            return difflib.SequenceMatcher(None, a, b).ratio() >= particulars_match
        
        # Pre-calculate shifted values once
        credit_shifted = df.credit.shift(-1)
        debit_shifted = df.debit.shift(-1)
        particulars_shifted = df.particulars.shift(-1)
        
        # Calculate matching conditions once
        condition1 = (df.debit - credit_shifted == 0) & df.particulars.combine(particulars_shifted, is_similar)
        condition2 = (df.credit - debit_shifted == 0) & df.particulars.combine(particulars_shifted, is_similar)
        
        # Combined condition
        matching_condition = condition1 | condition2
        
        # Check if any matches exist
        if not matching_condition.any():
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit", "credit", "balance"])
        
        # Get matching indices
        matching_indices = df.index[matching_condition].tolist()
        
        # Get both current and next row indices for matching pairs
        all_indices = set(matching_indices)
        for idx in matching_indices:
            if idx + 1 < len(df):  # Ensure next index exists
                all_indices.add(idx + 1)
        
        # Filter dataframe once with all relevant indices
        matching_rows = df.loc[sorted(all_indices)]
        
        # Extract days efficiently
        days = (
            matching_rows["date"]
            .drop_duplicates()
            .dt.strftime("%d %b %Y")
            .tolist()
        )
        
        # Extract records efficiently
        records = matching_rows[["date", "particulars", "debit", "credit", "balance"]].drop_duplicates()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit", "credit", "balance"])

def irregular_interest_credit(df, period=3):
    try:
        # Filter interest credits once
        df_interest_days = df[(df["type"] == "interest") & (df["credit"] > 0)]
        
        if df_interest_days.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance"])
        
        # Calculate expected interest dates efficiently
        first_interest_day = df_interest_days["date"].min()
        date_range = df["date"].max() - df["date"].min()
        number_of_months = int(date_range / np.timedelta64(1, "M")) + 1
        
        # Generate expected interest dates using vectorized operations
        expected_dates = pd.date_range(
            start=first_interest_day,
            periods=(number_of_months * 2) // period + 1,
            freq=f"{period}M"
        )
        
        # Convert to set of formatted dates for fast lookup
        expected_dates_str = set(expected_dates.strftime("%d %b %Y"))
        
        # Get actual interest dates as formatted strings
        actual_dates_str = df_interest_days["date"].dt.strftime("%d %b %Y")
        
        # Find irregular dates using vectorized operations
        irregular_mask = ~actual_dates_str.isin(expected_dates_str)
        
        if not irregular_mask.any():
            return "Not Detected", [], []
        
        # Extract irregular records efficiently
        irregular_records = df_interest_days[irregular_mask]
        
        # Get days list
        days = irregular_records["date"].dt.strftime("%d %b %Y").tolist()
        
        # Get records dataframe
        records = irregular_records[["date", "particulars", "credit", "balance"]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance"])

def greater_cash_deposits(df):
    try:
        # Get max salary efficiently
        salary_credits = df[df.type == "salary"].credit
        
        # Early return if no salary records exist
        if salary_credits.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category", "type"])
        
        max_salary = salary_credits.max()
        
        # Filter credits greater than max salary
        cred_gt_salary_check = df[df.credit > max_salary]
        
        # Early return if no records found
        if cred_gt_salary_check.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category", "type"])
        
        # Extract days using vectorized operation
        days = cred_gt_salary_check.date.dt.strftime("%d %b %Y").tolist()
        
        # Extract records
        records = cred_gt_salary_check[[
            "date",
            "particulars", 
            "credit",
            "balance",
            "category",
            "type"
        ]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category", "type"])

def round_figure_tax(df):
    try:
        # Filter tax debits once and reuse
        tax_debits = df[(df["type"] == "tax") & (df["debit"] > 0)]
        
        if tax_debits.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])
        
        # Check for round numbers (whole numbers) in tax debits
        round_tax_mask = tax_debits["debit"] % 1 == 0
        
        if not round_tax_mask.any():
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])
        
        # Filter round tax transactions
        round_tax_records = tax_debits[round_tax_mask]
        
        # Extract days using vectorized operation
        days = round_tax_records["date"].dt.strftime("%d %b %Y").tolist()
        
        # Extract records
        records = round_tax_records[["date", "particulars", "debit"]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])

def metrics_rules_unlikely_scenarios(df):
    # Define the rules to execute with their corresponding keys
    rules = [
        ("Immediate Large Withdrawal Post Payday", lambda: big_debit_after_salary(df, percent=0.7, day=7)),
        ("Identical Debit v/s Credit", lambda: equal_credit_debit(df)),
        ("Inconsistent Interest Deposits", lambda: irregular_interest_credit(df, period=3)),
        ("Cash Deposits Larger than Salary", lambda: greater_cash_deposits(df)),
        ("Tax Payments in Whole Number", lambda: round_figure_tax(df))
    ]
    
    metrics_unlikely_scenarios = {}
    default_result = ["Not Detected", [], []]
    
    # Execute each rule and handle any exceptions
    for rule_name, rule_func in rules:
        try:
            flag, days, records = rule_func()
            metrics_unlikely_scenarios[rule_name] = [flag, days, records]
        except KeyError:
            metrics_unlikely_scenarios[rule_name] = default_result.copy()
    
    return metrics_unlikely_scenarios

def infrequent_salary_transfers(df, period=1):
    try:
        # Filter salary credits once
        df_salary_days = df[(df["type"] == "salary") & (df["credit"] > 0)]
        
        if df_salary_days.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category"])
        
        # Calculate expected salary dates efficiently
        first_salary_day = df[df["type"] == "salary"].date.min()
        date_range = df.date.max() - df.date.min()
        number_of_months = int(date_range / np.timedelta64(1, "M")) + 1
        
        # Generate expected salary dates using vectorized operations
        expected_dates = pd.date_range(
            start=first_salary_day,
            periods=(number_of_months * 2) // period + 1,
            freq=f"{period}M"
        )
        
        # Convert to set of formatted dates for fast lookup
        expected_dates_str = set(expected_dates.strftime("%d %b %Y"))
        
        # Get actual salary dates as formatted strings
        actual_dates_str = df_salary_days.date.dt.strftime("%d %b %Y")
        
        # Find infrequent dates using vectorized operations
        infrequent_mask = ~actual_dates_str.isin(expected_dates_str)
        
        if not infrequent_mask.any():
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category"])
        
        # Extract infrequent records efficiently
        infrequent_records = df_salary_days[infrequent_mask]
        
        # Get days list
        days = infrequent_records.date.dt.strftime("%d %b %Y").tolist()
        
        # Get records dataframe
        records = infrequent_records[["date", "particulars", "credit", "balance", "category"]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "credit", "balance", "category"])

def negative_eod_balance(df):
    try:
        # Filter negative balance records once
        negative_balance_records = df[df["balance"] < 0]
        
        if negative_balance_records.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "balance"])
        
        # Extract days using vectorized operation
        days = negative_balance_records["date"].dt.strftime("%d %b %Y").tolist()
        
        # Extract records
        records = negative_balance_records[["date", "particulars", "balance"]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "balance"])

def inconsistent_interest_debits(df, period=1):
    try:
        # Filter interest debits once
        df_interest_debit_days = df[(df["type"] == "interest") & (df["debit"] > 0)]
        
        if df_interest_debit_days.empty:
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])
        
        # Calculate expected interest dates efficiently
        first_interest_day = df_interest_debit_days["date"].min()
        date_range = df.date.max() - df.date.min()
        number_of_months = int(date_range / np.timedelta64(1, "M")) + 1
        
        # Generate expected interest dates using vectorized operations
        expected_dates = pd.date_range(
            start=first_interest_day,
            periods=(number_of_months * 2) // period + 1,
            freq=f"{period}M"
        )
        
        # Convert to set of formatted dates for fast lookup
        expected_dates_str = set(expected_dates.strftime("%d %b %Y"))
        
        # Get actual interest dates as formatted strings
        actual_dates_str = df_interest_debit_days["date"].dt.strftime("%d %b %Y")
        
        # Find inconsistent dates using vectorized operations
        inconsistent_mask = ~actual_dates_str.isin(expected_dates_str)
        
        if not inconsistent_mask.any():
            return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])
        
        # Extract inconsistent records efficiently
        inconsistent_records = df_interest_debit_days[inconsistent_mask]
        
        # Get days list
        days = inconsistent_records["date"].dt.strftime("%d %b %Y").tolist()
        
        # Get records dataframe
        records = inconsistent_records[["date", "particulars", "debit"]].copy()
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["date", "particulars", "debit"])

def amount_balance_inconsistency(df):
    try:
        # Work with a copy to avoid modifying the original dataframe
        df_work = df.copy().reset_index(drop=True)
        
        # Fill NaN values efficiently
        df_work[["credit", "debit", "balance"]] = df_work[["credit", "debit", "balance"]].fillna(0)
        
        # Calculate inconsistent amounts vectorized
        df_work["inconsistent_amount"] = (
            df_work["balance"].shift(1) + df_work["credit"] - df_work["debit"] - df_work["balance"]
        ).fillna(0).astype(int)
        
        # Find inconsistent records
        inconsistent_mask = df_work["inconsistent_amount"] != 0
        
        if not inconsistent_mask.any():
            return "Not Detected", [], pd.DataFrame(columns=["transaction", "reason", "date", "particulars", "debit", "credit", "balance", "inconsistent_amount"])
        
        # Get inconsistent records
        inconsistent_records = df_work[inconsistent_mask]
        
        # Extract days using vectorized operation
        days = inconsistent_records["date"].dt.strftime("%d %b %Y").tolist()
        
        # Add transaction and reason columns efficiently
        df_work["transaction"] = np.where(inconsistent_mask, "Inconsistent", "Previous")
        df_work["reason"] = np.where(
            df_work["inconsistent_amount"] > 0, "Excess Balance",
            np.where(df_work["inconsistent_amount"] < 0, "Deficit Balance", "No Error")
        )
        
        # Get indices for records to include (current inconsistent + previous records)
        inconsistent_indices = inconsistent_records.index
        previous_indices = inconsistent_indices - 1
        
        # Filter out negative indices (for first row cases)
        valid_previous_indices = previous_indices[previous_indices >= 0]
        
        # Combine indices and get unique sorted indices
        all_indices = np.unique(np.concatenate([valid_previous_indices, inconsistent_indices]))
        
        # Extract records efficiently
        records = df_work.loc[all_indices, [
            "transaction", "reason", "date", "particulars", 
            "debit", "credit", "balance", "inconsistent_amount"
        ]].drop_duplicates()
        # display(records)
        
        return "Detected", days, records
        
    except KeyError:
        return "Not Detected", [], pd.DataFrame(columns=["transaction", "reason", "date", "particulars", "debit", "credit", "balance", "inconsistent_amount"])

def metrics_rules_calculations_violations(df):
    # Define the rules to execute with their corresponding keys
    rules = [
        # ("Irregular Received Salary", lambda: infrequent_salary_transfers(df)),
        # ("Negative EOD Balance", lambda: negative_eod_balance(df)),
        # ("Irregular Interest Charges", lambda: inconsistent_interest_debits(df)),
        ("Amount Tallying Inconsistency", lambda: amount_balance_inconsistency(df))
    ]
    
    metrics_calculation_violations = {}
    default_result = ["Not Detected", [], []]
    
    # Execute each rule and handle any exceptions
    for rule_name, rule_func in rules:
        try:
            flag, days, records = rule_func()
            metrics_calculation_violations[rule_name] = [flag, days, records]
        except KeyError:
            metrics_calculation_violations[rule_name] = default_result.copy()
    
    return metrics_calculation_violations

def metrics_rules_parent_func(df):
    # metrics_unlikely_scenarios = metrics_rules_unlikely_scenarios(df)
    metrics_unlikely_scenarios = {}
    metrics_calculation_violations = metrics_rules_calculations_violations(df)

    return {**metrics_unlikely_scenarios, **metrics_calculation_violations}

