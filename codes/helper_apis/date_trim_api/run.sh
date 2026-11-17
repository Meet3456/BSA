cd /home/ubuntu/bsa_uk/codes
uvicorn helper_apis.date_trim_api.app:app --host 0.0.0.0 --port 9032 --workers 2