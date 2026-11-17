cd /home/ubuntu/bsa_uk/codes
uvicorn helper_apis.automation_api.app:app --host 0.0.0.0 --port 9035 --workers 2