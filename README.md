# bsa_uk
Bank Statement Analyzer for UK

database mongo 
    applications - output of cumulative report analysis
    Transactions - output of standardizer

terminologies
        MCA_LIST - mca keyword transations 
        LOAN_LIST - loan keyword match list
        COLLECTION_LIST - collection transations
        COMPANY_STOPWORDS - before nontrue is checked 
        default_company_keywords - nontrue keywords
        non_true_exception_keywords - dont consider it as nontrue
        category_keywords - not in use
        type_keywords - only Returned Transaction and Transfer Transaction inuse 
        negation_keywords - not in use
        CIAS, experian, shareholder, overdraft 

important api rules
        merged pdf not allowed
        only non true can be chaged after report generation 
        config file is not on git repo of any bsa codes/utils/config.py



directory - "code" folder
1 - main api - standardizer
        uvicorn api.rest_server:app --port 8720 --reload
        url - http://127.0.0.1:8720/api/v1/bank_analyzer

        balance brough forward important for balance calculation
        where balance is empty in some statments


        folder name - codes


        1 - gets input to /api/v1/bank_analyzer (function name "api")
            used inputs - request_id, start_time, doc_base64, doc_type, report_type, non_true_txn_keywords, start_page, end_page, app_id
        
        2 - iterates each pdf and processes in parallel using (process_pdf_sync function)
        3 - return_type - only json_app in use 
        4 - json_to_df.convert_df_to_json for dict input
        5 - analyzer_v7.analyze convert pdf to dataframe






2 - cumulative report analysis
        uvicorn helper_apis.cumulative_report.app:app --port 8725 --reload
        http://127.0.0.1:8725/api/v1/generate_cumulative_report

        folder name - cumulative_report

        calls only send_bsa_json_app function
        
        - Basic Information
                directly from database
        
        - Account Summary
                from dataframe Transactions
        
        - Transactions
                directly from Transactions merage with all months
        
        - Transaction Summary
                calculated using Transactions monthwise and then total
        
        - Balance Trends
                balance related calculation 
                Monthly Percent Change is just chnage in debit and credit percent

        - Daily balances
                datewise opening, closing balance and overdraft balance and closing balance of true Transactions
        
        - Daily balances without Non True
                not in use
        
        - Monthly Top5 Transactions
                months wise top 5 credits and debits with amount and paticuler
        
        - Inflow Transactions
                repeated Transaction of credit with a repeat thresthold 
        
        - Outflow Transactions
                repeated Transaction of debit with a repeat thresthold

        - Recurring Credits
                monthly recurring credits
        
        - Recurring Debits
                monthly recurring debits
        
        - Fraud Analysis
                anomilies with debit credit balance calculation 

        - Returned Transactions
                keyword check returned Transactions
        
        - final_df_json
                the whole table
        
        - Transfer Transaction
                made new column and then keyword check "transfer Transactions" 
        
        - Non True Transactions
                keyword check in (Non True Transactions) list
        
        - MCA Transactions
                just mca keyword match
                companies list and monthly summary

        - Loan Transactions Automation
                keyword match from loan list used for automation api
        
        - Loan Transactions
                keyword match from loan list
        
        - Collection Transactions
                keyword match from collection list

        - HMRC Transactions Automation
                keyword match from hmrc list for automation api

        - HMRC Transactions
                keyword match from hmrc list
                
        - Balance Forecast Graph
                graph forecast
        
        - Balance Trends Graph
                violin plot and summary of data frame monthly

        - Transaction Summary Graph
                total transaction summary and credit to debit ration pie plot
                transation,amount with month graph

        - Basic Information Monthwise
                monthwise basic information
        
        - Average Monthly Credits
                average over all months
        
        - AI Summary
                basic llm summary


3 - bsa automation
        uvicorn helper_apis.automation_api.app:app --port 8730 --reload
        http://127.0.0.1:8730/api/v1/bsa_automation

        folder name - automation_api
        - accountNumberConsistency  
                unique account number found and number of account number

        - allStatementsReconciled
                total statements, working statemnts and ReconciledCheck which
                check if both are equal

        - startingEndingBalanceMatches 
                tally check with given balances and dataframe balances

        - companyNameValidation 
                validate if all all non true tranx sarts with specific suffixes 
        
        - minimumMonthlyAverageTurnover
                overallAverageMonthlyCredits and minimumMonthlyTurnoverCheck is just a greater than min turn over value check
        
        - minimumAverageDailyBalance
                Calculate overall average daily balance across all documents and check against minimum threshold. 
                it is calculated based on overdraft balance

        - maximumNegativeDays
                Calculate maximum negative balance days across all documents in the last 6 months.
                and does a negativeDaysCheck check

        - accountNumbers 
                get all accouint number in a list 
        
        - overdraftLimits 
                Extract overdraft limits organized by account number across all documents monthwise ( overdraft limit is given monthwise )

        - loansInfo
                get list of account number and loan data as explained below
                Analyze loan transactions company-wise with latest transaction, frequency and transaction amount. loan is identified by keyword. 
                loan info is credit

        - loansRepaymentInfo 
                Extract loan transaction information by account number.
                loan repayment is debit

        - hmrcPaymentsInfo 
                Extract HMRC payment transaction information organized by account number 
                hmrc is extracted by keyword
                monthly check present or not
        
        - bouncedTransactionsInfo
                Extract bounced/returned transactions information organized by account number.
                bounce identified by keyword
        
        - negativeDaysInfo
                Extract monthly negative balance days organized by account number.

        - aiSummaryInfo
                basic summary on cumulative report

        - metricsData
                grossProfit total (debit - credit)
                avgMonthlyRevenue credits 
                avgMonthlyExpenses debits
                basic stats for statment
        
        - combinedMetrics
                stats for different accounts number 
        


4 - daily balance calculator after changing non true transactions 
        uvicorn helper_apis.balance_calc.app:app --host 0.0.0.0 --port 9050 --workers 2
        http://127.0.0.1:9050/balance_calculator

        folder name - balance_calc
        1 - recalculates opening closing daily balance , total_non_true_credits and no_non_true_credits after changing non true transactions 
        2 - groupby logic date and last transaction and if any balance empty take previous balance


5 - date trim report
        uvicorn helper_apis.date_trim_api.app:app --host 0.0.0.0 --port 9032 --workers 2
        http://127.0.0.1:9032/trim_with_dates

        folder name - date_trim_api
        1 - based of the date recalculates the extire generate report (generate_cumulative_report)


6 - for json notrue input
        uvicorn helper_apis.bsa_non_true.app:app --host 0.0.0.0 --port 9031 --workers 2
        http://127.0.0.1:9031/extract_non_true

        folder name - bsa_non_true
        1 - extract required fields from input json
        2 - create a non true list from all the extracted keywords
    

7 - for pdf nontrue input 
        uvicorn helper_apis.experian_info_extraction.app:app --host 0.0.0.0 --port 9033 --workers 2
        http://127.0.0.1:9033/api/v1/experian_info_extraction

        folder name - experian_info_extraction
        1 - extract directors name , company name using openai  
        2 - overdraft limit is extracted from entity parsor



