from babel.numbers import format_currency
from loguru import logger


def to_INR(x):
    #Returns a string
    try:
        return format_currency(x, 'GBP', locale='en_GB')
    except:
        # print('Error in converting currency to country\'s format', flush=True)
        return None #create log

def upi_atm_conflict(df):
    try:
        df.loc[
            (df["particulars"].str.contains("UPI")) & (df["category"] == "ATM"),
            "category",
        ] = "UPI"

        # print("UPI and ATM conflict resolved")
        return df

    except:
        return df

def trim_df_dotdot(df):

    try:

        df.date = df.date.dt.strftime('%d %b %Y')
        df_len = len(df)
        df_sum = round(df.amount.sum(), 2)

        if len(df) > 5:

            df.reset_index(drop=True, inplace=True)
            df.loc[5, ["date", "particulars", "amount"]] = "..."
            df.loc[6, ["date", "particulars", "amount"]] = "..."
            df.loc[7, ["date", "particulars", "amount"]] = "", "Total", df_sum
            df.drop(df.index[8:], inplace=True)
            return df

        else:

            df.reset_index(drop=True, inplace=True)
            df.loc[df_len + 1, ["date", "particulars", "amount"]] = [
                "",
                "Total",
                df_sum,
            ]
            df.sort_values(by="amount", ascending=True, inplace=True)

            return df

    except:
        logger.debug('Could not trim dataframe for report')
        return df
