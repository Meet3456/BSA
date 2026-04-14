import requests
import base64
import json
import time
import os

# API endpoint
url = "http://127.0.0.1:9033/api/v1/experian_info_extraction"

# Folder containing PDFs
PDF_FOLDER = "/home/savio/savio/bsa_uk_imp_files/experian_with_json_april_10/"

# Convert file to base64
def file_to_base64(file_path):
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

# Headers
headers = {
    "Content-Type": "application/json"
}

# Get all PDF files
pdf_files = [f for f in os.listdir(PDF_FOLDER) if f.endswith(".pdf")]

for pdf in pdf_files[:76]:
    file_path = os.path.join(PDF_FOLDER, pdf)

    try:
        encoded_file = file_to_base64(file_path)

        payload = {
            "req_id": "12345",
            "ref_id": pdf,
            "docs_base64": [encoded_file]
        }

        print(f"\nProcessing: {pdf}")

        start_time = time.time()

        response = requests.post(url, headers=headers, data=json.dumps(payload))

        end_time = time.time()
        total_time = end_time - start_time

        print("Status Code:", response.status_code)

        # Prepare output file path (same name, .json extension)
        output_file = os.path.join(PDF_FOLDER, pdf.replace(".pdf", "new.json"))

        try:
            response_data = response.json()
        except:
            response_data = {"raw_response": response.text}

        # Save response to JSON file
        with open(output_file, "w") as f:
            json.dump(response_data, f, indent=4)

        print(f"Saved output to: {output_file}")
        print(f"Execution Time: {total_time:.3f} seconds")

    except Exception as e:
        print(f"Error processing {pdf}: {str(e)}")