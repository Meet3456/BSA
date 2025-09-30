cd /home/ubuntu/bsa_uk/codes
uvicorn helper_apis.cumulative_report.app:app --host 0.0.0.0 --port 9034 --workers 2