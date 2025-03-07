# Standard library imports


import json
import datetime
import calendar
from datetime import timedelta
from itertools import chain
from typing import Optional, Dict, List, Tuple, Any, Callable, Union
import logging
import math

# Third-party library imports


import numpy as np
import pandas as pd

# Local module imports


import analyzer_v7
import bse_openai
import common_functions
import config_keywords
import metrics_account_summary
import metrics_balance
import metrics_inflow_outflow
import metrics_recurring_inflow_outflow
import metrics_overview
import metrics_rules

# Logger configuration


logger = logging.getLogger(__name__)

# Constants and column names are defined here for several reasons:
# - Improves code readability and maintainability
# - Reduces errors from typos or inconsistent usage
# - Centralizes values for easy updates
# - Facilitates refactoring and ensures consistency across the project

# Constants

NO_INFO_MESSAGE = "NO INFORMATION TO SHOW!"
DATE_FORMAT = "%Y-%m-%d"
MONTH_YEAR_FORMAT = "%b %Y"
CREDIT_TYPE = "CREDIT"
DEBIT_TYPE = "DEBIT"

# Column names

COL_AMOUNT = "amount"
COL_BALANCE = "balanceAfterTransaction"
COL_BANK = "bank"
COL_CATEGORY = "category"
COL_DATE = "date"
COL_DESCRIPTION = "description"
COL_MONTH_AND_YEAR = "monthAndYear"
COL_TOTAL = "total"
COL_TYPE = "type"


def account_summary_json(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate an account summary JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing account data.

    Returns:
        Dict[str, Any]: A JSON object containing summary metrics, top debit lines, and top credit lines.
    """
    try:
        # Get the summary metrics and top debit/credit lines using the 'get_account_summary_full' function

        summary_metrics, top_debits_lines, top_credits_lines = (
            metrics_account_summary.get_account_summary_full(df)
        )

        # Assign the top debit/credit lines to the summary metrics

        summary_metrics["top_debits"] = top_debits_lines
        summary_metrics["top_credits"] = top_credits_lines

        logger.info("Account summary JSON generated successfully")
        return summary_metrics
    except Exception as e:
        logger.error(f"Error generating account summary JSON: {str(e)}")
        return {}


def replace_nan_with_none(d: Union[Dict, List, Any]) -> Union[Dict, List, Any]:
    """
    Recursively replace NaN and Inf values with None in a nested structure.

    Args:
        d (Union[Dict, List, Any]): Input data structure (dict, list, or other type).

    Returns:
        Union[Dict, List, Any]: Data structure with NaN and Inf values replaced by None.
    """
    if isinstance(d, dict):
        return {k: replace_nan_with_none(v) for k, v in d.items()}
    elif isinstance(d, list):
        return [replace_nan_with_none(i) for i in d]
    elif isinstance(d, float) and (np.isnan(d) or np.isinf(d)):
        return None
    else:
        return d


def group_transactions_by_month(
    grouped_transactions: Dict[str, List[Dict[str, Any]]]
) -> List[Dict[str, Any]]:
    """
    Group transactions by month and calculate summary statistics.

    Args:
        grouped_transactions (Dict[str, List[Dict[str, Any]]]): Transactions grouped by month.

    Returns:
        List[Dict[str, Any]]: List of monthly transaction summaries with statistics.
    """
    return [
        {
            "month": k,
            "count": len(v),
            COL_TOTAL: round(sum(x[COL_AMOUNT] for x in v)),
            "average": round(sum(x[COL_AMOUNT] for x in v) / len(v), 2),
            "transactions": v,
        }
        for k, v in sorted(
            grouped_transactions.items(),
            key=lambda x: datetime.datetime.strptime(x[0], MONTH_YEAR_FORMAT),
        )
    ]


def transaction_summary_json(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a transaction summary JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: A JSON object containing transaction summary data.
    """
    try:
        count_df = df.groupby(COL_DATE).count()
        sum_df = df.groupby(COL_DATE).sum()
        highest_cred = df.groupby(COL_DATE)["credit"].max()
        highest_deb = df.groupby(COL_DATE)["debit"].max()

        columns = pd.to_datetime(df[COL_DATE].unique())
        columns_str = columns.strftime(MONTH_YEAR_FORMAT)

        data_dict = {
            "Index": [
                "Total No. of Debit Transactions",
                "Total Amt. of Debit Transactions",
                "Total No. of Credit Transactions",
                "Total Amt. of Credit Transactions",
                "Max Debit Amount",
                "Max Credit Amount",
            ]
        }

        for col, col_str in zip(columns, columns_str):
            data_dict[col_str] = [
                count_df.loc[col, "debit"],
                sum_df.loc[col, "debit"],
                count_df.loc[col, "credit"],
                sum_df.loc[col, "credit"],
                highest_deb.loc[col],
                highest_cred.loc[col],
            ]
        temp_df = pd.DataFrame(data_dict)
        temp_df.set_index("Index", inplace=True)

        temp_df[COL_TOTAL] = temp_df.sum(axis=1)

        debit_credit_ratio = (
            temp_df.loc["Total Amt. of Debit Transactions"]
            / temp_df.loc["Total Amt. of Credit Transactions"]
        )
        temp_df.loc["Debit:Credit Ratio"] = debit_credit_ratio

        positivity = (
            temp_df.loc["Total Amt. of Credit Transactions"]
            .gt(temp_df.loc["Total Amt. of Debit Transactions"])
            .replace({True: "Yes", False: "No"})
        )
        temp_df.loc["Positivity (Credit > Debit)"] = positivity

        # Round the numerical values to 2 decimal places

        temp_df = temp_df.round(2)

        result_dict = temp_df.to_dict()

        # Replace NaN with None

        result_dict = replace_nan_with_none(result_dict)

        logger.info("Transaction summary JSON generated successfully")
        return result_dict
    except Exception as e:
        logger.error(f"Error generating transaction summary JSON: {str(e)}")
        return {COL_DESCRIPTION: NO_INFO_MESSAGE}


def overview_json(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate an overview JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing overview data.

    Returns:
        Dict[str, Any]: A JSON object containing the overview metrics.
    """
    try:
        temp_dict = metrics_overview.get_metrics_for_overview(df)
        final_dict = {}
        for x in temp_dict:
            final_dict.update(x)
        # Remove keys containing 'string'

        final_dict = {k: v for k, v in final_dict.items() if "string" not in k}

        logger.info("Overview JSON generated successfully")
        return final_dict
    except Exception as e:
        logger.error(f"Error generating overview JSON: {str(e)}")
        return {COL_DESCRIPTION: NO_INFO_MESSAGE}


def format_return_values(chainmap: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format the return values in the given dictionary.

    Args:
        chainmap (Dict[str, Any]): Dictionary containing return values.

    Returns:
        Dict[str, Any]: Dictionary with formatted return values.
    """
    try:
        for key, value in chainmap.items():
            if isinstance(value, str):
                chainmap[key] = value.strip("₹")
            elif isinstance(value, (np.int64, np.float64)):
                chainmap[key] = float(value)
            elif isinstance(value, list):
                chainmap[key] = [
                    item.strip("₹") if isinstance(item, str) else item for item in value
                ]
        logger.info("Return values formatted successfully")
        return chainmap
    except Exception as e:
        logger.error(f"Error formatting return values: {str(e)}")
        return {COL_DESCRIPTION: NO_INFO_MESSAGE}


def atm_withdrawals_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate an ATM withdrawals JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing ATM withdrawal data.

    Returns:
        List[Dict[str, Any]]: A JSON object containing the ATM withdrawals.
    """
    try:
        df_atm_withdrawals = df[(df[COL_CATEGORY] == "ATM") & (df["debit"] > 0)]

        if df_atm_withdrawals.empty:
            return [create_empty_atm_withdrawal()]
        df_atm_withdrawals = format_atm_withdrawals(df_atm_withdrawals)

        logger.info("ATM withdrawals JSON generated successfully")
        return json.loads(df_atm_withdrawals.to_json(orient="records"))
    except Exception as e:
        logger.error(f"Error generating ATM withdrawals JSON: {str(e)}")
        return [create_empty_atm_withdrawal()]


def create_empty_atm_withdrawal() -> Dict[str, Any]:
    """Create an empty ATM withdrawal dictionary."""
    return {
        COL_AMOUNT: None,
        COL_BANK: None,
        COL_DATE: None,
        COL_DESCRIPTION: None,
        COL_MONTH_AND_YEAR: None,
        COL_TOTAL: None,
    }


def format_atm_withdrawals(df: pd.DataFrame) -> pd.DataFrame:
    """Format the ATM withdrawals DataFrame."""
    df = df.copy()
    df[COL_DATE] = pd.to_datetime(df[COL_DATE]).dt.strftime(DATE_FORMAT)
    df = df.rename(columns={"amt": COL_AMOUNT, "particulars": COL_DESCRIPTION})
    df[COL_BANK] = None
    df[COL_MONTH_AND_YEAR] = None
    df[COL_TOTAL] = None
    return df[
        [COL_AMOUNT, COL_BANK, COL_DATE, COL_DESCRIPTION, COL_MONTH_AND_YEAR, COL_TOTAL]
    ]


def month_wise_analysis(dataframe: pd.DataFrame) -> Dict[str, Any]:
    """
    Perform month-wise analysis on the given DataFrame.

    Args:
        dataframe (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing month-wise analysis results.
    """
    try:
        dataframe[COL_DATE] = pd.to_datetime(dataframe[COL_DATE])
        dataframe[COL_MONTH_AND_YEAR] = dataframe[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        monthly_summary = calculate_monthly_summary(dataframe)
        monthly_details = create_monthly_details(monthly_summary)
        monthly_total_value = round(monthly_summary[COL_TOTAL].sum(), 2)

        json_output = {
            "month_wise_analysis": {
                "monthly_avg_bal": create_balance_output(
                    dataframe, monthly_details, monthly_total_value, "mean"
                ),
                "max_balance": create_balance_output(
                    dataframe, monthly_details, monthly_total_value, "max"
                ),
                "min_balance": create_balance_output(
                    dataframe, monthly_details, monthly_total_value, "min"
                ),
            }
        }

        logger.info("Month-wise analysis JSON generated successfully")
        return json_output
    except Exception as e:
        logger.error(f"Error generating month-wise analysis JSON: {str(e)}")
        return {COL_DESCRIPTION: NO_INFO_MESSAGE}


def calculate_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate monthly summary statistics."""
    return (
        df.groupby(COL_MONTH_AND_YEAR)
        .agg(
            total=(COL_AMOUNT, "sum"),
            average=(COL_AMOUNT, "mean"),
            transactions=(COL_AMOUNT, "count"),
        )
        .reset_index()
    )


def create_monthly_details(monthly_summary: pd.DataFrame) -> List[Dict[str, Any]]:
    """Create monthly details list for balance outputs."""
    return [
        {
            COL_MONTH_AND_YEAR: row[COL_MONTH_AND_YEAR],
            COL_TOTAL: int(row["transactions"]),
            "value": round(row["average"], 2),
        }
        for _, row in monthly_summary.iterrows()
    ]


def create_balance_output(
    df: pd.DataFrame,
    monthly_details: List[Dict[str, Any]],
    monthly_total_value: float,
    agg_func: str,
) -> Dict[str, Any]:
    """Create balance output dictionary."""
    return {
        "average": round(getattr(df["balance"], agg_func)(), 2),
        "monthlyDetails": monthly_details.copy(),
        COL_TOTAL: int(monthly_details[-1][COL_TOTAL]),
        "totalValue": monthly_total_value,
    }


def average_monthly_balance_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate average monthly balance JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing average monthly balance data.
    """
    try:
        # Calculate average balance per month

        avg_bal = df.groupby("g_month_plus_year")["balance"].mean()

        # Create DataFrame with monthly average balances

        temp_df = pd.DataFrame(avg_bal).reset_index()
        temp_df.columns = [COL_MONTH_AND_YEAR, "netAverageBalance"]

        # Format date and round balance

        temp_df[COL_MONTH_AND_YEAR] = pd.to_datetime(
            temp_df[COL_MONTH_AND_YEAR]
        ).dt.strftime(MONTH_YEAR_FORMAT)
        temp_df["netAverageBalance"] = temp_df["netAverageBalance"].round(2)

        # Convert to list of dictionaries

        data = temp_df.to_dict(orient="records")

        # Create day balance map

        day_balance_map = create_day_balance_map(df)

        # Add day balance map to each month's data

        for item in data:
            item["dayBalanceMap"] = day_balance_map.get(item[COL_MONTH_AND_YEAR], {})
        logger.info("Average monthly balance JSON generated successfully")
        return data
    except Exception as e:
        logger.error(f"Error generating average monthly balance JSON: {str(e)}")
        return [{COL_DESCRIPTION: NO_INFO_MESSAGE}]


def create_day_balance_map(df: pd.DataFrame) -> Dict[str, Dict[str, List[float]]]:
    """Create day balance map for each month."""
    try:
        # Prepare DataFrame

        temp_df = df.set_index("date")[["balance"]].resample("D").last().ffill()
        temp_df["open"] = temp_df["balance"].shift(1)
        temp_df["close"] = temp_df["balance"]
        temp_df[COL_MONTH_AND_YEAR] = temp_df.index.strftime(MONTH_YEAR_FORMAT)

        days = [1, 5, 10, 15, 20, 25, 30]
        day_balance_map = {}

        for name, group in temp_df.groupby(COL_MONTH_AND_YEAR):
            day_map = {}
            for day in days:
                day_data = (
                    group[group.index.day >= day].iloc[0]
                    if not group[group.index.day >= day].empty
                    else None
                )
                day_map[str(day)] = (
                    [day_data["open"], day_data["close"]]
                    if day_data is not None
                    else [None, None]
                )
            day_balance_map[name] = day_map
        return day_balance_map
    except Exception as e:
        logger.error(f"Error creating day balance map: {str(e)}")
        return {}


def average_quarterly_balance_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate average quarterly balance JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing average quarterly balance data.
    """
    try:
        # Calculate average balance per month

        avg_bal = df.groupby("g_month_plus_year")["balance"].mean()

        # Create DataFrame with monthly average balances

        temp_df = pd.DataFrame(avg_bal)

        # Convert index to datetime and resample to quarters

        temp_df.index = pd.to_datetime(temp_df.index, format="%b %Y")
        quarterly_avg = temp_df.resample("Q", axis=0).mean().round(2)

        result = []
        for i, (date, balance) in enumerate(quarterly_avg.iterrows()):
            start_date = (date - pd.DateOffset(months=2)).strftime("%b %Y")
            end_date = date.strftime("%b %Y")

            result.append(
                {
                    "netAverageBalance": balance["balance"],
                    "monthAndYear": f"{start_date} - {end_date}",
                }
            )
        logger.info("Average quarterly balance JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating average quarterly balance JSON: {str(e)}")
        return [
            {"netAverageBalance": None, "monthAndYear": None}
            for _ in range(5)  # Return 5 empty entries as per the original function
        ]


def monthly_cash_deposits_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Extract monthly cash deposits information from the given DataFrame.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly cash deposits information.
    """
    try:
        # Filter relevant transactions (Cash Deposit with credit amount > 0)

        df_cash_deposits = df[
            (df[COL_TYPE] == "Cash Deposit") & (df["credit"] > 0)
        ].copy()

        if df_cash_deposits.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_cash_deposits[COL_DATE] = pd.to_datetime(
            df_cash_deposits[COL_DATE]
        ).dt.strftime(DATE_FORMAT)
        df_cash_deposits["month"] = pd.to_datetime(
            df_cash_deposits[COL_DATE]
        ).dt.strftime(MONTH_YEAR_FORMAT)

        # Rename columns and set default values

        df_cash_deposits = df_cash_deposits.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": COL_BALANCE,
                "particulars": COL_DESCRIPTION,
            }
        )

        df_cash_deposits[COL_BANK] = None
        df_cash_deposits[COL_CATEGORY] = "CASH_DEPOSIT"
        df_cash_deposits["mode"] = "CASH_DEPOSIT"
        df_cash_deposits["partyName"] = None
        df_cash_deposits["purpose"] = None
        df_cash_deposits[COL_TOTAL] = None
        df_cash_deposits["transactionType"] = CREDIT_TYPE

        columns_to_keep = [
            COL_AMOUNT,
            COL_BALANCE,
            COL_BANK,
            COL_CATEGORY,
            COL_DATE,
            COL_DESCRIPTION,
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_cash_deposits = df_cash_deposits[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_deposits = (
            df_cash_deposits.groupby("month")
            .apply(lambda x: x.to_dict(orient="records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_deposits)

        logger.info("Monthly cash deposits JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly cash deposits JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def expenses_per_month_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate expenses per month JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing expenses per month data.
    """
    try:
        df_expenses = df[df.debit > 0].copy()

        if df_expenses.empty:
            return [{"message": NO_INFO_MESSAGE}]
        df_expenses[COL_DATE] = pd.to_datetime(df_expenses[COL_DATE])
        df_expenses["Date"] = df_expenses[COL_DATE].dt.strftime(DATE_FORMAT)
        df_expenses["month"] = df_expenses[COL_DATE].dt.strftime(MONTH_YEAR_FORMAT)

        df_expenses = df_expenses.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": COL_BALANCE,
                "particulars": COL_DESCRIPTION,
            }
        )

        df_expenses[COL_TYPE] = np.select(
            [df_expenses["credit"] > 0, df_expenses["debit"] > 0],
            [CREDIT_TYPE, DEBIT_TYPE],
        )

        default_values = {
            COL_BANK: None,
            COL_CATEGORY: df_expenses[COL_CATEGORY],
            "merchantType": None,
            "mode": df_expenses[COL_TYPE],
            COL_MONTH_AND_YEAR: None,
            "partyName": None,
            "purpose": None,
            COL_TOTAL: None,
        }

        for col, value in default_values.items():
            df_expenses[col] = value
        columns_to_keep = [
            COL_AMOUNT,
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "merchantType",
            "mode",
            "month",
            COL_MONTH_AND_YEAR,
            "partyName",
            "purpose",
            COL_TOTAL,
        ]
        df_expenses = df_expenses[columns_to_keep]

        grouped_expenses = (
            df_expenses.groupby("month").apply(lambda x: x.to_dict("records")).to_dict()
        )

        result = group_transactions_by_month(grouped_expenses)

        logger.info("Expenses per month JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating expenses per month JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_high_value_transactions_json(
    df: pd.DataFrame, threshold: float = 100000
) -> List[Dict[str, Any]]:
    """
    Generate monthly high value transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.
        threshold (float): Minimum amount to consider as high value transaction. Default is 100000.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly high value transactions data.
    """
    try:
        high_value_transaction = df[
            np.logical_or(df["credit"] > threshold, df["debit"] > threshold)
        ].copy()

        if high_value_transaction.empty:
            return [{"message": NO_INFO_MESSAGE}]
        high_value_transaction["date"] = pd.to_datetime(high_value_transaction["date"])
        high_value_transaction["Date"] = high_value_transaction["date"].dt.strftime(
            DATE_FORMAT
        )
        high_value_transaction["month"] = high_value_transaction["date"].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        high_value_transaction["credit"] = high_value_transaction["credit"].fillna(0)
        high_value_transaction["debit"] = high_value_transaction["debit"].fillna(0)

        high_value_transaction = high_value_transaction.rename(
            columns={
                "balance": "balanceAfterTransaction",
                "amt": "amount",
                "particulars": "description",
            }
        )

        high_value_transaction["type"] = np.select(
            [high_value_transaction["credit"] > 0, high_value_transaction["debit"] > 0],
            [CREDIT_TYPE, DEBIT_TYPE],
        )

        high_value_transaction["bank"] = None

        columns_to_keep = [
            "amount",
            "balanceAfterTransaction",
            "bank",
            "category",
            "Date",
            "description",
            "month",
            "type",
        ]
        high_value_transaction = high_value_transaction[columns_to_keep]

        grouped_transactions = (
            high_value_transaction.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = [
            {
                "month": k,
                "count": len(v),
                "total": round(sum(x["amount"] for x in v)),
                "average": round(sum(x["amount"] for x in v) / len(v), 2),
                "transactions": v,
            }
            for k, v in sorted(
                grouped_transactions.items(),
                key=lambda x: datetime.datetime.strptime(x[0], MONTH_YEAR_FORMAT),
            )
        ]

        logger.info("Monthly high value transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly high value transactions JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def income_per_month_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate income per month JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing income per month data.
    """
    try:
        df_incomes = df[
            np.logical_or(
                np.logical_or(
                    df[COL_TYPE] == "Cash Deposit", df[COL_TYPE] == "Interest"
                ),
                df[COL_TYPE] == "salary",
            )
        ].copy()

        if df_incomes.empty:
            return [{"message": NO_INFO_MESSAGE}]
        df_incomes[COL_DATE] = pd.to_datetime(df_incomes[COL_DATE])
        df_incomes["Date"] = df_incomes[COL_DATE].dt.strftime(DATE_FORMAT)
        df_incomes["month"] = df_incomes[COL_DATE].dt.strftime(MONTH_YEAR_FORMAT)

        df_incomes["credit"] = df_incomes["credit"].fillna(0)
        df_incomes["debit"] = df_incomes["debit"].fillna(0)

        df_incomes = df_incomes.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_incomes["transactionType"] = np.select(
            [df_incomes["credit"] > 0, df_incomes["debit"] > 0],
            [CREDIT_TYPE, DEBIT_TYPE],
        )

        df_incomes["isSalary"] = df_incomes[COL_TYPE] == "salary"
        df_incomes["isSalaryCheck"] = df_incomes[COL_TYPE] == "salary"
        df_incomes["mode"] = df_incomes[COL_TYPE]
        df_incomes[COL_BANK] = None
        df_incomes[COL_CATEGORY] = df_incomes[COL_CATEGORY] = df_incomes[COL_TYPE]
        df_incomes["partyName"] = None
        df_incomes["purpose"] = None
        df_incomes[COL_TOTAL] = None
        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "isSalary",
            "isSalaryCheck",
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_incomes = df_incomes[columns_to_keep]
        grouped_incomes = (
            df_incomes.groupby("month").apply(lambda x: x.to_dict("records")).to_dict()
        )
        result = group_transactions_by_month(grouped_incomes)
        logger.info("Income per month JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating income per month JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_investments_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly investments JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly investments data.
    """
    try:
        # Filter for relevant transactions

        df_investments = df[
            np.logical_or(
                np.logical_or(df[COL_TYPE] == "ECS", df[COL_TYPE] == "Insurance"),
                df[COL_TYPE] == "Charges",
            )
        ].copy()

        if df_investments.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_investments[COL_DATE] = pd.to_datetime(df_investments[COL_DATE])
        df_investments["Date"] = df_investments[COL_DATE].dt.strftime(DATE_FORMAT)
        df_investments["month"] = df_investments[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        # Fill missing values and rename columns

        df_investments["credit"] = df_investments["credit"].fillna(0)
        df_investments["debit"] = df_investments["debit"].fillna(0)
        df_investments = df_investments.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        # Add transaction category and subcategory columns

        df_investments[COL_CATEGORY] = df_investments[COL_TYPE]
        df_investments["transactionSubCategory"] = np.select(
            [df_investments["credit"] > 0, df_investments["debit"] > 0],
            [CREDIT_TYPE, DEBIT_TYPE],
        )
        df_investments[COL_BANK] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "month",
            "transactionSubCategory",
        ]
        df_investments = df_investments[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_investments = (
            df_investments.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_investments)

        logger.info("Monthly investments JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly investments JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def minimum_balances_json(
    df: pd.DataFrame, threshold: float = 100
) -> List[Dict[str, Any]]:
    """
    Generate minimum balances JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.
        threshold (float): Balance threshold to consider. Default is 100.

    Returns:
        List[Dict[str, Any]]: JSON output containing minimum balances data.
    """
    try:
        df_minimum_balances = df[df.balance < threshold].copy()

        if df_minimum_balances.empty:
            return [{COL_DESCRIPTION: NO_INFO_MESSAGE}]
        df_minimum_balances[COL_DATE] = pd.to_datetime(
            df_minimum_balances[COL_DATE]
        ).dt.strftime(DATE_FORMAT)

        df_minimum_balances = df_minimum_balances.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_minimum_balances["transactionType"] = np.select(
            [df_minimum_balances["credit"] > 0, df_minimum_balances["debit"] > 0],
            [CREDIT_TYPE, DEBIT_TYPE],
        )

        df_minimum_balances[COL_BANK] = None
        df_minimum_balances[COL_CATEGORY] = df_minimum_balances[COL_TYPE]

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            COL_DATE,
            COL_DESCRIPTION,
            "transactionType",
        ]
        df_minimum_balances = df_minimum_balances[columns_to_keep]

        result = df_minimum_balances.to_dict(orient="records")

        logger.info("Minimum balances JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating minimum balances JSON: {str(e)}")
        return [{COL_DESCRIPTION: NO_INFO_MESSAGE}]


def missing_months_json(df: pd.DataFrame) -> List[Dict[str, List[str]]]:
    """
    Generate a JSON representation of missing months from a given DataFrame.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.

    Returns:
        List[Dict[str, List[str]]]: A list containing a JSON object representing the missing months.
        If no missing months are found, the function returns [{}].
    """
    try:
        temp = pd.to_datetime(df.g_month_plus_year.unique())
        expected_dates = pd.date_range(start=temp.min(), end=temp.max(), freq="MS")
        missing_dates = expected_dates[~expected_dates.isin(temp)]
        output = {}

        if not missing_dates.empty:
            for month in missing_dates:
                year = str(month.year)
                if year not in output:
                    output[year] = []
                output[year].append(month.strftime(MONTH_YEAR_FORMAT))
            logger.info("Missing months JSON generated successfully")
            return [output]
        else:
            logger.info("No missing months found")
            return [{}]
    except Exception as e:
        logger.error(f"Error generating missing months JSON: {str(e)}")
        return [{}]


def daily_open_close_json(
    df: pd.DataFrame, opening_balance: float, from_date: str, to_date: str
) -> List[Dict[str, List[Dict[str, Any]]]]:
    """
    Generate a JSON representation of daily opening and closing balances from a given DataFrame.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.
        opening_balance (float): The opening balance for the first date.
        from_date (str): The starting date in the format 'dd MMM YYYY'.
        to_date (str): The ending date in the format 'dd MMM YYYY'.

    Returns:
        List[Dict[str, List[Dict[str, Any]]]]: A list containing a JSON object representing the daily opening and closing balances grouped by month and year.
    """
    try:
        df_n = df.set_index(COL_DATE)
        temp_df = df_n.resample("D").agg({"balance": ["first", "last"]})
        temp_df.columns = ["open", "close"]
        temp_df = temp_df.reindex(df_n.index)
        temp_df["open"] = temp_df["close"].shift(1)
        temp_df = temp_df.reset_index()
        temp_df = temp_df.drop_duplicates(subset=COL_DATE, keep="first")
        temp_df["monthAndYear"] = temp_df[COL_DATE]
        temp_df["month_and_year"] = temp_df.monthAndYear.dt.strftime(MONTH_YEAR_FORMAT)
        temp_df.monthAndYear = temp_df.monthAndYear.dt.strftime("%d %b %Y")
        temp_df[COL_DATE] = temp_df[COL_DATE].dt.day

        grouped_df = temp_df.groupby("month_and_year")
        output = []
        for key, item in grouped_df:
            output.append(
                {
                    key: item.drop(["month_and_year", "monthAndYear"], axis=1).to_dict(
                        "records"
                    )
                }
            )
        # Replace NaN with None

        output = replace_nan_with_none(output)

        # Fill in missing dates and balances

        from_date = datetime.datetime.strptime(from_date, "%d %b %Y")
        to_date = datetime.datetime.strptime(to_date, "%d %b %Y")
        current_date = from_date
        current_balance = opening_balance

        while current_date <= to_date:
            month_year = current_date.strftime(MONTH_YEAR_FORMAT)
            day = current_date.day

            # Find or create the month entry

            month_entry = next((item for item in output if month_year in item), None)
            if month_entry is None:
                month_entry = {month_year: []}
                output.append(month_entry)
            # Find or create the day entry

            day_entry = next(
                (item for item in month_entry[month_year] if item["date"] == day), None
            )
            if day_entry is None:
                day_entry = {
                    "date": day,
                    "open": current_balance,
                    "close": current_balance,
                }
                month_entry[month_year].append(day_entry)
            else:
                if day_entry["open"] is None:
                    day_entry["open"] = current_balance
                current_balance = day_entry["close"] or current_balance
            current_date += datetime.timedelta(days=1)
            current_balance = day_entry["close"]
        # Sort the output

        output.sort(
            key=lambda x: datetime.datetime.strptime(
                list(x.keys())[0], MONTH_YEAR_FORMAT
            )
        )
        for month_entry in output:
            for month, days in month_entry.items():
                days.sort(key=lambda x: x["date"])
        logger.info("Daily open/close JSON generated successfully")
        return output
    except Exception as e:
        logger.error(f"Error generating daily open/close JSON: {str(e)}")
        return [{}]


def top_five_funds_received(df: pd.DataFrame) -> List[Dict[str, List[Dict[str, Any]]]]:
    """
    Generate a JSON representation of the top five months based on credit transactions received.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.

    Returns:
        List[Dict[str, List[Dict[str, Any]]]]: A JSON object representing the top five months and their transactions.
    """
    try:
        # Filter for credit transactions and categorize by month

        df_credit = df[df["credit"] > 0].copy()
        df_credit["month"] = pd.to_datetime(df_credit[COL_DATE]).dt.to_period("M")
        df_credit_month = df_credit.groupby("month").agg(
            {COL_AMOUNT: ["count", "mean", "sum"]}
        )
        df_credit_month.columns = ["count", "mean", "sum"]
        df_credit_month = df_credit_month.reset_index()

        # Get top 5 months based on count and format JSON output

        top_five = df_credit_month.nlargest(5, "count")
        top_five = top_five.sort_values("month")  # sort by month
        output = {}
        for _, row in top_five.iterrows():
            month = row["month"].strftime(MONTH_YEAR_FORMAT)
            transactions = []
            df_month = df_credit[df_credit["month"] == row["month"]].nlargest(
                5, "credit"
            )
            for _, trans in df_month.iterrows():
                transactions.append(
                    {
                        COL_AMOUNT: round(float(trans["credit"]), 2),
                        COL_DESCRIPTION: trans["particulars"],
                        COL_CATEGORY: trans[COL_CATEGORY],
                    }
                )
            output[month] = [
                {
                    "count": len(transactions),
                    COL_TOTAL: round(sum(t[COL_AMOUNT] for t in transactions), 2),
                    "average": round(
                        sum(t[COL_AMOUNT] for t in transactions) / len(transactions), 2
                    ),
                    "transactions": transactions,
                }
            ]
        logger.info("Top five funds received JSON generated successfully")
        return [output]
    except Exception as e:
        logger.error(f"Error generating top five funds received JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def top_five_funds_transfer(df: pd.DataFrame) -> List[Dict[str, List[Dict[str, Any]]]]:
    """
    Generate a JSON representation of the top five months based on debit transactions made.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.

    Returns:
        List[Dict[str, List[Dict[str, Any]]]]: A JSON object representing the top five months and their transactions.
    """
    try:
        # Filter for debit transactions and categorize by month

        df_debit = df[df["debit"] > 0].copy()
        df_debit["month"] = pd.to_datetime(df_debit[COL_DATE]).dt.to_period("M")
        df_debit_month = df_debit.groupby("month").agg(
            {COL_AMOUNT: ["count", "mean", "sum"]}
        )
        df_debit_month.columns = ["count", "mean", "sum"]
        df_debit_month = df_debit_month.reset_index()

        # Get top 5 months based on count and format JSON output

        top_five = df_debit_month.nlargest(5, "count")
        top_five = top_five.sort_values("month")  # sort by month
        output = {}
        for _, row in top_five.iterrows():
            month = row["month"].strftime(MONTH_YEAR_FORMAT)
            transactions = []
            df_month = df_debit[df_debit["month"] == row["month"]].nlargest(5, "debit")
            for _, trans in df_month.iterrows():
                transactions.append(
                    {
                        COL_AMOUNT: round(float(trans["debit"]), 2),
                        COL_DESCRIPTION: trans["particulars"],
                        COL_CATEGORY: trans[COL_CATEGORY],
                    }
                )
            output[month] = [
                {
                    "count": len(transactions),
                    COL_TOTAL: round(sum(t[COL_AMOUNT] for t in transactions), 2),
                    "average": round(
                        sum(t[COL_AMOUNT] for t in transactions) / len(transactions), 2
                    ),
                    "transactions": transactions,
                }
            ]
        logger.info("Top five funds transfer JSON generated successfully")
        return [output]
    except Exception as e:
        logger.error(f"Error generating top five funds transfer JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_all_cheque_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly all cheque transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly all cheque transactions data.
    """
    try:
        # Filter for relevant transactions

        df_all_cheque_transactions = df[df[COL_TYPE] == "Cheque"].copy()

        if df_all_cheque_transactions.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_all_cheque_transactions[COL_DATE] = pd.to_datetime(
            df_all_cheque_transactions[COL_DATE]
        )
        df_all_cheque_transactions["Date"] = df_all_cheque_transactions[
            COL_DATE
        ].dt.strftime(DATE_FORMAT)
        df_all_cheque_transactions["month"] = df_all_cheque_transactions[
            COL_DATE
        ].dt.strftime(MONTH_YEAR_FORMAT)

        df_all_cheque_transactions["credit"] = df_all_cheque_transactions[
            "credit"
        ].fillna(0)
        df_all_cheque_transactions["debit"] = df_all_cheque_transactions[
            "debit"
        ].fillna(0)

        df_all_cheque_transactions = df_all_cheque_transactions.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_all_cheque_transactions["transactionType"] = np.select(
            [
                df_all_cheque_transactions["credit"] > 0,
                df_all_cheque_transactions["debit"] > 0,
            ],
            [CREDIT_TYPE, DEBIT_TYPE],
        )

        df_all_cheque_transactions["isSalary"] = False
        df_all_cheque_transactions["isSalaryCheck"] = False
        df_all_cheque_transactions["mode"] = df_all_cheque_transactions[COL_TYPE]
        df_all_cheque_transactions[COL_BANK] = None
        df_all_cheque_transactions[COL_CATEGORY] = df_all_cheque_transactions[COL_TYPE]
        df_all_cheque_transactions["monthAndYear"] = None
        df_all_cheque_transactions["partyName"] = None
        df_all_cheque_transactions["purpose"] = None
        df_all_cheque_transactions[COL_TOTAL] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "monthAndYear",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_all_cheque_transactions = df_all_cheque_transactions[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_all_cheque_transactions.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_transactions)

        logger.info("Monthly all cheque transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly all cheque transactions JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_cheque_issue_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly cheque issue JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly cheque issue data.
    """
    try:
        # Filter for relevant transactions

        df_cheque_issue = df[
            np.logical_and(df[COL_TYPE] == "Cheque", df["credit"] > 0)
        ].copy()

        if df_cheque_issue.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_cheque_issue[COL_DATE] = pd.to_datetime(df_cheque_issue[COL_DATE])
        df_cheque_issue["Date"] = df_cheque_issue[COL_DATE].dt.strftime(DATE_FORMAT)
        df_cheque_issue["month"] = df_cheque_issue[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        df_cheque_issue["credit"] = df_cheque_issue["credit"].fillna(0)
        df_cheque_issue["debit"] = df_cheque_issue["debit"].fillna(0)

        df_cheque_issue = df_cheque_issue.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_cheque_issue["transactionType"] = CREDIT_TYPE
        df_cheque_issue[COL_BANK] = None
        df_cheque_issue[COL_CATEGORY] = "CHEQUE_ISSUE"
        df_cheque_issue["mode"] = "CHEQUE_ISSUE"
        df_cheque_issue["partyName"] = None
        df_cheque_issue["purpose"] = None
        df_cheque_issue[COL_TOTAL] = None
        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_cheque_issue = df_cheque_issue[columns_to_keep]
        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_cheque_issue.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )
        result = [
            {
                "month": k,
                "count": len(v),
                COL_TOTAL: round(sum(x[COL_AMOUNT] for x in v)),
                "average": round(sum(x[COL_AMOUNT] for x in v) / len(v), 2),
                "transactions": v,
            }
            for k, v in sorted(
                grouped_transactions.items(),
                key=lambda x: datetime.datetime.strptime(x[0], MONTH_YEAR_FORMAT),
            )
        ]
        logger.info("Monthly cheque issue JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly cheque issue JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_cheque_deposit_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly cheque deposit JSON object.
    Args:
    df (pd.DataFrame): Input DataFrame containing transaction data.
    Returns:
    List[Dict[str, Any]]: JSON output containing monthly cheque deposit data.
    """
    try:
        # Filter for relevant transactions

        df_cheque_deposit = df[
            np.logical_and(df[COL_TYPE] == "Cheque", df["debit"] > 0)
        ].copy()
        if df_cheque_deposit.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_cheque_deposit[COL_DATE] = pd.to_datetime(df_cheque_deposit[COL_DATE])
        df_cheque_deposit["Date"] = df_cheque_deposit[COL_DATE].dt.strftime(DATE_FORMAT)
        df_cheque_deposit["month"] = df_cheque_deposit[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )
        df_cheque_deposit["credit"] = df_cheque_deposit["credit"].fillna(0)
        df_cheque_deposit["debit"] = df_cheque_deposit["debit"].fillna(0)
        df_cheque_deposit = df_cheque_deposit.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )
        df_cheque_deposit["transactionType"] = DEBIT_TYPE
        df_cheque_deposit[COL_BANK] = None
        df_cheque_deposit[COL_CATEGORY] = "CHEQUE_DEPOSIT"
        df_cheque_deposit["mode"] = "CHEQUE_DEPOSIT"
        df_cheque_deposit["partyName"] = None
        df_cheque_deposit["purpose"] = None
        df_cheque_deposit[COL_TOTAL] = None
        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_cheque_deposit = df_cheque_deposit[columns_to_keep]
        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_cheque_deposit.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )
        result = group_transactions_by_month(grouped_transactions)
        logger.info("Monthly cheque deposit JSON generated successfully")
        return result
    except Exception as e:
        logger.error(f"Error generating monthly cheque deposit JSON: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_inward_bounce_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly inward bounce transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly inward bounce transactions data.
    """
    try:
        # Filter for relevant transactions

        df_inward_bounce = df[
            np.logical_and(
                np.logical_or(df[COL_TYPE] == "Return", df[COL_TYPE] == "Penalty"),
                df["credit"] > 0,
            )
        ].copy()

        if df_inward_bounce.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_inward_bounce[COL_DATE] = pd.to_datetime(df_inward_bounce[COL_DATE])
        df_inward_bounce["Date"] = df_inward_bounce[COL_DATE].dt.strftime(DATE_FORMAT)
        df_inward_bounce["month"] = df_inward_bounce[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        df_inward_bounce["credit"] = df_inward_bounce["credit"].fillna(0)
        df_inward_bounce["debit"] = df_inward_bounce["debit"].fillna(0)

        df_inward_bounce = df_inward_bounce.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_inward_bounce["transactionType"] = CREDIT_TYPE
        df_inward_bounce[COL_BANK] = None
        df_inward_bounce[COL_CATEGORY] = "INWARD_BOUNCE"
        df_inward_bounce["mode"] = df_inward_bounce[COL_TYPE]
        df_inward_bounce["partyName"] = None
        df_inward_bounce["purpose"] = None
        df_inward_bounce[COL_TOTAL] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_inward_bounce = df_inward_bounce[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_inward_bounce.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_transactions)

        logger.info("Monthly inward bounce transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly inward bounce transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def monthly_outward_bounce_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly outward bounce transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly outward bounce transactions data.
    """
    try:
        # Filter for relevant transactions

        df_outward_bounce = df[
            np.logical_and(
                np.logical_or(df[COL_TYPE] == "Return", df[COL_TYPE] == "Penalty"),
                df["debit"] > 0,
            )
        ].copy()

        if df_outward_bounce.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_outward_bounce[COL_DATE] = pd.to_datetime(df_outward_bounce[COL_DATE])
        df_outward_bounce["Date"] = df_outward_bounce[COL_DATE].dt.strftime(DATE_FORMAT)
        df_outward_bounce["month"] = df_outward_bounce[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        df_outward_bounce["credit"] = df_outward_bounce["credit"].fillna(0)
        df_outward_bounce["debit"] = df_outward_bounce["debit"].fillna(0)

        df_outward_bounce = df_outward_bounce.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )
        df_outward_bounce["transactionType"] = DEBIT_TYPE
        df_outward_bounce[COL_BANK] = None
        df_outward_bounce[COL_CATEGORY] = "OUTWARD_BOUNCE"
        df_outward_bounce["mode"] = df_outward_bounce[COL_TYPE]
        df_outward_bounce["partyName"] = None
        df_outward_bounce["purpose"] = None
        df_outward_bounce[COL_TOTAL] = None
        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_outward_bounce = df_outward_bounce[columns_to_keep]
        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_outward_bounce.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )
        result = group_transactions_by_month(grouped_transactions)
        logger.info("Monthly outward bounce transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly outward bounce transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def group_by_month(data: List[Dict[str, Any]]) -> List[Dict[str, Dict[str, Any]]]:
    """
    Group transaction data by month.

    Args:
        data (List[Dict[str, Any]]): List of transaction dictionaries.

    Returns:
        List[Dict[str, Dict[str, Any]]]: Grouped data by month.
    """
    try:
        grouped_data = {}

        for d in data:
            if d.get("date") is not None:
                date_obj = datetime.strptime(d["date"], DATE_FORMAT)
                month_year_str = date_obj.strftime(MONTH_YEAR_FORMAT)

                if month_year_str not in grouped_data:
                    grouped_data[month_year_str] = {"count": 0, "transactions": []}
                grouped_data[month_year_str]["count"] += 1
                grouped_data[month_year_str]["transactions"].append(d)
        if not grouped_data:
            logger.warning("No data to group by month")
            return [{"message": NO_INFO_MESSAGE}]
        result = [{key: grouped_data[key] for key in sorted(grouped_data)}]

        logger.info("Data grouped by month successfully")
        return result
    except Exception as e:
        logger.error(f"Error grouping data by month: {str(e)}")
        return [{"message": NO_INFO_MESSAGE}]


def monthly_credit_digital_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly credit digital transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly credit digital transactions data.
    """
    try:
        # Filter for relevant transactions

        df_digital_transactions_credit = df[
            np.logical_or(
                np.logical_or(df[COL_TYPE] == "ECS", df[COL_TYPE] == "POS"),
                np.logical_or(df[COL_CATEGORY] == "UPI", df[COL_TYPE] == "Charges"),
            )
        ]

        df_digital_transactions_credit = df_digital_transactions_credit[
            df_digital_transactions_credit["credit"] > 0
        ].copy()

        if df_digital_transactions_credit.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_digital_transactions_credit[COL_DATE] = pd.to_datetime(
            df_digital_transactions_credit[COL_DATE]
        )
        df_digital_transactions_credit["Date"] = df_digital_transactions_credit[
            COL_DATE
        ].dt.strftime(DATE_FORMAT)
        df_digital_transactions_credit["month"] = df_digital_transactions_credit[
            COL_DATE
        ].dt.strftime(MONTH_YEAR_FORMAT)

        df_digital_transactions_credit["credit"] = df_digital_transactions_credit[
            "credit"
        ].fillna(0)
        df_digital_transactions_credit["debit"] = df_digital_transactions_credit[
            "debit"
        ].fillna(0)

        df_digital_transactions_credit = df_digital_transactions_credit.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_digital_transactions_credit["transactionType"] = CREDIT_TYPE
        df_digital_transactions_credit["mode"] = df_digital_transactions_credit[
            COL_TYPE
        ]
        df_digital_transactions_credit[COL_BANK] = None
        df_digital_transactions_credit[COL_CATEGORY] = df_digital_transactions_credit[
            COL_CATEGORY
        ]
        df_digital_transactions_credit["subCategory"] = df_digital_transactions_credit[
            COL_CATEGORY
        ]
        df_digital_transactions_credit["monthAndYear"] = None
        df_digital_transactions_credit["partyName"] = None
        df_digital_transactions_credit["purpose"] = None
        df_digital_transactions_credit[COL_TOTAL] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "subCategory",
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "monthAndYear",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_digital_transactions_credit = df_digital_transactions_credit[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_digital_transactions_credit.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_transactions)

        logger.info("Monthly credit digital transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly credit digital transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def monthly_debit_digital_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly debit digital transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly debit digital transactions data.
    """
    try:
        # Filter for relevant transactions

        df_digital_transactions_debit = df[
            np.logical_or(
                np.logical_or(df[COL_TYPE] == "ECS", df[COL_TYPE] == "POS"),
                np.logical_or(df[COL_CATEGORY] == "UPI", df[COL_TYPE] == "Charges"),
            )
        ]

        df_digital_transactions_debit = df_digital_transactions_debit[
            df_digital_transactions_debit["debit"] > 0
        ].copy()

        if df_digital_transactions_debit.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_digital_transactions_debit[COL_DATE] = pd.to_datetime(
            df_digital_transactions_debit[COL_DATE]
        )
        df_digital_transactions_debit["Date"] = df_digital_transactions_debit[
            COL_DATE
        ].dt.strftime(DATE_FORMAT)
        df_digital_transactions_debit["month"] = df_digital_transactions_debit[
            COL_DATE
        ].dt.strftime(MONTH_YEAR_FORMAT)

        df_digital_transactions_debit["credit"] = df_digital_transactions_debit[
            "credit"
        ].fillna(0)
        df_digital_transactions_debit["debit"] = df_digital_transactions_debit[
            "debit"
        ].fillna(0)

        df_digital_transactions_debit = df_digital_transactions_debit.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        df_digital_transactions_debit["transactionType"] = DEBIT_TYPE
        df_digital_transactions_debit["mode"] = df_digital_transactions_debit[COL_TYPE]
        df_digital_transactions_debit[COL_BANK] = None
        df_digital_transactions_debit[COL_CATEGORY] = df_digital_transactions_debit[
            COL_CATEGORY
        ]
        df_digital_transactions_debit["subCategory"] = df_digital_transactions_debit[
            COL_CATEGORY
        ]
        df_digital_transactions_debit["monthAndYear"] = None
        df_digital_transactions_debit["partyName"] = None
        df_digital_transactions_debit["purpose"] = None
        df_digital_transactions_debit[COL_TOTAL] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "subCategory",
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "monthAndYear",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_digital_transactions_debit = df_digital_transactions_debit[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_digital_transactions_debit.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_transactions)

        logger.info("Monthly debit digital transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly debit digital transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def monthly_money_received_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate monthly money received transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly money received transactions data.
    """
    try:
        # Filter for relevant transactions

        df_money_received = df[df["credit"] > 0].copy()

        if df_money_received.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_money_received[COL_DATE] = pd.to_datetime(df_money_received[COL_DATE])
        df_money_received["Date"] = df_money_received[COL_DATE].dt.strftime(DATE_FORMAT)
        df_money_received["month"] = df_money_received[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        df_money_received["credit"] = df_money_received["credit"].fillna(0)
        df_money_received["debit"] = df_money_received["debit"].fillna(0)

        df_money_received = df_money_received.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )
        df_money_received["transactionType"] = CREDIT_TYPE
        df_money_received["mode"] = df_money_received[COL_TYPE]
        df_money_received[COL_BANK] = None
        df_money_received[COL_CATEGORY] = df_money_received[COL_CATEGORY]
        df_money_received["subCategory"] = df_money_received[COL_CATEGORY]
        df_money_received["monthAndYear"] = None
        df_money_received["partyName"] = None
        df_money_received["purpose"] = None
        df_money_received[COL_TOTAL] = None
        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "subCategory",
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "monthAndYear",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        df_money_received = df_money_received[columns_to_keep]
        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            df_money_received.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )
        result = group_transactions_by_month(grouped_transactions)
        logger.info("Monthly money received transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly money received transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def monthly_recurring_credit_transactions_json(
    df: pd.DataFrame,
) -> List[Dict[str, Any]]:
    """
    Generate monthly recurring credit transactions JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing monthly recurring credit transactions data.
    """
    try:
        # Filter for relevant transactions

        df_recurring_credit = df[df["credit"] > 0].copy()

        if df_recurring_credit.empty:
            return [{"message": NO_INFO_MESSAGE}]
        # Convert date columns to string format

        df_recurring_credit[COL_DATE] = pd.to_datetime(df_recurring_credit[COL_DATE])
        df_recurring_credit["Date"] = df_recurring_credit[COL_DATE].dt.strftime(
            DATE_FORMAT
        )
        df_recurring_credit["month"] = df_recurring_credit[COL_DATE].dt.strftime(
            MONTH_YEAR_FORMAT
        )

        # Identify recurring transactions

        recurring_transactions = (
            metrics_recurring_inflow_outflow.get_recurring_transactions(
                df_recurring_credit, "credit"
            )
        )

        if recurring_transactions.empty:
            return [{"message": NO_INFO_MESSAGE}]
        recurring_transactions = recurring_transactions.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": "balanceAfterTransaction",
                "particulars": COL_DESCRIPTION,
            }
        )

        recurring_transactions["transactionType"] = CREDIT_TYPE
        recurring_transactions["mode"] = recurring_transactions[COL_TYPE]
        recurring_transactions[COL_BANK] = None
        recurring_transactions[COL_CATEGORY] = recurring_transactions[COL_CATEGORY]
        recurring_transactions["subCategory"] = recurring_transactions[COL_CATEGORY]
        recurring_transactions["monthAndYear"] = None
        recurring_transactions["partyName"] = None
        recurring_transactions["purpose"] = None
        recurring_transactions[COL_TOTAL] = None

        columns_to_keep = [
            COL_AMOUNT,
            "balanceAfterTransaction",
            COL_BANK,
            COL_CATEGORY,
            "subCategory",
            "Date",
            COL_DESCRIPTION,
            "mode",
            "month",
            "monthAndYear",
            "partyName",
            "purpose",
            COL_TOTAL,
            "transactionType",
        ]
        recurring_transactions = recurring_transactions[columns_to_keep]

        # Group transactions by month and convert to JSON format

        grouped_transactions = (
            recurring_transactions.groupby("month")
            .apply(lambda x: x.to_dict("records"))
            .to_dict()
        )

        result = group_transactions_by_month(grouped_transactions)

        logger.info("Monthly recurring credit transactions JSON generated successfully")
        return result
    except Exception as e:
        logger.error(
            f"Error generating monthly recurring credit transactions JSON: {str(e)}"
        )
        return [{"message": NO_INFO_MESSAGE}]


def inflow_json_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate inflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing inflow analysis data.
    """
    try:
        inflow, _ = metrics_inflow_outflow.metrics_inflow_outflow_analysis_parent_func(
            df
        )
        inflow_json = {}

        for key in config_keywords.category_keywords.keys():
            if not inflow[key]:
                continue
            df_category = inflow[key][0]
            if df_category.empty:
                continue
            df_category["bank"] = None
            df_category["category"] = key.upper()
            df_category["monthAndYear"] = None
            df_category["total"] = None
            df_category["type"] = "CREDIT"

            df_category = df_category.rename(columns={"particulars": "description"})

            df_category[COL_DATE] = pd.to_datetime(df_category[COL_DATE]).dt.strftime(
                "%Y-%m-%d"
            )

            columns_order = [
                "amount",
                "date",
                "category",
                "description",
                "monthAndYear",
                "total",
                "type",
            ]
            df_category = df_category[columns_order]

            transactions = df_category.to_dict(orient="records")
            num_transactions = len(transactions)
            total = round(sum(transaction["amount"] for transaction in transactions), 2)
            avg = round(total / num_transactions, 2) if num_transactions > 0 else 0

            inflow_json[key.upper()] = {
                "No. of Transactions": num_transactions,
                "Total": total,
                "Average": avg,
                "Transactions": transactions,
            }
        logger.info("Inflow JSON analysis generated successfully")
        return inflow_json
    except Exception as e:
        logger.error(f"Error generating inflow JSON analysis: {str(e)}")
        return {key.upper(): [] for key in config_keywords.category_keywords.keys()}


def outflow_json_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate outflow JSON analysis.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: JSON output containing outflow analysis data.
    """
    try:
        _, outflow = metrics_inflow_outflow.metrics_inflow_outflow_analysis_parent_func(
            df
        )
        outflow_json = {}

        for key in config_keywords.category_keywords.keys():
            if not outflow[key]:
                continue
            df_category = outflow[key][0]
            if df_category.empty:
                continue
            df_category["bank"] = None
            df_category["category"] = key.upper()
            df_category["monthAndYear"] = None
            df_category["total"] = None
            df_category["type"] = "DEBIT"

            df_category = df_category.rename(columns={"particulars": "description"})

            df_category[COL_DATE] = pd.to_datetime(df_category[COL_DATE]).dt.strftime(
                "%Y-%m-%d"
            )

            columns_order = [
                "amount",
                "date",
                "category",
                "description",
                "monthAndYear",
                "total",
                "type",
            ]
            df_category = df_category[columns_order]

            transactions = df_category.to_dict(orient="records")
            num_transactions = len(transactions)
            total = round(sum(transaction["amount"] for transaction in transactions), 2)
            avg = round(total / num_transactions, 2) if num_transactions > 0 else 0

            outflow_json[key.upper()] = {
                "No. of Transactions": num_transactions,
                "Total": total,
                "Average": avg,
                "Transactions": transactions,
            }
        logger.info("Outflow JSON analysis generated successfully")
        return outflow_json
    except Exception as e:
        logger.error(f"Error generating outflow JSON analysis: {str(e)}")
        return {key.upper(): [] for key in config_keywords.category_keywords.keys()}


def inflows_recurring_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate inflows recurring JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing inflows recurring data.
    """
    try:
        inflow_recurring, _ = (
            metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(
                df
            )
        )
        inflow_recurring_json = []

        if "no_recurring" in inflow_recurring[0]:
            return [
                {
                    "amount": None,
                    "bank": None,
                    "date": None,
                    "description": "There are no inflow recurring transactions",
                    "monthAndYear": None,
                    "total": None,
                }
            ]
        for key, transactions in inflow_recurring[0].items():
            if key in ["total", "Average", "No. of transactions"]:
                continue
            df_category = pd.DataFrame(transactions)
            if df_category.empty:
                continue
            df_category["bank"] = None
            df_category["category"] = key.upper()
            df_category["monthAndYear"] = None
            df_category["total"] = None
            df_category["type"] = "CREDIT"

            df_category = df_category.rename(columns={"particulars": "description"})
            df_category["date"] = pd.to_datetime(df_category["date"]).dt.strftime(
                "%Y-%m-%d"
            )

            columns_order = [
                "amount",
                "date",
                "category",
                "description",
                "monthAndYear",
                "total",
                "type",
            ]
            df_category = df_category[columns_order]

            transactions_list = df_category.to_dict(orient="records")

            inflow_recurring_json.append(
                {
                    "category": key.upper(),
                    "No. of Transactions": len(transactions_list),
                    "Total": round(sum(t["amount"] for t in transactions_list), 2),
                    "Average": round(
                        sum(t["amount"] for t in transactions_list)
                        / len(transactions_list),
                        2,
                    ),
                    "transactions": transactions_list,
                }
            )
        logger.info("Inflows recurring JSON generated successfully")
        return inflow_recurring_json
    except Exception as e:
        logger.error(f"Error generating inflows recurring JSON: {str(e)}")
        return [
            {
                "amount": None,
                "bank": None,
                "date": None,
                "description": "Error occurred while processing inflow recurring transactions",
                "monthAndYear": None,
                "total": None,
            }
        ]


def outflows_recurring_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate outflows recurring JSON object.

    Args:
        df (pd.DataFrame): Input DataFrame containing transaction data.

    Returns:
        List[Dict[str, Any]]: JSON output containing outflows recurring data.
    """
    try:
        _, outflow_recurring = (
            metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(
                df
            )
        )
        outflow_recurring_json = []

        if "no_recurring" in outflow_recurring[0]:
            return [
                {
                    "amount": None,
                    "bank": None,
                    "date": None,
                    "description": "There are no outflow recurring transactions",
                    "monthAndYear": None,
                    "total": None,
                }
            ]
        for key, transactions in outflow_recurring[0].items():
            if key in ["total", "Average", "No. of transactions"]:
                continue
            df_category = pd.DataFrame(transactions)
            if df_category.empty:
                continue
            df_category["bank"] = None
            df_category["category"] = key.upper()
            df_category["monthAndYear"] = None
            df_category["total"] = None
            df_category["type"] = "DEBIT"

            df_category = df_category.rename(columns={"particulars": "description"})
            df_category["date"] = pd.to_datetime(df_category["date"]).dt.strftime(
                "%Y-%m-%d"
            )

            columns_order = [
                "amount",
                "date",
                "category",
                "description",
                "monthAndYear",
                "total",
                "type",
            ]
            df_category = df_category[columns_order]

            transactions_list = df_category.to_dict(orient="records")

            outflow_recurring_json.append(
                {
                    "category": key.upper(),
                    "No. of Transactions": len(transactions_list),
                    "Total": round(sum(t["amount"] for t in transactions_list), 2),
                    "Average": round(
                        sum(t["amount"] for t in transactions_list)
                        / len(transactions_list),
                        2,
                    ),
                    "transactions": transactions_list,
                }
            )
        logger.info("Outflows recurring JSON generated successfully")
        return outflow_recurring_json
    except Exception as e:
        logger.error(f"Error generating outflows recurring JSON: {str(e)}")
        return [
            {
                "amount": None,
                "bank": None,
                "date": None,
                "description": "Error occurred while processing outflow recurring transactions",
                "monthAndYear": None,
                "total": None,
            }
        ]


def fraud_analysis_json(
    df: pd.DataFrame,
) -> Dict[str, Union[str, List[Dict[str, Union[str, float, None]]]]]:
    """
    Perform fraud analysis on the given DataFrame and return a structured report.

    This function processes transaction data to detect potential fraudulent activities
    based on various metrics. It uses the metrics_rules_parent_func to generate initial
    metrics, then processes these metrics to produce a comprehensive fraud analysis report.

    Parameters:
    df (pd.DataFrame): A pandas DataFrame containing transaction data.
                       Expected columns may include 'credit', 'debit', 'balance',
                       'particulars', and date-related columns.

    Returns:
    Dict[str, Union[str, List[Dict[str, Union[str, float, None]]]]]: A dictionary containing:
        - "Suspicious Transactions": "SUSPICIOUS" if any fraudulent activities detected,
                                     "NOT SUSPICIOUS" otherwise.
        - "Detected Metrics": A list of names of the metrics that detected suspicious activity.
        - "Fraud Analysis": A list of dictionaries, each representing a suspicious transaction
                            with details about the fraud type, amount, date, etc.
        - "Message": An informational message (only present if no suspicious transactions found).

    Raises:
    ValueError: If the input is not a valid pandas DataFrame or if it's empty.
    Exception: For any unexpected errors during processing.

    Note:
    - The function relies on external constants (e.g., COL_BALANCE, CREDIT_TYPE) which
      should be defined in the module or imported from a config file.
    - The metrics_rules_parent_func is expected to return a tuple of three dictionaries
      containing different types of fraud metrics.
    """

    def process_metric(name, data):
        if not isinstance(data, list) or len(data) < 2 or data[0] != "Detected":
            return []
        df_metric = (
            data[2] if len(data) > 2 and isinstance(data[2], pd.DataFrame) else None
        )

        if not isinstance(df_metric, pd.DataFrame) or df_metric.empty:
            return []
        df_metric = df_metric.copy()
        df_metric["Fraud"] = name
        df_metric["Flag"] = data[0]

        # Standardize column names
        col_map = {
            "credit": "credit_amount",
            "debit": "debit_amount",
            "balance": COL_BALANCE,
            "particulars": COL_DESCRIPTION,
        }
        df_metric.rename(columns=col_map, inplace=True)

        # Set default values for missing columns
        for col in [
            COL_BANK,
            COL_MONTH_AND_YEAR,
            COL_TOTAL,
            COL_CATEGORY,
            COL_AMOUNT,
            COL_BALANCE,
            COL_DATE,
            COL_DESCRIPTION,
            COL_TYPE,
        ]:
            if col not in df_metric.columns:
                df_metric[col] = None

        # Handle amount column and determine transaction type
        if "credit_amount" in df_metric.columns and "debit_amount" in df_metric.columns:
            df_metric[COL_AMOUNT] = df_metric["credit_amount"].fillna(0) - df_metric["debit_amount"].fillna(0)
            df_metric[COL_TYPE] = np.where(df_metric[COL_AMOUNT] >= 0, CREDIT_TYPE, DEBIT_TYPE)
        elif "credit_amount" in df_metric.columns:
            df_metric[COL_AMOUNT] = df_metric["credit_amount"].fillna(0)
            df_metric[COL_TYPE] = CREDIT_TYPE
        elif "debit_amount" in df_metric.columns:
            df_metric[COL_AMOUNT] = df_metric["debit_amount"].fillna(0)
            df_metric[COL_TYPE] = DEBIT_TYPE
        else:
            df_metric[COL_AMOUNT] = 0
            df_metric[COL_TYPE] = "Unknown"

        # Ensure amount is always positive
        df_metric[COL_AMOUNT] = df_metric[COL_AMOUNT].abs()

        # Convert date columns to string format
        for date_col in [COL_DATE, COL_MONTH_AND_YEAR]:
            if date_col in df_metric.columns and pd.api.types.is_datetime64_any_dtype(
                df_metric[date_col]
            ):
                df_metric[date_col] = df_metric[date_col].dt.strftime(
                    DATE_FORMAT if date_col == COL_DATE else MONTH_YEAR_FORMAT
                )

        # Select and order final columns
        columns = [
            "Fraud",
            "Flag",
            COL_AMOUNT,
            COL_BALANCE,
            COL_BANK,
            COL_CATEGORY,
            COL_DATE,
            COL_DESCRIPTION,
            COL_MONTH_AND_YEAR,
            COL_TOTAL,
            COL_TYPE,
        ]
        columns = [col for col in columns if col in df_metric.columns]
        return df_metric[columns].to_dict("records")

    # Get metrics from metrics_rules_parent_func
    metrics_result = metrics_rules.metrics_rules_parent_func(df)

    # Ensure we have three dictionaries, even if some are empty
    (
        metrics_unlikely_scenarios,
        metrics_calculation_violations,
        metrics_rbi_violations,
    ) = (
        metrics_result + ({}, {}, {})[: 3 - len(metrics_result)]
    )

    # Combine all metrics
    all_metrics = {
        **metrics_unlikely_scenarios,
        **metrics_calculation_violations,
        **metrics_rbi_violations,
    }

    # Process all metrics, keeping only detected ones
    fraud_entries = []
    for name, data in all_metrics.items():
        fraud_entries.extend(process_metric(name, data))

    # Compile the final response
    if fraud_entries:
        response = {
            "Suspicious Transactions": "SUSPICIOUS",
            "Detected Metrics": list(set(entry["Fraud"] for entry in fraud_entries)),
            "Fraud Analysis": fraud_entries,
        }
    else:
        response = {
            "Suspicious Transactions": "NOT SUSPICIOUS",
            "Detected Metrics": [],
            "Fraud Analysis": [],
            "Message": NO_INFO_MESSAGE,
        }

    return response


def all_transactions_json(df: pd.DataFrame) -> List[Dict[str, Any]]:
    try:
        df_all_transactions = df.copy()

        # Convert datetime columns to string

        df_all_transactions.update(
            df_all_transactions.select_dtypes("datetime").apply(
                lambda x: x.dt.strftime(DATE_FORMAT)
            )
        )

        if df_all_transactions.empty:
            return [create_empty_transaction()]
        df_all_transactions["credit"] = df_all_transactions["credit"].fillna(0)
        df_all_transactions["debit"] = df_all_transactions["debit"].fillna(0)

        df_all_transactions = df_all_transactions.rename(
            columns={
                "amt": COL_AMOUNT,
                "balance": COL_BALANCE,
                "particulars": COL_DESCRIPTION,
                COL_DATE: "dateTime",
            }
        )

        df_all_transactions["transactionType"] = np.where(
            df_all_transactions["credit"] > 0, CREDIT_TYPE, DEBIT_TYPE
        )

        new_columns = {
            COL_BANK: None,
            "batchID": None,
            COL_CATEGORY: df_all_transactions[COL_TYPE],
            "merchantType": None,
            "partyName": None,
            "remark": None,
            "transactionId": None,
            "transactionNumber": None,
            "transactionSubCategory": df_all_transactions[COL_CATEGORY],
            "valueDate": None,
        }
        df_all_transactions = df_all_transactions.assign(**new_columns)

        columns_to_keep = [
            COL_AMOUNT,
            COL_BALANCE,
            COL_BANK,
            "batchID",
            COL_CATEGORY,
            "dateTime",
            COL_DESCRIPTION,
            "merchantType",
            "partyName",
            "remark",
            "transactionId",
            "transactionNumber",
            "transactionType",
            "transactionSubCategory",
            COL_TYPE,
            "valueDate",
        ]
        df_all_transactions = df_all_transactions[columns_to_keep]

        return json.loads(df_all_transactions.to_json(orient="records"))
    except Exception as e:
        logger.error(f"Error in all_transactions_json: {str(e)}")
        return [create_empty_transaction()]


def create_empty_transaction() -> Dict[str, Any]:
    return {
        COL_AMOUNT: None,
        COL_BALANCE: None,
        COL_BANK: None,
        "batchID": None,
        COL_CATEGORY: None,
        "dateTime": None,
        COL_DESCRIPTION: None,
        "merchantType": None,
        "partyName": None,
        "remark": None,
        "transactionId": None,
        "transactionNumber": None,
        "transactionSubCategory": None,
        "transactionType": None,
        COL_TYPE: None,
        "valueDate": None,
    }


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



def send_bsa_json(
    source_pdf, content_type="application/pdf", req_id="", start_date="", end_date=""
):
    # Main function that compiles all information from other functions into a single dictionary to convert and send as json

    df, result = analyzer_v7.analyze(
        source_pdf, start_date, end_date, for_jupyter=False
    )

    common_functions.upi_atm_conflict(df)

    bsa_json = {}

    bsa_json["bank_account"] = bse_openai.bse_extract_all_json(df, result, source_pdf)
    from_date = bsa_json["bank_account"]["fromDate"]
    to_date = bsa_json["bank_account"]["toDate"]
    bsa_json["account_summary"] = format_return_values(account_summary_json(df))
    opening_balance = bsa_json["account_summary"]["opening_balance"]
    bsa_json["transaction_summary"] = transaction_summary_json(df)
    bsa_json["balance"] = format_return_values(
        metrics_balance.get_metrics_for_balance(df)
    )
    bsa_json["overview"] = format_return_values(overview_json(df))
    bsa_json["atm_withdrawals"] = atm_withdrawals_json(df)

    bsa_json["average_monthly_balance"] = average_monthly_balance_json(df)
    bsa_json["average_quarterly_balance"] = average_quarterly_balance_json(df)
    bsa_json["daily_open_close"] = daily_open_close_json(
        df, opening_balance, from_date, to_date
    )
    bsa_json["top_five_funds_received"] = top_five_funds_received(df)
    bsa_json["top_five_funds_transfer"] = top_five_funds_transfer(df)
    bsa_json["monthly_cash_deposits"] = monthly_cash_deposits_json(df)
    bsa_json["monthly_expenses"] = expenses_per_month_json(df)
    bsa_json["monthly_high_value_transactions"] = monthly_high_value_transactions_json(
        df
    )
    bsa_json["income_per_month"] = income_per_month_json(df)
    bsa_json["investments_per_month"] = monthly_investments_json(df)
    bsa_json["minimum_balances"] = minimum_balances_json(df)
    bsa_json["missing_months"] = missing_months_json(df)
    bsa_json["monthly_money_received_transactions"] = (
        monthly_money_received_transactions_json(df)
    )
    bsa_json["all_monthly_cheque_transactions"] = monthly_all_cheque_transactions_json(
        df
    )
    bsa_json["monthly_cheque_issue_transactions"] = monthly_cheque_issue_json(df)
    bsa_json["monthly_cheque_deposit_transactions"] = monthly_cheque_deposit_json(df)
    bsa_json["monthly_inward_bounce_transactions"] = (
        monthly_inward_bounce_transactions_json(df)
    )
    bsa_json["monthly_outward_bounce_transactions"] = (
        monthly_outward_bounce_transactions_json(df)
    )
    bsa_json["credit_digital_transactions"] = monthly_credit_digital_transactions_json(
        df
    )
    bsa_json["debit_digital_transactions"] = monthly_debit_digital_transactions_json(df)
    bsa_json["other_inflow_transactions"] = inflow_json_analysis(df)
    bsa_json["other_outflow_transactions"] = outflow_json_analysis(df)
    bsa_json["recurring_inflows"] = inflows_recurring_json(df)
    bsa_json["recurring_outflows"] = outflows_recurring_json(df)
    bsa_json["fraud_analysis"] = fraud_analysis_json(df)
    bsa_json["transactions"] = all_transactions_json(df)

    sanitized_bsa_json = sanitize_for_json(bsa_json)
    return sanitized_bsa_json
