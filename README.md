# bsa_uk
Bank Statement Analyzer for UK



directory - "code" folder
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
    http://127.0.0.1:9050/balance_calculator

date trim report
    uvicorn helper_apis.date_trim_api.app:app --host 0.0.0.0 --port 9032 --workers 2
    http://127.0.0.1:9032/trim_with_dates

for json notrue input
    uvicorn helper_apis.bsa_non_true.app:app --host 0.0.0.0 --port 9031 --workers 2
    http://127.0.0.1:9031/extract_non_true
    
for pdf nontrue input
    uvicorn helper_apis.experian_info_extraction.app:app --host 0.0.0.0 --port 9033 --workers 2
    http://127.0.0.1:9033/api/v1/experian_info_extraction



