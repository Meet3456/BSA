cd /home/ubuntu/bsa_uk/codes
uvicorn helper_apis.balance_calc.app:app --host 0.0.0.0 --port 9050 --workers 2
