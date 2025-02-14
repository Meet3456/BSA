from tempfile import TemporaryFile
import difflib
import numpy as np
import pandas as pd

# --------------------------------------------------- UNLIKELY SCENARIOS ------------------------------------------------------ #


def big_debit_after_salary(df, percent=0.7, day=7):
    try:
        salary_incoming = df[(df["type"] == "salary") & (df["credit"] > 0)]
        flag = "Not Detected"
        days = []
        records = []

        if salary_incoming.empty:
            return flag, days, pd.DataFrame(records)
        for salary_date, salary in zip(
            salary_incoming["date"], salary_incoming["credit"]
        ):
            lt_date = salary_date + pd.DateOffset(days=day)
            temp_df = df[(df["date"] >= salary_date) & (df["date"] <= lt_date)]
            next_seven_days_check = salary * percent - temp_df["debit"] < 0

            if next_seven_days_check.any():
                flag = "Detected"
                days.append(
                    temp_df.loc[next_seven_days_check.idxmax(), "date"].strftime(
                        "%d %b %Y"
                    )
                )
                records.append(
                    temp_df.loc[
                        next_seven_days_check.idxmax(),
                        ["date", "particulars", "debit", "balance", "category", "type"],
                    ]
                )
        return flag, days, pd.DataFrame(records)
    except Exception as e:
        return "Not Detected", [], pd.DataFrame()



def equal_credit_debit(df, particulars_match=0.7):
    """
    Equal Credit Debit (Both count and amount)

    This function checks if there are equal credit and debit transactions in the dataframe. It compares the debit and credit
    amounts for consecutive transactions and checks if the particulars (description) of the transactions are similar based on
    a given match ratio.

    Args:
        df (DataFrame): The dataframe to be used for the analysis.
        particulars_match (float, optional): The match ratio threshold for considering two particulars as similar. Defaults to 0.7.

    Returns:
        tuple: A tuple containing the flag indicating if equal credit and debit transactions were detected ("Detected" or "Not Detected"),
               a list of days where the detection occurred, and a DataFrame containing the matching records.

    """

    flag = "Not Detected"
    days = []
    records = []

    try:

        def is_similar(a, b):
            if pd.isnull(a) or pd.isnull(b):
                return False
            return difflib.SequenceMatcher(None, a, b).ratio() >= particulars_match

        if (
            (
                (df.debit - df.credit.shift(-1) == 0)
                & df.particulars.combine(df.particulars.shift(-1), is_similar)
            )
            | (
                (df.credit - df.debit.shift(-1) == 0)
                & df.particulars.combine(df.particulars.shift(-1), is_similar)
            )
        ).any():
            flag = "Detected"

            matching_rows = df[
                (
                    (df.debit - df.credit.shift(-1) == 0)
                    & df.particulars.combine(df.particulars.shift(-1), is_similar)
                )
                | (
                    (df.credit - df.debit.shift(-1) == 0)
                    & df.particulars.combine(df.particulars.shift(-1), is_similar)
                )
            ].append(
                df.loc[
                    df[
                        (
                            (df.debit - df.credit.shift(-1) == 0)
                            & df.particulars.combine(
                                df.particulars.shift(-1), is_similar
                            )
                        )
                        | (
                            (df.credit - df.debit.shift(-1) == 0)
                            & df.particulars.combine(
                                df.particulars.shift(-1), is_similar
                            )
                        )
                    ].index
                    + 1,
                    :,
                ]
            )

            days = (
                matching_rows.sort_index()
                .loc[:, ["date"]]
                .drop_duplicates()
                .date.apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )

            records = matching_rows.sort_index().loc[
                :, ["date", "particulars", "debit", "credit", "balance"]
            ]

            records.drop_duplicates(inplace=True)

        return flag, days, records

    except KeyError:
        return flag, days, []


# def equal_credit_debit_record(df):
#     return df[(df['credit'] == df['debit']) | (df['credit'].count() == df['debit'].count())]


def irregular_interest_credit(df, period=3):
    """
    Irregular Interest Credit Detection

    This function detects if the interest credits in a dataframe are not occurring quarterly. It checks the dates of the
    interest credits and compares them to the expected quarterly dates based on the given period.

    Args:
        df (DataFrame): Dataframe with the transactions.
        period (int, optional): Number of months in a quarter. Defaults to 3.

    Returns:
        tuple: A tuple containing the flag indicating if irregular9=9 interest credits were detected ("Detected" or "Not Detected"),
               a list of days where the detection occurred, and a DataFrame containing the matching records.

    """
    flag = "Not Detected"
    days = []
    days_records = []

    df_interest_days = df[np.logical_and(df["type"] == "interest", df["credit"] > 0)]
    number_of_months = (
        int((df.date.max() - df.date.min()) / np.timedelta64(1, "M")) + 1
    ) * 2

    if df_interest_days.empty:
        flag = "Not Detected"
        return flag, [], []

    try:
        interest_days = []
        first_interest_day = df[
            np.logical_and(df["type"] == "interest", df["credit"] > 0)
        ].date.min()
        # interest_days.append(first_interest_day)

        for i in range(0, number_of_months, period):
            interest_day = first_interest_day + pd.DateOffset(months=i)
            interest_days.append(interest_day)

        interest_credit_days = pd.DataFrame(interest_days)
        interest_credit_days.columns = ["date"]

        days = (
            df_interest_days[
                df_interest_days["date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .isin(
                    interest_credit_days["date"].apply(lambda x: x.strftime("%d %b %Y"))
                )
                == False
            ]
            .loc[:, "date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .to_list()
        )

        days_records = df_interest_days[
            df_interest_days["date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .isin(interest_credit_days["date"].apply(lambda x: x.strftime("%d %b %Y")))
            == False
        ].loc[:, ["date", "particulars", "credit", "balance"]]

        records = pd.DataFrame(days_records)

    except KeyError:
        return flag, [], []

    if records.empty:
        flag = "Not Detected"
        return flag, [], []

    if days:
        flag = "Detected"
    return flag, days, records


def greater_cash_deposits(df):
    """
    Greater Cash Deposits Detection

    This function detects if there are any cash deposits greater than the maximum salary amount in a given dataframe.
    It checks the credit amounts and compares them to the maximum salary amount to identify suspicious transactions.

    Args:
        df (DataFrame): The dataframe to be used for the analysis.

    Returns:
        tuple: A tuple containing the flag indicating if greater cash deposits were detected ("Detected" or "Not Detected"),
               a list of days where the detection occurred, and a DataFrame containing the matching records.

    """

    flag = "Not Detected"
    days = []
    records = []

    try:
        max_salary = df[df.type == "salary"].credit.max()
        cred_gt_salary_check = df[df.credit > max_salary]
        if cred_gt_salary_check.shape[0] != 0:
            flag = "Detected"
            days = cred_gt_salary_check.date.apply(
                lambda x: x.strftime("%d %b %Y")
            ).to_list()
            records = cred_gt_salary_check.loc[
                :,
                [
                    "date",
                    "particulars",
                    "credit",
                    "balance",
                    "category",
                    "type",
                ],
            ]

        return flag, days, records

    except KeyError:
        return flag, days, records


def round_figure_tax(df):
    """
    Round Figure Tax Payments Detection

    This function detects if there are any tax payments with round figure amounts in a given dataframe.
    It checks the debit amounts for the "tax" type transactions and identifies suspicious transactions with round figure amounts.

    Args:
        df (DataFrame): Dataframe with the transactions.

    Returns:
        tuple: A tuple containing the flag indicating if round figure tax payments were detected ("Detected" or "Not Detected"),
               a list of days where the detection occurred, and a DataFrame containing the matching records.

    """
    flag = "Not Detected"
    df_tax_days = df[np.logical_and(df["type"] == "tax", df["debit"] > 0)]
    if df_tax_days.empty:
        flag = "Not Detected"
        return flag, [], []
    try:
        if np.logical_and(
            df["type"] == "tax", df["debit"] % 1 == 0
        ).any():  # This will be true if the number is a round number. If yes, it is suspicious.
            flag = "Detected"
            days = (
                df[np.logical_and(df["type"] == "tax", df["debit"] % 1 == 0)]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )
            records = df[np.logical_and(df["type"] == "tax", df["debit"] % 1 == 0)].loc[
                :, ["date", "particulars", "debit"]
            ]
            return flag, days, records
        else:
            return flag, [], []
    except KeyError:
        return flag, [], []


def metrics_rules_unlikely_scenarios(df):
    metrics_unlikely_scenarios = {}

    # df = salary_values(df)

    try:
        flag, days, records = big_debit_after_salary(df, percent=0.7, day=7)
        metrics_unlikely_scenarios["Immediate Large Withdrawal Post Payday"] = [
            flag,
            days,
            records,
        ]
        # metrics_unlikely_scenarios["big_debit_after_salary_record"] = records
    except KeyError:
        metrics_unlikely_scenarios["Immediate Large Withdrawal Post Payday"] = [
            "Not Detected",
            [],
            [],
        ]
        # metrics_unlikely_scenarios["big_debit_after_salary_record"] = []

    try:
        flag, days, records = equal_credit_debit(df)
        metrics_unlikely_scenarios["Identical Debit v/s Credit"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_unlikely_scenarios["Identical Debit v/s Credit"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = irregular_interest_credit(df, period=3)
        metrics_unlikely_scenarios["Inconsistent Interest Deposits"] = [
            flag,
            days,
            records,
        ]
        # metrics_unlikely_scenarios["irregular_interest_credit_record"] = records
    except KeyError:
        metrics_unlikely_scenarios["Inconsistent Interest Deposits"] = [
            "Not Detected",
            [],
            [],
        ]
        # metrics_unlikely_scenarios["irregular_interest_credit_record"] = []

    try:
        flag, days, records = greater_cash_deposits(df)
        metrics_unlikely_scenarios["Cash Deposits Larger than Salary"] = [
            flag,
            days,
            records,
        ]
        # metrics_unlikely_scenarios["greater_cash_deposits_record"] = records

    except KeyError:
        metrics_unlikely_scenarios["Cash Deposits Larger than Salary"] = [
            "Not Detected",
            [],
            [],
        ]
        # metrics_unlikely_scenarios["greater_cash_deposits_record"] = []

    try:
        flag, days, records = round_figure_tax(df)
        metrics_unlikely_scenarios["Tax Payments in Whole Number"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_unlikely_scenarios["Tax Payments in Whole Number"] = [
            "Not Detected",
            [],
            [],
        ]

    return metrics_unlikely_scenarios


# ---------------------------------------- RBI RULES VIOLATIONS ---------------------------------------- #
def get_holidays(df):
    """
    Reference: The list of the holidays could be found here: https://paytm.com/blog/money-transfer/neft/complete-list-of-neft-holidays/

    This list includes holidays from 2021 and 2022.

    """

    india_holidays = {
        "26-01-2021": "Republic Day",
        "01-04-2021": "Bank's Annual closing",
        "02-04-2021": "Good Friday",
        "08-15-2021": "Independence Day",
        "10-02-2021": "Gandhi Jayanti",
        "25-12-2021": "Christmas",
        "26-01-2022": "Republic Day",
        "01-04-2022": "Bank's Annual closing",
        "15-04-2022": "Good Friday",
        "03-05-2022": "Id-Ul-Fitr",
        "08-15-2022": "Independence Day",
        "10-02-2022": "Gandhi Jayanti",
        "25-12-2022": "Christmas",
        "26-01-2023": "Republic Day",
        "01-04-2023": "Bank's Annual closing",
        "07-04-2023": "Good Friday",
        "15-08-2023": "Independence Day",
        "02-10-2023": "Gandhi Jayanti",
        "25-12-2023": "Christmas",
        "26-01-2024": "Republic Day",
        "01-04-2024": "Bank's Annual closing",
        "19-04-2024": "Good Friday",
        "15-08-2024": "Independence Day",
        "02-10-2024": "Gandhi Jayanti",
        "25-12-2024": "Christmas",
    }

    holidays_df = pd.DataFrame(india_holidays.items(), columns=["date", "holiday"])
    holidays_df["date"] = pd.to_datetime(holidays_df["date"])
    df = df.join(holidays_df.set_index("date"), on="date", how="left")
    df = df.sort_values(by=["date"])
    df["holiday"] = df["holiday"].fillna(0)
    return df


def suspicious_atm_withdrawals(df):
    """

    Suspicious ATM Withdrawals : ATM Withdrawals when amount is not a multiple of 100

    Args:
        df : DataFrame

    Returns:
        True/False: Returns a boolean value, whether the condition is true or false.

    """

    flag = "Not Detected"
    days = []
    records = []

    try:
        if (df["debit"][df["category"] == "ATM"] % 100 != 0).any():
            flag = "Detected"
            days = (
                df[np.logical_and(df["debit"] % 100 != 0, df["category"] == "ATM")]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )
            records = df[
                np.logical_and(df["debit"] % 100 != 0, df["category"] == "ATM")
            ].loc[:, ["date", "particulars", "debit", "balance"]]

            return flag, days, records

        else:
            return flag, days, records

    except KeyError:
        return flag, days, records


def suspicious_salary_transfer(df):
    """
    Suspicious Salary transfer. Salary transfer on bank holidays.

    Args:
        df : DataFrame

    Returns:
        True/False: Returns a boolean value, whether the condition is true or false.
    """

    flag = "Not Detected"
    days = []
    records = []

    try:
        if (df[df["type"] == "salary"]["holiday"] != 0).any():
            flag = "Detected"
            days = (
                df[np.logical_and(df["type"] == "salary", df["holiday"] != 0)]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )
            records = df[(df["holiday"] != 0) & (df["type"] == "salary")].loc[
                :,
                [
                    "date",
                    "particulars",
                    "credit",
                    "holiday",
                    "category",
                    "type",
                ],
            ]

            return flag, days, records

        else:
            return flag, days, records

    except KeyError:
        return flag, days, records


def transfer_bank_holidays(df):
    """# Transfer on Bank holidays
        # NEFT,RTGS, Cheque deposit are not allowed on Bank holidays

        Reference: The list of the holidays could be found here: https://paytm.com/blog/money-transfer/neft/complete-list-of-neft-holidays/

    Holidays: {
    '26-01-2022': 'Republic Day',
    '04-03-2022': "Bank's Annual closing",
    '15-04-2022': 'Good Friday',
    '05-03-2022': 'Id-Ul-Fitr',
    '08-15-2022': 'Independence Day',
    '10-02-2022': 'Gandhi Jayanti',
    '25-12-2022': 'Christmas',
    }

    Args:
        df (_type_): _description_

    Returns:
        True/False: Returns a boolean value, whether the condition is true or false.
    """
    flag = "Not Detected"
    days = []
    records = []

    try:
        if (
            (df[df["category"] == "NEFT"]["holiday"] != 0).any()
            or (df[df["category"] == "RTGS"]["holiday"] != 0).any()
            or (df[df["category"] == "IMPS"]["holiday"] != 0).any()
        ):
            flag = "Detected"
            days = (
                df[
                    (df["holiday"] != 0)
                    & (
                        (df["category"] == "NEFT")
                        | (df["category"] == "RTGS")
                        | (df["category"] == "IMPS")
                    )
                ]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )
            records = df[
                (df["holiday"] != 0)
                & (
                    (df["category"] == "NEFT")
                    | (df["category"] == "RTGS")
                    | (df["category"] == "IMPS")
                )
            ].loc[
                :,
                [
                    "date",
                    "particulars",
                    "credit",
                    "debit",
                    "balance",
                    "category",
                    "holiday",
                ],
            ]
            return flag, days, records

        else:
            return flag, days, records

    except KeyError:
        return flag, days, records


def suspicious_rtgs_transfer(df, rtgs_low_limit=200000, rtgs_max_limit=1000000):
    """Suspicious RTGS Transfer: RBI has prescribed a minimum transfer limit for RTGS.
        The minimum transaction value from RTGS is Rs 2 Lakh and the maximum transaction value is Rs 10 Lakh.

    Check for suspicious salary transfers that occur on bank holidays.

    Args:
        df (pandas.DataFrame): DataFrame containing the transaction records.

    Returns:
        tuple: A tuple containing a flag indicating detection status, a list of suspicious days,
               and a DataFrame of suspicious salary transfer records.

    """
    flag = "Not Detected"
    days = []
    records = []

    try:
        if (
            np.logical_and(df["category"] == "RTGS", df["credit"] < rtgs_low_limit)
            | np.logical_and(df["category"] == "RTGS", df["credit"] > rtgs_max_limit)
        ).any():
            flag = "Detected"
            days = (
                df[
                    np.logical_and(
                        df["category"] == "RTGS", df["credit"] < rtgs_low_limit
                    )
                    | np.logical_and(
                        df["category"] == "RTGS", df["credit"] > rtgs_max_limit
                    )
                ]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )

            records = df[
                np.logical_and(df["category"] == "RTGS", df["credit"] < rtgs_low_limit)
                | np.logical_and(
                    df["category"] == "RTGS", df["credit"] > rtgs_max_limit
                )
            ].loc[
                :,
                [
                    "date",
                    "particulars",
                    "credit",
                    "balance",
                ],
            ]
            return flag, days, records

        else:
            return flag, days, records

    except KeyError:
        return flag, days, records


def metrics_rules_rbi_violations(df):
    metrics_rbi_violations = {}

    df = get_holidays(df)  # Get holidays
    # df = salary_values(df)

    try:
        flag, days, records = suspicious_atm_withdrawals(df)
        metrics_rbi_violations["Invalid ATM Withdrawal Amount"] = [
            flag,
            days,
            records,
        ]
        # metrics_calculation_violations["infrequent_salary_transfers_record"] = records

    except KeyError:
        metrics_rbi_violations["Invalid ATM Withdrawal Amount"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = suspicious_salary_transfer(df)
        metrics_rbi_violations["Salary received on a Bank Holiday"] = [
            flag,
            days,
            records,
        ]
        # metrics_calculation_violations["infrequent_salary_transfers_record"] = records

    except KeyError:
        metrics_rbi_violations["Salary received on a Bank Holiday"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = transfer_bank_holidays(df)
        metrics_rbi_violations["Cheque/NEFT Credit on Bank Holiday"] = [
            flag,
            days,
            records,
        ]
        # metrics_calculation_violations["infrequent_salary_transfers_record"] = records

    except KeyError:
        metrics_rbi_violations["Cheque/NEFT Credit on Bank Holiday"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = suspicious_rtgs_transfer(df)
        metrics_rbi_violations["RTGS Transfer Below/Above Allowed Limit"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_rbi_violations["RTGS Transfer Below/Above Allowed Limit"] = [
            "Not Detected",
            [],
            [],
        ]

    return metrics_rbi_violations


# ----------------------------------- CALCULATION VIOLATION -----------------------------------


# def infrequent_salary_transfers(df):

#     """
#     Infrequent Salary Transfers
#     Salary transfer when they are not occurring every month

#     Returns:
#         True/False: Returns a boolean value, whether the condition is true or false.
#     """

#     flag = "Not Detected"
#     records = []

#     df["g_month_plus_year"] = (
#         df.date.dt.month_name().str.slice(stop=3) + " " + (df.date.dt.year).astype(str)
#     )
#     temp_df = (
#         df[df.type == "salary"].groupby(["g_month_plus_year", "type"])["credit"].count()
#     )
#     temp_df = temp_df.reset_index()
#     for x in range(temp_df.shape[0]):
#         if temp_df.credit[x] != 1:
#             flag = "Detected"
#             current_month = temp_df.g_month_plus_year
#             detected_dates = df[
#                 (df.g_month_plus_year == current_month) & (df.type == "salary")
#             ].date
#             detected_dates = detected_dates.apply(
#                 lambda x: x.strftime("%d %b %Y")
#             ).to_list()
#             records.append(detected_dates)
#     df["g_month_plus_year"] = pd.to_datetime(df["g_month_plus_year"], format="%b %Y")

#     return flag, records


def infrequent_salary_transfers(df, period=1):
    """Check for infrequent salary transfers in a DataFrame.

    Args:
        df (DataFrame): Input DataFrame containing transaction records.
        period (int): The period between expected salary transfers in months. Default is 1.

    Returns:
        Tuple: A tuple containing the detection flag, days of infrequent transfers, and records of infrequent transfers.

    Raises:
        KeyError: If the required columns are not present in the DataFrame.

    Notes:
        - The function assumes the DataFrame contains the following columns: "type", "credit", "date", "particulars", "balance", "category".
        - The "type" column is used to identify salary transfers.
        - The "credit" column represents the credit amount of each transaction.
        - The "date" column represents the date of each transaction.
        - The "particulars" column contains details of the transaction.
        - The "balance" column represents the balance after each transaction.
        - The "category" column is used to classify the transaction category.

    """

    flag = "Not Detected"
    df_salary_days = df[np.logical_and(df["type"] == "salary", df["credit"] > 0)]

    # Calculate the number of months based on the earliest and latest dates in the DataFrame
    number_of_months = (
        int((df.date.max() - df.date.min()) / np.timedelta64(1, "M")) + 1
    ) * 2

    if df_salary_days.empty:
        # No salary transfers found
        return flag, [], []

    try:
        salary_days = []
        first_salary_day = df[df["type"] == "salary"].date.min()

        # Generate a list of expected salary days based on the period
        for i in range(0, number_of_months, period):
            salary_day = first_salary_day + pd.DateOffset(months=i)
            salary_days.append(salary_day)

        salary_credit_days = pd.DataFrame(salary_days)
        salary_credit_days.columns = ["date"]

        # Check for infrequent salary transfer days
        days = (
            df_salary_days[
                df_salary_days["date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .isin(
                    salary_credit_days["date"].apply(lambda x: x.strftime("%d %b %Y"))
                )
                == False
            ]
            .loc[:, "date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .to_list()
        )

        # Get records of infrequent salary transfers
        records = df_salary_days[
            df_salary_days["date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .isin(salary_credit_days["date"].apply(lambda x: x.strftime("%d %b %Y")))
            == False
        ].loc[:, ["date", "particulars", "credit", "balance", "category"]]

        if records.empty:
            # No infrequent transfers found
            return flag, [], []

    except KeyError:
        # Required columns are not present in the DataFrame
        return flag, [], []

    if days:
        # Infrequent transfers detected
        flag = "Detected"

    return flag, days, records


def negative_eod_balance(df):
    """Check for negative end of day balances in a DataFrame.

    Args:
        df (DataFrame): Input DataFrame containing transaction records.

    Returns:
        Tuple: A tuple containing the detection flag, days with negative balances, and records of transactions with negative balances.

    Raises:
        KeyError: If the required columns are not present in the DataFrame.

    Notes:
        - The function assumes the DataFrame contains the following columns: "balance", "date", "particulars".
        - The "balance" column represents the account balance at the end of each day.
        - The "date" column represents the date of each transaction.
        - The "particulars" column contains details of the transaction.
    """

    flag = "Not Detected"
    days = []
    records = []

    try:
        if (df["balance"] < 0).any():
            # Negative end of day balance detected
            flag = "Detected"

            # Extract days with negative balances
            days = (
                df[df["balance"] < 0]
                .loc[:, "date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .to_list()
            )

            # Extract records of transactions with negative balances
            records = df[df["balance"] < 0].loc[
                :,
                [
                    "date",
                    "particulars",
                    "balance",
                ],
            ]

            return flag, days, records

        else:
            # No negative end of day balances found
            return flag, days, records

    except KeyError:
        # Required columns are not present in the DataFrame
        return flag, days, records


def inconsistent_interest_debits(df, period=1):
    """
    Inconsistent Interest Debits ( Not periodic)
    Interest Debits which are not occurring all months within a narrow date range

    Args:
        df (_type_): _description_
        period (int, optional): _description_. Defaults to 3.
        day: Interest debits within a narrow day range. Defaults to 15.

    """

    flag = "Not Detected"
    days = []
    days_records = []

    df_interest_debit_days = df[
        np.logical_and(df["type"] == "interest", df["debit"] > 0)
    ]
    number_of_months = (
        int((df.date.max() - df.date.min()) / np.timedelta64(1, "M")) + 1
    ) * 2

    if df_interest_debit_days.empty:
        flag = "Not Detected"
        return flag, [], []

    try:
        interest_days = []
        first_interest_day = df[
            np.logical_and(df["type"] == "interest", df["debit"] > 0)
        ].date.min()
        # interest_days.append(first_interest_day)

        for i in range(0, number_of_months, period):
            interest_day = first_interest_day + pd.DateOffset(months=i)
            interest_days.append(interest_day)

        interest_debit_days = pd.DataFrame(interest_days)
        interest_debit_days.columns = ["date"]

        days = (
            df_interest_debit_days[
                df_interest_debit_days["date"]
                .apply(lambda x: x.strftime("%d %b %Y"))
                .isin(
                    interest_debit_days["date"].apply(lambda x: x.strftime("%d %b %Y"))
                )
                == False
            ]
            .loc[:, "date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .to_list()
        )

        days_records = df_interest_debit_days[
            df_interest_debit_days["date"]
            .apply(lambda x: x.strftime("%d %b %Y"))
            .isin(interest_debit_days["date"].apply(lambda x: x.strftime("%d %b %Y")))
            == False
        ].loc[:, ["date", "particulars", "debit"]]

        records = pd.DataFrame(days_records)

    except KeyError:
        return flag, [], []

    if records.empty:
        flag = "Not Detected"
        return flag, [], []

    if days:
        flag = "Detected"
    return flag, days, records



def amount_balance_inconsistency(df):
    """Detects amount-balance inconsistencies in a DataFrame.

    Args:
        df (DataFrame): Input DataFrame containing transaction records.

    Returns:
        Tuple: A tuple containing the detection flag, inconsistent days, and records of amount-balance inconsistencies.

    Raises:
        KeyError: If the required columns are not present in the DataFrame.

    Notes:
        - The function assumes the DataFrame contains the following columns: "credit", "debit", "balance", "date", "particulars".
        - The "credit" column represents the credit amount of each transaction.
        - The "debit" column represents the debit amount of each transaction.
        - The "balance" column represents the balance amount after each transaction.
        - The "date" column represents the date of each transaction.
        - The "particulars" column contains details of the transaction.
        - The function detects inconsistencies where the amount/balance is not consistent with the previous transaction.
    """

    flag = "Not Detected"
    days = []
    records = []

    try:
        df.reset_index(drop=True, inplace=True)

        df_credit = df["credit"].fillna(0)
        df_debit = df["debit"].fillna(0)
        df_balance = df["balance"].fillna(0)

        df["inconsistent_amount"] = (
            (df_balance.shift(1) + df_credit - df_debit - df_balance)
            .fillna(0)
            .astype(int)
        )

        df["transaction"] = np.where(
            df["inconsistent_amount"] != 0, "Inconsistent", "Previous"
        )

        if df["inconsistent_amount"].any() != 0:
            flag = "Detected"

        df["reason"] = np.where(
            df["inconsistent_amount"] > 0, "Excess Balance", "Deficit Balance"
        )
        df.loc[df["inconsistent_amount"] == 0, "reason"] = "No Error"

        if df["inconsistent_amount"].any() != 0:
            flag = "Detected"

        days = (
            df[df["inconsistent_amount"] != 0]
            .date.apply(lambda x: x.strftime("%d %b %Y"))
            .to_list()
        )

        inconsistent_records = df[df["inconsistent_amount"] != 0]
        records = (
            df.loc[inconsistent_records.index - 1, :]
            .append(inconsistent_records)
            .sort_index()
            .loc[
                :, ["transaction", "reason", "date", "particulars", "debit", "credit", "balance", "inconsistent_amount"]
            ]
        )

        records.drop_duplicates(inplace=True)

        if records.empty:
            return flag, days, []

        return flag, days, records

    except KeyError:
        return flag, days, records


def metrics_rules_calculations_violations(df):
    metrics_calculation_violations = {}

    # df = salary_values(df)

    try:
        flag, days, records = infrequent_salary_transfers(df)
        metrics_calculation_violations["Irregular Received Salary"] = [
            flag,
            days,
            records,
        ]
        # metrics_calculation_violations["infrequent_salary_transfers_record"] = records

    except KeyError:
        metrics_calculation_violations["Irregular Received Salary"] = [
            "Not Detected",
            [],
            [],
        ]
        # metrics_calculation_violations["infrequent_salary_transfers_record"] = []

    try:
        flag, days, records = negative_eod_balance(df)
        metrics_calculation_violations["Negative EOD Balance"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_calculation_violations["Negative EOD Balance"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = inconsistent_interest_debits(df)
        metrics_calculation_violations["Irregular Interest Charges"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_calculation_violations["Irregular Interest Charges"] = [
            "Not Detected",
            [],
            [],
        ]

    try:
        flag, days, records = amount_balance_inconsistency(df)
        metrics_calculation_violations["Amount Tallying Inconsistency"] = [
            flag,
            days,
            records,
        ]

    except KeyError:
        metrics_calculation_violations["Amount Tallying Inconsistency"] = [
            "Not Detected",
            [],
            [],
        ]

    return metrics_calculation_violations


# --------------------------------- PARENT FUNCTION ---------------------------------


def metrics_rules_parent_func(df):
    metrics_unlikely_scenarios = metrics_rules_unlikely_scenarios(df)
    metrics_rbi_violations = metrics_rules_rbi_violations(df)
    metrics_calculation_violations = metrics_rules_calculations_violations(df)

    # return (
    #     metrics_unlikely_scenarios,
    #     metrics_calculation_violations,
    #     metrics_rbi_violations,
    # )

    for x in [
        metrics_unlikely_scenarios,
        metrics_calculation_violations,
        metrics_rbi_violations,
    ]:
        for key, value in x.items():
            if value[0] == "Detected":
                x[key].append("rgb(245, 198, 203)")
            else:
                x[key].append("rgb(195, 230, 203)")

            if value[1] == []:
                x[key][1] = ""
            elif (type(value[1]) == list) and (len(value[1]) >= 1):
                x[key][1] = "(" + ", ".join(value[1]) + ")"

    return (
        metrics_unlikely_scenarios,
        metrics_calculation_violations,
        metrics_rbi_violations,
    )


# def metrics_rules_parent_func_with_colors(df):

#     metrics_unlikely_scenarios, metrics_calculation_violations, metrics_rbi_violations = metrics_rules_parent_func(df)
