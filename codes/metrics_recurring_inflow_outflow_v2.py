import nltk
import pandas as pd
import re
import traceback
from collections import OrderedDict
from nltk.corpus import stopwords
import time

nltk.download("punkt")
nltk.download("stopwords")
cached_stopwords = set(stopwords.words("english"))

def format_key(key):
    key = re.sub(r"_", " ", key)
    words = key.split()
    cleaned_words = OrderedDict.fromkeys(words)
    formatted_key = " ".join(cleaned_words.keys())
    formatted_key = formatted_key.title()
    return formatted_key

def preprocess_text(text):
    text = re.sub(r"http\S+", "", text)
    text = re.sub("[^A-Za-z]+", " ", text)
    tokens = nltk.word_tokenize(text)
    tokens = [w for w in tokens if not w.lower() in cached_stopwords]
    text = " ".join(tokens)
    text = text.lower().strip()
    return text

def metrics_recurring(df, transaction_type, start_time, for_excel=False, min_threshold=-3, max_threshold=3, min_transactions=5, min_tran_for_keys=3):
    try:
        df_filtered = df[df[transaction_type] > 0][["date", "particulars", transaction_type, "day", "month"]]

        cluster_results = {}
        cluster_transactions = {}
        cluster_summary = {}

        if len(df_filtered) < min_transactions:
            cluster_results["no_recurring"] = f"There are no recurring {transaction_type} transactions in this bank statement"
            cluster_results["total"] = 0
            cluster_results["Average"] = 0
            cluster_results["No. of transactions"] = 0

            cluster_transactions["no_flow"] = f"There are no more {transaction_type} transactions in this bank statement"
            cluster_transactions["total"] = 0

            cluster_summary["no_flow_summary"] = f"There is no {transaction_type} summary for this bank statement"
            return (cluster_results, cluster_transactions, cluster_summary)
        
        df_filtered["cleaned"] = df_filtered["particulars"].apply(preprocess_text)
        df_filtered["cleaned"] = df_filtered["cleaned"].apply(format_key)
        df_filtered = df_filtered[df_filtered["cleaned"] != ""]
        df_filtered.rename(columns={transaction_type: "amount"}, inplace=True)

        filtered_groups = []
        valid_groups = {}
        df_filtered_group = df_filtered.groupby("cleaned")

        for key, group in df_filtered_group:
            if len(group) >= min_tran_for_keys:
                filtered_groups.append(group)
                valid_groups[key] = group

        df_filtered = pd.concat(filtered_groups, ignore_index=True)
        
        if (df.date.max() - df.date.min()).days < 90:
            cluster_results["no_recurring"] = "This statement is too small for calculating recurring transactions"
            cluster_results["total"] = 0
            cluster_results["Average"] = 0
            cluster_results["No. of transactions"] = 0
        else:
            total_recurring = 0
            average_recurring = 0
            no_of_transactions_recurring = 0

            for key, df_group_ in valid_groups.items():
                df_group = df_group_.copy()
                df_group['month_diff'] = df_group.month.diff().fillna(0)
                df_group.loc[df_group.month_diff == -11, "month_diff"] = 1

                non_month_diff_row = df_group[df_group["month_diff"] != 1].iloc[0:1]
                month_diff_rows = df_group[df_group["month_diff"] == 1]
                df_group = pd.concat([non_month_diff_row, month_diff_rows], ignore_index=True)

                df_group["day_diff"] = (df_group.day.diff().fillna(0))
                df_group.loc[df_group.day_diff == -29, "day_diff"] = 1  #added extra
                df_group.loc[df_group.day_diff == -30, "day_diff"] = 1  #added extra
                df_group = df_group[df_group["day_diff"].between(min_threshold, max_threshold)]
                df_group = df_group[["date", "particulars", "amount"]]  # removed "cleaned" column here only

                if len(df_group) < min_tran_for_keys:
                    continue

                cluster_results[key] = df_group
                total_recurring += df_group["amount"].sum()
                average_recurring += df_group["amount"].mean()
                no_of_transactions_recurring += len(df_group)
            cluster_results["total"] = total_recurring
            cluster_results["Average"] = average_recurring
            cluster_results["No. of transactions"] = no_of_transactions_recurring

        for key, df_group_ in valid_groups.items():
            df_group = df_group_.copy()
            df_group = df_group[["date", "particulars", "amount"]]  # removed "cleaned" column here only

            if len(df_group) < min_tran_for_keys:
                continue
            cluster_transactions[key] = df_group

        if for_excel:
            for key, df_group_ in cluster_transactions.items():
                df_group = df_group_.copy()
                monthly_summary = df_group.groupby(pd.Grouper(key="date", freq="M"))
                df_month_summary = round(monthly_summary.sum().reset_index(), 2)
                df_month_summary["key"] = key
                df_month_summary["date"] = df_month_summary.date.dt.strftime("%b %Y")
                df_month_summary["Average"] = round(monthly_summary["amount"].mean().reset_index()["amount"].fillna(0), 2)
                df_month_summary["No. of transactions"] = (monthly_summary["particulars"].count().reset_index()["particulars"])

                total_amount = df_month_summary["amount"].sum()
                total_transactions = df_month_summary["No. of transactions"].sum()
                average_amount = round(total_amount / total_transactions, 2)

                summary_row = ["Total", total_amount, key, average_amount, total_transactions]
                df_month_summary.loc[len(df_month_summary)] = summary_row

                df_month_summary.rename(columns={"amount": "Total", "date": "Month"}, inplace=True)
                df_month_summary = df_month_summary[["Month", "key", "Total", "Average", "No. of transactions"]]
                df_month_summary["key"] = df_month_summary["key"].str.upper()

                df_month_summary.loc[1:, 'key'] = ''    # df["key"] = df.key.mask(df.key.duplicated(), "")
                df_month_summary = df_month_summary.T
                df_month_summary.columns = df_month_summary.iloc[0]
                df_month_summary = df_month_summary.reset_index().rename(columns={"index": "Month"})
                cluster_summary[key] = df_month_summary
        
        # print("Inflow, outflow, recurring credits, recurring debits computed successfully")
        return (cluster_results, cluster_transactions, cluster_summary)
    except Exception as e:
        print(f"Error in computing inflow, outflow, recurring credits, recurring debits: {e}")
        traceback.print_exc()
        cluster_results = {}
        cluster_transactions = {}
        cluster_summary = {}

        cluster_results["no_recurring"] = f"There are no recurring {transaction_type} transactions in this bank statement"
        cluster_results["total"] = 0
        cluster_results["Average"] = 0
        cluster_results["No. of transactions"] = 0

        cluster_transactions["no_flow"] = f"There are no more {transaction_type} transactions in this bank statement"
        cluster_transactions["total"] = 0

        cluster_summary["no_flow_summary"] = f"There is no {transaction_type} summary for this bank statement"
        return (cluster_results, cluster_transactions, cluster_summary)

def metrics_inflow_outflow_recurring_parent_func(df, start_time, for_excel=False):
    metric_inflow_recurring = metrics_recurring(df, "credit", start_time, for_excel)
    metric_outflow_recurring = metrics_recurring(df, "debit", start_time, for_excel)
    return metric_inflow_recurring, metric_outflow_recurring