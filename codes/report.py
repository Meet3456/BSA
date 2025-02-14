import base64
import datetime
import os
import pdfkit
import re
import shutil
import time
from io import BytesIO
from loguru import logger
from pikepdf import Pdf

import ai_summary
import analyzer_v7
import bse
import common_functions
import config
import graphing
import metrics_account_summary
import metrics_balance
import metrics_inflow_outflow
import metrics_overview
import metrics_pie
import metrics_recurring_inflow_outflow
import metrics_rules


def generate_rules_html_strings(metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html):
    
    rules_html_str_all_regions = f"""<tr><td></td><td></td><td></td></tr>
                                            <tr style="background-color: #666666">
                                                <th colspan="3" style="color: #fff">RARE FINDINGS</th>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_unlikely_html['Immediate Large Withdrawal Post Payday'][-1]}">
                                                <td>Immediate Large Withdrawal Post Payday</td>
                                                <td>: {metrics_rules_unlikely_html['Immediate Large Withdrawal Post Payday'][0]}</td>
                                                <td>{metrics_rules_unlikely_html['Immediate Large Withdrawal Post Payday'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_unlikely_html['Identical Debit v/s Credit'][-1]}">
                                                <td>Identical Debit vs Credit</td>
                                                <td>: {metrics_rules_unlikely_html['Identical Debit v/s Credit'][0]}</td>
                                                <td></td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_unlikely_html['Inconsistent Interest Deposits'][-1]}">
                                                <td>Inconsistent Interest Deposits</td>
                                                <td>: {metrics_rules_unlikely_html['Inconsistent Interest Deposits'][0]}</td>
                                                <td>{metrics_rules_unlikely_html['Inconsistent Interest Deposits'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_unlikely_html['Cash Deposits Larger than Salary'][-1]}">
                                                <td>Cash Deposits Larger than Salary</td>
                                                <td>: {metrics_rules_unlikely_html['Cash Deposits Larger than Salary'][0]}</td>
                                                <td>{metrics_rules_unlikely_html['Cash Deposits Larger than Salary'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_unlikely_html['Tax Payments in Whole Number'][-1]}">
                                                <td>Tax Payments in Whole Number</td>
                                                <td>: {metrics_rules_unlikely_html['Tax Payments in Whole Number'][0]}</td>
                                                <td>{metrics_rules_unlikely_html['Tax Payments in Whole Number'][1]}</td>
                                            </tr>
                                            <tr><td></td><td></td></tr>
                                            <tr><td></td><td></td></tr>
                                            <tr style="background-color: #666666">
                                                <th colspan="3" style="color: #fff">CALCULATION INCONSISTENCIES</th>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_calviolations_html['Irregular Interest Charges'][-1]}">
                                                <td>Irregular Interest Charges</td>
                                                <td>: {metrics_rules_calviolations_html['Irregular Interest Charges'][0]}</td>
                                                <td>{metrics_rules_calviolations_html['Irregular Interest Charges'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_calviolations_html['Irregular Received Salary'][-1]}">
                                                <td>Irregular Received Salary</td>
                                                <td>: {metrics_rules_calviolations_html['Irregular Received Salary'][0]}</td>
                                                <td>{metrics_rules_calviolations_html['Irregular Received Salary'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_calviolations_html['Negative EOD Balance'][-1]}">
                                                <td>Negative EOD Balance</td>
                                                <td>: {metrics_rules_calviolations_html['Negative EOD Balance'][0]}</td>
                                                <td>{metrics_rules_calviolations_html['Negative EOD Balance'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_calviolations_html['Amount Tallying Inconsistency'][-1]}">
                                                <td>Amount Tallying Inconsistency</td>
                                                <td>: {metrics_rules_calviolations_html['Amount Tallying Inconsistency'][0]}</td>
                                                <td>{metrics_rules_calviolations_html['Amount Tallying Inconsistency'][1]}</td>
                                            </tr>
                                            <tr><td></td><td></td></tr>"""
    
    if metrics_rules_rbiviolations_html != {}:
        rules_html_india_region = f"""<tr><td></td><td></td></tr>
                                            <tr style="background-color: #666666">
                                                <th colspan="3" style="color: #fff">AGAINST RBI REGULATIONS</th>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_rbiviolations_html['Invalid ATM Withdrawal Amount'][-1]}">
                                                <td>Invalid ATM Withdrawal Amount</td>
                                                <td>: {metrics_rules_rbiviolations_html['Invalid ATM Withdrawal Amount'][0]}</td>
                                                <td>{metrics_rules_rbiviolations_html['Invalid ATM Withdrawal Amount'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_rbiviolations_html['Salary received on a Bank Holiday'][-1]}">
                                                <td>Salary Received on Bank Holiday</td>
                                                <td>: {metrics_rules_rbiviolations_html['Salary received on a Bank Holiday'][0]}</td>
                                                <td>{metrics_rules_rbiviolations_html['Salary received on a Bank Holiday'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_rbiviolations_html['Cheque/NEFT Credit on Bank Holiday'][-1]}">
                                                <td>Cheque/NEFT Credit on Bank Holiday</td>
                                                <td>: {metrics_rules_rbiviolations_html['Cheque/NEFT Credit on Bank Holiday'][0]}</td>
                                                <td>{metrics_rules_rbiviolations_html['Cheque/NEFT Credit on Bank Holiday'][1]}</td>
                                            </tr>
                                            <tr style="background-color: {metrics_rules_rbiviolations_html['RTGS Transfer Below/Above Allowed Limit'][-1]}">
                                                <td>RTGS Transfer Below/Above Allowed Limit</td>
                                                <td>: {metrics_rules_rbiviolations_html['RTGS Transfer Below/Above Allowed Limit'][0]}</td>
                                                <td>{metrics_rules_rbiviolations_html['RTGS Transfer Below/Above Allowed Limit'][1]}</td>
                                            </tr>"""
    else:
        rules_html_india_region = ""
    
    return rules_html_str_all_regions, rules_html_india_region



def get_rules_records_html_table(metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html):
    rules_html_str = ''
    for rule_category in (metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html):
        for key,value in rule_category.items():
            if value[0] == 'Not Detected' or len(value) == 2:
                continue
            df = value[2]
            df.columns = df.columns.str.title()
            rules_html_str += df.to_html(index=False, justify='center', classes='table table-bordered table-sm table-striped', border=1).replace('<thead>','<thead>'+key.upper()) + '<br>'
    return rules_html_str


def get_inflow_outflow_html_table(inflow, outflow):

    idx_tracker = 0
    html_inflow_string = ''
    html_outflow_string = ''

    for flow in inflow, outflow:
        for key,value in flow.items():
            if len(value) == 0:
                continue
            df = common_functions.trim_df_dotdot(value[0])
            count = value[1]
            mab = value[2]
            df.columns = df.columns.str.title()
            if idx_tracker == 0:
                html_inflow_string += df.to_html(index=False, justify='center', classes='table table-bordered table-sm table-striped', border=1).replace('<thead>','<thead><b>'+key.upper() + '</b> (Tran. Count: ' + str(count) + ', Avg: ' + str(mab) + ')') + '<br><br>'
            elif idx_tracker == 1:
                html_outflow_string += df.to_html(index=False, justify='center', classes='table table-bordered table-sm table-striped', border=1).replace('<thead>','<thead><b>'+key.upper() + '</b> (Tran. Count: ' + str(count) + ', Avg: ' + str(mab) + ')') + '<br><br>'
        idx_tracker += 1

    if not html_inflow_string:
        html_inflow_string = 'There were no groupable inflow transactions found.'
    if not html_outflow_string:
        html_outflow_string = 'There were no groupable outflow transactions found.'
        
    return html_inflow_string, html_outflow_string


def get_inflow_outflow_clustering_html_table(inflow_new, outflow_new):

    idx_tracker = 0
    html_inflow_clustering_str = ""
    html_outflow_clustering_str = ""

    for flow in inflow_new, outflow_new:
        for key, value in flow.items():
            if type(value) != list or type(value) == int or len(value) == 0:
                continue
            df = common_functions.trim_df_dotdot(value[0])
            count = value[1]
            mab = value[2]

            try:
                df.columns = df.columns.str.title()
                if idx_tracker == 0:
                    html_inflow_clustering_str += (
                        df.to_html(
                            index=False,
                            justify="center",
                            classes="table table-bordered table-sm table-striped",
                            border=1,
                        ).replace(
                            "<thead>",
                            "<thead><b>"
                            + key.upper()
                            + "</b> (Tran. Count: "
                            + str(count)
                            + ", Avg: "
                            + str(mab)
                            + ")",
                        )
                        + "<br><br>"
                    )
                elif idx_tracker == 1:
                    html_outflow_clustering_str += (
                        df.to_html(
                            index=False,
                            justify="center",
                            classes="table table-bordered table-sm table-striped",
                            border=1,
                        ).replace(
                            "<thead>",
                            "<thead><b>"
                            + key.upper()
                            + "</b> (Tran. Count: "
                            + str(count)
                            + ", Avg: "
                            + str(mab)
                            + ")",
                        )
                        + "<br><br>"
                    )
        

            except:
                html_inflow_clustering_str = ""
                html_outflow_clustering_str = ""

        idx_tracker += 1

    if not html_inflow_clustering_str:
        html_inflow_clustering_str = (
            "There were no more groupable inflow transactions found."
        )
    if not html_outflow_clustering_str:
        html_outflow_clustering_str = (
            "There were no more groupable outflow transactions found."
        )

    return html_inflow_clustering_str, html_outflow_clustering_str



def get_recurring_html_table(recurring_tran):
    
    if recurring_tran.get('no_recurring',0) != 0:
        return recurring_tran['no_recurring']

    if recurring_tran.get('no_inflow',0) != 0:
        return ''

    if recurring_tran.get('no_outflow', 0) != 0:
        return ''

    recurring_html_string = ''

    for key,value in recurring_tran.items():
        if key == 'total' or key == 'Average' or key == 'No. of transactions':
            continue
        value.columns = value.columns.str.title()
        recurring_html_string += value.to_html(index=False, justify='center', classes='table table-bordered table-sm table-striped', border=1).replace('<thead>','<thead><b>'+key.upper() + '</b>') + '<br><br>'

    return recurring_html_string


def send_as_json(source_pdf, content_type='application/pdf', req_id = '', start_date='', end_date=''):

    df, result = analyzer_v7.analyze(source_pdf, start_date, end_date, for_jupyter=False)

    common_functions.upi_atm_conflict(df)

    bse_personal_information_html = bse.bse_extract_all(df, result, source_pdf, content_type)
    summary_metrics_html, top_debits_lines_html, top_credits_lines_html = metrics_account_summary.get_account_summary_full(df)
    

def create_pdf_report(source_pdf, content_type='application/pdf', req_id = '', start_date='', end_date=''):

    
    #Will raise error FLAG in ai_process and terminate with error message
    if type(source_pdf) == str:         #check added to run in jupyter
        pass
    else:
        with Pdf.open(BytesIO(source_pdf)) as w:
            pass
    
    #Configuring logger
    logger.remove()
    logger.add('bsa.log', format=config.logger_format, level='TRACE')
    logger.trace('Request ID: ', req_id)

    df, result = analyzer_v7.analyze(source_pdf, start_date, end_date, for_jupyter=False)
    graphing.create_and_save_graphs(df)
    logger.success('Graphs created and saved')

    #TITLE & PERSONAL INFORMATION
    todays_date_html = datetime.datetime.today().strftime('%d %b %Y')
    bse_personal_information_html = bse.bse_extract_all(df, result, source_pdf, content_type)
    logger.success('Personal Information extraction complete')

    #AI SUMMARY
    ai_summary_string = ai_summary.get_gpt_response(df, result)
    ai_summary_split = re.split('["."][^0-9]', ai_summary_string)
    ai_summary_string_html = '<ul>' + ''.join(['<li style="padding-top:10px; font-size:20pt">' + x + '.</li>' for x in ai_summary_split]) + '</ul>'

    #ACCOUNT SUMMARY
    summary_metrics_html, top_debits_lines_html, top_credits_lines_html = metrics_account_summary.get_account_summary_full(df)
    logger.success('Account summary metrics calculation complete')
    
    #RULES FOR FRAUD ANALYTICS
    metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html = metrics_rules.metrics_rules_parent_func(df)
    rules_html_str_all_regions, rules_html_india_region = generate_rules_html_strings(metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html)
    rules_records_html_str = get_rules_records_html_table(metrics_rules_unlikely_html, metrics_rules_calviolations_html, metrics_rules_rbiviolations_html)
    logger.success('Rules fraud analysis complete')
    
    #INFLOW OUTFLOW ANALYSIS
    inflow, outflow = metrics_inflow_outflow.metrics_inflow_outflow_analysis_parent_func(df)
    html_inflow_str, html_outflow_str = get_inflow_outflow_html_table(inflow, outflow)
    logger.success('Inflow outflow complete')


    #BALANCE ACROSS STATEMENT PERIOD
    metrics_for_balance_html = metrics_balance.get_metrics_for_balance(df)
    logger.success('Balance graph metrics calculation complete')

    #OVERVIEW OF TRANSACTIONS
    metrics_overview_focus_html, metrics_overview_mab_html, metrics_overview_amount_html, metrics_overview_count_html = metrics_overview.get_metrics_for_overview(df)
    logger.success('Overview metrics calculation complete')

    #PIE CHARTS
    metrics_pie_value_html, metrics_pie_count_html = metrics_pie.get_metrics_for_pie(df)
    logger.success('Pie chart metrics calculation complete')

    # RECURRING TRANSACTIONS
    recurring_inflow, recurring_outflow = metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(df)
    html_recurring_inflow_str = get_recurring_html_table(recurring_inflow[0])
    html_recurring_outflow_str = get_recurring_html_table(recurring_outflow[0])

    logger.success("Recurring detection complete")

    # INFLOW OUTFLOW -> NEW LOGIC
    inflow_new, outflow_new = metrics_recurring_inflow_outflow.metrics_inflow_outflow_recurring_parent_func(df)
    html_inflow_clustering_str, html_outflow_clustering_str = get_inflow_outflow_clustering_html_table(inflow_new[1], outflow_new[1])

    # html_inflow_clustering_str = get_recurring_html_table(recurring_inflow[1])
    # html_outflow_clustering_str = get_recurring_html_table(recurring_outflow[1])

    logger.success("Inflow outflow complete")

    #Creating string to convert into HTML
    html_head_str = """
    <!DOCTYPE html>
    <html lang = "en">
        <head>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-1BmE4kWBq78iYhFldvKuhfTAU6auU8tT94WrHftjDbrCEXSU1oBoqyl2QvZ6jIW3" crossorigin="anonymous">
            <meta name="viewport", charset="utf-8">
            <style>
                body {
                    font-family:'Tahoma';
                    font-size: 19pt;
                    background: #f9f9f9;
                    letter-spacing: 0.8px;
                }

                .head{padding-top: 20px; padding-bottom: 0px;}
                
                .white-bg{box-shadow: rgb(0 0 0 / 12%) 0px 2px 7px; background-color: #fff;}
                .table td, .table th{border:none; padding-top: 15px; border-bottom: 15px;}
                .table thead{background: #d5d5d5; color: #444;}
                .table>:not(:first-child) { border-top: none;}
                .title{font-size: 20pt; font-weight: 600; color: #fff;background: #2A3F5F;
                        border-radius: 0px 0px 0 0; padding: 10px 20px;text-transform: uppercase}
                
                .ul{list-style-type:none;}

                .row {
                        display: -webkit-box;
                        margin-left: 20px;
                        margin-right: 10px;
                    }
                
                .logo_img {
                    width: 180px;
                    height: auto;
                    right: 0;
                    top: 0;
                    margin-top: 15px;
                    margin-bottom: 20px;
                    /*float: right;*/ /*style = "clear: right" in next element*/
                }
                .my-border {
                    border: 3px solid #2A3F5F;
                }

                .link_right {
                    float: right; /*style = "clear: right" in next element*/
                }

            </style>
        </head>
        """



    html_body_str = f"""
        <body> <!--     1 page = 94 <br>      -->

        <!-- ----------------------------------------- PAGE NO. 1 - ACCOUNT SUMMARY & RULES ------------------------------------------------- -->
                <div class='my-border'>
                    <div class="container-fluid head pad-lr" style="margin-bottom: 19px;">
                        <div class="row">
                            <div class="col-6 text-start">
                                <p class="mb-0"><b style="color: #2A3F5F; font-size: 35pt;">Bank Statement Analysis Report</b></p>
                                <p class="mb-0">Created On: {todays_date_html}</p>
                            </div>
                            <div class="col-6" style="text-align: right">
                                <img src="logo.png" class="img-fluid mt-1 logo_img">
                                <br>
                                <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                            </div>
                        </div>
                    </div>
                    <div style="padding: 20px; background-color: #f9f9f9; clear:right"></div>

                    <!-- PERSONAL INFORMATION -->

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0">Personal Information</p>
                            <div style="padding: 20px;">
                                <div class="row">
                                    <div class="col-3 mb-2 text-center" style="color: #2A3F5F"><b>Account Holder's Name</b></div>
                                    <div class="col-3 mb-2 text-center" style="color: #2A3F5F"><b>Account No.</b></div>
                                    <div class="col-3 mb-2 text-center" style="color: #2A3F5F"><b>Bank Name</b></div>
                                    <div class="col-3 mb-2 text-center" style="color: #2A3F5F"><b>Statement Period</b></div>
                                </div>
                                <div class="row">
                                    <div class="col-3 mb-0 text-center" style="text-transform: uppercase;">{bse_personal_information_html['accountholder_name']}</div>
                                    <div class="col-3 mb-0 text-center" style="text-transform: uppercase;">{bse_personal_information_html['account_number']}</div>
                                    <div class="col-3 mb-0 text-center" style="text-transform: uppercase;">{bse_personal_information_html['bank_name']}</div>
                                    <div class="col-3 mb-0 text-center">{bse_personal_information_html['statement_period']}</div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div style="padding: 20px;"></div>

                    <!-- AI SUMMARY -->

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0">AI Summary</p>
                            <div style="padding: 20px;">
                                <div style="padding-left: 50px; padding-top: 40px; padding-bottom: 15px; font-size:20pt">
                                    Below are the points formulated by the AI:
                                </div>
                                <div style="padding-left: 100px; padding-right: 100px;">
                                    {ai_summary_string_html}
                                </div>
                            </div>
                        </div>
                    </div>

                    <div style="padding: 20px;"></div>

                    <!-- ACCOUNT SUMMARY -->

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0">Account Summary</p>
                            <div style="padding: 20px">
                                <div class="table-responsive">
                                    <table class="table border-none">
                                        <tbody>
                                            <tr style="background-color: aliceblue">
                                                <td>Opening Balance</td>
                                                <td>: {summary_metrics_html['opening_balance']}</td>
                                            </tr>
                                            <tr>
                                                <td>Closing Balance</td>
                                                <td>: {summary_metrics_html['closing_balance']}</td>
                                            </tr>
                                            <tr style="background-color: aliceblue">
                                                <td>Average Balance</td>
                                                <td>: {summary_metrics_html['avg_balance']}</td>
                                            </tr>
                                            <tr>
                                                <td>{metrics_overview_amount_html['deb_cred_amt_ratio_order']}</td>
                                                <td>: {metrics_overview_amount_html['deb_cred_amt_ratio']} <b>:</b> 1</td>
                                            </tr>
                                            <tr style="background-color: aliceblue">
                                                <td>Overall Credits</td>
                                                <td>: {summary_metrics_html['overall_credits']}</td>
                                            </tr>
                                            <tr>
                                                <td>Overall Debits</td>
                                                <td>: {summary_metrics_html['overall_debits']}</td>
                                            </tr>
                                            <tr style="background-color: aliceblue">
                                                <td>No. of Credit Transactions</td>
                                                <td>: {summary_metrics_html['credit_count']}</td>
                                            </tr>
                                            <tr>
                                                <td>No. of Debit Transactions</td>
                                                <td>: {summary_metrics_html['debit_count']}</td>
                                            </tr>
                                            <tr style="background-color: aliceblue">
                                                <td>Total Recurring Credits</td>
                                                <td>: {common_functions.to_INR(recurring_inflow[0]['total'])}</td>
                                            </tr>
                                            <tr>
                                                <td>Total Recurring Debits</td>
                                                <td>: {common_functions.to_INR(recurring_outflow[0]['total'])}</td>
                                            </tr>
                                            <tr style="background-color: aliceblue">
                                                <td>Highest Debits</td>
                                                <td>
                                                    :&nbsp;{top_debits_lines_html[0]}<br>
                                                    &nbsp;&nbsp;{top_debits_lines_html[1]}<br>
                                                    &nbsp;&nbsp;{top_debits_lines_html[2]}
                                                </td>
                                            </tr>
                                            <tr>
                                                <td>Highest Credits</td>
                                                <td>
                                                    :&nbsp;{top_credits_lines_html[0]}<br>
                                                    &nbsp;&nbsp;{top_credits_lines_html[1]}<br>
                                                    &nbsp;&nbsp;{top_credits_lines_html[2]}
                                                </td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div style="page-break-before:always;"></div>

                
                <!-- ----------------------------------------- PAGE NO. 2 FRAUD ANALYSIS --------------------------------------------------- -->

                
                <div class="my-border">

                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>

                    <!-- FRAUD ANALYSIS -->

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0"><a id="fraud_analysis">FRAUD ANALYSIS</a></p>
                            <div style="padding: 20px">
                            <a href="#fraud_analysis_records" class= "link_right">Detailed Records</a>
                                <div class="table-responsive" style = "clear: right">
                                    <table class="table table-bordered">
                                        <tbody>
                                            {rules_html_str_all_regions}
                                            {rules_html_india_region}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0">Balance Across Statement Period<br><sup><span style="font-size:0.8em">(With Weekly Moving Average)</span></sup></p>
                            <div style="padding: 20px;">
                                <div class="row">
                                        <img src="graph_images/fig_bal.svg" class="img-fluid">
                                </div>
                                <br><br>
                                <div class="row">
                                    <div>
                                        <div style="background-color: #f9f9f9; padding: 14px; border-radius: 6px;">
                                            <p class="mb-2">Bank Statement Duration: {metrics_for_balance_html['num_months']} months</p>
                                            <ul>
                                                <li><div class="row"><div class="col-3">Highest Balance</div><div class="col-8">: {metrics_for_balance_html['max_bal']}, on {metrics_for_balance_html['max_bal_date']}</div></div></li>
                                                <li><div class="row"><div class="col-3">Lowest Balance</div><div class="col-8">: {metrics_for_balance_html['min_bal']}, on {metrics_for_balance_html['min_bal_date']}</div></div></li>
                                                <li><div class="row"><div class="col-3">Average balance</div><div class="col-8">: {metrics_for_balance_html['avg_bal']}</div></div></li>
                                                <li><div class="row"><div class="col-3">Max credit amount</div><div class="col-8">: {metrics_for_balance_html['max_cred']} on {metrics_for_balance_html['max_cred_date']}</div></div></li>
                                                <li><div class="row"><div class="col-3">Max debit amount</div><div class="col-8">: {metrics_for_balance_html['max_deb']} on {metrics_for_balance_html['max_deb_date']}</div></div></li>
                                                <li><div class="row"><div class="col-3">Average change per month</div><div class="col-8">: {metrics_for_balance_html['pct_change_per_month']}</div></div></li>
                                            </ul>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div style="padding: 60px;"></div>
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>
                <div style="page-break-before:always;"></div>

                <!-- ----------------------------------------- PAGE NO. 2 PIE CHARTS AND WHAT NOT --------------------------------------------------- -->

                <div class="my-border">

                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>
                    
                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0">Overview of Transactions</p>
                            <div style="padding: 20px;">
                                <div>
                                    <img src = 'graph_images/fig_deb_cred.svg' class="img-fluid" style="width:605px;height:auto;">
                                    <img src = 'graph_images/fig_mab.svg' class="img-fluid" style="width:605px;height:auto;">
                                    <img src = 'graph_images/fig_deb_cred_count.svg' class="img-fluid" style="width:605px;height:auto;">
                                </div>
                                <div style="padding: 10px;"></div>
                                <div style="background-color: #f9f9f9; padding: 14px; border-radius: 6px;">
                                    <div class="row text-center">
                                        <div class="row text-center">
                                            <div class="col-3">
                                                <div class="mb-1">Overall Credits</div>
                                                <div class="mb-0" style="font-size: 18px; font-weight: 600;">{summary_metrics_html['overall_credits']}</div>
                                            </div>
                                            <div class="col-3" style="border-left: 1px solid #ccc;">
                                                <div class="mb-1">Overall Debits</div>
                                                <div class="mb-0" style="font-size: 18px; font-weight: 600;">{summary_metrics_html['overall_debits']}</div>
                                            </div>
                                            <div class="col-3" style="border-left: 1px solid #ccc;">
                                                <div class="mb-1">Percent of all Income Spent</div>
                                                <div class="mb-0" style="font-size: 18px; font-weight: 600;">{metrics_overview_focus_html['percent_income_spent']}</div>
                                            </div>
                                            <div class="col-3" style="border-left: 1px solid #ccc;">
                                                <div class="mb-1">Percent of all Income Saved</div>
                                                <div class="mb-0" style="font-size: 18px; font-weight: 600;">{metrics_overview_focus_html['percent_income_saved']}</div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                                <div style="padding: 15px;"></div>
                                <ul>
                                    <li><div class="row"><div class="col-3">Total Months</div><div class="col-8">: {metrics_for_balance_html['num_months']}</div></div></li>
                                    <li><div class="row"><div class="col-3">Months where Credit > Debit (Amt)</div><div class="col-8">: {metrics_overview_amount_html['html_cred_months']}</div></div></li>
                                    <li>{metrics_overview_amount_html['deb_cred_amt_ratio_string']}</li>
                                    <li><div class="row"><div class="col-3">Highest monthly average balance</div><div class="col-8">: {metrics_overview_mab_html['max_mab']}</div></div></li>
                                    <li><div class="row"><div class="col-3">Lowest monthly average balance</div><div class="col-8">: {metrics_overview_mab_html['min_mab']}</div></div></li>
                                </ul>
                                <div style="padding: 15px;"></div>
                                <div style="background-color: #f9f9f9; padding: 14px; border-radius: 6px;">
                                    <div class="row text-center">
                                        <div class="col-4">
                                            <div class="mb-1">Total No. of Transactions</div>
                                            <div class="mb-0" style="font-size: 18px; font-weight: 600;">{metrics_overview_focus_html['total_tran']}</div>
                                        </div>
                                        <div class="col-4">
                                            <div class="mb-1">No. of Credit Transactions</div>
                                            <div class="mb-0" style="font-size: 18px; font-weight: 600;">{summary_metrics_html['credit_count']}</div>
                                        </div>
                                        <div class="col-4" style="border-left: 1px solid #ccc;">
                                            <div class="mb-1">No. of Debit Transactions</div>
                                            <div class="mb-0" style="font-size: 18px; font-weight: 600;">{summary_metrics_html['debit_count']}</div>
                                        </div>
                                    </div>
                                </div>
                                <div style="padding: 15px;"></div>
                                <ul>
                                    <li><div class="row"><div class="col-3">Most Debit Transactions</div><div class="col-8">: {metrics_overview_count_html['max_deb_count']}</div></div></li>
                                    <li><div class="row"><div class="col-3">Least Debit Transactions</div><div class="col-8">: {metrics_overview_count_html['min_deb_count']}</div></div></li>
                                    <li><div class="row"><div class="col-3">Most Credit Transactions</div><div class="col-8">: {metrics_overview_count_html['max_cred_count']}</div></div></li>
                                    <li><div class="row"><div class="col-3">Least Credit Transactions</div><div class="col-8">: {metrics_overview_count_html['min_cred_count']}</div></div></li>
                                    <li>{metrics_overview_count_html['deb_cred_count_ratio_string']}</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                
                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0">Transactions Categorised By Transaction Size   <span style="font-size:0.8em">(In Local Currency)</span></p>
                            <div style="padding: 20px;">
                                <div class="row">
                                    <div class="col-8">
                                        <img src="graph_images/fig_size_pie.svg" class="img-fluid">
                                    </div>
                                    <div class="col-4 mt-4">
                                        <div class="mb-3" style="background-color: #f9f9f9; padding: 14px; border-radius: 6px;">
                                            <p class="mb-2">Total Debit value: {summary_metrics_html['overall_debits']}</p>
                                            <ul>
                                                <li>{metrics_pie_value_html['html_vpie11']} at {metrics_pie_value_html['html_vpie12']}</li>
                                                <li>{metrics_pie_value_html['html_vpie13']} at {metrics_pie_value_html['html_vpie14']}</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Credit value: {summary_metrics_html['overall_credits']}</p>
                                            <ul>
                                                <li>{metrics_pie_value_html['html_vpie21']} at {metrics_pie_value_html['html_vpie22']}</li>
                                                <li>{metrics_pie_value_html['html_vpie23']} at {metrics_pie_value_html['html_vpie24']}.</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Debit count: {summary_metrics_html['debit_count']}</p>
                                            <ul>
                                                <li>{metrics_pie_count_html['html_cpie11']} at ({metrics_pie_count_html['html_cpie12']}) times</li>
                                                <li>{metrics_pie_count_html['html_cpie13']} at ({metrics_pie_count_html['html_cpie14']}) times</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Credit count: {summary_metrics_html['credit_count']}</p>
                                            <ul>
                                                <li>{metrics_pie_count_html['html_cpie21']} at ({metrics_pie_count_html['html_cpie22']}) times</li>
                                                <li>{metrics_pie_count_html['html_cpie23']} at ({metrics_pie_count_html['html_cpie24']}) times</li>
                                            </ul>
                                        </div>
                                    </div>
                                </div>                    
                            </div>
                        </div>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px;">
                        <div class="white-bg">
                            <p class="title mb-0">Transactions Categorised By Mode Of Payment</p>
                            <div style="padding: 20px;">
                                <div class="row">
                                    <img src = 'graph_images/fig_cat_type_deb.svg' class="img-fluid" style="width:605px;height:auto;">
                                    <img src = 'graph_images/fig_cat_type_cred.svg' class="img-fluid" style="width:605px;height:auto;">
                                    <div class="col-4 mt-4">
                                        <div class="mb-3" style="background-color: #f9f9f9; padding: 14px; border-radius: 6px;">
                                            <p class="mb-2">Total Debit value: {summary_metrics_html['overall_debits']}</p>
                                            <ul>
                                                <li>{metrics_pie_value_html['html_vpie31']} at {metrics_pie_value_html['html_vpie32']}</li>
                                                <li>{metrics_pie_value_html['html_vpie33']} at {metrics_pie_value_html['html_vpie34']}</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Credit value: {summary_metrics_html['overall_credits']}</p>
                                            <ul>
                                                <li>{metrics_pie_value_html['html_vpie41']} at {metrics_pie_value_html['html_vpie42']}</li>
                                                <li>{metrics_pie_value_html['html_vpie43']} at {metrics_pie_value_html['html_vpie44']}</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Debit count: {summary_metrics_html['debit_count']}</p>
                                            <ul>
                                                <li>{metrics_pie_count_html['html_cpie31']} at {metrics_pie_count_html['html_cpie32']} transactions</li>
                                                <li>{metrics_pie_count_html['html_cpie33']} at {metrics_pie_count_html['html_cpie34']} transactions</li>
                                            </ul>
                                            <br>
                                            <p class="mb-2">Total Credit count: {summary_metrics_html['credit_count']}</p>
                                            <ul>
                                                <li>{metrics_pie_count_html['html_cpie41']} at {metrics_pie_count_html['html_cpie42']} transactions</li>
                                                <li>{metrics_pie_count_html['html_cpie43']} at {metrics_pie_count_html['html_cpie44']} transactions</li>
                                            </ul>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div style="padding: 0px;"></div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>
                
                <div style="page-break-before:always;"></div>  
                
                <!-- ----------------------------------------- PAGE NO. 3 INFLOW OUTFLOW --------------------------------------------------- -->
                
                <div class="my-border">

                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0">INFLOW AND OUTFLOW ANALYSIS</p>
                            <div style="padding: 60px;">
                                <div class="text-center">
                                    <u><b><text style="font-size:30px">INFLOWS</text></b></u>
                                    <br><br>
                                    {html_inflow_str}
                                </div>
                                <br><br><br>
                                <div class="text-center">
                                    <!-- <u><b><text style="font-size:30px">INFLOW CLUSTERING</text></b></u> -->
                                    <!-- <br><br> -->
                                    {html_inflow_clustering_str}
                                </div>
                                <br><br><br>
                                <div class="text-center">
                                    <u><b><text style="font-size:30px">OUTFLOWS</text></b></u>
                                    <br><br>
                                    {html_outflow_str}
                                <br><br><br>
                                <div class="text-center">
                                    <!-- <u><b><text style="font-size:30px">OUTFLOW CLUSTERING</text></b></u> -->
                                    <!-- <br><br> -->
                                    {html_outflow_clustering_str}
                                </div>
                                <br><br><br>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>
                
                <div style="page-break-before:always;"></div>

                <!-- ----------------------------------------- PAGE NO. 4 TOP 5 MONTHLY & BALANCE GRAPH --------------------------------------------------- -->

                <div class="my-border">

                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0">Top 5 Monthly Debits/Credits</p>
                            <div style="padding: 60px;">
                                <div class="text-center">
                                    <img src="graph_images/fig_monthly_top5_table_1.svg" class="img-fluid">
                                    <br>
                                    <img src="graph_images/fig_monthly_top5_table_2.svg" class="img-fluid">
                                    <br>
                                    <img src="graph_images/fig_monthly_top5_table_3.svg" class="img-fluid">
                                    <br>
                                    <img src="graph_images/fig_monthly_top5_table_4.svg" class="img-fluid">
                                    <br>
                                    <img src="graph_images/fig_monthly_top5_table_5.svg" class="img-fluid">
                                </div>
                            </div>
                        </div>
                    </div>
                    <div style="padding: 100px;"></div>
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>

                <div style="page-break-before:always;"></div>

                <div class="my-border">
                    
                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <div style="padding: 60px;">
                                <div class="text-center">
                                    <img src="graph_images/fig_monthly_top5_table_6.svg" class="img-fluid">
                                    <br>
                                    <img src="graph_images/fig_monthly_top5_table_7.svg" class="img-fluid">
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>

                <div style="page-break-before:always;"></div>
                

                <!-- ----------------------------------------- PAGE NO. 5 - FRAUD ANALYSIS RECORDS -------------------------------------------------- -->

                <div class="my-border">

                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>
                    
                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0"><a id="fraud_analysis_records">FRAUD ANALYSIS RECORDS</a></p>
                            <div style="padding: 10px">
                            <a href="#fraud_analysis" class= "link_right">Back to Fraud Analysis</a>
                            <div style="padding: 60px; clear:right">
                                <div class="text-center">
                                    {rules_records_html_str}
                                </div>                                
                            </div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>
                
                <div style="page-break-before:always;"></div>


                <!-- ----------------------------------------- PAGE NO. 6 - RECURRING -------------------------------------------------- -->

                <div class="my-border">
                    
                    <div class="col-12" style="text-align: right">
                        <img src="logo.png" class="img-fluid mt-1 logo_img">
                        <br>
                        <a href="https://api.arya.ai" class="link_right" style="margin-right:6px">https://api.arya.ai</a>
                    </div>

                    <div class="container-fluid pad-lr" style="margin-bottom: 30px; clear:right;">
                        <div class="white-bg">
                            <p class="title mb-0">RECURRING TRANSACTIONS</p>
                            <div style="padding: 60px;">
                                <div class="text-center">
                                    <u><b><text style="font-size:30px">RECURRING DEBITS</text></b></u>
                                    <br><br>
                                    {html_recurring_outflow_str}
                                </div>
                                <br><br><br>
                                <div class="text-center">
                                    <u><b><text style="font-size:30px">RECURRING CREDITS</text></b></u>
                                    <br><br>
                                    {html_recurring_inflow_str}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-12 text-center">
                            <p style="font-size: 18px; text-align: right">Private & Confidential</p>                    
                        </div>
                    </div>
                </div>
            </body>
        </html>"""



    html_str = html_head_str + html_body_str

    if type(source_pdf) == str:
        filename_suffix = source_pdf.split('/')[-1].split('.')[0]
        filename = 'bsa_' + filename_suffix
    else:
        filename = 'bsa_' + req_id + "_" + str(int(time.time()))

    with open(filename + '.html', 'w', encoding='utf-8') as file:
        file.write(html_str)
    logger.success('HTML file created')

    pdfkit.from_file(filename + '.html', filename + '.pdf', options={'enable-local-file-access':None,
                                                                    'page-height':750,
                                                                    'page-width':520,
                                                                    'disable-smart-shrinking':True})
    logger.success('HTML to PDF conversion comlpete. PDF saved\n')

    #Convert PDF bytes to base64
    with open(filename + '.pdf', 'rb') as pdf_file:
        pdf_base64 = base64.b64encode(pdf_file.read()).decode('utf-8')

    try:
        #Delete HTML, SVG and PDF files
        shutil.rmtree('graph_images')
        os.remove(filename + '.html')
        if req_id:
            os.remove(filename + '.pdf')
        else:
            os.makedirs('output_files', exist_ok=True)
            cwd = os.getcwd()
            dest = cwd + '\\output_files'
            shutil.move(os.path.join(cwd, filename + '.pdf'), os.path.join(dest, filename + '.pdf'))
    except:
        print('Helper files were not removed.')
        pass

    return pdf_base64