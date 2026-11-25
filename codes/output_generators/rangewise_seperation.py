import numpy as np
import pandas as pd
import metrics.metrics_rules_v2 as metrics_rules_v2


def fraud_json_analysis(df):
    try:
        all_metrics = metrics_rules_v2.metrics_rules_parent_func(df)

        fraud_json = {}
        for name, data in all_metrics.items():
            if data[0] == 'Detected':
                df_fraud = data[2]
                df_fraud["date"] = df_fraud["date"].dt.strftime("%d %b %Y")
                json_df_fraud = df_fraud.to_dict(orient='records')
                fraud_json[name] = json_df_fraud

        if not fraud_json:
            fraud_json['message'] = "This statement period does not contain any anomalies"

        # logger.info("Fraud analysis JSON generated successfully")
        return fraud_json
    except Exception as e:
        # logger.error(f"Error generating fraud JSON analysis: {str(e)}")
        return {}

def calculate_basic_info(df, basic_info, od_limit):
    """
    Shared logic to calculate basic info for a given period.
    """
    info = basic_info.copy()
    df = df.copy()

    info["Total Credits"] = round(df.credit.sum(), 2)
    info["Total Debits"] = round(df.debit.sum(), 2)

    # Opening Balance
    if np.isnan(df.debit.iloc[0]):
        info["Opening Balance"] = round(df.balance.iloc[0] - df.credit.iloc[0], 2)
    elif np.isnan(df.credit.iloc[0]):
        info["Opening Balance"] = round(df.balance.iloc[0] + df.debit.iloc[0], 2)

    info["Closing Balance"] = df.balance.iloc[-1]

    info["Statement Start"] = df.date.iloc[0]
    info["Statement End"] = df.date.iloc[-1]
    info["Overdraft Limit"] = od_limit

    return info


def process_monthwise(df, basic_info, od_limit):
    """
    Handles month splitting and JSON structuring.
    """
    df["month_and_year"] = df.date.dt.strftime("%b %Y")
    json_output = {}

    for month_year_str, month_data in df.groupby("month_and_year", sort=False):
        output_df = month_data.copy()
        fraud_analysis = fraud_json_analysis(output_df)
        output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")

        info = calculate_basic_info(output_df, basic_info, od_limit)
        json_output[month_year_str] = {
            "transactions": output_df.to_dict(orient='records'),
            "basic_info": info,
            "fraud_analysis": fraud_analysis
        }

    return json_output


def process_single_period(df, basic_info, od_limit, start_date, end_date):
    """
    Handles a single range (≤45 days).
    """
    output_df = df[(df.date >= start_date) & (df.date <= end_date)].copy()
    fraud_analysis = fraud_json_analysis(output_df)
    output_df["date"] = output_df["date"].dt.strftime("%d %b %Y")

    info = calculate_basic_info(output_df, basic_info, od_limit)
    end_month_year = end_date.strftime("%b %Y")

    return {
        end_month_year: {
            "transactions": output_df.to_dict(orient="records"),
            "basic_info": info,
            "fraud_analysis": fraud_analysis
        }
    }


def non_true_transactions_json_analysis_rangewise(df_non_true_txns, basic_info, date_ranges):
    df = df_non_true_txns.copy()
    result = {}

    # Case 1: No date_ranges (auto detect full period)
    if not date_ranges:
        print("No date ranges found")

        # start = df.date.min().date()
        start = pd.to_datetime(df.date.min())
        # end = df.date.max().date()
        end = pd.to_datetime(df.date.max())
        days_diff = (end - start).days
        print(f"Calculated statement period: {days_diff} days")
        print("overdraft limit ",basic_info["Overdraft Limit"])

        if days_diff <= 45:
            print("Calling single period function")
            return process_single_period(df, basic_info, basic_info["Overdraft Limit"], start, end)
        else:
            print("Calling monthwise function")
            return process_monthwise(df, basic_info, basic_info["Overdraft Limit"])

    # Case 2: With date_ranges (range-wise processing)
    print("Date ranges found")
    try:
        for period, od_limit in date_ranges.items():
            temp = period.replace("From", "").strip()
            start_date, end_date = [pd.to_datetime(x.strip()) for x in temp.split("to")]
            print(f"Start date: {start_date}")
            print(f"End date: {end_date}")

            days_diff = (end_date - start_date).days
            print(f"Calculated statement period: {days_diff} days")

            if days_diff <= 45:
                print("Calling single period function")
                result.update(process_single_period(df, basic_info, od_limit, start_date, end_date))
            else:
                print("Calling monthwise function")
                filtered_df = df[(df.date >= start_date) & (df.date <= end_date)]
                result.update(process_monthwise(filtered_df, basic_info, od_limit))
    except Exception as e:
        print(f"Error in spliting df rangewise: {e}")
        # start = df.date.min().date()
        # end = df.date.max().date()
        start = pd.to_datetime(df.date.min())
        end = pd.to_datetime(df.date.max())
        days_diff = (end - start).days
        print(f"Calculated statement period: {days_diff} days")

        if days_diff <= 45:
            print("Calling single period function")
            return process_single_period(df, basic_info, 0.0, start, end)
        else:
            print("Calling monthwise function")
            return process_monthwise(df, basic_info, 0.0)

    return result
