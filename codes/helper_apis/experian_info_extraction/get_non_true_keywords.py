import helper_apis.experian_info_extraction.config as config
import requests
import re
import json
import time
import utils.setup_openai as setup_openai
import io
from PyPDF2 import PdfReader, PdfWriter
# from config import SYSTEM_PROMPT, openapi_key
import openai
import traceback
from helper_apis.experian_info_extraction.key import openapi_key, openapi_url
# import config
from datetime import datetime



def process_read_layout_old(image_data, language='en'):
    headers = {'Ocp-Apim-Subscription-Key': config.apim_key, 'Content-Type': 'application/octet-stream'}
    params = {'language': language}
    response = requests.post(config.post_url, headers=headers, params=params, data=image_data)
    response.raise_for_status()

    operation_url = response.headers["Operation-Location"]
    analysis = {}
    poll = True
    while poll:
        response_final = requests.get(operation_url, headers=headers)
        analysis = response_final.json()

        if "analyzeResult" in analysis:
            poll = False
        if "status" in analysis and analysis['status'] == 'failed':
            poll = False
        time.sleep(2)
    return analysis

def get_layout_general(input_data, language='en'):
    page_texts = []
    result_json = process_read_layout(input_data, language)

    print("Response obtained from Azure")
    if result_json['status'] == 'succeeded':
        for para in result_json['analyzeResult']['pages']:
            page_content = "\n".join(line['content'] for line in para['lines'])
            page_texts.append(page_content)
        # with open("output.txt", "w", encoding="utf-8") as f:
        #     f.write("\n\n".join(page_texts))

    return page_texts

def process_read_layout(image_data, language='en'):
    headers = {'Ocp-Apim-Subscription-Key': config.apim_key, 'Content-Type': 'application/octet-stream'}
    params = {'language': language}
    response = requests.post(config.post_url, headers=headers, params=params, data=image_data, timeout=60)
    response.raise_for_status()

    operation_url = response.headers["Operation-Location"]
    analysis = {}
    start_time = time.time()
    max_wait_seconds = 90

    while True:
        response_final = requests.get(operation_url, headers=headers, timeout=60)
        response_final.raise_for_status()
        analysis = response_final.json()

        if "analyzeResult" in analysis:
            break
        if analysis.get("status") == "failed":
            break
        if time.time() - start_time > max_wait_seconds:
            raise TimeoutError("Azure layout analysis timed out")

        time.sleep(0.5)

    return analysis
def save_first_and_last_pages(source_pdf_bytes, req_id, index):
    if isinstance(source_pdf_bytes, str):  # For running in Jupyter
        with open(source_pdf_bytes, "rb") as file:
            source_pdf_bytes = file.read()

    # Creating file-like stream for bytes to pass to PdfReader()
    stream = io.BytesIO(source_pdf_bytes)
    reader = PdfReader(stream)

    total_pages = len(reader.pages)
    writer = PdfWriter()

    # Add first 3 pages
    for i in range(min(3, total_pages)):
        writer.add_page(reader.pages[i])

    # Add last 3 pages (avoid duplicates if total_pages <= 6)
    start_last_pages = max(total_pages - 3, 3)  # ensures we don't re-add from first pages
    for i in range(start_last_pages, total_pages):
        writer.add_page(reader.pages[i])

    final_page_count = len(writer.pages)
    print("clock time",datetime.now().strftime("%A, %Y-%m-%d %H:%M:%S"))
    print("final_page_count_extract_keywords = ",final_page_count)
    # Write to output stream
    output_stream = io.BytesIO()
    writer.write(output_stream)
    output_stream.seek(0)

    return output_stream.getvalue()


def get_text_from_azure(source):
    if type(source) == str:  # For running in Jupyter
        print(f"Reading PDF from {source}")
        with open(source, 'rb') as file:
            source = file.read()
    print("PDF read successfully")

    text_list = get_layout_general(source, 'en')
    print("Text extracted from Azure")
    return text_list


GENERIC_ERROR_MSG = "Error: Temporary issue in Arya.ai extraction service. Please try again later."

PROMPT_TEMPLATE = """You are an expert information-extraction engine. From the given text, identify and extract:

1) All directors' names — a director is any person explicitly described as a director, board member, or equivalent governing role of a company in the text. Include current and previous directors. Preserve original spelling and casing. Remove duplicates in the output.

2) All company / legal entity names — a company is any named business, organisation, or registered legal entity (e.g., Pvt Ltd, Limited, Ltd., LLP, LLC, Inc., PLC, GmbH, SAS, S.A., BV, Pte. Ltd., Co., Corporation, Bank, Insurance Co., government-owned corporation, or subsidiary). 
Include:
- Current company names
- Previous names
- Trading names
- Group or parent company names
- Lender, mortgagee, or security trustee names
- Subsidiaries and aliases
Preserve original spelling and casing from the text. Remove duplicates in the output.

Rules:
- Use only names explicitly present in the text; do not infer or guess.
- Include all unique names from anywhere in the document.
- If none found, return empty lists.
- Output must be valid minified JSON with no extra text, no markdown, and no explanations.

Output format (exactly):
{"director_name":["<string>","<string>"],"company_name":["<string>","<string>"]}

Now extract from this text:
{TEXT}"""

def build_payload(text: str):
    prompt = PROMPT_TEMPLATE.replace("{TEXT}", text)
    return {
        "messages": [
            {"role": "system", "content": "You are precise and always return valid JSON with no extra text."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 200,
        "temperature": 0,
        "top_p": 1
    }

def post_with_retries(payload, retries=2, timeout=15):
    headers = {"Content-Type": "application/json", "api-key": openapi_key}
    for attempt in range(1, retries + 1):
        try:
            resp = requests.post(openapi_url, headers=headers, json=payload, timeout=timeout)
            if resp.status_code == 200:
                return resp.json()
            if 500 <= resp.status_code < 600 and attempt < retries:
                time.sleep(1.5 ** attempt)
                continue
            raise RuntimeError("Upstream error")
        except (requests.Timeout, requests.ConnectionError):
            if attempt == retries:
                raise
            time.sleep(1.5 ** attempt)
    raise RuntimeError("Failed after retries")

def extract_json_block(text: str):
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return text
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("No JSON found")
    return m.group(0)

def parse_and_validate(content: str):
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = json.loads(extract_json_block(content))
    if not isinstance(data, dict) or "director_name" not in data or "company_name" not in data:
        raise ValueError("Missing required keys")
    return {
        "director_name": [n.strip() for n in data["director_name"] if isinstance(n, str) and n.strip()],
        "company_name": [n.strip() for n in data["company_name"] if isinstance(n, str) and n.strip()]
    }

def get_keywords_from_openai(text: str):
    try:
        payload = build_payload(text)
        api_json = post_with_retries(payload)
        choice = api_json["choices"][0]["message"]["content"]
        return parse_and_validate(choice)
    except Exception:
        traceback.print_exc()
        return {"error": GENERIC_ERROR_MSG}

def extract_keywords(pdf_bytes_list, req_id=None):
    final_directors = set()
    final_companies = set()

    for index, source in enumerate(pdf_bytes_list):
        first_page_bytes = save_first_and_last_pages(source, req_id, index)

        text_list = get_text_from_azure(first_page_bytes)
        for text in text_list:
            extracted = get_keywords_from_openai(text)
            if "error" not in extracted:
                final_directors.update(extracted["director_name"])
                final_companies.update(extracted["company_name"])

    keywords_lst = list(final_directors) + list(final_companies)
    print(f"Extracted keywords: {keywords_lst}")

    # return {
    #     "director_name": sorted(final_directors),
    #     "company_name": sorted(final_companies)
    # }
    return keywords_lst


    
