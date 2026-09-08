import base64
import calendar
import glob
import openpyxl
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
from plotly.subplots import make_subplots
import pandas as pd
import seaborn as sns
import time
from datetime import datetime
from dateutil import relativedelta
from metrics.forecast import forecast_main
from openpyxl.chart import BarChart, Series, Reference
from openpyxl.drawing.image import Image
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side
import plotly.graph_objects as go
from rapidfuzz import fuzz
import re
import shutil
from scipy.stats import gaussian_kde
import metrics.ai_summary as ai_summary
import data_standardization.analyzer_v7 as analyzer_v7
import metrics.bse_openai as bse_openai
import metrics.metrics_account_summary as metrics_account_summary
import metrics.metrics_inflow_outflow as metrics_inflow_outflow
import metrics.metrics_overview as metrics_overview
import metrics.metrics_recurring_inflow_outflow as metrics_recurring_inflow_outflow
import metrics.metrics_rules as metrics_rules
from utils.paths import EXCEL_TEMPLATE_PATH


def insert_images_to_forecast_sheet(
    workbook, sheet_name, image_folder, image_names, row_offset=1
):

    """
        Inserts images from the specified 'image_folder' into the 'workbook' sheet with the given 'sheet_name'.
        
        Parameters:
            workbook (openpyxl.Workbook): The workbook where the images will be inserted.
            sheet_name (str): The name of the sheet in the workbook.
            image_folder (str): The folder containing the images to be inserted.
            image_names (list): A list of image file names to be inserted.
            row_offset (int, optional): The starting row index for inserting images. Defaults to 1.
            
        Note:
            - Images are inserted one below the other, starting from the specified row_offset.
            - The 'image_folder' should contain the images to be inserted.
            - 'image_names' should be a list of file names in the 'image_folder'.
            - Adjust 'row_offset' if necessary based on the image heights to prevent overlap.

        Example:
            insert_images_to_forecast_sheet(
                workbook,
                "Sheet1",
                "/path/to/image_folder",
                ["image1.png", "image2.jpg"],
                row_offset=3
            )
        """

    sheet = workbook[sheet_name]

    # Start adding images from the given row offset
    for idx, image_name in enumerate(image_names):
        image_path = os.path.join(image_folder, image_name)
        position = (row_offset, 1)

        img = Image(image_path)
        sheet.add_image(img, anchor=sheet.cell(*position).coordinate)

        # Update row_offset based on the height of the image, you may need to adjust this value
        row_offset += int(img.height / 17.5)


def delete_images_from_folder(folder_path):
    # Get a list of all the .png files in the folder
    files = glob.glob(os.path.join(folder_path, "*.png")) + glob.glob(os.path.join(folder_path, "*.svg"))

    # Delete each file
    for file in files:
        os.remove(file)

    # Remove the folder after deleting files
    os.rmdir(folder_path)



def get_statement_duration(statement_start: str, statement_end: str) -> str:
    start_date = pd.to_datetime(statement_start)
    end_date = pd.to_datetime(statement_end)
    ymd = relativedelta.relativedelta(end_date, start_date)

    statement_duration = ""
    if ymd.years:
        statement_duration += str(ymd.years) + " years, "
    if ymd.months:
        statement_duration += str(ymd.months) + " months, "
    statement_duration += str(ymd.days) + " days"

    return statement_duration
    
# def get_non_true_transactions(df, non_true_txn_keywords):
#     df_sheet = df.copy()
#     df_sheet = df_sheet[["date", "particulars", "debit", "credit", "balance"]]
#     df_sheet[["matched_company", "similarity_score"]] = df_sheet["particulars"].apply(lambda x: pd.Series(find_similar_particulars(x, non_true_txn_keywords)))
#     df_filtered = df_sheet[df_sheet["matched_company"].notna()]
#     df_filtered = df_filtered[df_filtered['credit'].notna()]   
#     return df_filtered

def account_summary_excel(
    df, df_non_true_txns, result, sheet, recur_deb, recur_cred
):
    if not result.get('analyzeResult', ''):
        bse_extracted_fields = {}
        bse_extracted_fields["accountholder_name"] = result['report']['items'][0]['accounts'][0]['name']
        bse_extracted_fields["account_number"] = result['report']['items'][0]['accounts'][0]['mask']
        bse_extracted_fields["bank_name"] = result['report']['items'][0]['institution_name']
        bse_extracted_fields["customer_address"] = result['report']['items'][0]['institution_name']
        start_date = df.date.min().date().strftime(format="%d %b %Y")
        end_date = df.date.max().date().strftime(format="%d %b %Y")
        bse_extracted_fields["statement_period"] = f"From {start_date} to {end_date}"
        personal_info = bse_extracted_fields
    else:
        personal_info = bse_openai.bse_extract_all(df, result)
    statement_start, statement_end = (
        personal_info["statement_period"].replace("From", "").split("to")
    )
    statement_duration = get_statement_duration(statement_start, statement_end)

    sheet["b4"].value = personal_info["accountholder_name"]
    sheet["b5"].value = personal_info["account_number"]
    sheet["b6"].value = (
        personal_info["bank_name"].upper()
        if type(personal_info["bank_name"]) == str
        else None
    )
    sheet["b7"].value = statement_start
    sheet["b8"].value = statement_end
    sheet["b9"].value = statement_duration

    summary_metrics = metrics_account_summary.get_account_summary_full(
        df, for_excel=True
    )

    sheet["b12"].value = summary_metrics["opening_balance"]
    sheet["b13"].value = summary_metrics["closing_balance"]
    sheet["b14"].value = summary_metrics["avg_balance"]
    sheet["b15"].value = summary_metrics["overall_debits"]
    sheet["b16"].value = summary_metrics["debit_count"]
    sheet["b17"].value = summary_metrics["overall_credits"]
    sheet["b18"].value = summary_metrics["credit_count"]

    _, _, metrics_overview_amount, _ = metrics_overview.get_metrics_for_overview(df)

    sheet["b19"].value = metrics_overview_amount["deb_cred_amt_ratio"]

    sheet["b20"].value = recur_deb
    sheet["b21"].value = recur_cred

    total_non_true_txns = df_non_true_txns.credit.sum()
    total_non_true_cnt = df_non_true_txns.credit.count()

    sheet["b22"].value = total_non_true_txns
    sheet["b23"].value = total_non_true_cnt

    return summary_metrics, statement_start, statement_end


def configure_cell_styles(wb):
    # Configuring style for header cells
    header_font = Font(name="Calibri", bold=True)
    header_side = Side(border_style="thin")
    header_border = Border(
        left=header_side, right=header_side, top=header_side, bottom=header_side
    )
    header_alignment = Alignment(horizontal="center")
    header_fill = PatternFill(fgColor="D9EAD3", fill_type="solid")

    header = NamedStyle(name="header_style")
    header.font = header_font
    header.border = header_border
    header.alignment = header_alignment
    header.fill = header_fill

    wb.add_named_style(header)

    # Configuring style for non-header cells
    cell_font = Font(name="Calibri")
    cell_side = Side(border_style="thin")
    cell_border = Border(left=cell_side, right=cell_side)
    cell_fill = PatternFill(fgColor="FFF2CC", fill_type="solid")

    cell = NamedStyle(name="cell_style")
    cell.font = cell_font
    cell.border = cell_border
    cell.fill = cell_fill

    wb.add_named_style(cell)


def add_df_to_excel(sheet, df, start_row=None, start_col="A"):
    """
    df should have only those columns which are to be added to sheet.
    start_row is the no. of row to start from.
        If start_row is None:
            starts from the second row after max_row
    start_col is the no. of columnn to start from filling from
    """

    if start_row is None:
        start_row = sheet.max_row + 2
    start_col = column_index_from_string(start_col)

    df = df.rename(columns={"excel_amt": "Amount"})
    df.columns = df.columns.str.title()
    df.loc[-1] = df.columns
    df = df.sort_index()
    col_names_with_num_format = (
        "Debit",
        "Credit",
        "Amount",
        "Balance",
        "Open",
        "Close",
        "Total",
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    )

    calibri_font = Font(name="Calibri")

    for col_no, col_name in enumerate(df.columns):
        for row_no, cell_value in enumerate(df[col_name].tolist()):
            selected_cell = sheet.cell(
                row=row_no + start_row, column=col_no + start_col
            )
            selected_cell.value = cell_value
            selected_cell.font = calibri_font  # Apply Calibri font
            selected_cell.style = "header_style" if row_no == 0 else "cell_style"
            if row_no == df.shape[0] - 1:
                last_cell_side = Side(border_style="thin")
                selected_cell.border = Border(
                    left=last_cell_side, right=last_cell_side, bottom=last_cell_side
                )
            selected_cell.number_format = (
                "#,##0.00;(#,##0.00)"
                if col_name.translate(str.maketrans("", "", " 1234567890"))
                in col_names_with_num_format
                else "dd-mm-yyyy" if col_name == "Date" else "General"
            )
    for col_no in range(len(df.columns)):
        max_cell_len = df.iloc[:, col_no].astype(str).str.len().max()
        sheet.column_dimensions[get_column_letter(col_no + start_col)].width = (
            max_cell_len * 1.23
        )


def add_stacked_bar_chart_to_excel(
    sheet, cell_location, bottom_row_no, top_row_no, chart_name
):
    """
    Code will ignore the column last column('Total') while plotting
    chart_name is a title of the chart
    """

    # Create a clustered bar chart
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = chart_name

    # Plot the first row of data on the chart as the first series
    data1 = Reference(
        sheet,
        min_col=1,
        min_row=bottom_row_no,
        max_col=sheet.max_column - 1,
        max_row=bottom_row_no,
    )
    series1 = Series(data1, title_from_data=True)
    chart.series.append(series1)

    # Plot the second row of data on the chart as the second series
    data2 = Reference(
        sheet,
        min_col=1,
        min_row=top_row_no,
        max_col=sheet.max_column - 1,
        max_row=top_row_no,
    )
    series2 = Series(data2, title_from_data=True)
    chart.series.append(series2)

    # Set the categories for the chart
    cats = Reference(sheet, min_col=2, min_row=1, max_col=sheet.max_column - 1)
    chart.set_categories(cats)
    chart.grouping = "stacked"
    chart.overlap = 100
    # add chart to worksheet
    sheet.add_chart(chart, cell_location)


def add_bar_chart_to_excel(sheet, cell_location, row_no, chart_name):
    # Plotting the data
    # Create a new bar chart
    chart = BarChart()
    chart.type = "col"
    chart.title = chart_name
    chart.style = 10

    # Plot the data on the chart
    data = Reference(
        sheet, min_col=2, min_row=row_no, max_col=sheet.max_column - 1, max_row=row_no
    )
    series = Series(data, title_from_data=False)
    chart.append(series)

    # Set the categories for the chart
    cats = Reference(sheet, min_col=2, min_row=1, max_col=sheet.max_column - 1)
    chart.set_categories(cats)
    chart.x_axis.bottom = 500
    # add chart to worksheet
    sheet.add_chart(chart, cell_location)


def transactions(df, sheet):
    df_sheet = df.copy()
    df_sheet["type"] = df_sheet["type"].str.title()
    df_sheet = df_sheet[
        ["date", "particulars", "debit", "credit", "category", "type", "balance"]
    ]
    add_df_to_excel(sheet, df_sheet, 2)

def normalize_text(text):
    return re.sub(r'[^\w\s]', '', text.lower().strip()) if text else ""

# Prepare company names DataFrame with normalized versions
def prepare_normalized_companies(company_names):
    return pd.DataFrame({
        "original": company_names,
        "normalized": [normalize_text(name) for name in company_names]
    })

# Find the best match for a single transaction's 'particulars'
def find_similar_particulars(particular, normalized_companies_df, threshold=35):
    norm_particular = normalize_text(particular)
    if not norm_particular:
        return (None, None)

    def compute_score(row):
        token_score = fuzz.token_set_ratio(norm_particular, row['normalized'])
        partial_score = fuzz.partial_ratio(norm_particular, row['normalized'])
        ratio_score = fuzz.ratio(norm_particular, row['normalized'])
        base_score = (token_score * 0.3) + (partial_score * 0.3) + (ratio_score * 0.4)

        # Define stop words to ignore
        stop_words = {'a', 'an', 'the', 'of', 'in', 'at', 'to', 'for', 'and', 'or', 'but', 'is', 'are', 'was', 'were'}
        
        # Get meaningful common words (excluding stop words)
        particular_words = set(norm_particular.split()) - stop_words
        company_words = set(row['normalized'].split()) - stop_words
        meaningful_common_words = particular_words & company_words

        # Apply common words penalty
        if len(meaningful_common_words) < 1:
            base_score *= 0.5
            
        return base_score
    
    # Print scores for each keyword against this particular
    # print(f"\nMatching '{particular}' against keywords:")
    # for idx, row in normalized_companies_df.iterrows():
    #     score = compute_score(row)
    #     print(f"  '{row['original']}' -> Score: {score:.2f}")

    scores = normalized_companies_df['normalized'].apply(lambda norm: compute_score({'normalized': norm}))
    best_idx = scores.idxmax()
    best_score = scores[best_idx]
    best_match = normalized_companies_df.at[best_idx, 'original']

    # # Penalize if no common words
    # common_words = set(norm_particular.split()) & set(normalize_text(best_match).split())
    # if len(common_words) < 1:
    #     best_score *= 0.5

    return (best_match, round(best_score, 2)) if best_score >= threshold else (None, None)

def non_true_transactions(df_non_true_txns, sheet):
    add_df_to_excel(sheet, df_non_true_txns, 2)

# Main function to detect non-true transactions
def get_non_true_transactions(df, non_true_txn_keywords):
    df_sheet = df[["date", "particulars", "debit", "credit", "balance"]].copy()

    # Create empty columns for all rows
    df_sheet["matched_company"] = None
    df_sheet["similarity_score"] = None
    df_sheet["is_matched"] = False
    if not non_true_txn_keywords:
        return df_sheet

    normalized_companies_df = prepare_normalized_companies(non_true_txn_keywords)
    
    def matcher(particular):
        return find_similar_particulars(particular, normalized_companies_df)
    
    # Get mask for rows where credit is not null
    credit_not_null_mask = df_sheet["credit"].notna()
    
    # Apply matcher only to rows where credit is not null
    if credit_not_null_mask.any():  # Only proceed if there are rows with credit not null
        matches = df_sheet.loc[credit_not_null_mask, "particulars"].apply(
            lambda x: pd.Series(matcher(x))
        )
        matches.columns = ["matched_company", "similarity_score"]
        
        # Fill the matched results only for rows where credit is not null
        df_sheet.loc[credit_not_null_mask, ["matched_company", "similarity_score"]] = matches.values
        df_sheet.loc[credit_not_null_mask, "is_matched"] = matches["matched_company"].notna()
    return df_sheet

def get_mca_transactions(df,MCA_LIST):
    df_sheet = df[["date", "particulars", "debit", "credit", "balance"]].copy()
    normalized_mca_companies_df = prepare_normalized_companies(MCA_LIST)

    def matcher(particular):
        return find_similar_particulars(particular, normalized_mca_companies_df)

    matches = df_sheet["particulars"].apply(lambda x: pd.Series(matcher(x)))
    matches.columns = ["matched_company", "similarity_score"]

    df_sheet = pd.concat([df_sheet, matches], axis=1)
    df_filtered = df_sheet[df_sheet["matched_company"].notna()]
    return df_filtered

def monthly_keyword_count_sum(df, keyword, deb_or_cred):
    # Helper function for monthly_analysis. Groups by count and sum, and returns debit and credit values from that group

    keyword_df = df[df.type == keyword]
    count_df = keyword_df.groupby("g_month_plus_year").count()
    sum_df = keyword_df.groupby("g_month_plus_year").sum()

    if deb_or_cred == "both":
        return count_df.credit, count_df.debit, sum_df.credit, sum_df.debit
    else:
        return count_df[deb_or_cred], sum_df[deb_or_cred]


def monthly_analysis(df, sheet):
    # BALANCE METRICS
    first_df = df.groupby("g_month_plus_year").first()
    opening_bal = first_df.balance - first_df.excel_amt
    closing_bal = df.groupby("g_month_plus_year").last().balance
    monthly_pct_change = ((closing_bal - opening_bal) / opening_bal) * 100

    # Creating daily EOD df, to compute average balance (avg of all EOD balances in a month) and more
    eod_df = df.groupby("date").last()
    eod_df = eod_df[["balance", "g_month_plus_year"]]
    min_max_daterange = pd.date_range(eod_df.index[0], eod_df.index[-1], freq="D")
    eod_df = eod_df.reindex(min_max_daterange, method="ffill")

    lowest_bal = eod_df.groupby("g_month_plus_year").min().balance
    highest_bal = eod_df.groupby("g_month_plus_year").max().balance
    avg_bal = eod_df.groupby("g_month_plus_year").mean().balance
    firstday_eod_bal = eod_df.groupby("g_month_plus_year").first().balance
    lastday_eod_bal = eod_df.groupby("g_month_plus_year").last().balance
    median_eod_bal = eod_df.groupby("g_month_plus_year").median().balance

    # TRANSACTION METRICS
    count_df = df.groupby("g_month_plus_year").count()
    sum_df = df.groupby("g_month_plus_year").sum()

    no_of_deb_tran = count_df.debit
    no_of_cred_tran = count_df.credit
    total_amt_deb = sum_df.debit
    total_amt_cred = sum_df.credit
    deb_cred_ratio = total_amt_deb / total_amt_cred
    positivity = sum_df.day * np.nan  # dummy value, gets filled at the end of function
    highest_deb = df.groupby("g_month_plus_year").debit.max()
    highest_cred = df.groupby("g_month_plus_year").credit.max()

    # KEYWORD METRICS
    (
        cash_deposit_count,
        cash_withdrawal_count,
        cash_deposit_sum,
        cash_withdrawal_sum,
    ) = monthly_keyword_count_sum(df, "cash", "both")
    (
        chq_deposit_count,
        chq_withdrawal_count,
        chq_deposit_sum,
        chq_withdrawal_sum,
    ) = monthly_keyword_count_sum(df, "cheque", "both")
    bounce_count, bounce_amt = monthly_keyword_count_sum(df, "bounce", "debit")
    salary_count, salary_amt = monthly_keyword_count_sum(df, "salary", "debit")
    _, cc_tran_sum = monthly_keyword_count_sum(df, "cc", "debit")
    loan_count, loan_amt = monthly_keyword_count_sum(df, "loan", "debit")
    ecs_count, ecs_amt = monthly_keyword_count_sum(df, "ecs", "debit")
    returns_count, returns_amt = monthly_keyword_count_sum(df, "return", "credit")
    chgs_count, chgs_amt = monthly_keyword_count_sum(df, "charges", "debit")
    penalty_count, penalty_amt = monthly_keyword_count_sum(df, "penalty", "debit")

    # ADDING TO DATAFRAME (that gets added to excel sheet)
    temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
    temp_df = temp_df.append(
        [
            opening_bal,
            closing_bal,
            monthly_pct_change,
            lowest_bal,
            highest_bal,
            avg_bal,
            firstday_eod_bal,
            lastday_eod_bal,
            median_eod_bal,
        ]
    )
    temp_df = temp_df.append(
        [
            no_of_deb_tran,
            no_of_cred_tran,
            total_amt_deb,
            total_amt_cred,
            deb_cred_ratio,
            positivity,
            highest_deb,
            highest_cred,
        ]
    )
    temp_df = temp_df.append(
        [
            cash_deposit_count,
            cash_withdrawal_count,
            cash_deposit_sum,
            cash_withdrawal_sum,
            chq_deposit_count,
            chq_withdrawal_count,
            chq_deposit_sum,
            chq_withdrawal_sum,
            bounce_count,
            bounce_amt,
            salary_count,
            salary_amt,
            cc_tran_sum,
            loan_count,
            loan_amt,
            ecs_count,
            ecs_amt,
            returns_count,
            returns_amt,
            chgs_count,
            chgs_amt,
            penalty_count,
            penalty_amt,
        ]
    )
    temp_df = temp_df.reset_index(drop=True)
    temp_df.columns = temp_df.columns.strftime("%b %Y")
    temp_df["Total"] = temp_df.iloc[:, :].sum(axis=1)
    temp_df.loc[14] = (temp_df.loc[12] > temp_df.loc[11]).replace(
        {True: "Yes", False: "No"}
    )  # Positivity
    temp_df = temp_df.fillna(0)
    add_df_to_excel(sheet, temp_df, 1, start_col="B")
    # plotting the graphs
    add_bar_chart_to_excel(sheet, "C43", row_no=7, chart_name="Monthly Average Balance")
    add_stacked_bar_chart_to_excel(
        sheet,
        "A60",
        bottom_row_no=11,
        top_row_no=12,
        chart_name="Count of Transactions",
    )
    add_stacked_bar_chart_to_excel(
        sheet,
        "E60",
        bottom_row_no=13,
        top_row_no=14,
        chart_name="Amount of Transactions",
    )


def daily_balances(df, sheet):
    """
    Process a DataFrame containing daily balance data and populate an Excel sheet with the data in a specific format.
    
    Parameters:
    df (pd.DataFrame): A DataFrame containing daily balance data. Must have a 'date' column with datetime objects and a 'balance' column.
    sheet (openpyxl worksheet object): The Excel sheet in which the processed data will be written.
    
    The function performs the following tasks:
    1. Groups the DataFrame by the 'date' and takes the last entry for each date.
    2. Reindexes the DataFrame to include all dates in the min-max date range.
    3. Calculates the 'open' and 'close' balances for each date.
    4. Groups the data by month and year and inserts it into the Excel sheet in the desired format.
    
    The resulting Excel sheet will have columns for 'date', 'open', and 'close' balances, grouped by month and year.
    """

    df = df.groupby("date").last()
    df = df[["balance"]]
    min_max_daterange = pd.date_range(df.index[0], df.index[-1], freq="D")
    df = df.reindex(min_max_daterange, method="ffill")
    df = df.reset_index().rename(columns={"index": "date"})

    # df['balance'] currently holds the correct closing balance for each day
    df["open"] = df.balance.shift(1) # Opening balance is the previous day's closing balance
    df["close"] = df.balance      # Closing balance IS the balance for the current day

    df["month_and_year"] = (
        df.date.dt.month_name().str.slice(stop=3) + " " + df.date.dt.year.astype(str)
    )

    for idx, x in enumerate(df.month_and_year.unique()):
        month_start_col = (
            idx + 1
        ) * 3 + 1  # Add 1 to accommodate an additional column for date
        month_end_col = (
            month_start_col + 2
        )  # Add 2 to accommodate an additional column for date

        # Merge month header cells and set the value
        sheet.merge_cells(
            start_row=1,
            start_column=month_start_col,
            end_row=1,
            end_column=month_end_col,
        )
        current_cell = sheet.cell(row=1, column=month_start_col)
        current_cell.value = x
        current_cell.style = "header_style"

        # Get the relevant subset of the dataframe for the current month and year
        x_month_df = df[df.month_and_year == x][["date", "open", "close"]]

        # Extend the date range to include the start of the first month and the end of the last month
        min_date = x_month_df["date"].min()
        max_date = x_month_df["date"].max()
        last_day = calendar.monthrange(max_date.year, max_date.month)[1]
        extended_date_range = pd.date_range(
            min_date.replace(day=1), max_date.replace(day=last_day), freq="D"
        )

        # Merge the extended date range with the subset's date column
        merged_df = pd.merge(
            extended_date_range.to_frame(name="date"), x_month_df, on="date", how="left"
        )

        # Fill missing values with empty strings
        merged_df.fillna("", inplace=True)

        # Reorder the columns to match the desired output
        merged_df = merged_df[["date", "open", "close"]]

        # Convert dates to the desired format
        merged_df["date"] = merged_df["date"].dt.strftime("%d-%m-%Y")

        col_letter = get_column_letter(month_start_col)
        add_df_to_excel(sheet, merged_df, 2, col_letter)


def transaction_summary(df, sheet):  # overview graphs
    count_df = df.groupby("g_month_plus_year").count()
    sum_df = df.groupby("g_month_plus_year").sum()
    highest_cred = df.groupby("g_month_plus_year")["credit"].max()
    highest_deb = df.groupby("g_month_plus_year")["debit"].max()

    temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
    temp_df = temp_df.append(
        [
            count_df.debit,
            sum_df.debit,
            count_df.credit,
            sum_df.credit,
            highest_deb,
            highest_cred,
        ]
    )
    temp_df = temp_df.reset_index(drop=True)

    temp_df.columns = temp_df.columns.strftime("%b %Y")
    temp_df["Total"] = temp_df.iloc[:, :].sum(axis=1)
    temp_df.loc[6] = temp_df.loc[1] / temp_df.loc[3]
    temp_df.loc[7] = temp_df.apply(lambda x: "Yes" if x.loc[3] > x.loc[1] else "No")

    add_df_to_excel(sheet, temp_df, 1, start_col="B")
    # plotting the graphs
    add_stacked_bar_chart_to_excel(
        sheet, "A11", bottom_row_no=2, top_row_no=4, chart_name="Count of Transactions"
    )
    add_stacked_bar_chart_to_excel(
        sheet, "G11", bottom_row_no=3, top_row_no=5, chart_name="Amount of Transactions"
    )


def plot_transaction_summary(df, req_id):
    """
    Generate and save multiple visualizations related to monthly debit and credit transactions.

    Parameters:
    -----------
    df : DataFrame
        Input data frame containing transaction details. Should contain columns 'g_month_plus_year', 'debit', and 'credit'.

    Returns:
    --------
    List[str]
        List containing the filenames of saved graphs.

    Notes:
    ------
    1. Generates a stacked bar graph comparing monthly total debits and credits.
    2. Plots line graphs for monthly debit and credit totals.
    3. Generates a pie chart showing the credit-to-debit ratio.

    Raises:
    -------
    Exception: 
        If any error occurs during plotting.

    Examples:
    ---------
    >>> plot_transaction_summary(df)
    ['transaction_summary_monthly_debit_credit_comparison.png', 'transaction_summary_total_debit_credit.png', 'transaction_summary_credit_debit_ratio.png']
    """
    try:
        image_transaction_summary_names = []
        if not os.path.exists(f"graph_images_{req_id}"):
            os.makedirs(f"graph_images_{req_id}")
        count_df = df.groupby("g_month_plus_year").count()
        sum_df = df.groupby("g_month_plus_year").sum()
        highest_cred = df.groupby("g_month_plus_year")["credit"].max()
        highest_deb = df.groupby("g_month_plus_year")["debit"].max()

        temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
        temp_df = temp_df.append(
            [
            count_df.debit,
            sum_df.debit,
            count_df.credit,
            sum_df.credit,
            highest_deb,
            highest_cred,
            ]
        )
        temp_df = temp_df.reset_index(drop=True)

        temp_df.columns = temp_df.columns.strftime("%b %Y")
        temp_df["Total"] = temp_df.iloc[:, :].sum(axis=1)
        temp_df.loc[6] = temp_df.loc[1] / temp_df.loc[3]
        temp_df.loc[7] = temp_df.apply(lambda x: "Yes" if x.loc[3] > x.loc[1] else "No")

        months = temp_df.columns[:-1]
        directory = f"graph_images_{req_id}"

        # plt.figure(figsize=[12, 8], dpi=80)
        go.Figure().update_layout(width=960,height= 640)


        # Stacked Bar Graph
        fig= go.Figure()
        bar_width = 0.35
        index = np.arange(len(months))
        # colors = cm.get_cmap("tab10")
        # random_colors = [colors(random.random()) for _ in range(2)]
        # bars_debit = plt.bar(
        #     index,
        #     temp_df.iloc[1, :-1],
        #     bar_width,
        #     label="Total Debit",
        #     color=random_colors[0],
        #     edgecolor="black",
        #     alpha=0.8,
        # )


        bars_debit=fig.add_trace(go.Bar(
            x= index,
            y= temp_df.iloc[1, :-1],
            width=bar_width,
            name="Total Debit",
            marker_color="indianred",
            marker_line_color="blue",
            marker_line_width=1,
            opacity=0.8,
        )) 
        # bars_credit = plt.bar(
        #     index + bar_width,
        #     temp_df.iloc[3, :-1],
        #     bar_width,
        #     label="Total Credit",
        #     color=random_colors[1],
        #     edgecolor="black",
        #     alpha=0.8,
        # )

        bars_credit= fig.add_trace(go.Bar(
            x= index + bar_width,
            y= temp_df.iloc[3, :-1],
            width=bar_width,
            name="Total Credit",
            marker_color="seagreen",
            marker_line_color="blue",
            marker_line_width=1,
            opacity=0.8,
        ))
        fig.update_layout(
            # xaxis_title="Month",
            # yaxis_title= "Amount",
            title_text= "Comparison of Monthly Debit and Credit Transactions",
            title_x=0.5,
            title_y=0.9,
            xaxis=dict(
            title= dict(text= "Month"),
            tickmode='array',
            tickvals=index + bar_width / 2,
            ticktext=months,
            tickangle=45,
            ),
            yaxis= dict(title= dict(text= "Amount")),
        )

        def add_annotations(fig, bars):
            data = fig.data[-1]  # Get the last added trace
            for i, y in enumerate(data.y):
                fig.add_annotation(
                    x=data.x[i],
                    y=y + 50,
                    text=str(int(y)),
                    showarrow=False,
                    font=dict(size=12),
                    align="center",
                    xanchor="center",
                    yanchor="bottom"
                )

        add_annotations(fig, bars_debit)
        add_annotations(fig, bars_credit)
        fig.update_layout(
            barmode='group',
            bargap=0.15,
            bargroupgap=0.1,
            yaxis=dict(title='Amount'),
            xaxis=dict(title='Month', tickmode='array', tickvals=index + bar_width / 2, ticktext=months, tickangle=45),
            legend=dict(font=dict(size=10)),
            title=dict(text="Comparison of Monthly Debit and Credit Transactions", x=0.5, xanchor='center')
        )
        fig.write_image(f"{directory}/transaction_summary_monthly_debit_credit_comparison.png")
        image_transaction_summary_names.append("transaction_summary_monthly_debit_credit_comparison.png")

        # Plot for Total Debit
        # plt.figure(figsize=(12, 8))
        # plt.subplot(2, 1, 1)
        # plt.plot(
        #     months,
        #     temp_df.iloc[1, :-1],
        #     "g-",
        #     lw=2.5,
        #     marker="o",
        #     markersize=8,
        #     label="Total Debit",
        # )
        # plt.title("Monthly Debit Transactions", fontsize=16, fontweight="bold")
        # plt.xlabel("Month", fontsize=14)
        # plt.ylabel("Amount", fontsize=14)
        # plt.xticks(rotation=45, fontsize=12)
        # plt.yticks(fontsize=12)
        # plt.legend(fontsize=12)
        # plt.grid(True, linestyle="--", alpha=0.5)

        fig= make_subplots(rows=2,cols=1)
        fig.add_trace(go.Scatter(
            x= months,
            y= temp_df.iloc[1, :-1],
            mode= "lines+markers",
            name="Total Debit",
            line= dict(
                color= "green",
                width= 2.5
            ),
            marker= dict(
                symbol= "circle",
                size= 8,
                color= "firebrick"
            )
         ))

        fig.update_layout(
            title=dict(
                text='Monthly Debit Transactions',
                x=0.5,
                xanchor='center',
                font=dict(size=16)
            ),
            xaxis_title=dict(text='Month', font=dict(size=14)),
            yaxis_title=dict(text='Amount', font=dict(size=14)),
            showlegend=True,
            width=800,
            height=500
        )

        # Plot for Total Credit
        # plt.subplot(2, 1, 2)
        fig= make_subplots(rows=2,cols=1)
        # plt.plot(
        #     months,
        #     temp_df.iloc[3, :-1],
        #     "b-",
        #     lw=2.5,
        #     marker="s",
        #     markersize=8,
        #     label="Total Credit",
        # )

        fig.add_trace(go.Scatter(
            x= months,
            y= temp_df.iloc[1, :-1],
            name= "Total Credit",
            mode= "lines+markers",
            line= dict(
                color= 'blue',
                width= 2.5
            ),
            marker= dict(
                color= 'blue',
                size=8,
                symbol= 'square'
            )
        ))
        fig.update_layout(
            title=dict(
                text='Monthly Credit Transactions',
                x=0.5,
                xanchor='center',
                font=dict(size=16)
            ),
            xaxis_title=dict(text='Month', font=dict(size=14)),
            yaxis_title=dict(text='Amount', font=dict(size=14)),
            showlegend=True,
            xaxis=dict(tickmode='array', tickvals=index, ticktext=months, tickangle=45),
            yaxis=dict(tickfont=dict(size=12)),
            legend=dict(font=dict(size=12)),
            width=800,
            height=500
        )

        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        image_name = "transaction_summary_total_debit_credit.png"
        fig.write_image(f"{directory}/{image_name}")
        image_transaction_summary_names.append(image_name)

        # Pie Chart for Credit/Debit Ratio
        # fig= go.Figure(figsize=(12, 8))
        explode = [0.1, 0]
        labels = ["Debit", "Credit"]
        sizes = [temp_df.iloc[1, -1], temp_df.iloc[3, -1]]
        colors = [sns.color_palette("Pastel1")[0], sns.color_palette("Pastel1")[1]]
        wedgeprops = {"edgecolor": "black"}

        fig= go.Figure(data= go.Pie(
            values= sizes,
            pull=explode,
            labels=labels,
            hole= 0.65,
            textinfo="percent",
            marker =dict(colors=colors,line=dict(color="black", width=2)),
        ))
        # plt.gca().add_artist(
        #     plt.Circle((0, 0), 0.65, color="white")
        # )  # Creates the donut hole

        fig.update_layout(
            showlegend=True,
            legend=dict(
            x=0.85,
            y=0.95,
            font=dict(size=12)
            ),
            title=dict(
            text="Credit to Debit Ratio<br>Total Debit: {:.2f}<br>Total Credit: {:.2f}".format(sizes[0], sizes[1]),
            font=dict(size=16, family="Arial", color="black"),
            x=0.5,
            xanchor="center",
            y=0.95,
            yanchor="top"
            ),
            margin=dict(t=100, b=50, l=50, r=50)
        )
        image_name = "transaction_summary_credit_debit_ratio.png"
        fig.write_image(f"{directory}/{image_name}")
        image_transaction_summary_names.append(image_name)
    except Exception as e:
        print(f"An error occurred while plotting transaction summary: {e}")
    return image_transaction_summary_names


# def analyze_and_plot_transaction_summary(df, workbook, sheet):
#     temp_df = transaction_summary(df, sheet)
#     image_transaction_summary_names = plot_transaction_summary(temp_df)
#     insert_images_to_forecast_sheet(workbook, 'Transaction Summary', 'graph_images', image_transaction_summary_names)


def daily_open_close(df, opening_balance, fromDate, toDate):
    """
    Process a DataFrame to generate daily open and close balances for each month
    within a specified date range. Balances are aggregated on a daily basis.

    Parameters:
    - df (pandas.DataFrame): DataFrame containing 'date' and 'balance' columns.
    - opening_balance (str): The opening balance for the fromDate as a string.
    - fromDate (str): The starting date in the format 'dd mmm YYYY' (e.g., '01 Jan 2022').
    - toDate (str): The ending date in the format 'dd mmm YYYY' (e.g., '31 Jan 2022').

    Returns:
    - list: A list of dictionaries. Each dictionary represents data for one month and contains
            date-wise open and close balances.

    Exceptions:
    - Returns [{}] if any exception occurs during the process.
    """

    # {'Sep 2021': [{'date': 22, 'open': None, 'close': 28100.56},
    # {'date': 23, 'open': 28100.56, 'close': 29460.56},
    # {'date': 24, 'open': 29460.56, 'close': 4460.56},
    # {'date': 29, 'open': 4460.56, 'close': 17810.56}]},
    try:
        df_n = df.set_index("date")
        temp_df = df_n.resample("D").agg({"balance": ["first", "last"]})
        temp_df.columns = ["open", "close"]
        temp_df = temp_df.reindex(df_n.index)
        temp_df["open"] = temp_df["close"].shift(1)
        # convert index to column
        temp_df = temp_df.reset_index()
        # identify duplicate dates and keep first occurrence
        temp_df = temp_df.drop_duplicates(subset="date", keep="first")
        temp_df["monthAndYear"] = temp_df["date"]
        temp_df["month_and_year"] = (
            temp_df.monthAndYear.dt.month_name().str.slice(stop=3)
            + " "
            + (temp_df.monthAndYear.dt.year).astype(str)
        )
        temp_df["month_and_year"] = pd.to_datetime(temp_df["month_and_year"])
        temp_df.monthAndYear = temp_df.monthAndYear.dt.strftime("%d %b %Y")
        temp_df.date = temp_df.date.dt.strftime("%d %b %Y")
        temp_df.date = df["date"].dt.day
        grouped_df = temp_df.groupby(temp_df.month_and_year)
        output = []
        for key, item in grouped_df:
            output.append(
                {
                    key.strftime("%b %Y"): item.drop(
                        ["month_and_year", "monthAndYear"], axis=1
                    ).to_dict("record")
                }
            )
        for item in output:
            for key, value in item.items():
                for dictionary in value:
                    for k, v in dictionary.items():
                        if v != v:
                            dictionary[k] = None
        try:
            opening_balance = float(opening_balance.replace(",", ""))
            fromDate = datetime.datetime.strptime(fromDate, "%d %b %Y")
            toDate = datetime.datetime.strptime(toDate, "%d %b %Y")
            first_month_dict = output[0]
            last_month_dict = output[-1]

            # Extract the month strings from the keys of the first and last dictionaries
            first_month_str = datetime.datetime.strptime(
                list(first_month_dict.keys())[0], "%b %Y"
            )
            last_month_str = datetime.datetime.strptime(
                list(last_month_dict.keys())[0], "%b %Y"
            )
            count = 0
            while fromDate < first_month_str:
                month_str = fromDate.strftime("%b %Y")
                month_days = calendar.monthrange(fromDate.year, fromDate.month)[1]
                month_data = [
                    {
                        "date": f"{d:02d}",
                        "open": opening_balance,
                        "close": opening_balance,
                    }
                    for d in range(fromDate.day, month_days)
                ]
                output.insert(count, {month_str: month_data})
                count = count + 1
                fromDate = fromDate.replace(day=1) + timedelta(days=month_days)
            current_month = fromDate
            while current_month < last_month_str:
                month_str = current_month.strftime("%b %Y")
                month_days = calendar.monthrange(
                    current_month.year, current_month.month
                )[1]
                date_str = 1
                check = 0
                for i in range(len(output)):
                    if month_str in output[i]:
                        for d in output[i][month_str]:
                            while date_str < int(d["date"]):
                                output[i][month_str].insert(
                                    date_str - 1,
                                    {
                                        "date": f"{date_str:02d}",
                                        "open": opening_balance,
                                        "close": opening_balance,
                                    },
                                )
                                date_str = date_str + 1
                            else:
                                if not d["open"]:
                                    d["open"] = opening_balance
                                opening_balance = d["close"]
                                date_str = int(d["date"]) + 1
                        check = 1
                        count = count + 1
                        break
                if check == 0:
                    month_data = [
                        {
                            "date": f"{d:02d}",
                            "open": opening_balance,
                            "close": opening_balance,
                        }
                        for d in range(1, month_days)
                    ]
                    output.insert(count, {month_str: month_data})
                    count = count + 1
                while date_str <= month_days and check == 1:
                    output[i][month_str].append(
                        {
                            "date": f"{date_str:02d}",
                            "open": opening_balance,
                            "close": opening_balance,
                        }
                    )
                    date_str = date_str + 1
                current_month = current_month.replace(day=1) + timedelta(
                    days=month_days
                )
            month_str = current_month.strftime("%b %Y")
            month_days = calendar.monthrange(current_month.year, current_month.month)[1]
            date_str = 1
            for i in range(len(output)):
                if month_str in output[i]:
                    for d in output[i][month_str]:
                        while date_str < int(d["date"]):
                            output[i][month_str].insert(
                                date_str - 1,
                                {
                                    "date": f"{date_str:02d}",
                                    "open": opening_balance,
                                    "close": opening_balance,
                                },
                            )
                            date_str = date_str + 1
                        else:
                            if not d["open"]:
                                d["open"] = opening_balance
                            opening_balance = d["close"]
                            date_str = int(d["date"]) + 1
                    break
            while date_str <= toDate.day:
                output[i][month_str].append(
                    {
                        "date": f"{date_str:02d}",
                        "open": opening_balance,
                        "close": opening_balance,
                    }
                )
                date_str = date_str + 1
            return output
        except Exception as py:
            return output
    except Exception as py:
        return [{}]


def all_time_top_transactions(df, sheet):
    temp_df = df.nlargest(5, "debit")
    temp_df = temp_df.append(df.nlargest(5, "credit"))
    temp_df = temp_df[["date", "particulars", "debit", "credit"]]
    add_df_to_excel(sheet, temp_df, 2, "B")


def balance_trends(df, sheet):
    first_df = df.groupby("g_month_plus_year").first()
    opening_bal = first_df.balance - first_df.excel_amt
    closing_bal = df.groupby("g_month_plus_year").last().balance
    highest_bal = df.groupby("g_month_plus_year")["balance"].max()
    lowest_bal = df.groupby("g_month_plus_year")["balance"].min()
    avg_bal = df.groupby("g_month_plus_year").mean().balance

    temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
    temp_df = temp_df.append(
        [opening_bal, closing_bal, highest_bal, lowest_bal, avg_bal]
    )
    temp_df = temp_df.reset_index(drop=True)

    temp_df.columns = temp_df.columns.strftime("%b %Y")
    temp_df["Total"] = temp_df.iloc[:, :].sum(axis=1)
    temp_df.loc[5] = (
        (temp_df.loc[1] - temp_df.loc[0]) / temp_df.loc[0]
    ) * 100  # monthly_percent_change

    # Assuming you have the following functions to add data to excel
    add_df_to_excel(sheet, temp_df, 1, start_col="B")
    add_bar_chart_to_excel(sheet, "B11", row_no=6, chart_name="Monthly Average Balance")


def plot_balance_trends(df, req_id):
    """
    Plot various types of balance trends and statistics based on the given DataFrame.

    Parameters:
    df (DataFrame): The DataFrame containing balance-related columns like 'g_month_plus_year', 'balance', and 'excel_amt'.

    Returns:
    List[str]: List of names of the saved plot images.

    """
    image_names = []

    try:
        sns.set_theme(style="whitegrid")

        first_df = df.groupby("g_month_plus_year").first()
        opening_bal = first_df.balance - first_df.excel_amt
        closing_bal = df.groupby("g_month_plus_year").last().balance
        highest_bal = df.groupby("g_month_plus_year")["balance"].max()
        lowest_bal = df.groupby("g_month_plus_year")["balance"].min()
        avg_bal = df.groupby("g_month_plus_year").mean().balance

        temp_df = pd.DataFrame(columns=df.g_month_plus_year.unique())
        temp_df = temp_df.append(
            [opening_bal, closing_bal, highest_bal, lowest_bal, avg_bal]
        )
        temp_df = temp_df.reset_index(drop=True)
        temp_df.columns = temp_df.columns.strftime("%b %Y")
        temp_df = temp_df.transpose()

        temp_df.columns = [
            "Opening Balance",
            "Closing Balance",
            "Highest Balance",
            "Lowest Balance",
            "Average Balance",
        ]
        temp_df = temp_df[:-1]

        # Custom palette
        palette = sns.color_palette("Set2")
        directory = f"graph_images_{req_id}"
        if not os.path.exists(directory):
            os.makedirs(directory)
        # Bar Graph
        # fig, ax = plt.subplots(figsize=(10, 6))
        fig= go.Figure()
        fig.add_trace(go.Bar(
            x= temp_df.index,
            y= temp_df["Opening Balance"],
            name= "Opening Balance",
            marker_color= f'rgb(31, 119, 180)',  
            width= 0.4 
        ))
        # temp_df[["Opening Balance", "Closing Balance"]].plot.bar(
        #     ax=ax, color=palette[:2], width=0.8
        
        fig.add_trace(go.Bar(
            x= temp_df.index,
            y= temp_df["Closing Balance"],
            name= "Closing Balance",
            marker_color= f'rgb(255, 127, 14)',  
            width= 0.4 
        ))

        fig.update_layout(
            title= {
            'text': 'Opening and Closing Balances Over Months',
            'x': 0.5,
            'xanchor': 'center',
            'font': dict(size=18)
            },
            xaxis= dict(title= 'Month',
            tickangle= 45,
            tickmode= 'array',
            ticktext= temp_df.index,
            tickfont= dict(size= 12)
            ),
            yaxis= dict(title= 'Balance',
            tickfont= dict(size= 12)
            ),
            barmode= 'group',  
            legend= dict(
            title= dict(text= 'Balance Type'),
            font= dict(size= 12),
            orientation="h"
            ),
            width= 800,
            height= 500,
        )
        # plt.xlabel("Month")
        # plt.ylabel("Balance")
        # plt.title("Opening and Closing Balances Over Months", fontsize=18)
        # plt.xticks(rotation=45, ha="right")
        # plt.legend(title="Balance Type")
        # plt.tight_layout()
        image_name = "balance_trends_bar_graph.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)


        # Line Plot
        fig= go.Figure()

        line_types = ["solid", "dash", "dot", "dashdot", "longdash"]
        for i, column in enumerate(["Opening Balance", "Closing Balance", "Highest Balance", "Lowest Balance", "Average Balance"]):
            fig.add_trace(go.Scatter(
            x=temp_df.index,
            y=temp_df[column],
            mode="lines",
            name=column,
            line=dict(color='rgba{}'.format(palette[i]), width=2.5, dash=line_types[i])
            ))

        fig.update_layout(
            title= "Balance Trends Over Months",
            xaxis_title= "Month",
            yaxis_title= "Balance",
            xaxis_tickangle= 45,
            legend_title= "Balance Type",
            legend= dict(orientation= "h", x=0.5, xanchor= "center", y=1.1, yanchor= "top")
        )
        # fig.title("Balance Trends Over Months", fontsize=18)
        # plt.xticks(rotation=45, ha="right")
        # plt.legend(title="Balance Type")
        # plt.tight_layout()
        image_name = "balance_trends_line_plot.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)


        fig = make_subplots(rows=2, cols=3, subplot_titles=temp_df.columns[:5])
        
        for idx, balance_type in enumerate(temp_df.columns[:5]):
            row = idx // 3 + 1
            col = idx % 3 + 1

            
            data= temp_df[balance_type].dropna()
            if len(data)<1:
                raise ValueError("Not Enough Data Points To Plot!")
            else:
                fig.add_trace(
                go.Histogram(
                    x=temp_df[balance_type],
                    name=balance_type,
                    nbinsx=10,
                    marker_color='rgba{}'.format(tuple(np.random.choice(range(256), size=3))),
                    showlegend=False
                ),
                row=row, col=col
                )

                kde_x = np.linspace(min(temp_df[balance_type]), max(temp_df[balance_type]), 100)
                kde = gaussian_kde(temp_df[balance_type].dropna())
                kde_y = kde(kde_x)            
                
            
            fig.add_trace(
                go.Scatter(
                    x=kde_x,
                    y=kde_y * len(temp_df[balance_type]) * (max(temp_df[balance_type]) - min(temp_df[balance_type])) / 10,
                    mode='lines',
                    line=dict(color='rgba(255, 99, 71, 0.8)', width=2, dash='dash'),  
                    name=f'KDE - {balance_type}',
                    showlegend=False
                ),
                row=row, col=col
            )

        # Update layout
        fig.update_layout(
            title_text="Distribution of Balances",
            title_x=0.5,
            title_font_size=18,
            height=800,
            width=1200,
            showlegend=False
        )
        
        # Update axes labels
        for i in range(1, 7):
            fig.update_xaxes(title_text="Balance", row=(i-1)//3 + 1, col=(i-1)%3 + 1)
            fig.update_yaxes(title_text="Frequency", row=(i-1)//3 + 1, col=(i-1)%3 + 1)

        image_name = "balance_trends_histograms.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)
        # Update axes labels

        image_name = "balance_trends_histograms.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)

        # Violin Plot
        fig = go.Figure()
        for i, col in enumerate(temp_df.columns[:5]):
            fig.add_trace(go.Violin(
            y=temp_df[col],
            name=col,
            box_visible=True,
            meanline_visible=True,
            line_color='rgba{}'.format(palette[i]),
            fillcolor='rgba{}'.format(palette[i]),
            opacity=0.6
            ))

        fig.update_layout(
            title={
            'text': 'Violin Plot of Balances<br>(Shows where most data points are and how spread out they are)',
            'y':0.95,
            'x':0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {'size': 18}
            },
            xaxis_title="Balance Type",
            yaxis_title="Balance",
            xaxis={'tickangle': 45},
            width=800,
            height=600,
            showlegend=False
        )

        image_name = "balance_trends_violin_plot.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)

        # Heatmap
        # plt.figure(figsize=(10, 6))
        # sns.heatmap(
        #     temp_df.astype(float), cmap="YlGnBu", annot=True, fmt=".2f", linewidths=0.5
        # )
        # plt.title("Heatmap of Balances", fontsize=18)
        # plt.xticks(rotation=45, ha="right")
        # plt.yticks(rotation=0)
        # plt.tight_layout()
        fig = go.Figure(
            data=go.Heatmap(
            z=temp_df.astype(float).values,
            x=temp_df.columns,
            y=temp_df.index,
            colorscale="YlGnBu",
            text=temp_df.astype(float).round(2).values,
            hoverinfo="text",
            showscale=True,
            texttemplate="%{text:.0f}",  
            textfont={"size": 10},
            )
        )

        fig.update_layout(
            title_text="Heatmap of Balances",
            title_x=0.5,
            title_font_size=18,
            width=1000,
            height=600,
        )
        fig.update_xaxes(
            tickangle=45,
            tickmode="array",
            tickvals=list(range(len(temp_df.columns))),
            ticktext=temp_df.columns,
        )
        fig.update_yaxes(
            tickmode="array",
            tickvals=list(range(len(temp_df.index))),
            ticktext=temp_df.index,
        )
        image_name = "balance_trends_heatmap.png"
        fig.write_image(f"{directory}/{image_name}")
        image_names.append(image_name)
    except Exception as e:
        print(f"An error occurred while plotting balance trends: {e}")
    return image_names


def analyze_and_plot_balances(df, workbook, sheet):
    """
    Analyze and plot balance trends from the DataFrame and insert them into an Excel sheet.

    Parameters:
    df (DataFrame): The DataFrame containing balance-related columns.
    workbook: Excel workbook object where the images will be inserted.
    sheet (str): Name of the Excel sheet where the images will be placed.

    """
    temp_df = balance_trends(df, sheet)
    image_names = plot_balance_trends(temp_df)
    insert_images_to_forecast_sheet(
        workbook, "Balance Trends", "graph_images", image_names
    )


def high_value_transactions(df, sheet, threshold=100000):
    """
    Adds high-value transactions to the provided Excel worksheet.

    Parameters:
        df (DataFrame): The input DataFrame containing transaction data.
        sheet (Worksheet): The target Excel worksheet.
        threshold (int): The threshold for a high-value transaction. Default is 100000.

    Returns:
        None: Writes high-value transactions or a message to the worksheet.
    """

    def display_message(sheet, message):
        """
        Utility function to display messages in the sheet with specified styling.

        Parameters:
            sheet (Worksheet): The target Excel worksheet.
            message (str): The message to display.

        Returns:
            None: Styles and writes the message to the worksheet.
        """
        # Merge cells
        cell_range = "B2:G2"
        sheet.merge_cells(cell_range)

        # Style the cell
        cell = sheet["B2"]
        cell.font = Font(name="Calibri", bold=True, color="000000")  # Black font
        cell.fill = PatternFill(
            start_color="FFFF99", end_color="FFFF99", fill_type="solid"
        )  # Light yellow background
        cell.alignment = Alignment(horizontal="center", vertical="center")

        # Insert the message
        cell.value = message

    high_value_transaction = df[
        np.logical_or(df["credit"] > threshold, df["debit"] > threshold)
    ]
    high_value_transaction = high_value_transaction[
        ["date", "particulars", "category", "type", "credit", "debit"]
    ]

    sheet.merge_cells("B1:G1")
    sheet["B1"].value = (
        "High value transactions are those which are above 100000 in local currency."
    )
    sheet["B1"].fill = PatternFill(
        fgColor="ADD8E6", fill_type="solid"
    )  # Light blue color
    sheet["B1"].font = Font(name="Calibri", bold=True)

    if high_value_transaction.empty:
        display_message(
            sheet,
            "There are no high value transactions above 100000 in local currency in this bank statement",
        )
    else:
        add_df_to_excel(sheet, high_value_transaction, start_col="B")


def display_message(sheet, message, color):
    """
    Utility function to display messages in the sheet with specified styling.

    Parameters:
        sheet (Worksheet): The target Excel worksheet.
        message (str): The message to display.
        color (str): Background color for the cell.

    Returns:
        None: Styles and writes the message to the worksheet.
    """
    # Merge cells
    cell_range = "B10:L10"
    sheet.merge_cells(cell_range)

    # Style the cell
    cell = sheet["B10"]
    cell.font = Font(name="Calibri", bold=True, color="000000")
    cell.fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
    cell.alignment = Alignment(horizontal="center", vertical="center")

    # Insert the message
    cell.value = message


def non_revenue_transactions(df, sheet):
    """
    Adds non-revenue transactions to the Excel sheet.

    Parameters:
        df (DataFrame): Transaction data.
        sheet (Worksheet): Target Excel worksheet.

    Returns:
        None: Writes either the transaction data or a message to the Excel sheet.
    """
    # Filter non-revenue transactions
    non_revenue_transaction = df[
        np.logical_or(df["type"] == "ECS", df["category"] == "Charges")
    ]
    # Column selection
    non_revenue_transaction = non_revenue_transaction[
        ["date", "particulars", "category", "type", "credit", "debit"]
    ]
    # Insert header and style
    sheet.merge_cells("B1:I1")
    sheet["B1"].value = (
        "Non-revenue transactions are those of type 'ECS' or category 'Charges'."
    )
    sheet["B1"].fill = PatternFill(fgColor="00FF7F", fill_type="solid")
    sheet["B1"].font = Font(name="Calibri", bold=True)

    if non_revenue_transaction.empty:
        display_message(
            sheet,
            "There are no ECS or debit charges which are non-revenue transactions in this bank statement",
            "98FB98",
        )
    else:
        add_df_to_excel(sheet, non_revenue_transaction, start_col="B")


def loan_transactions(df, sheet):
    """
    Adds loan transactions to the Excel sheet.

    Parameters:
        df (DataFrame): Transaction data.
        sheet (Worksheet): Target Excel worksheet.

    Returns:
        None: Writes either the transaction data or a message to the Excel sheet.
    """
    # Filter loan transactions
    loan_transaction = df[df["type"] == "Loan"]
    # Column selection
    loan_transaction = loan_transaction[
        ["date", "particulars", "category", "type", "credit", "debit"]
    ]
    # Insert header and style
    sheet.merge_cells("B1:G1")
    sheet["B1"].value = (
        "This section displays transactions classified under the 'Loan' type."
    )
    sheet["B1"].fill = PatternFill(
        fgColor="FF6961", fill_type="solid"
    )  # Lime green color
    sheet["B1"].font = Font(name="Calibri", bold=True)

    if loan_transaction.empty:
        display_message(
            sheet,
            "There are no loan-related transactions in this bank statement",
            "FFE4E1",
        )
    else:
        add_df_to_excel(sheet, loan_transaction, start_col="B")


def bounce_transactions(df, sheet):
    """
    Adds bounce transactions to the Excel sheet.

    Parameters:
        df (DataFrame): Transaction data.
        sheet (Worksheet): Target Excel worksheet.

    Returns:
        None: Writes either the transaction data or a message to the Excel sheet.
    """
    # Filter bounce transactions
    bounce_transaction = df[df["type"] == "Return"]
    # Column selection
    bounce_transaction = bounce_transaction[
        ["date", "particulars", "category", "type", "credit", "debit"]
    ]
    # Insert header and style
    sheet.merge_cells("B2:L2")
    sheet["B2"].value = (
        "This section outlines transactions marked as 'Return', which typically indicates bounced checks or other failed transactions."
    )
    sheet["B2"].fill = PatternFill(
        start_color="90EE90", end_color="90EE90", fill_type="solid"
    )
    sheet["B2"].font = Font(name="Calibri", bold=True)

    if bounce_transaction.empty:
        display_message(
            sheet,
            "There are no bounced or return transactions in this bank statement",
            "FFFFE0",
        )
    else:
        add_df_to_excel(sheet, bounce_transaction, start_col="B")


def add_key_to_excel(sheet, key):
    """
    Enhances the visual appeal of the key being added to an Excel sheet.
    Exclusively for inflows, outflows, recurring debits, recurring credits, and fraud analysis records.
    """
    key_row = sheet.max_row + 2  # Determine the row to add the key
    key_cell = sheet["B" + str(key_row)]  # Add the key value to the cell
    key_cell.value = key.upper()

    # Style settings
    font = openpyxl.styles.Font(name="Calibri", bold=True, color="000000")  # Black text
    fill = openpyxl.styles.PatternFill(
        start_color="E6F7FF", end_color="E6F7FF", fill_type="solid"
    )  # Light blue background
    border = openpyxl.styles.Border(
        left=openpyxl.styles.Side(border_style="thin"),
        right=openpyxl.styles.Side(border_style="thin"),
        top=openpyxl.styles.Side(border_style="thin"),
        bottom=openpyxl.styles.Side(border_style="thin"),
    )
    alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

    # Apply the styles
    key_cell.font = font
    key_cell.fill = fill
    key_cell.border = border
    key_cell.alignment = alignment


def monthly_top5_excel(df, sheet):
    # Convert 'date' column to datetime if not already
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"])
    # Group by month and year, and get top 5 credits and debits
    top5_cred = (
        df.groupby(df["date"].dt.to_period("M"))["credit"]
        .nlargest(5)
        .reset_index(level=0, drop=True)
    )
    top5_deb = (
        df.groupby(df["date"].dt.to_period("M"))["debit"]
        .nlargest(5)
        .reset_index(level=0, drop=True)
    )

    # Join back with original dataframe to get corresponding rows
    cred_df = df.loc[top5_cred.index].copy()
    deb_df = df.loc[top5_deb.index].copy()

    # Add type column
    cred_df["type"] = "Cr"
    deb_df["type"] = "Dr"

    # Combine credit and debit dataframes
    combined_df = pd.concat([cred_df, deb_df])

    # Format date and sort
    combined_df["Formatted Date"] = combined_df["date"].dt.strftime("%d %b %Y")
    combined_df = combined_df.sort_values(by="date")

    # Select and rename columns
    final_df = combined_df[["Formatted Date", "particulars", "amt", "type"]]
    final_df.columns = ["Date", "Particulars", "Amount", "Type"]

    # Export to Excel
    for group, group_df in final_df.groupby(combined_df["date"].dt.to_period("M")):
        add_key_to_excel(sheet, group.strftime("%B %Y"))
        add_df_to_excel(sheet, group_df[["Date", "Particulars", "Amount", "Type"]])


def add_inflow_outflow_summary_df_to_excel(sheet, df, start_row=None, start_col="A"):
    """
    Adds a DataFrame to an Excel worksheet with stylization.

    Parameters:
    - sheet: Excel worksheet object
    - df: DataFrame containing the data
    - start_row: Row number to start inserting data. Defaults to next empty row.
    - start_col: Column identifier to start inserting data. Defaults to "A".

    The function applies the following styles:
    - Headers: Bold font with black color, light blue background
    - Odd rows: Light green background with Calibri font
    - Even rows: Light grey background with Calibri font
    - All cells: Thin borders
    - Number formats are set based on column names

    Also adjusts the column widths based on the maximum length of data in each column.
    """
    if start_row is None:
        start_row = sheet.max_row + 2
    start_col_idx = column_index_from_string(start_col)

    # Styles
    header_font = Font(name="Calibri", bold=True, color="000000")
    cell_font = Font(name="Calibri")  # Calibri font for all cells
    header_fill = PatternFill(
        start_color="DDF3F8", end_color="DDF3F8", fill_type="solid"
    )
    alt_row_fill1 = PatternFill(
        start_color="E2EFD9", end_color="E2EFD9", fill_type="solid"
    )
    alt_row_fill2 = PatternFill(
        start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"
    )
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Populate and style cells
    for col_no, col_name in enumerate(df.columns):
        for row_no, cell_value in enumerate(df[col_name].tolist()):
            cell = sheet.cell(row=row_no + start_row, column=col_no + start_col_idx)
            cell.alignment = Alignment(horizontal="center")
            cell.value = cell_value

            if row_no == 0:
                cell.font = header_font
                cell.fill = header_fill
            else:
                cell.font = cell_font  # Apply Calibri font to all cells
                cell.fill = alt_row_fill1 if row_no % 2 == 1 else alt_row_fill2
            cell.border = thin_border
            cell.number_format = (
                "#,##0.00"
                if col_name == "Amount"
                else "dd-mm-yyyy" if col_name == "Date" else "General"
            )
    # Adjust column widths
    for col_no in range(len(df.columns)):
        max_len = df.iloc[:, col_no].astype(str).str.len().max()
        col_width = max_len * 1.23
        sheet.column_dimensions[get_column_letter(col_no + start_col_idx)].width = (
            col_width
        )


def inflows_summary_excel(df, sheet, recurring_inflow):
    try:
        sheet.merge_cells("B1:D1")
        # sheet.cell(row = 1, column = 2).value = "Summary of Inflow Transactions"
        sheet["b1"].font = Font(name="Calibri", bold=True)
        sheet["b1"].fill = PatternFill(fgColor="DDF3F8", fill_type="solid")
        sheet["b1"].value = "Summary of Inflow Transactions"

        for inflows_summary_values in recurring_inflow.values():
            if type(inflows_summary_values) == pd.DataFrame:
                add_inflow_outflow_summary_df_to_excel(
                    sheet, inflows_summary_values, start_col="A"
                )
    except:
        return


def outflows_summary_excel(df, sheet, recurring_outflow):
    try:
        sheet.merge_cells("B1:D1")
        # sheet.cell(row = 2, column = 2).value = "Summary of Outflow Transactions"
        sheet["b1"].font = Font(name="Calibri", bold=True)
        sheet["b1"].fill = PatternFill(fgColor="DDF3F8", fill_type="solid")
        sheet["b1"].value = "Summary of Outflow Transactions"

        for outflows_summary_values in recurring_outflow.values():
            if type(outflows_summary_values) == pd.DataFrame:
                add_inflow_outflow_summary_df_to_excel(
                    sheet, outflows_summary_values, start_col="A"
                )
    except:
        return


def inflows_excel(df, sheet):
    """
    Add the inflow dataframe to the inflow sheet
    """
    try:
        inflow = metrics_inflow_outflow.metrics_inflow_analysis(df)

        # Extract the keys and values from the inflow dataframe
        for inflow_keys, inflow_values in inflow.items():
            if inflow_values != []:
                # Add the key of the dataframe just before the add_df_to_excel function

                add_key_to_excel(sheet, inflow_keys.upper())

                # Add the columns of the dataframe to the sheet
                # inflow_values[0].loc[-1] = inflow_values[0].columns
                # inflow_values[0] = inflow_values[0].sort_index()

                # Add the dataframe to the sheet
                add_df_to_excel(sheet, inflow_values[0], start_col="A")
    except:
        return


def outflows_excel(df, sheet):
    """
    Add the outflow dataframe to the inflow sheet
    """
    try:
        outflow = metrics_inflow_outflow.metrics_outflow_analysis(df)

        # Extract the keys and values from the outflow dataframe

        for outflow_keys, outflow_values in outflow.items():
            if outflow_values != []:
                # Add the key of the dataframe just before the add_df_to_excel function

                add_key_to_excel(sheet, outflow_keys.upper())

                # Add the columns of the dataframe to the sheet
                # outflow_values[0].loc[-1] = outflow_values[0].columns
                # outflow_values[0] = outflow_values[0].sort_index()

                # Add the dataframe to the sheet
                add_df_to_excel(sheet, outflow_values[0], start_col="A")
    except:
        return


def inflows_clustering_excel(df, sheet, recurring_inflow):
    """
    Clusters and displays recurring inflow transactions in an Excel sheet.

    Args:
        df (pandas.DataFrame): The input DataFrame containing transaction data.
        sheet: The Excel sheet where the results will be displayed.
        recurring_inflow (dict): A dictionary containing recurring inflow transactions.

    Returns:
        None
    """

    try:
        for recurring_inflow_keys, recurring_inflow_values in recurring_inflow.items():
            if type(recurring_inflow_values[0]) == pd.DataFrame:
                add_key_to_excel(sheet, recurring_inflow_keys.upper())
                add_df_to_excel(sheet, recurring_inflow_values[0], start_col="A")
            else:
                display_no_inflow_message(sheet)
    except:
        display_no_inflow_message(sheet)


def display_no_inflow_message(sheet):
    """
    Displays a message in the specified Excel sheet when there are no inflow transactions.

    Args:
        sheet: The Excel sheet where the message will be displayed.

    Returns:
        None
    """
    cell_range = "B10:I10"

    # Merge cells
    sheet.merge_cells(cell_range)

    # Style the cell
    cell = sheet["B10"]
    cell.font = Font(name="Calibri", bold=True)
    cell.fill = PatternFill(start_color="DDF3F8", end_color="DDF3F8", fill_type="solid")
    cell.alignment = Alignment(horizontal="center", vertical="center")

    # Insert the message
    cell.value = "This statement period does not contain more inflow transactions"


def outflows_clustering_excel(df, sheet, recurring_outflow):
    """
    Clusters and displays recurring outflow transactions in an Excel sheet.

    Args:
        df (pandas.DataFrame): The input DataFrame containing transaction data.
        sheet: The Excel sheet where the results will be displayed.
        recurring_outflow (dict): A dictionary containing recurring outflow transactions.

    Returns:
        None
    """

    try:
        for (
            recurring_outflow_keys,
            recurring_outflow_values,
        ) in recurring_outflow.items():
            if type(recurring_outflow_values[0]) == pd.DataFrame:
                add_key_to_excel(sheet, recurring_outflow_keys.upper())
                add_df_to_excel(sheet, recurring_outflow_values[0], start_col="A")
            else:
                display_no_outflow_message(sheet)
    except:
        display_no_outflow_message(sheet)


def display_no_outflow_message(sheet):
    """
    Displays a message in the specified Excel sheet when there are no outflow transactions.

    Args:
        sheet: The Excel sheet where the message will be displayed.

    Returns:
        None
    """
    cell_range = "B10:I10"

    # Merge cells
    sheet.merge_cells(cell_range)

    # Style the cell
    cell = sheet["B10"]
    cell.font = Font(name="Calibri", bold=True)
    cell.fill = PatternFill(start_color="DDF3F8", end_color="DDF3F8", fill_type="solid")
    cell.alignment = Alignment(horizontal="center", vertical="center")

    # Insert the message
    cell.value = "This statement does not contain more outflow transactions"


def recurring_cred_excel(df, sheet, recurring_inflow):
    """
    Clusters and displays recurring inflow transactions in an Excel sheet.

    Args:
        df (pandas.DataFrame): The input DataFrame containing transaction data.
        sheet: The Excel sheet where the results will be displayed.
        recurring_inflow (dict): A dictionary containing recurring inflow transactions.

    Returns:
        None
    """

    def display_recurring_message(sheet, message):
        cell_range = "B10:L10"

        # Merge cells
        sheet.merge_cells(cell_range)

        # Style the cell
        cell = sheet["B10"]
        cell.font = Font(name="Calibri", bold=True, color="000000")  # Black font
        cell.fill = PatternFill(
            start_color="00FF00", end_color="00FF00", fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center", vertical="center")

        # Insert the message
        cell.value = message

    # Merge cells from B1 to H1 for the title
    sheet.merge_cells("B1:H1")

    # Add the title
    sheet["B1"].value = "Recurring Credits (Monthly for at least 3 months) Summary"

    # Style the title cell with Calibri font
    sheet["B1"].font = Font(name="Calibri", bold=True)
    sheet["B1"].fill = PatternFill(
        start_color="FFF44F", end_color="FFF44F", fill_type="solid"
    )

    try:
        if (df.date.max() - df.date.min()).days < 90 or [
            type(recurring_dfs) for recurring_dfs in recurring_inflow.values()
        ][0] == str:
            display_recurring_message(
                sheet,
                "This statement period is too short for calculating inflow recurring transactions (less than 90 days)",
            )
            return  # Return early to skip the rest of the code
        for recurring_inflow_keys, recurring_inflow_values in recurring_inflow.items():
            if type(recurring_inflow_values) == pd.DataFrame:
                add_key_to_excel(sheet, recurring_inflow_keys.upper())
                add_df_to_excel(sheet, recurring_inflow_values, start_col="A")
    except:
        display_recurring_message(
            sheet,
            "This statement period does not contain any inflow recurring transactions (less than 90 days)",
        )


def recurring_deb_excel(df, sheet, recurring_outflow):
    """
    Clusters and displays recurring outflow transactions in an Excel sheet.

    Args:
        df (pandas.DataFrame): The input DataFrame containing transaction data.
        sheet: The Excel sheet where the results will be displayed.
        recurring_outflow (dict): A dictionary containing recurring outflow transactions.

    Returns:
        None
    """

    def display_recurring_message(sheet, message):
        cell_range = "B10:L10"
        sheet.merge_cells(cell_range)
        cell = sheet["B10"]
        cell.font = Font(name="Calibri", bold=True, color="000000")
        cell.fill = PatternFill(
            start_color="00FF00", end_color="00FF00", fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.value = message

    # Merge cells from B1 to H1 for the title
    sheet.merge_cells("B1:H1")

    # Add the title
    sheet["B1"].value = "Recurring Debits (Monthly for at least 3 months) Summary"

    # Style the title cell
    sheet["B1"].font = Font(name="Calibri", bold=True)
    sheet["B1"].fill = PatternFill(
        start_color="FFD700", end_color="FFD700", fill_type="solid"
    )

    if (df.date.max() - df.date.min()).days < 90 or [
        type(recurring_dfs) for recurring_dfs in recurring_outflow.values()
    ][0] == str:
        display_recurring_message(
            sheet,
            "This statement period is too short for calculating outflow recurring transactions (less than 90 days)",
        )
    try:
        for (
            recurring_outflow_keys,
            recurring_outflow_values,
        ) in recurring_outflow.items():
            if type(recurring_outflow_values) == pd.DataFrame:
                add_key_to_excel(sheet, recurring_outflow_keys.upper())
                add_df_to_excel(sheet, recurring_outflow_values, start_col="A")
    except:
        display_recurring_message(
            sheet,
            "This statement period does not contain any outflow recurring transactions (less than 90 days)",
        )


def fraud_analysis_excel(df, sheet):
    try:
        # Use the metrics_rules_parent_func as provided
        (
            metrics_rules_unlikely,
            metrics_rules_calviolations,
            metrics_rules_rbiviolations,
        ) = metrics_rules.metrics_rules_parent_func(df)

        rules_data = {
            "Rare Findings": metrics_rules_unlikely,
            "Calculation Inconsistencies": metrics_rules_calviolations,
            "Against Regulations": metrics_rules_rbiviolations
        }

        # Write summary to sheet
        write_summary(sheet, rules_data)

        # Add detailed rules to excel
        row = sheet.max_row + 2
        for category, rules in rules_data.items():
            row = add_rules_to_excel(rules, sheet, start_row=row)

    except Exception as e:
        print(f"An error occurred: {str(e)}")
        raise  # Re-raise the exception for proper handling

def write_summary(sheet, rules_data):
    summary_mapping = {
        "Rare Findings": [
            ("B2", "Immediate Large Withdrawal Post Payday"),
            ("B3", "Identical Debit v/s Credit"),
            ("B4", "Inconsistent Interest Deposits"),
            ("B5", "Cash Deposits Larger than Salary"),
            ("B6", "Tax Payments in Whole Number")
        ],
        "Calculation Inconsistencies": [
            ("B8", "Irregular Interest Charges"),
            ("B9", "Irregular Received Salary"),
            ("B10", "Negative EOD Balance"),
            ("B11", "Amount Tallying Inconsistency")
        ],
        "Against Regulations": [
            ("B13", "Invalid ATM Withdrawal Amount"),
            ("B14", "Salary received on a Bank Holiday"),
            ("B15", "Cheque/NEFT Credit on Bank Holiday"),
            ("B16", "RTGS Transfer Below/Above Allowed Limit")
        ]
    }

    for category, cells in summary_mapping.items():
        for cell, rule in cells:
            if category in rules_data and rule in rules_data[category]:
                sheet[cell].value = rules_data[category][rule][0]

def add_rules_to_excel(rules_dict, sheet, start_row):
    calibri_font = Font(name="Calibri")
    col_names_with_num_format = (
        "Debit", "Credit", "Amount", "Balance", "Open", "Close", "Total",
        "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    )

    for rule_name, rule_data in rules_dict.items():
        if rule_data[0] == "Detected":
            # Write rule name
            rule_cell = sheet.cell(row=start_row, column=1)
            rule_cell.value = rule_name.upper()
            rule_cell.font = Font(name="Calibri", bold=True)
            rule_cell.alignment = Alignment(horizontal='center', vertical='center')
            rule_cell.fill = PatternFill(start_color="E2F0F4", end_color="E2F0F4", fill_type="solid")
            
            # Prepare DataFrame
            if isinstance(rule_data[2], list):
                # If rule_data[2] is a list, convert it to a DataFrame
                df = pd.DataFrame(rule_data[2])
            else:
                # If it's already a DataFrame, just copy it
                df = rule_data[2].copy()
            
            # Rename 'excel_amt' column to 'Amount' if it exists
            if 'excel_amt' in df.columns:
                df = df.rename(columns={"excel_amt": "Amount"})
            df.columns = df.columns.str.title()
            
            # Merge cells for the rule name across all columns of the data
            sheet.merge_cells(start_row=start_row, start_column=1, 
                              end_row=start_row, end_column=len(df.columns))
            
            start_row += 1

            # Write DataFrame headers
            for col_no, col_name in enumerate(df.columns, start=1):
                cell = sheet.cell(row=start_row, column=col_no)
                cell.value = col_name
                cell.font = Font(name="Calibri", bold=True)
                cell.style = "header_style"

            start_row += 1

            # Write DataFrame content
            for row_no, row in enumerate(df.itertuples(index=False), start=start_row):
                for col_no, value in enumerate(row, start=1):
                    cell = sheet.cell(row=row_no, column=col_no)
                    cell.value = value
                    cell.font = calibri_font
                    cell.style = "cell_style"
                    
                    if row_no == start_row + df.shape[0] - 1:
                        last_cell_side = Side(border_style="thin")
                        cell.border = Border(left=last_cell_side, right=last_cell_side, bottom=last_cell_side)
                    
                    col_name = df.columns[col_no - 1]
                    cell.number_format = (
                        "#,##0.00;(#,##0.00)"
                        if col_name.translate(str.maketrans("", "", " 1234567890")) in col_names_with_num_format
                        else "dd-mm-yyyy" if col_name == "Date" else "General"
                    )

            # Adjust column widths
            for col_no, col_name in enumerate(df.columns, start=1):
                max_cell_len = max(len(str(cell.value)) for cell in sheet[get_column_letter(col_no)])
                sheet.column_dimensions[get_column_letter(col_no)].width = max_cell_len * 1.23

            start_row += df.shape[0] + 2  # Move to next rule

    return start_row


def previous_balance_before_salary(df, sheet):
    """
    Update an Excel sheet with the 'Previous Balance before Salary Credit' information.

    This function extracts relevant data from a DataFrame (df) containing transaction details
    and updates a specified Excel sheet (sheet) with a summary of transactions where credit > 0
    and type is 'salary'. It calculates the 'Previous Balance' by subtracting credit from balance.

    Parameters:
        df (DataFrame): The input DataFrame containing transaction data.
        sheet (Excel sheet): The target Excel sheet to update.

    Returns:
        None
    """
    try:
        if np.logical_and(df.credit > 0, df.type == "salary").any():
            sheet.merge_cells("B1:D1")
            # sheet.cell(row = 1, column = 2).value = "Summary of Inflow Transactions"
            sheet["b1"].font = Font(bold=True)
            sheet["b1"].fill = PatternFill(fgColor="DDF3F8", fill_type="solid")
            sheet["b1"].value = "Previous Balance before Salary Credit"

            df_salary = df[np.logical_and(df.credit > 0, df.type == "salary")]
            df_salary["Previous Balance"] = round(
                df_salary.balance - df_salary.credit, 2
            )
            df_salary = df_salary.loc[
                :, ["date", "particulars", "Previous Balance", "credit", "balance"]
            ]

            add_df_to_excel(sheet, df_salary)
    except:
        return


# ----------------------------- PARENT FUNCTION ---------------------------- #


def excel_parent_func(
    df, result, start_time, non_true_txn_keywords, req_id=""
):
    df["excel_amt"] = df.apply(
        lambda x: -x.debit if pd.notnull(x["debit"]) else x.credit, axis=1
    )

    wb = openpyxl.load_workbook(EXCEL_TEMPLATE_PATH)
    configure_cell_styles(wb)

    # Call the main function from forecast.py to generate the PNG files
    forecast_main(df, req_id)

    # [0] -> inflow/outflow recurring
    # [1] -> inflow/outflow clusters

    (
        recurring_inflow,
        recurring_outflow,
    ) = metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(
        df, start_time
    )

    df_non_true_txns = get_non_true_transactions(df, non_true_txn_keywords)

    sheet_account_summary = wb["Account Summary"]
    summary, fromDate, toDate = account_summary_excel(
        df,
        df_non_true_txns,
        result,
        sheet_account_summary,
        recurring_outflow[0]["total"],
        recurring_inflow[0]["total"],
    )

    
    # Initialize API call for summary text
    ai_summary_string = ai_summary.get_gpt_response(df, fromDate, toDate)
    summary_segments = re.split(r"\.(?![0-9])", ai_summary_string)
    summary_text = "\n\n".join(
        f"• {segment.strip()}." for segment in summary_segments if segment.strip()
    )

    title_text = "AI Summary"

    # Define font, fill, alignment, and border styles
    calibri_font = Font(name="Calibri", size=11)
    title_font = Font(name="Calibri", size=14, bold=True)
    fill = PatternFill(start_color="B2DFFC", end_color="B2DFFC", fill_type="solid")
    alignment_center = Alignment(horizontal="center", vertical="center")
    alignment_left = Alignment(horizontal="left", vertical="top", wrap_text=True)
    thick_border = Border(
        left=Side(style="thick"),
        right=Side(style="thick"),
        top=Side(style="thick"),
        bottom=Side(style="thick"),
    )
    # summary_fill = PatternFill(start_color='D9EAD3', end_color='D9EAD3', fill_type='solid')
    top_left_wrap_alignment = Alignment(
        horizontal="left", vertical="top", wrap_text=True
    )  # Adjusted for left alignment
    # Merge and format cells for the title
    sheet_account_summary.merge_cells("G3:J3")
    title_cell = sheet_account_summary["G3"]
    title_cell.value = title_text
    title_cell.font = title_font
    title_cell.fill = fill
    title_cell.alignment = alignment_center
    title_cell.border = thick_border

    # Merge and format cells for the summary
    sheet_account_summary.merge_cells("G4:J40")
    summary_cell = sheet_account_summary["G4"]
    summary_cell.value = summary_text
    summary_cell.font = calibri_font
    summary_cell.alignment = top_left_wrap_alignment
    summary_cell.fill = PatternFill(
        start_color="D9EAD3", end_color="D9EAD3", fill_type="solid"
    )
    summary_cell.border = thick_border

    # Apply thick border to the entire range G3 to J36
    for row in sheet_account_summary["G3:J40"]:
        for cell in row:
            cell.border = thick_border

    # Merge cells for the summary from G4 to J24 and add the summary text
    sheet_account_summary.merge_cells("G4:J40")
    summary_cell = sheet_account_summary["G4"]
    summary_cell.value = summary_text
    summary_cell.font = calibri_font
    center_wrap_alignment = Alignment(
        horizontal="center", vertical="top", wrap_text=True
    )
    summary_cell.alignment = top_left_wrap_alignment
    summary_fill = PatternFill(
        start_color="D9EAD3", end_color="D9EAD3", fill_type="solid"
    )
    summary_cell.fill = summary_fill
    summary_cell.border = thick_border
    
    sheet_transactions = wb["Transactions"]  # full dataframe
    transactions(df, sheet_transactions)

    sheet_non_true_transactions = wb["Non True Transactions"]
    non_true_transactions(df_non_true_txns, sheet_non_true_transactions)

    sheet_all_time_top = wb["All Time Top Transactions"]
    all_time_top_transactions(df, sheet_all_time_top)

    sheet_daily_balances = wb["Daily Balances"]
    daily_balances(df, sheet_daily_balances)

    sheet_tran_summary = wb["Transaction Summary"]
    transaction_summary(df, sheet_tran_summary)

    sheet_balance_trends = wb["Balance Trends"]
    balance_trends(df, sheet_balance_trends)

    sheet_monthly_top5 = wb["Monthly Top5 Transactions"]
    monthly_top5_excel(df, sheet_monthly_top5)

    sheet_high_value_transactions = wb["High Value Transactions"]
    high_value_transactions(df, sheet_high_value_transactions)

    sheet_non_revenue_transactions = wb["Non Revenue Transactions"]
    non_revenue_transactions(df, sheet_non_revenue_transactions)

    sheet_loan_transactions = wb["Loan Analysis"]
    loan_transactions(df, sheet_loan_transactions)

    sheet_bounce_transactions = wb["Bounce Transactions"]
    bounce_transactions(df, sheet_bounce_transactions)

    sheet_inflows_summary = wb["Inflows"]
    inflows_summary_excel(df, sheet_inflows_summary, recurring_inflow[2])

    sheet_outflows_summary = wb["Outflows"]
    outflows_summary_excel(df, sheet_outflows_summary, recurring_outflow[2])

    sheet_inflows = wb["Inflows"]
    inflows_excel(df, sheet_inflows)

    sheet_outflows = wb["Outflows"]
    outflows_excel(df, sheet_outflows)

    sheet_inflows_clustering = wb["Inflows"]
    inflows_clustering_excel(df, sheet_inflows_clustering, recurring_inflow[1])

    sheet_outflows_clustering = wb["Outflows"]
    outflows_clustering_excel(df, sheet_outflows_clustering, recurring_outflow[1])

    sheet_recurring_debits = wb["Recurring Debits"]
    recurring_deb_excel(df, sheet_recurring_debits, recurring_outflow[0])

    sheet_recurring_credits = wb["Recurring Credits"]
    recurring_cred_excel(df, sheet_recurring_credits, recurring_inflow[0])

    sheet_fraud_analysis = wb["Fraud Analysis"]
    fraud_analysis_excel(df, sheet_fraud_analysis)

    image_folder = f"graph_images_{req_id}/"

    plot_transaction_summary(df, req_id)

    image_names_transaction_summary = [
        "transaction_summary_monthly_debit_credit_comparison.png",
        "transaction_summary_total_debit_credit.png",
        "transaction_summary_credit_debit_ratio.png",
    ]

    try:
        insert_images_to_forecast_sheet(
            workbook=wb,
            sheet_name="Transaction Summary",
            image_folder=image_folder,
            image_names=image_names_transaction_summary,
            row_offset=30,
        )
    except:
        pass
    plot_balance_trends(df, req_id)

    image_names = [
        "balance_trends_bar_graph.png",
        "balance_trends_line_plot.png",
        "balance_trends_histograms.png",
        "balance_trends_violin_plot.png",
        "balance_trends_heatmap.png",
    ]

    try:
        insert_images_to_forecast_sheet(
            workbook=wb,
            sheet_name="Balance Trends",
            image_folder=image_folder,
            image_names=image_names,
            row_offset=27,
        )
    except:
        pass
    image_names_template = ["forecast_{}.png", "forecast_{}_trend_seasonality.png"]

    forecast_sheets = [
        "Balance Forecast",
    ]

    for sheet_name in forecast_sheets:
        forecast_type = sheet_name.split(" ")[0].lower()
        image_names = [name.format(forecast_type) for name in image_names_template]

        try:
            if (df.date.max() - df.date.min()).days <= 60 or not any(
                os.path.exists(os.path.join(image_folder, image_name))
                for image_name in image_names
            ):
                sheet = wb[sheet_name]
                sheet.merge_cells("B3:I3")
                sheet["B3"].value = (
                    "Duration is less than 2 month. Forecasting not performed."
                )
                sheet["B3"].font = Font(name="Calibri", bold=True)
                sheet["B3"].fill = PatternFill(fgColor="DDF3F8", fill_type="solid")
            else:
                insert_images_to_forecast_sheet(
                    wb, sheet_name, image_folder, image_names, row_offset=1
                )
        except Exception as e:
            sheet = wb[sheet_name]
            sheet.merge_cells("B2:I2")
            sheet["B2"].value = (
                "Duration is less than 2 month. Forecasting not performed."
            )
            sheet["B2"].font = Font(bold=True)
            sheet["B2"].fill = PatternFill(fgColor="DDF3F8", fill_type="solid")
    sheet_previous_balance_before_salary = wb["Salary Credits"]

    if np.logical_and(df.credit > 0, df.type == "salary").any():
        previous_balance_before_salary(df, sheet_previous_balance_before_salary)
    else:
        del wb["Salary Credits"]
    sheet_account_summary["c2"].value = datetime.strftime(
        datetime.now(), "%d-%b-%Y %H:%M:%S %Z"
    )
    sheet_account_summary["d2"].value = req_id

    # Access the 'Account Summary' sheet
    ws = wb["Account Summary"]

    sheet_names = [
        "Account Summary",
        "Transactions",
        "All Time Top Transactions",
        "Transaction Summary",
        "Balance Trends",
        "Daily Balances",
        "Monthly Top5 Transactions",
        "Inflows",
        "Outflows",
        "Recurring Credits",
        "Recurring Debits",
        "Fraud Analysis",
        "Balance Forecast",
        "High Value Transactions",
        "Non Revenue Transactions",
        "Loan Analysis",
        "Bounce Transactions",
    ]

    # Style the title cell
    title_cell = ws.cell(row=3, column=4, value="Quick Links to Sheets")
    title_cell.font = Font(name="Calibri", size=16, bold=True)
    title_cell.fill = PatternFill(
        start_color="B2DFFC", end_color="B2DFFC", fill_type="solid"
    )
    title_cell.border = Border(
        left=Side(border_style="medium", color="000000"),
        right=Side(border_style="medium", color="000000"),
        top=Side(border_style="medium", color="000000"),
        bottom=Side(border_style="medium", color="000000"),
    )
    title_cell.alignment = Alignment(horizontal="center", vertical="center")

    # Adjust column width
    ws.column_dimensions[get_column_letter(4)].width = 35

    # Style hyperlinks
    row_start = 4
    hyperlink_font = Font(name="Arial", size=12, bold=True, underline="single")
    mauve_fill = PatternFill(
        start_color="D9EAD3", end_color="D9EAD3", fill_type="solid"
    )

    for i, sheet_name in enumerate(sheet_names):
        cell = ws.cell(row=row_start + i, column=4)
        hyperlink_formula = f'=HYPERLINK("#\'{sheet_name}\'!A1", "{sheet_name}")'
        cell.value = hyperlink_formula
        cell.font = hyperlink_font
        cell.fill = (
            mauve_fill if i % 2 == 0 else PatternFill(fill_type=None)
        )  # Zebra stripes
        cell.border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )
        cell.alignment = Alignment(horizontal="center", vertical="center")

        wb.active = 0
    return wb


def save_excel_file(wb, req_id=""):
    excel_filename = "bsa_excel_" + req_id + "_" + str(int(time.time())) + ".xlsx"
    wb.save(excel_filename)

    with open(excel_filename, "rb") as f:
        excel_b64 = base64.b64encode(f.read()).decode("utf-8")
    try:
        if req_id:
            os.remove(excel_filename)
            pass
        else:
            os.makedirs("output_files", exist_ok=True)
            cwd = os.getcwd()
            dest = cwd + "\\output_files"
            shutil.move(
                os.path.join(cwd, excel_filename), os.path.join(dest, excel_filename)
            )
    except:
        print("Excel Helper files were not removed.")
        pass
    return excel_b64


def excel_main_func(
    source_pdf, non_true_txn_keywords=[], content_type="application/pdf", req_id="", start_date="", end_date=""
):
    df, result , bank_name = analyzer_v7.analyze(
        source_pdf, start_date, end_date, for_jupyter=False
    )

    wb = excel_parent_func(
        df, result, source_pdf, non_true_txn_keywords, content_type=content_type, req_id=req_id
    )

    excel_b64 = save_excel_file(source_pdf, wb, req_id)

    # Delete all .png images from the graph_images folder
    delete_images_from_folder(f"graph_images_{req_id}/")

    return excel_b64

def excel_main_func_cumulative(
    # Function for generating cumulative report from all individual reports
    
    df_list, non_true_txn_keywords, result, start_time, req_id=""
):
    df = pd.concat(df_list, ignore_index=True)

    df = df.sort_values(by='date', kind='stable').reset_index(drop=True)
    df = df.drop_duplicates(subset=['date', 'particulars', 'debit', 'credit', 'balance'], keep='first')
    # print("printing head \n", df.head(10))
    # print("printing tail \n", df.tail(10))
    # print("printing shape \n", df.shape)

    wb = excel_parent_func(
        df, result, start_time, non_true_txn_keywords, req_id=req_id
    )

    excel_b64 = save_excel_file(wb, req_id)

    # Delete all .png images from the graph_images folder
    delete_images_from_folder(f"graph_images_{req_id}/")

    return excel_b64