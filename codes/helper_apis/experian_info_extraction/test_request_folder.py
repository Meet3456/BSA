import asyncio
import base64
import json
import sys
from pathlib import Path
import requests
from typing import Dict

from helper_apis.experian_info_extraction.ai_process import Analyzer

# ================== CONFIG ==================

FOLDER_PATH = "/home/aditi/Documents/Projects/BSA-Test_files/Multiple-acc"

SERVER_URL = "http://127.0.0.1:8000/api/v1/experian_info_extraction"
MODE = "server"  # or "local"

REF_ID = "manual_batch_test"
REQ_ID_PREFIX = "req_batch_3_"

# ===========================================

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_DIR))


# ---------- Helpers ----------

def encode_document(pdf_path: Path) -> str:
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    return base64.b64encode(pdf_path.read_bytes()).decode("utf-8")


def build_payload(pdf_path: Path, req_id: str) -> Dict:
    return {
        "ref_id": REF_ID,
        "req_id": req_id,
        "docs_base64": [encode_document(pdf_path)],
    }


def save_response(pdf_path: Path, response: Dict):
    output_path = pdf_path.with_suffix("")  # remove .pdf
    output_file = f"{output_path}_json.json"
    
    with open(output_file, "w") as f:
        json.dump(response, f, indent=2)


# ---------- Main Logic ----------

def main():
    folder = Path(FOLDER_PATH)

    if not folder.exists():
        print(f"Folder not found: {folder}")
        return

    pdf_files = list(folder.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    print(f"Found {len(pdf_files)} PDF files.\n")

    for idx, pdf_path in enumerate(pdf_files):
        print(f"Processing: {pdf_path.name}")

        req_id = f"{REQ_ID_PREFIX}{idx}"

        try:
            payload = build_payload(pdf_path, req_id)

            if MODE == "server":
                response = requests.post(SERVER_URL, json=payload, timeout=120)
                response.raise_for_status()
                result = response.json()
            else:
                result = asyncio.run(Analyzer.run(payload))

            save_response(pdf_path, result)

            print(f"Saved: {pdf_path.stem}_json.json\n")

        except Exception as e:
            print(f"Failed for {pdf_path.name}: {e}\n")


if __name__ == "__main__":
    main()
