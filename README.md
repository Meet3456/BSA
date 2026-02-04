# bsa_uk
Bank Statement Analyzer for UK



directory - code folder
main api - standardizer
    uvicorn api.rest_server:app --port 8720 --reload
    url - http://127.0.0.1:8720/api/v1/bank_analyzer

cumulative report analysis
    uvicorn helper_apis.cumulative_report.app:app --port 8725 --reload
    http://127.0.0.1:8725/api/v1/generate_cumulative_report

bsa automation
    uvicorn helper_apis.automation_api.app:app --port 8730 --reload
    http://127.0.0.1:8730/api/v1/bsa_automation

daily balance calculator after changing non true transactions 
    uvicorn helper_apis.balance_calc.app:app --host 0.0.0.0 --port 9050 --workers 2

    http://127.0.0.1:8730/trim_with_dates
    