import requests, json
# LOGS_URL = "http://localhost:8000/webhook"
LOGS_URL = "https://maxcap--qa.sandbox.my.salesforce-sites.com/services/apexrest/aryasso/webhook"
logs_headers = {
    "Content-Type": "application/json"
}



def update_logs(content_logs,ref_id):
    try:
        payload = {     "event_logs": content_logs,
                            "ref_id": ref_id  }
        response = requests.post(LOGS_URL, headers=logs_headers,data=json.dumps(payload))
    except:
        print("Error while sending logs")