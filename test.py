import requests
import json
import base64,time
import glob, os
print("in")
url = "http://0.0.0.0:9030/api/v1/bank_analyzer"

for pdf_path in glob.glob("/home/savio/savio/bsa_uk_imp_files/RE_bank_wise_classification/HANDELSBANKEN/*.pdf"):
  time.sleep(5)
  # pdf_path = "/home/savio/savio/bsa_uk_imp_files/RE_bank_wise_classification/alica/BusAcctSt_38136_1776080478_1776080388_Allica_Statement_00393665_2026-02-01_2026-02-28.pdf"
  with open(pdf_path, "rb") as pdf_file:
      pdf_bytes = pdf_file.read()
      pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")


  payload = json.dumps({
    "req_id": "12345",
    "docs_base64": [pdf_base64],
    "doc_type": "pdf",
    "report_type": "json_app",
    "non_true_txn_keywords": [
            "MR SHANE CHARLES HULL",
            "C S ABSEILING CLEANING & SUPPORT SERVICES LTD",
            "experian"
        ]
  })
  headers = {
    'Content-Type': 'application/json'
  }
  s1 = time.time()
  response = requests.request("POST", url, headers=headers, data=payload)
  print(time.time() - s1)
  # print(response.text)


  if response.status_code == 200:
      response_json = response.json()

      # Create output file path (same folder as PDF)
      json_path = os.path.splitext(pdf_path)[0] + "_output.json"

      # Save JSON response
      with open(json_path, "w") as json_file:
          json.dump(response_json, json_file, indent=4)

      print(f"Saved: {json_path}")
  else:
      print(f"Failed for {pdf_path} | Status Code: {response.status_code}")