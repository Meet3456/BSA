import nltk
import numpy as np
import pandas as pd
import re
import traceback
from nltk.corpus import stopwords
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import LabelEncoder 

import utils.common_functions as common_functions

nltk.download("punkt")
nltk.download("stopwords")
stop_words = nltk.corpus.stopwords.words("english")

# --------------------------------------- INFLOW RECURRING ----------------------------------- #


def inflow_recurring_clustering_results(df, min_threshold=-8, max_threshold=8):

    try:
        if df.empty:
            return []

        if (df.date.max() - df.date.min()).days < 90:
            return "This statement is too small for calculating recurring transactions"

        df_credit = df[df["credit"] > 0].loc[
            :, ["date", "particulars", "credit", "day", "month"]
        ]

        df_credit["days_bins"] = pd.cut(
            df.day,
            bins=[1, 10, 21, 31],
            labels=["1-10", "11-20", "20-31"],
            include_lowest=True,
        ).sort_values()

        credit_max_rounded = -(len(str(df.credit.max())) - 3)
        credit_bins = np.arange(
            0, round(df.credit.max() + 5000, credit_max_rounded) + 1, 2000
        )
        df_credit["credit_bins"] = pd.cut(
            df.credit, bins=credit_bins, include_lowest=True
        )

        df_credit["days_bins_num"] = LabelEncoder().fit_transform(
            df_credit["days_bins"]
        )
        df_credit["credit_bins_num"] = LabelEncoder().fit_transform(
            df_credit["credit_bins"]
        )

        # df_credit['month_diff_num'] = (df.month - df.month.shift(1)).fillna(0)

        # df_credit = df_credit.sample(frac=1, random_state=42) # shuffle with random_state = 42 for reproducibility

        # Create one hot encoding for the type of transaction

        # df_credit['credit_binned'] = LabelEncoder().fit_transform(df_credit['credit_binned'])

        # df_credit = pd.get_dummies(df_credit, columns = ['type'])

        # df_credit["date_binned"] = pd.cut(df_credit["date"], bins=4, labels=False, include_lowest= True)

        def preprocess_text(text: str, remove_stopwords: bool) -> str:
            """
            This utility function sanitizes a string by:
            - removing links
            - removing special characters
            - removing numbers
            - removing stopwords
            - transforming in lowercase
            - removing excessive whitespaces
            Args:
                text (str): the input text you want to clean
                remove_stopwords (bool): whether or not to remove stopwords
            Returns:
                str: the cleaned text
            """

            # remove links
            text = re.sub(r"http\S+", "", text)
            # remove special chars and numbers
            text = re.sub("[^A-Za-z]+", " ", text)
            # remove stopwords
            if remove_stopwords:
                # 1. tokenize
                tokens = nltk.word_tokenize(text)
                # 2. check if stopword
                tokens = [
                    w for w in tokens if not w.lower() in stopwords.words("english")
                ]
                # 3. join back together
                text = " ".join(tokens)
            # return text in lower case and stripped of whitespaces
            text = text.lower().strip()
            return text

        df_credit["cleaned"] = df_credit["particulars"].apply(
            lambda x: preprocess_text(x, True)
        )

        # stop_words = stop_words + ['one', 'two', 'three', 'four', 'five', 'get']
        tfidf_credit = TfidfVectorizer(
            min_df=0.1, max_df=0.99, sublinear_tf=True, stop_words="english"
        )

        tfidf_credit.fit(df_credit["cleaned"])
        X_credit = tfidf_credit.transform(df_credit["cleaned"])

        X_credit_array = pd.DataFrame(
            X_credit.toarray(), columns=tfidf_credit.get_feature_names()
        )
        # display(X_credit_array)
        # Add X_credit_array to df_credit
        # df_credit = pd.concat([df_credit, X_credit_array], axis=1)
        # df_credit.fillna(0, inplace=True)

        # df_credit = pd.concat([df_credit.reset_index(drop=True), X_credit_array.reset_index(drop=True)], axis=1)
        # df = pd.concat([T1.reset_index(drop=True),T2.reset_index(drop=Tru‌​e)], axis=1)

        # df_credit_final = df_credit.drop(['date', 'particulars', 'cleaned'], axis=1)

        # Standardize the data

        # scaler = StandardScaler()
        # df_credit_final = scaler.fit_transform(df_credit_final)

        # Get ideal number of clusters using silhouette scores

        # def get_ideal_clusters(df):

        silhouette_scores = []

        # Number of clusters and "recursive" clusters based on testing statements. Arbitrary number of clusters.
        no_of_clusters = 30

        if no_of_clusters < len(df_credit):

            for n_cluster in range(2, no_of_clusters, 1):
                silhouette_scores.append(
                    silhouette_score(
                        X_credit,
                        KMeans(n_clusters=n_cluster,
                               verbose=0).fit_predict(X_credit),
                    )
                )

            # Choose the best number of clusters

            ideal_clusters = silhouette_scores.index(max(silhouette_scores))

        # If the number of clusters is greater than the number of transactions, reduce the number of clusters

        elif no_of_clusters > len(df_credit):
            for n_cluster in range(2, len(df_credit), 1):
                silhouette_scores.append(
                    silhouette_score(
                        X_credit,
                        KMeans(n_clusters=n_cluster,
                               verbose=0).fit_predict(X_credit),
                    )
                )

            # Get ideal number of clusters using silhouette scores

            ideal_clusters = silhouette_scores.index(max(silhouette_scores))

        if max(silhouette_scores) < 0.4:
            return "There are no recurring credit transactions in this bank statement due to low Silhouette Score"

            # return ideal_clusters

        # initialize kmeans with 4 centroids
        kmeans_credit = KMeans(n_clusters=ideal_clusters, random_state=42)

        # fit the model
        kmeans_credit.fit(np.array(X_credit_array))

        # store cluster labels in a variable
        kmeans_credit_labels = kmeans_credit.labels_

        cluster_center_credit = kmeans_credit.cluster_centers_

        df_credit["cluster"] = kmeans_credit_labels

        # Rename the "credit" column to amount
        df_credit.rename(columns={"credit": "amount"}, inplace=True)

        # if df_credit["days_bins_num"] == 0:
        #     # Check if the values are equal
        #     if df_credit["amount"].unique()[0] != 0:

        df_credit_clusters = df_credit

        cluster_results = []
        # cluster_results_inflow = []

        for outputs in range(0, ideal_clusters, 1):
            cluster_results.append(
                df_credit_clusters[df_credit["cluster"] == outputs][
                    [
                        "date",
                        "particulars",
                        "cleaned",
                        "amount",
                        "month",
                        "day",
                        "cluster",
                        "days_bins",
                        "days_bins_num",
                        "credit_bins",
                        "credit_bins_num",
                    ]
                ].sort_values(by="date", ascending=True)
            )

            # df_credit['block'] = (df_credit.month_diff.shift(1) != df_credit.month_diff).astype(int).cumsum()

            # Get monthly dates for each cluster
            # cluster_results[outputs]['date'] = cluster_results[outputs]['date'].apply(lambda x: x.strftime('%d-%m-%Y'))

            # If the credit_bins_num is 0, then only show rows if the amount is equal to each other
            if cluster_results[outputs]["credit_bins_num"].unique()[0] == 0:
                cluster_results[outputs] = cluster_results[outputs][
                    cluster_results[outputs]["amount"]
                    == cluster_results[outputs]["amount"].unique()[0]
                ]

            # cluster_results[outputs] = cluster_results[outputs][cluster_results[outputs]['credit_bins_num'] != 0]

            cluster_results[outputs]["month_diff"] = (
                cluster_results[outputs].month.diff().fillna(0)
            )

            # If month_diff is -11, then rename it to 1
            cluster_results[outputs].loc[
                cluster_results[outputs].month_diff == -11, "month_diff"
            ] = 1

            # Only show rows which have a month_diff of 1 but keep the first row

            cluster_results[outputs] = (
                cluster_results[outputs][cluster_results[outputs]
                                         ["month_diff"] != 1]
                .iloc[0:1]
                .append(
                    cluster_results[outputs][
                        cluster_results[outputs]["month_diff"] == 1
                    ]
                )
            )

            # Make the clusters look more periodic
            cluster_results[outputs]["day_diff"] = (
                cluster_results[outputs].day.diff().fillna(0)
            )

            # If day_diff is more than the thresholds, then only show rows which have a difference of +-5 days from the previous row
            cluster_results[outputs] = cluster_results[outputs][
                cluster_results[outputs]["day_diff"].between(
                    min_threshold, max_threshold
                )
            ]

            # If the length of dataframe in any cluster is less than 2, then remove the cluster
            if len(cluster_results[outputs]) < 3:
                cluster_results[outputs] = []
                continue

            if cluster_results[outputs].empty:
                return "There are no recurring credit transactions in this bank statement"

            # Only get date, particulars and amount column in the dataframe
            cluster_results[outputs] = cluster_results[outputs][
                ["date", "particulars", "cleaned", "amount"]
            ]

    except Exception as e:
        print("Error Detecting Recurring Transactions,", e, flush=True)
        traceback.print_exc()
        return "There are no recurring credit transactions in this bank statement"

    return cluster_results


# --------------------------------------- OUTFLOW RECURRING ----------------------------------- #


def outflow_recurring_clustering_results(df, min_threshold=-8, max_threshold=8):

    try:
        if df.empty:
            return []

        if (df.date.max() - df.date.min()).days < 90:
            return "This statement is too small for calculating recurring transactions"

        df_debit = df[df["debit"] > 0].loc[
            :, ["date", "particulars", "debit", "day", "month"]
        ]

        df_debit["days_bins"] = pd.cut(
            df.day,
            bins=[1, 10, 21, 31],
            labels=["1-10", "11-20", "20-31"],
            include_lowest=True,
        ).sort_values()

        debit_max_rounded = -(len(str(df.debit.max())) - 3)
        debit_bins = np.arange(
            0, round(df.debit.max() + 5000, debit_max_rounded) + 1, 2000
        )
        df_debit["debit_bins"] = pd.cut(
            df.debit, bins=debit_bins, include_lowest=True)

        df_debit["days_bins_num"] = LabelEncoder(
        ).fit_transform(df_debit["days_bins"])
        df_debit["debit_bins_num"] = LabelEncoder().fit_transform(
            df_debit["debit_bins"]
        )

        # df_debit['month_diff_num'] = (df.month - df.month.shift(1)).fillna(0)

        # df_debit = df_debit.sample(frac=1, random_state=42) # shuffle with random_state = 42 for reproducibility

        # Create one hot encoding for the type of transaction

        # df_debit['debit_binned'] = LabelEncoder().fit_transform(df_debit['debit_binned'])

        # df_debit = pd.get_dummies(df_debit, columns = ['type'])

        # df_debit["date_binned"] = pd.cut(df_debit["date"], bins=4, labels=False, include_lowest= True)

        def preprocess_text(text: str, remove_stopwords: bool) -> str:
            """
            This utility function sanitizes a string by:
            - removing links
            - removing special characters
            - removing numbers
            - removing stopwords
            - transforming in lowercase
            - removing excessive whitespaces
            Args:
                text (str): the input text you want to clean
                remove_stopwords (bool): whether or not to remove stopwords
            Returns:
                str: the cleaned text
            """

            # remove links
            text = re.sub(r"http\S+", "", text)
            # remove special chars and numbers
            text = re.sub("[^A-Za-z]+", " ", text)
            # remove stopwords
            if remove_stopwords:
                # 1. tokenize
                tokens = nltk.word_tokenize(text)
                # 2. check if stopword
                tokens = [
                    w for w in tokens if not w.lower() in stopwords.words("english")
                ]
                # 3. join back together
                text = " ".join(tokens)
            # return text in lower case and stripped of whitespaces
            text = text.lower().strip()
            return text

        df_debit["cleaned"] = df_debit["particulars"].apply(
            lambda x: preprocess_text(x, True)
        )

        # stop_words = stop_words + ['one', 'two', 'three', 'four', 'five', 'get']
        tfidf_debit = TfidfVectorizer(
            min_df=0.1, max_df=0.99, sublinear_tf=True, stop_words="english"
        )

        tfidf_debit.fit(df_debit["cleaned"])
        X_debit = tfidf_debit.transform(df_debit["cleaned"])

        X_debit_array = pd.DataFrame(
            X_debit.toarray(), columns=tfidf_debit.get_feature_names()
        )

        # Add X_debit_array to df_debit
        # df_debit = pd.concat([df_debit, X_debit_array], axis=1)
        # df_debit.fillna(0, inplace=True)

        # df_debit = pd.concat([df_debit.reset_index(drop=True), X_debit_array.reset_index(drop=True)], axis=1)
        # df = pd.concat([T1.reset_index(drop=True),T2.reset_index(drop=Tru‌​e)], axis=1)

        # df_debit_final = df_debit.drop(['date', 'particulars', 'cleaned'], axis=1)

        # Standardize the data

        # scaler = StandardScaler()
        # df_debit_final = scaler.fit_transform(df_debit_final)

        # Get ideal number of clusters using silhouette scores

        # def get_ideal_clusters(df):

        silhouette_scores = []

        # Number of clusters and "recursive" clusters based on testing statements. Arbitrary number of clusters.
        no_of_clusters = 30

        if no_of_clusters < len(df_debit):

            for n_cluster in range(2, no_of_clusters, 1):
                silhouette_scores.append(
                    silhouette_score(
                        X_debit,
                        KMeans(n_clusters=n_cluster,
                               verbose=0).fit_predict(X_debit),
                    )
                )

            # Choose the best number of clusters

            ideal_clusters = silhouette_scores.index(max(silhouette_scores))

        # If the number of clusters is greater than the number of transactions, reduce the number of clusters

        elif no_of_clusters > len(df_debit):
            for n_cluster in range(2, len(df_debit), 1):
                silhouette_scores.append(
                    silhouette_score(
                        X_debit,
                        KMeans(n_clusters=n_cluster,
                               verbose=0).fit_predict(X_debit),
                    )
                )

            # Get ideal number of clusters using silhouette scores

            ideal_clusters = silhouette_scores.index(max(silhouette_scores))

        if max(silhouette_scores) < 0.4:
            return "There are no recurring debit transactions in this bank statement due to low Silhouette Score"

            # return ideal_clusters

        # initialize kmeans with 4 centroids
        kmeans_debit = KMeans(n_clusters=ideal_clusters, random_state=42)

        # fit the model
        kmeans_debit.fit(np.array(X_debit_array))

        # store cluster labels in a variable
        kmeans_debit_labels = kmeans_debit.labels_

        cluster_center_debit = kmeans_debit.cluster_centers_

        df_debit["cluster"] = kmeans_debit_labels

        # for outputs in range(0, get_ideal_clusters(df_debit_final)-1, 1):

        # df_debit_clusters = df_debit[df_debit['cluster'] == outputs][['date','particulars','debit','cluster']].sort_values(by='date', ascending=True)

        # Return a dataframe with the cluster labels

        # Rename the "debit" column to amount
        df_debit.rename(columns={"debit": "amount"}, inplace=True)

        # if df_debit["days_bins_num"] == 0:
        #     # Check if the values are equal
        #     if df_debit["amount"].unique()[0] != 0:

        df_debit_clusters = df_debit

        cluster_results = []
        # cluster_results_inflow = []

        for outputs in range(0, ideal_clusters, 1):
            cluster_results.append(
                df_debit_clusters[df_debit["cluster"] == outputs][
                    [
                        "date",
                        "particulars",
                        "cleaned",
                        "amount",
                        "month",
                        "day",
                        "cluster",
                        "days_bins",
                        "days_bins_num",
                        "debit_bins",
                        "debit_bins_num",
                    ]
                ].sort_values(by="date", ascending=True)
            )

            # df_debit['block'] = (df_debit.month_diff.shift(1) != df_debit.month_diff).astype(int).cumsum()

            # Get monthly dates for each cluster
            # cluster_results[outputs]['date'] = cluster_results[outputs]['date'].apply(lambda x: x.strftime('%d-%m-%Y'))

            # If the debit_bins_num is 0, then only show rows if the amount is equal to each other
            if cluster_results[outputs]["debit_bins_num"].unique()[0] == 0:
                cluster_results[outputs] = cluster_results[outputs][
                    cluster_results[outputs]["amount"]
                    == cluster_results[outputs]["amount"].unique()[0]
                ]

            # cluster_results[outputs] = cluster_results[outputs][cluster_results[outputs]['debit_bins_num'] != 0]

            cluster_results[outputs]["month_diff"] = (
                cluster_results[outputs].month.diff().fillna(0)
            )

            # If month diff is same, then only show rows which have a difference of 5 days from the previous row

            # If month_diff is -11, then rename it to 1
            cluster_results[outputs].loc[
                cluster_results[outputs].month_diff == -11, "month_diff"
            ] = 1

            # Only show rows which have a month_diff of 1 but keep the first row
            cluster_results[outputs] = (
                cluster_results[outputs][cluster_results[outputs]
                                         ["month_diff"] != 1]
                .iloc[0:1]
                .append(
                    cluster_results[outputs][
                        cluster_results[outputs]["month_diff"] == 1
                    ]
                )
            )

            # Make the clusters look more periodic
            cluster_results[outputs]["day_diff"] = (
                cluster_results[outputs].day.diff().fillna(0)
            )

            # If day_diff is more than the thresholds, then only show rows which have a difference of +-5 days from the previous row
            cluster_results[outputs] = cluster_results[outputs][
                cluster_results[outputs]["day_diff"].between(
                    min_threshold, max_threshold
                )
            ]

            # If the length of dataframe in any cluster is less than 2, then remove the cluster
            if len(cluster_results[outputs]) < 3:
                cluster_results[outputs] = []
                continue

            if cluster_results[outputs].empty:
                return "There are no recurring debit transactions in this bank statement"

            # Only get date, particulars and amount column in the dataframe
            cluster_results[outputs] = cluster_results[outputs][
                ["date", "particulars", "cleaned", "amount"]
            ]

    except Exception as e:
        print("Error Detecting Recurring Transactions,", e, flush=True)
        traceback.print_exc()
        return "There are no recurring debit transactions in this bank statement"

    return cluster_results


# ----------------------------------------------------- X -------------------------------------------------------------------- #


def modify_recur_cat_in_main_df(recurring_cluster_df, main_df, recur_cat_increment):

    indices_to_mark = recurring_cluster_df.index
    main_df.loc[indices_to_mark, "recur_cat"] = recur_cat_increment


def metrics_recurring_clustering(df, flow="inflow"):

    metrics_recurring = {}

    if flow == "inflow":
        recurring_clusters = inflow_recurring_clustering_results(df)

    elif flow == "outflow":
        recurring_clusters = outflow_recurring_clustering_results(df)

    # for string return values when no recurring transactions are found
    if type(recurring_clusters) == str:
        metrics_recurring['no_recurring'] = recurring_clusters
        metrics_recurring['total'] = common_functions.to_INR(0)
        return metrics_recurring

    total = 0
    recur_cat_increment = 1

    for keys in recurring_clusters:
        if (
            len(keys) == 0
        ):  # for ignoring empty list (forms when a cluster does not classify as recurring)
            continue
        else:
            recurring_mode = stats.mode(keys["cleaned"]).mode[0].upper()
            keys = keys.drop("cleaned", axis=1)
            modify_recur_cat_in_main_df(keys, df, recur_cat_increment)
            recur_cat_increment += 1
            metrics_recurring[recurring_mode] = keys
            total += keys.amount.sum()

    metrics_recurring["total"] = common_functions.to_INR(total)

    return metrics_recurring


# --------------------------------------------- PARENT FUNCTION -------------------------------------------------------------- #


def metrics_recurring_clustering_parent_func(df):

    metrics_inflow_recurring = metrics_recurring_clustering(df, flow="inflow")
    metrics_outflow_recurring = metrics_recurring_clustering(
        df, flow="outflow")

    return (metrics_inflow_recurring, metrics_outflow_recurring)
