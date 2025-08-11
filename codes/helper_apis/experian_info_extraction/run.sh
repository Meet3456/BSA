cd /home/ubuntu/bsa_uk/codes
uvicorn helper_apis.experian_info_extraction.app:app --host 0.0.0.0 --port 9033 --workers 2