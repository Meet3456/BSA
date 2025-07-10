import pandas as pd
import utils.config_keywords as config_keywords
from typing import List, Dict, Union
from enum import Enum


class TransactionType(Enum):
    INFLOW = "inflow"
    OUTFLOW = "outflow"


def analyze_transactions(
    df: pd.DataFrame, keyword: str, transaction_type: TransactionType
) -> pd.DataFrame:
    """
    Analyze transactions (inflow or outflow) for a given keyword.

    Args:
        df (pd.DataFrame): Input dataframe
        keyword (str): Keyword to filter transactions
        transaction_type (TransactionType): Type of transaction (INFLOW or OUTFLOW)

    Returns:
        pd.DataFrame: Filtered and processed transactions
    """
    col_name = (
        "type" if keyword.lower() in config_keywords.type_keywords else "category"
    )
    keyword = keyword.upper() if col_name == "category" else keyword.lower()

    if keyword == "salary":
        col_name = "type"
        keyword = keyword.lower()
    if df[df[col_name] == keyword].empty:
        return pd.DataFrame()
    amount_col = "credit" if transaction_type == TransactionType.INFLOW else "debit"
    records = df[(df[col_name] == keyword) & (df[amount_col] > 0)]

    if records.empty:
        return pd.DataFrame()
    records = records.rename(columns={amount_col: "amount"})
    return records[["date", "particulars", "amount"]]


def metrics_analysis(
    df: pd.DataFrame, transaction_type: TransactionType
) -> Dict[str, List[Union[pd.DataFrame, int, float]]]:
    """
    Perform metrics analysis for either inflow or outflow transactions.

    Args:
        df (pd.DataFrame): Input dataframe
        transaction_type (TransactionType): Type of transaction (INFLOW or OUTFLOW)

    Returns:
        Dict: Metrics for each keyword
    """
    metrics = {}
    keywords = set(config_keywords.category_keywords) | set(
        config_keywords.type_keywords
    )

    for key in keywords:
        records = analyze_transactions(df, key, transaction_type)
        if not records.empty:
            avg_monthly_amount = round(
                records.groupby(pd.PeriodIndex(records["date"], freq="M"))["amount"]
                .mean()
                .mean(),
                2,
            )
            metrics[key] = [records, len(records), avg_monthly_amount]
        else:
            metrics[key] = []
    return metrics


def metrics_inflow_outflow_analysis_parent_func(df: pd.DataFrame) -> tuple:
    """
    Perform both inflow and outflow analysis on the given dataframe.

    Args:
        df (pd.DataFrame): Input dataframe

    Returns:
        tuple: Metrics for inflow and outflow transactions
    """
    return (
        metrics_analysis(df, TransactionType.INFLOW),
        metrics_analysis(df, TransactionType.OUTFLOW),
    )
