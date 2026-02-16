# bsa_uk
Bank Statement Analyzer for UK

database mongo 
    applications - output of cumulative report analysis
    transations - output of standardizer

directory - "code" folder
1 - main api - standardizer
        uvicorn api.rest_server:app --port 8720 --reload
        url - http://127.0.0.1:8720/api/v1/bank_analyzer

2 - cumulative report analysis
        uvicorn helper_apis.cumulative_report.app:app --port 8725 --reload
        http://127.0.0.1:8725/api/v1/generate_cumulative_report

        folder name - cumulative_report

        calls only send_bsa_json_app function
        
        - Basic Information
                directly from database
        
        - Account Summary
                from dataframe transations
        
        - Transactions
                directly from transations merage with all months
        
        - Transaction Summary
                calculated using transations monthwise and then total
        
        - Balance Trends
                balance related calculation (Monthly Percent Change??)

        - Daily balances
                datewise opening, closing balance and overdraft balance and close true??
        
        - Daily balances without Non True
                ???
        
        - Monthly Top5 Transactions
                months wise top 5 credits and debits with amount and paticuler
        
        - Inflow Transactions
                all credit transation with date, paticular and amount what is "Stripe Payments Uk Xp" ??
        
        - Outflow Transactions
                all debit transation with date, paticular and amount what is "Stripe Payments Uk Xp" ??

        - Recurring Credits
                how is it identified??
        
        - Recurring Debits
                doubt
        
        - Fraud Analysis
                anomilies with debit credit balanace calculation right

        - Returned Transactions
                keyword check returned transations
        
        - final_df_json
                ??
        
        - Transfer Transaction
                ?? keyword check 
        
        - Non True Transactions
                explain ?
        
        - MCA Transactions
                just mca keyword match
                companies list and monthly summary

        - Loan Transactions Automation
                
        

        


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



