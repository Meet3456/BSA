import numpy as np
import pandas as pd
# import openai
import json
import random
import datetime
import bse_openai
import config
import config_keywords
import metrics_account_summary
import metrics_inflow_outflow
import metrics_overview
import traceback
from typing import List, Dict, Tuple, Union, Any
from openai import AzureOpenAI


## ------------------------------------------- Incomes/Inflows ---------------------------------------------------------------------------------------


def account_summary_json(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a summary of account transactions including top debits and credits.

    Args:
        df (pd.DataFrame): DataFrame containing account transaction data.

    Returns:
        Dict[str, Any]: A dictionary containing account summary metrics and top transactions.
    """
    summary_metrics, top_debits_lines, top_credits_lines = (
        metrics_account_summary.get_account_summary_full(df)
    )
    summary_metrics["top_debits"] = top_debits_lines
    summary_metrics["top_credits"] = top_credits_lines
    return summary_metrics


def transaction_summary_json(df: pd.DataFrame) -> Union[List[float], List[str]]:
    """
    Calculate monthly debit to credit ratios for the given transaction data.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Union[List[float], List[str]]: A list of monthly debit to credit ratios or error messages.
    """
    try:
        sum_df = df.groupby("g_month_plus_year").sum()
        columns = pd.to_datetime(df.g_month_plus_year.unique())
        ratios = []

        for col in columns:
            debit_amount = sum_df.loc[col, "debit"]
            credit_amount = sum_df.loc[col, "credit"]
            debit_credit_ratio = (
                debit_amount / credit_amount if credit_amount != 0 else float("inf")
            )
            ratios.append(round(debit_credit_ratio, 2))
        return ratios
    except Exception as e:
        return ["Error: " + str(e)]


def overview_json(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate an overview of metrics from the transaction data.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: A dictionary containing various overview metrics.
    """
    temp_dict = metrics_overview.get_metrics_for_overview(df)
    final_dict = {}
    for x in temp_dict:
        final_dict.update(x)
    for key in list(final_dict.keys()):
        if "string" in key:
            del final_dict[key]
    return final_dict


def format_return_values(chainmap: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format the return values to be more readable.

    Args:
        chainmap (Dict[str, Any]): A dictionary containing return values.

    Returns:
        Dict[str, Any]: A dictionary containing formatted return values.
    """
    for key, value in chainmap.items():
        if isinstance(value, str):
            chainmap[key] = value.strip("₹")
        elif isinstance(value, np.int64):
            chainmap[key] = int(value)
        elif isinstance(value, np.float64):
            chainmap[key] = float(value)
        elif isinstance(value, list):
            for idx, list_element in enumerate(value):
                try:
                    value[idx] = list_element.strip("₹")
                except:
                    pass
    return chainmap


def get_num_of_months(df: pd.DataFrame) -> int:
    """
    Calculate the number of months between the minimum and maximum dates in the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        int: The number of months between the minimum and maximum dates.
    """
    return (
        12 * (df.date.max().year - df.date.min().year)
        + (df.date.max().month - df.date.min().month)
    ) + 1


def get_metrics_for_balance(df: pd.DataFrame) -> str:
    """
    Calculate the percentage change in balance for each month.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        str: A string representing the percentage change in balance for each month.
    """
    pct_change_per_month = (
        str(
            round(
                df.groupby("g_month_plus_year", sort=False)
                .mean()
                .pct_change()
                .balance.mean()
                * 100,
                2,
            )
        )
        + "%"
    )
    return pct_change_per_month


# ---------------------------------------------------- Incomes/ Inflows ----------------------------------------------------


def inflow_json_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a JSON representation of inflow data.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: A dictionary containing inflow data.
    """
    inflow, outflow = (
        metrics_inflow_outflow.metrics_inflow_outflow_analysis_parent_func(df)
    )
    inflow_json = {}

    try:
        for key in config_keywords.category_keywords.keys():
            if not inflow[key]:
                continue
            for idx, item in enumerate(inflow[key]):
                inflow[key][0]["bank"] = None
                inflow[key][0]["category"] = key.upper()
                inflow[key][0]["monthAndYear"] = None
                inflow[key][0]["total"] = None
                inflow[key][0]["type"] = "CREDIT"
                inflow[key][0] = inflow[key][0].rename(
                    columns={"particulars": "description"}
                )
                inflow[key][0].update(
                    inflow[key][0]
                    .select_dtypes("datetime")
                    .apply(lambda x: x.dt.strftime("%Y-%m-%d"))
                )
                inflow[key][0] = inflow[key][0][
                    [
                        "amount",
                        "date",
                        "category",
                        "description",
                        "monthAndYear",
                        "total",
                        "type",
                    ]
                ]
                num_transactions = len(inflow[key][0])
                total = round(np.sum(inflow[key][0]["amount"]), 2)
                avg = round(np.mean(inflow[key][0]["amount"]), 2)
                key_dict = {"No. of Transactions": num_transactions, "Average": avg}
                inflow_json[key.upper()] = key_dict
    except:
        inflow_json = {
            key.upper(): [] for key in config_keywords.category_keywords.keys()
        }
    return inflow_json


def outflow_json_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a JSON representation of outflow data.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Dict[str, Any]: A dictionary containing outflow data.
    """
    inflow, outflow = (
        metrics_inflow_outflow.metrics_inflow_outflow_analysis_parent_func(df)
    )
    outflow_json = {}

    try:
        for key in config_keywords.category_keywords.keys():
            if not outflow[key]:
                continue
            transactions_df = outflow[key][0]
            transactions_df["bank"] = None
            transactions_df["monthAndYear"] = None
            transactions_df["total"] = None
            transactions_df["type"] = "DEBIT"
            transactions_df.rename(columns={"particulars": "description"}, inplace=True)
            transactions_df.update(
                transactions_df.select_dtypes("datetime").apply(
                    lambda x: x.dt.strftime("%Y-%m-%d")
                )
            )
            num_transactions = len(transactions_df)
            total = round(transactions_df["amount"].sum(), 2)
            avg = round(transactions_df["amount"].mean(), 2)
            key_dict = {
                "Transactions": transactions_df[
                    ["amount", "date", "description"]
                ].to_dict(orient="records")
            }
            outflow_json[key.upper()] = key_dict
    except Exception as e:
        print(f"An error occurred: {e}")
    return outflow_json


def monthly_high_value_transactions_json(
    df: pd.DataFrame, threshold: float = 100000
) -> Union[List[Dict[str, Any]], str]:
    """
    Generate a JSON representation of high-value transactions.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.
        threshold (float): The threshold for high-value transactions.

    Returns:
        Union[List[Dict[str, Any]], str]: A list of high-value transactions or an error message.
    """
    high_value_transaction = df[
        np.logical_or(df["credit"] > threshold, df["debit"] > threshold)
    ]

    try:
        high_value_transaction["date"] = pd.to_datetime(high_value_transaction["date"])
        high_value_transaction["Date"] = high_value_transaction["date"].dt.strftime(
            "%Y-%m-%d"
        )
        high_value_transaction["month"] = high_value_transaction["date"].dt.strftime(
            "%b %Y"
        )

        if high_value_transaction.empty:
            return ""
        else:
            high_value_transaction["credit"] = high_value_transaction["credit"].fillna(
                0
            )
            high_value_transaction["debit"] = high_value_transaction["debit"].fillna(0)
            high_value_transaction = high_value_transaction.rename(
                columns={
                    "balance": "balanceAfterTransaction",
                    "amt": "amount",
                    "particulars": "description",
                }
            )
            high_value_transaction["type"] = np.select(
                [
                    high_value_transaction["credit"] > 0,
                    high_value_transaction["debit"] > 0,
                ],
                ["CREDIT", "DEBIT"],
            )
            high_value_transaction["bank"] = None
            high_value_transaction = high_value_transaction[
                ["amount", "date", "description"]
            ]

            high_value_transaction = (
                high_value_transaction.groupby("month")
                .apply(lambda x: x.to_dict("records"))
                .to_dict()
            )
            high_value_transaction = [
                {
                    "month": k,
                    "count": len(v),
                    "total": round(sum(x["amount"] for x in v)),
                    "average": round(sum(x["amount"] for x in v) / len(v), 2),
                    "transactions": v,
                }
                for k, v in sorted(
                    high_value_transaction.items(),
                    key=lambda x: datetime.datetime.strptime(x[0], "%b %Y"),
                )
            ]

            monthly_income = (
                df[df["type"] == "income"]
                .groupby(df["date"].dt.strftime("%b %Y"))["amount"]
                .sum()
            )
            assessment = []
            for month_data in high_value_transaction:
                month = month_data["month"]
                income = monthly_income.get(month, 0)
                spending_ratio = month_data["total"] / income if income > 0 else 0
                behavior = "Needs Improvement" if spending_ratio > 0.5 else "Good"
                recommendation = (
                    "Consider reviewing your high-value discretionary spending."
                    if spending_ratio > 0.5
                    else "Your spending is within a healthy range."
                )
                month_data["financial_behavior"] = behavior
                month_data["recommendation"] = recommendation
                month_data["spending_ratio"] = spending_ratio
                assessment.append(month_data)
            return assessment
    except Exception as e:
        print(f"Error: {e}")
        return ""


def detect_overdraft_days(df: pd.DataFrame) -> str:
    """
    Detect the number of days with a negative balance in the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        str: A string representing the number of days with a negative balance.
    """
    negative_bal_days = len(df[df.balance < 0])
    total_days = len(df)
    return f"{negative_bal_days} days out of {total_days} days"


def find_bal_variability(df: pd.DataFrame) -> Tuple[int, int]:
    """
    Calculate the number of days with a balance that is 2 standard deviations away from the mean.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Tuple[int, int]: A tuple containing the number of days with a low and high balance.
    """
    std = df.balance.std()
    mean = df.balance.mean()
    variable_bal_low = len(df[df.balance < (mean - 2 * std)])
    variable_bal_high = len(df[df.balance > (mean + 2 * std)])
    return variable_bal_low, variable_bal_high


def get_no_of_bounced_cheques(df: pd.DataFrame) -> int:
    """
    Count the number of bounced cheques in the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        int: The number of bounced cheques.
    """
    bounced_cheques = len(df[df.type == "Bounce"])
    return bounced_cheques


def get_loan_payments(df: pd.DataFrame) -> Dict[str, float]:
    """
    Get a dictionary of loan payments for each date.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Dict[str, float]: A dictionary containing loan payments for each date.
    """
    loan_df = df[df.type == "Loan"]
    loan_dict = pd.Series(
        loan_df.debit.values, index=loan_df.date.dt.strftime("%d %b %Y")
    ).to_dict()
    return loan_dict


def get_cc_payments(df: pd.DataFrame) -> Dict[str, float]:
    """
    Get a dictionary of credit card payments for each date.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Dict[str, float]: A dictionary containing credit card payments for each date.
    """
    cc_df = df[df.type == "cc"]
    cc_dict = pd.Series(
        cc_df.debit.values, index=cc_df.date.dt.strftime("%d %b %Y")
    ).to_dict()
    return cc_dict


def calc_emergency_fund(df: pd.DataFrame) -> float: 
    """
    Calculate the emergency fund amount based on the average monthly expenses.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        float: The emergency fund amount.
    """
    avg_monthly_expenses = df.groupby("g_month_plus_year").debit.sum().mean()
    return avg_monthly_expenses * 3


def calc_expenses_to_income_ratio(df: pd.DataFrame) -> List[float]:
    """
    Calculate the expenses to income ratio for each month.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        List[float]: A list of expenses to income ratios for each month.
    """
    expenses_per_month = df.groupby("g_month_plus_year").debit.sum()
    incomes_per_month = df.groupby("g_month_plus_year").credit.sum()
    exp_to_inc_ratio = (expenses_per_month / incomes_per_month).round(2).to_list()
    return exp_to_inc_ratio


def average_monthly_balance_json(df: pd.DataFrame) -> Union[List[float], str]:
    """
    Calculate the average monthly balance for each month.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Union[List[float], str]: A list of average monthly balances or an error message.
    """
    try:
        avg_bal = df.groupby("g_month_plus_year").mean().balance.round(2).to_list()
        return avg_bal
    except Exception as e:
        print(f"Error: {e}")
        return ""


def calculate_proportion_and_ratios(group: pd.DataFrame) -> pd.Series:
    """
    Calculate the proportion and ratios for each month.

    Args:
        group (pd.DataFrame): DataFrame containing transaction data for a specific month.

    Returns:
        pd.Series: A Series containing the proportion and ratios for each month.
    """
    total_income = group["credit"].sum()
    total_expenses = group["debit"].sum()
    savings = total_income - total_expenses
    proportion_saved = savings / total_income if total_income != 0 else np.nan
    expense_income_ratio = (
        total_expenses / total_income if total_income != 0 else np.nan
    )
    return pd.Series(
        {
            "Total Income": total_income,
            "Total Expenses": total_expenses,
            "Savings": savings,
            "Proportion Saved": proportion_saved,
            "Expense vs Income Ratio": expense_income_ratio,
        }
    )


def calculate_monthly_savings_proportion(
    df: pd.DataFrame,
) -> Union[Tuple[List[float], List[float]], str]:
    """
    Calculate the monthly savings proportion and ratio for each month.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.

    Returns:
        Union[Tuple[List[float], List[float]], str]: A tuple of monthly savings proportions and ratios or an error message.
    """
    try:
        df["date"] = pd.to_datetime(df["date"])
        df["month_year"] = df["date"].dt.to_period("M")
        monthly_savings = (
            df.groupby("month_year")
            .apply(calculate_proportion_and_ratios)
            .reset_index()
            .round(2)
        )
        monthly_savings["month_year"] = monthly_savings["month_year"].dt.strftime(
            "%b %Y"
        )
        prop_result, debt_result = [], []
        for _, row in monthly_savings.iterrows():
            prop_result.append(row["Proportion Saved"])
            debt_result.append(row["Expense vs Income Ratio"])
        return prop_result, debt_result
    except Exception as e:
        print(f"Error: {e}")
        return ""


def estimate_size(data: Any) -> int:
    """
    Estimate the size of the given data.

    Args:
        data (Any): The data to be estimated.

    Returns:
        int: The estimated size of the data.
    """
    if isinstance(data, dict):
        return sum(estimate_size(k) + estimate_size(v) for k, v in data.items()) + 2
    elif isinstance(data, list):
        return sum(estimate_size(item) for item in data) + 2
    elif isinstance(data, str):
        return len(data) + 2  # Account for quotes
    elif isinstance(data, (int, float)):
        return len(str(data))
    elif data is None:
        return 4  # "null"
    elif isinstance(data, bool):
        return 5  # "true" or "false"
    else:
        return len(str(data))

def limit_json_size(json_data: Dict[str, Any], max_chars: int = 50000) -> Dict[str, Any]:
    def truncate_recursive(data: Any, remaining_chars: int) -> Tuple[Any, int]:
        """
        Recursively truncate the given data to fit within the specified character limit.
        """
        if isinstance(data, dict):
            new_dict = {}
            for k, v in data.items():
                if remaining_chars <= 0:
                    break
                key_size = estimate_size(k)
                new_v, value_size = truncate_recursive(v, remaining_chars - key_size - 2)  # 2 for : and ,
                if value_size > 0:
                    new_dict[k] = new_v
                    remaining_chars -= key_size + value_size + 2
            return new_dict, estimate_size(new_dict)
        
        elif isinstance(data, list):
            new_list = []
            for item in data:
                if remaining_chars <= 0:
                    break
                new_item, item_size = truncate_recursive(item, remaining_chars - 1)  # 1 for ,
                if item_size > 0:
                    new_list.append(new_item)
                    remaining_chars -= item_size + 1
            return new_list, estimate_size(new_list)
        
        else:
            size = estimate_size(data)
            if size <= remaining_chars:
                return data, size
            return None, 0


def summarize_inflows(df: pd.DataFrame) -> Dict[str, float]:
    inflows = inflow_json_analysis(df)
    return {k: sum(v.values()) for k, v in inflows.items()}


def summarize_outflows(df: pd.DataFrame) -> Dict[str, float]:
    outflows = outflow_json_analysis(df)
    return {k: sum(v["amount"] for v in v["Transactions"]) for k, v in outflows.items()}


def create_ai_json(df: pd.DataFrame, result: Any) -> Dict[str, Any]:
    """
    Create a JSON representation of the AI analysis results.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.
        result (Any): The result of the AI analysis.

    Returns:
        Dict[str, Any]: A dictionary containing AI analysis results.
    """
    bsa_ai_json = {}
    bsa_ai_json["statement period"] = bse_openai.get_year_month_days(df, result)
    bsa_ai_json["monthly debit to credit ratio"] = transaction_summary_json(df)
    bsa_ai_json["percentage change of balance per month"] = get_metrics_for_balance(df)
    bsa_ai_json["inflows"] = summarize_inflows(df)
    bsa_ai_json["outflows"] = summarize_outflows(df)
    bsa_ai_json["average monthly balance"] = average_monthly_balance_json(df)
    _, proportion_saved = calculate_monthly_savings_proportion(df)
    bsa_ai_json["overdraft days"] = detect_overdraft_days(df)
    (
        bsa_ai_json["no of times balance was more than 2 standard deviations less"],
        bsa_ai_json["no of times balance was more than 2 standard deviations high"],
    ) = find_bal_variability(df)
    bsa_ai_json["no of bounced cheques"] = get_no_of_bounced_cheques(df)
    bsa_ai_json["loan payments"] = get_loan_payments(df)
    bsa_ai_json["credit card payments"] = get_cc_payments(df)

    for key, value in bsa_ai_json.copy().items():
        if "standard deviation" in key:
            continue
        if not value:
            del bsa_ai_json[key]
    if bsa_ai_json["overdraft days"] == "0 days out of 98 days":
        del bsa_ai_json["overdraft days"]
    # Apply size limit to the resulting JSON

    limited_json = limit_json_size(
        bsa_ai_json, max_chars=50000
    )  # Adjust max_chars as needed
    return limited_json


def create_gpt_prompt(json_data: Dict[str, Any]) -> str:
    """
    Create a prompt for the GPT model based on the given JSON data.

    Args:
        json_data (Dict[str, Any]): A dictionary containing AI analysis results.

    Returns:
        str: A prompt for the GPT model.
    """
    prompt_prefix = "Functioning as a reporter of financial behaviors, compile a concise, factual summary suitable for an underwriter's review based on observed patterns. Describe debt management consistency, trends in overall debt levels, and credit utilization patterns. Detail savings activity, noting contribution regularity and balance trends. Characterize income flow regarding stability and regularity, qualitatively mentioning the source type if possible. Present these observations objectively in a paragraph, using only qualitative descriptions without figures or currency symbols. Strictly avoid subjective judgments, interpretations, or opinion words (like 'good', 'responsible', 'seems'); report only observed factual patterns neutrally to facilitate the underwriter's risk assessment.. Do not include the currency symbol."
    gpt_prompt = prompt_prefix + json.dumps(json_data)
    return gpt_prompt


def get_gpt_response(df: pd.DataFrame, result: Any) -> str:
    """
    Get a response from the GPT model based on the given transaction data and AI analysis results.

    Args:
        df (pd.DataFrame): DataFrame containing transaction data.
        result (Any): The result of the AI analysis.

    Returns:
        str: A response from the GPT model.
    """
    ai_json = create_ai_json(df, result)
    gpt_prompt = create_gpt_prompt(ai_json)

    # openai.api_key = config.openapi_key
    # openai.api_base = "https://arya-openai.openai.azure.com/"
    # openai.api_type = "azure"
    # openai.api_version = "2024-02-01"
    # deployment_name = "model_001"

    client = AzureOpenAI(azure_endpoint="https://arya-openai.openai.azure.com/",
    api_version="2024-02-01", #"2023-09-15-preview"
    api_key=config.openapi_key)

    try:
        response = client.completions.create(
            engine="model_002",
            prompt=gpt_prompt,
            temperature=0.1,
            max_tokens=200,
            top_p=1.0,
            frequency_penalty=0.5,
            presence_penalty=0.0,
        )

        summary_from_openai = response.choices[0].text.strip()
        last_fullstop_idx = summary_from_openai.rfind(".")
        summary_from_openai = summary_from_openai[0 : last_fullstop_idx + 1]

        print("OpenAI summary generated successfully")
        return summary_from_openai
    except Exception as e:
        print(f"Error: {e}\n", traceback.print_exc())
        return "An error occurred while generating the AI response. Please try again later."
