import requests
import json
import base64

pdf_path = "./GOBALFA FOOD & WINE LTD_AS 4431.pdf"

with open(pdf_path, "rb") as pdf_file:
    pdf_bytes = pdf_file.read()
    pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")

url = "http://0.0.0.0:9030/api/v1/bank_analyzer"

payload = json.dumps({
  "req_id": "12345",
  "docs_base64": [pdf_base64, pdf_base64, pdf_base64, pdf_base64, pdf_base64],
  "doc_type": "pdf",
  "report_type": "json_app",
  "non_true_txn_keywords": [
    "BOXGROVE VILLAGE STORES & CAFE LTD",
    "THE FAB FOOD BAKERY CO LTD",
    "ROGATE VILLAGE STORES LTD",
    "WARNHAM VILLAGE STORES LTD",
    "KIRDFORD VILLAGE"
  ]
})
headers = {
  'Content-Type': 'application/json'
}

response = requests.request("POST", url, headers=headers, data=payload)

# print(response.text)
