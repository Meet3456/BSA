cd /home/ubuntu/bsa_uk/codes/api
uvicorn rest_server:app --host 0.0.0.0 --port 9030 --workers 2