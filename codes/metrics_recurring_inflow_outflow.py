from typing import Dict, Tuple, Union, Callable
import nltk
import numpy as np
import pandas as pd
import re
import traceback
from collections import OrderedDict
from nltk.corpus import stopwords
import time

nltk.download("punkt")
nltk.download("stopwords")
stop_words = nltk.corpus.stopwords.words("english")


def format_key(key: str) -> str:
    """
    Format a key string by removing duplicates, capitalizing words, and replacing underscores with spaces.

    Args:
    key (str): The input key string to be formatted.

    Returns:
    str: The formatted key string.
    """
    key = re.sub(r"_", " ", key)
    words = key.split()
    cleaned_words = OrderedDict.fromkeys(
        words
    )  # Remove duplicate words while maintaining order
    formatted_key = " ".join(cleaned_words.keys())
    formatted_key = formatted_key.title()
    return formatted_key


def preprocess_text(text: str, remove_stopwords: bool) -> str:
    """
    Preprocess the input text by removing URLs, non-alphabetic characters, and optionally stopwords.

    Args:
    text (str): The input text to be preprocessed.
    remove_stopwords (bool): If True, remove stopwords from the text.

    Returns:
    str: The preprocessed text.
    """
    text = re.sub(r"http\S+", "", text)
    text = re.sub("[^A-Za-z]+", " ", text)
    if remove_stopwords:
        tokens = nltk.word_tokenize(text)
        tokens = [w for w in tokens if not w.lower() in stopwords.words("english")]
        text = " ".join(tokens)
    text = text.lower().strip()
    return text


def recurring_transactions(
    df: pd.DataFrame,
    start_time,
    transaction_type: str = "credit",
    min_threshold: int = -3,
    max_threshold: int = 3,
    min_transactions: int = 5,
    min_tran_for_keys: int = 3,
    
) -> Union[Tuple[str, str, str], Tuple[Dict, Dict, Dict]]:
    """
    Args:
    df (pandas.DataFrame): DataFrame containing bank transaction data.
    transaction_type (str): Type of transaction to analyze ('credit' or 'debit').
    min_threshold (int): Minimum threshold for day difference between transactions.
    max_threshold (int): Maximum threshold for day difference between transactions.
    min_transactions (int): Minimum number of transactions required to consider as recurring.
    min_tran_for_keys (int): Minimum number of transactions required for a particular key.

    Returns:
    tuple: Contains three elements:
        1. cluster_results (dict): Recurring transactions grouped by category.
        2. cluster_transactions (dict): All transactions grouped by category.
        3. cluster_summary (dict): Monthly summary of transactions for each category.
    """
    try:
        if df.empty:
            return []
        column = "credit" if transaction_type == "credit" else "debit"
        df_filtered = df[df[column] > 0].loc[
            :, ["date", "particulars", column, "day", "month"]
        ]

        if len(df_filtered) <= min_transactions:
            return (
                f"There are no recurring {transaction_type} transactions in this bank statement",
                f"There are no more {transaction_type} transactions in this bank statement",
                f"There is no {transaction_type} summary for this bank statement",
            )
        df_filtered["cleaned"] = df_filtered["particulars"].apply(
            lambda x: preprocess_text(x, True)
        )
        print("="*100 + f"After preprocess_text function: , {time.time() - start_time:.2f} sec")

        try:
            df_filtered = pd.concat(
                same_particulars
                for _, same_particulars in df_filtered.groupby("cleaned")
                if len(same_particulars) >= min_tran_for_keys
            )
        except:
            return (
                f"There are no recurring {transaction_type} transactions in this bank statement",
                f"There are no more {transaction_type} transactions in this bank statement",
                f"There is no {transaction_type} summary for this bank statement",
            )
        
        print("="*100 + f"After concat for loop: , {time.time() - start_time:.2f} sec")
        df_filtered.rename(columns={column: "amount"}, inplace=True)
        df_filtered["cleaned"] = df_filtered["cleaned"].apply(format_key)

        dict_cleaned = df_filtered["cleaned"].value_counts().to_dict()
        cluster_results = {}
        cluster_transactions = {}
        cluster_summary = {}

        for clean_keys in dict_cleaned.keys():
            if clean_keys == "":
                continue
            cluster_results[clean_keys] = []
            cluster_results[clean_keys].append(
                df_filtered[df_filtered["cleaned"].str.contains(clean_keys)]
            )

            cluster_transactions[clean_keys] = []
            cluster_transactions[clean_keys].append(
                df_filtered[df_filtered["cleaned"].str.contains(clean_keys)]
            )

            cluster_summary[clean_keys] = []
        for recurring_keys, recurring_dataframes in cluster_results.items():
            recurring_dataframes[0]["month_diff"] = (
                recurring_dataframes[0].month.diff().fillna(0)
            )

            recurring_dataframes[0].loc[
                recurring_dataframes[0].month_diff == -11, "month_diff"
            ] = 1

            recurring_dataframes[0] = (
                recurring_dataframes[0][recurring_dataframes[0]["month_diff"] != 1]
                .iloc[0:1]
                .append(
                    recurring_dataframes[0][recurring_dataframes[0]["month_diff"] == 1]
                )
            )

            recurring_dataframes[0]["day_diff"] = (
                recurring_dataframes[0].day.diff().fillna(0)
            )

            recurring_dataframes[0] = recurring_dataframes[0][
                recurring_dataframes[0]["day_diff"].between(
                    min_threshold, max_threshold
                )
            ]

            recurring_dataframes[0] = recurring_dataframes[0][
                ["date", "particulars", "cleaned", "amount"]
            ]

            recurring_dataframes[0] = recurring_dataframes[0].sort_values(
                by="date", ascending=True
            )

            if len(recurring_dataframes[0]) < min_tran_for_keys:
                recurring_dataframes[0] = []
        for transaction_keys, transaction_dataframes in cluster_transactions.items():
            transaction_dataframes[0] = transaction_dataframes[0][
                ["date", "particulars", "cleaned", "amount"]
            ]

            transaction_dataframes[0] = transaction_dataframes[0].sort_values(
                by="date", ascending=True
            )

            if len(transaction_dataframes[0]) < min_tran_for_keys:
                transaction_dataframes[0] = []
        for transaction_keys, transaction_dataframes in cluster_transactions.items():
            transaction_dataframes[0] = transaction_dataframes[0][
                ["date", "particulars", "cleaned", "amount"]
            ]

            monthly_summary = transaction_dataframes[0].groupby(
                pd.Grouper(key="date", freq="M")
            )
            df_month_summary = round(monthly_summary.sum().reset_index(), 2)
            df_month_summary["key"] = transaction_keys
            df_month_summary["date"] = df_month_summary.date.dt.strftime("%b %Y")
            df_month_summary["Average"] = round(
                monthly_summary["amount"].mean().reset_index()["amount"].fillna(0), 2
            )
            df_month_summary["No. of transactions"] = (
                monthly_summary["particulars"].count().reset_index()["particulars"]
            )

            df_month_summary.loc[len(df_month_summary.index)] = [
                "Total",
                np.sum(df_month_summary.amount),
                df_month_summary.key[0],
                round(
                    np.sum(df_month_summary.amount)
                    / np.sum(df_month_summary["No. of transactions"]),
                    2,
                ),
                np.sum(df_month_summary["No. of transactions"]),
            ]

            df_month_summary.rename(columns={"amount": "Total"}, inplace=True)
            df_month_summary.rename(columns={"date": "Month"}, inplace=True)

            df_month_summary = df_month_summary[
                ["Month", "key", "Total", "Average", "No. of transactions"]
            ]

            df_month_summary.key = df_month_summary.key.str.upper()

            cluster_summary[transaction_keys].append(
                df_month_summary[
                    df_month_summary["key"].str.contains(transaction_keys.upper()).T
                ]
            )
        for keys, summaries in cluster_summary.items():
            summaries[0]["key"] = summaries[0].key.mask(
                summaries[0].key.duplicated(), ""
            )
            summaries[0] = summaries[0].T
            summaries[0].columns = summaries[0].iloc[0]
            summaries[0] = summaries[0].reset_index().rename(columns={"index": "Month"})
        if (df.date.max() - df.date.min()).days < 90:
            return (
                "This statement is too small for calculating recurring transactions",
                cluster_transactions,
                cluster_summary,
            )
    except Exception as e:
        print(f"Error Detecting Recurring Transactions,", e, flush=True)
        traceback.print_exc()
        return (
            f"There are no recurring {transaction_type} transactions in this bank statement",
            f"There are no more {transaction_type} transactions in this bank statement",
            f"There is no {transaction_type} summary for this bank statement",
        )
    return cluster_results, cluster_transactions, cluster_summary


def modify_recur_cat_in_main_df(
    recurring_cluster_df: pd.DataFrame, main_df: pd.DataFrame, recur_cat_increment: int
) -> None:
    """
    Modify the 'recur_cat' column in the main DataFrame based on recurring transactions.

    Args:
    recurring_cluster_df (pandas.DataFrame): DataFrame containing recurring transactions.
    main_df (pandas.DataFrame): Main DataFrame to be modified.
    recur_cat_increment (int): Value to be assigned to the 'recur_cat' column.
    """
    indices_to_mark = recurring_cluster_df.index
    main_df.loc[indices_to_mark, "recur_cat"] = recur_cat_increment


def metrics_recurring(
    df: pd.DataFrame, transaction_type: str,
    start_time,
) -> Tuple[Dict, Dict, Dict]:
    """
    Calculate metrics for recurring transactions of a specific type.

    Args:
    df (pandas.DataFrame): DataFrame containing bank transaction data.
    transaction_type (str): Type of transaction to analyze ('credit' or 'debit').

    Returns:
    tuple: Contains three elements:
        1. transactions (dict): Recurring transactions grouped by category.
        2. flow (dict): Detailed flow of transactions for each category.
        3. flow_summary (dict): Monthly summary of transactions for each category.
    """
    transactions = {}
    flow = {}
    flow_summary = {}
    print("="*100 + f"Inside metrics recurring function: , {time.time() - start_time:.2f} sec")
    metric_recurring, metric_flow, metric_flow_summary = recurring_transactions(
        df, start_time, transaction_type
    )
    print("="*100 + f"Inside metrics recurring function after function call: , {time.time() - start_time:.2f} sec")
    total_recurring = 0
    average_recurring = 0
    no_of_transactions_recurring = 0

    total_flow = 0
    average_flow = 0
    no_of_transactions_flow = 0

    recur_cat_increment = 1

    # for string return values when no recurring transactions are found

    if isinstance(metric_recurring, str):
        transactions["no_recurring"] = metric_recurring
        transactions["total"] = 0
        transactions["Average"] = 0
        transactions["No. of transactions"] = 0
    else:
        for keys, recurring_dataframes in metric_recurring.items():
            if len(recurring_dataframes[0]) == 0:
                continue
            else:
                recurring_dataframes[0] = recurring_dataframes[0].drop(
                    ["cleaned"], axis=1
                )
                modify_recur_cat_in_main_df(
                    recurring_dataframes[0], df, recur_cat_increment
                )
                recur_cat_increment += 1
                transactions[keys] = recurring_dataframes[0]
                total_recurring += recurring_dataframes[0].amount.sum()
                average_recurring += recurring_dataframes[0].amount.mean()
                no_of_transactions_recurring += len(recurring_dataframes[0])
        transactions["total"] = total_recurring
        transactions["Average"] = average_recurring
        transactions["No. of transactions"] = no_of_transactions_recurring
    # for string return values when no recurring transactions are found

    if isinstance(metric_flow, str):
        flow["no_flow"] = metric_flow
        flow["total"] = 0
    else:
        for keys, flow_dataframes in metric_flow.items():
            if len(flow_dataframes[0]) == 0:
                continue
            else:
                flow_dataframes[0] = flow_dataframes[0].drop(["cleaned"], axis=1)
                flow[keys] = []
                flow[keys].append(flow_dataframes[0])
                flow[keys].append(len(flow_dataframes[0]))
                flow[keys].append(
                    round(
                        flow_dataframes[0]
                        .groupby(pd.PeriodIndex(flow_dataframes[0]["date"], freq="M"))[
                            "amount"
                        ]
                        .mean()
                        .mean(),
                        2,
                    )
                )
                flow[keys].append(round(np.sum(flow_dataframes[0]["amount"]), 2))
                total_flow += flow_dataframes[0].amount.sum()
                average_flow += flow_dataframes[0].amount.mean()
                no_of_transactions_flow += len(flow_dataframes[0])
    # for string return values when no recurring transactions are found

    if isinstance(metric_flow_summary, str):
        flow_summary["no_flow_monthly"] = metric_flow_summary
    else:
        for keys, summary_dataframes in metric_flow_summary.items():
            if len(summary_dataframes[0]) == 0:
                continue
            else:
                flow_summary[keys] = summary_dataframes[0]
    # Very Exceptional cases in which the output just returns an empty dict.

    if not transactions:
        transactions["no_recurring"] = (
            f"There are no recurring {transaction_type} transactions in this bank statement"
        )
        transactions["total"] = 0
        transactions["Average"] = 0
        transactions["No. of transactions"] = 0
    print("="*100 + f"Finished metrics_recurring function: , {time.time() - start_time:.2f} sec")
    return transactions, flow, flow_summary


def metrics_inflow_recurring(df: pd.DataFrame, start_time) -> Tuple[Dict, Dict, Dict]:
    """
    Calculate metrics for recurring inflow (credit) transactions.

    Args:
    df (pandas.DataFrame): DataFrame containing bank transaction data.

    Returns:
    tuple: Result of metrics_recurring function for credit transactions.
    """
    return metrics_recurring(df, "credit", start_time)


def metrics_outflow_recurring(df: pd.DataFrame, start_time) -> Tuple[Dict, Dict, Dict]:
    """
    Calculate metrics for recurring outflow (debit) transactions.

    Args:
    df (pandas.DataFrame): DataFrame containing bank transaction data.

    Returns:
    tuple: Result of metrics_recurring function for debit transactions.
    """
    return metrics_recurring(df, "debit", start_time)


def metrics_inflow_outflow_recurring_parent_func(
    df: pd.DataFrame,
    start_time,
) -> Tuple[Tuple[Dict, Dict, Dict], Tuple[Dict, Dict, Dict]]:
    """
    Analyze recurring inflow and outflow transactions in a given DataFrame.

    This function combines the analysis of recurring credit (inflow) and debit (outflow)
    transactions from a bank statement DataFrame. It utilizes the metrics_inflow_recurring
    and metrics_outflow_recurring functions to perform the analysis.

    Args:
    df (pandas.DataFrame): A DataFrame containing bank transaction data.
                           Expected columns: 'date', 'particulars', 'credit', 'debit', 'day', 'month'

    Returns:
    tuple: A tuple containing two elements:
        1. metric_inflow_recurring (tuple): Results of recurring inflow analysis
           (transactions, flow, flow_summary)
        2. metric_outflow_recurring (tuple): Results of recurring outflow analysis
           (transactions, flow, flow_summary)

    Each returned tuple contains:
    - transactions (dict): Recurring transactions grouped by category
    - flow (dict): Detailed flow of transactions for each category
    - flow_summary (dict): Monthly summary of transactions for each category

    Note:
    - The function relies on the metrics_inflow_recurring and metrics_outflow_recurring
      functions, which in turn use the recurring_transactions function.
    - The analysis includes identification of recurring patterns, calculation of totals,
      averages, and transaction counts.
    """
    metric_inflow_recurring = metrics_inflow_recurring(df, start_time)
    metric_outflow_recurring = metrics_outflow_recurring(df, start_time)
    return metric_inflow_recurring, metric_outflow_recurring
