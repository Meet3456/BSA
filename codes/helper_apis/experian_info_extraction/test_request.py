"""Utility to encode PDFs and test the Experian extraction API via hardcoded paths."""

import asyncio
import base64
import json
import sys
from pathlib import Path
import requests
from typing import List, Dict

# 1. SETUP PATHS - Add your file paths here
FILE_PATHS = [
    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/new_format/006R500000NorDZIAZ 1.pdf"
    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/pdf_nontrue_files/069Pu00000KMBCbIAP_0.pdf", 
    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/pdf_nontrue_files/069Pu00000KEZP0IAP_0.pdf"
    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/pdf_nontrue_files/069Pu00000KM656IAD_0.pdf"

    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/pdf_nontrue_files/069Pu00000KMBCbIAP_0.pdf"

    # "/home/aditi/Documents/Projects/BSA-Test_files/Unique-non-zero/LimitedBusinessRiskAJCSLOGISTICSLT_check.pdf"

    # "/home/aditi/Documents/Projects/bsa_uk 2/codes 1/codes/sample_files_for_each_api/new_format/006R500000NaP4HIAV.pdf"

    # "/home/aditi/Documents/Projects/BSA-Test_files/Unique-non-zero/LimitedBusinessRiskAJCSLOGISTICSLT_check.pdf"

    # new format
    # "sample_files_for_each_api/new_format/RiskReport_2026_04_10_10_40_14.pdf"
    "sample_files_for_each_api/new_format/RiskReport_2026_04_10_10_43_38.pdf"
    ]

# Configure settings
SERVER_URL = "http://127.0.0.1:8000/api/v1/experian_info_extraction"
MODE = "server"  # Change to "local" to bypass the API and run logic directly
REF_ID = "manual_test_02"
REQ_ID = "req_12"

# Ensure the root directory is in sys.path for imports
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_DIR))

from helper_apis.experian_info_extraction.ai_process import Analyzer

def encode_documents(pdf_paths: List[str]) -> List[str]:
    docs_base64 = []
    for pdf_path in pdf_paths:
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path.absolute()}")
        # Read bytes, encode to base64, then decode to utf-8 string
        encoded_string = base64.b64encode(path.read_bytes()).decode("utf-8")
        docs_base64.append(encoded_string)
    return docs_base64

def build_request_payload(pdf_paths: List[str], ref_id: str, req_id: str) -> Dict[str, str]:
    return {
        "ref_id": ref_id,
        "req_id": req_id,
        "docs_base64": encode_documents(pdf_paths),
    }

def main() -> None:
    # 2. GENERATE PAYLOAD
    try:
        payload = build_request_payload(FILE_PATHS, REF_ID, REQ_ID)
        print(f"Encoded {len(payload['docs_base64'])} documents successfully.")
    except Exception as e:
        print(f"Encoding Error: {e}")
        return

    # 3. EXECUTE
    if MODE == "server":
        print(f"Sending request to {SERVER_URL}...")
        try:
            response = requests.post(SERVER_URL, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
        except Exception as e:
            print(f"HTTP Request failed: {e}")
            return
    else:
        print("Invoking Analyzer.run locally...")
        result = asyncio.run(Analyzer.run(payload))

    # 4. PRINT RESULT
    print("\n--- Response ---")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()