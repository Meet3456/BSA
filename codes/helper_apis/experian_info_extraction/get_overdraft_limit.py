import helper_apis.experian_info_extraction.entities_parser as entities_parser
import helper_apis.experian_info_extraction.cais_structured_helper as cais_structured_helper
import requests
import time
import math
import json
import os
from datetime import datetime

# post_url = "https://arya-bsa-uk-1.cognitiveservices.azure.com/formrecognizer/documentModels/prebuilt-read:analyze?api-version=2023-07-31&stringIndexType=textElements"
# apim_key = "6dyEmHWhqL9mkK3tpvWVkl9egj30xVeutGADzMIV9pPGRvxx3nPWJQQJ99BFACmepeSXJ3w3AAALACOGNoTP"

post_url = 'https://bsa-uk-layout.cognitiveservices.azure.com/documentintelligence/documentModels/prebuilt-read:analyze?api-version=2024-11-30&features=ocr.highResolution'
apim_key = "1WUDLQJ1cp0PuJFhz9fCtpKMDPpoMC7YGP7OoPEGOUyBxvQDiHn1JQQJ99BJACmepeSXJ3w3AAALACOG33rg"

def cais(azure_json):
    lines = []

    for page_idx, page in enumerate(azure_json['analyzeResult']['pages']):
        for line in page['lines']:
            poly = line['polygon']
            xs = poly[0::2]
            ys = poly[1::2]
            y_min = min(ys)
            lines.append({
                'content': line['content'],
                'boundingBox': poly,
                'page': page_idx,
                'x': min(xs),
                'y': math.ceil(y_min * 100) / 100
            })

    lines = sorted(lines, key=lambda x: (x['page'], x['y'], x['x']))
    
    print(f"\nTotal lines extracted from Azure JSON: {len(lines)}", flush=True)

    parser = entities_parser.Parser()
    try:
        blocks = cais_structured_helper.extract_cais_blocks_structured(
            lines,
            parser.clean_field_value
        )
    except Exception as exc:
        print(f"[Structured CAIS] Failed, falling back to legacy parser: {exc}", flush=True)
        blocks = []

    if not blocks:
        print("[Structured CAIS] No usable blocks found, using legacy parser", flush=True)
        blocks = parser.extract_cais_blocks(lines)
    else:
        print(f"[Structured CAIS] Using {len(blocks)} structured blocks", flush=True)

    if len(blocks) == 0:
        ent_data = {
            'credit_limit': None,
            'overdraft_detected': False,
            'is_unique': False,
            'total_accounts_found': 0,
            'message': 'No overdraft limit detected in CAIS report', 
        }
        return ent_data
    
    credit_limit, is_unique = parser.filter_bank_current_accounts(blocks)
    
    if is_unique and credit_limit is not None:
        ent_data = {
            'credit_limit': credit_limit,
            'overdraft_detected': True,
            'is_unique': True,
            'total_accounts_found': len(blocks),
            'message': 'Unique Overdraft limit detected in CAIS report', 
        }
    elif is_unique and credit_limit is None:
        ent_data = {
            'credit_limit': None,
            'overdraft_detected': True,
            'is_unique': True,
            'total_accounts_found': len(blocks),
            'message': 'Unique overdraft account detected, but credit limit could not be extracted', 
        }
    else:
        ent_data = {
            'credit_limit': None,
            'overdraft_detected': True,
            'is_unique': False,
            'total_accounts_found': len(blocks),
            'message': 'Multiple Overdraft limits detected in CAIS report',
        }
    
    return ent_data

def process_read_layout_old(image_data, language='en'):
    headers = {'Ocp-Apim-Subscription-Key': apim_key, 'Content-Type': 'application/octet-stream'}
    params = {'language': language}
    response = requests.post(post_url, headers=headers, params=params, data=image_data)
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
    
def process_read_layout(image_data, language='en', req_id=None, doc_index=0):
    headers = {'Ocp-Apim-Subscription-Key': apim_key, 'Content-Type': 'application/octet-stream'}
    params = {'language': language}
    response = requests.post(post_url, headers=headers, params=params, data=image_data)
    response.raise_for_status()

    operation_url = response.headers["Operation-Location"]
    analysis = {}
    
    while True:
        response_final = requests.get(operation_url, headers=headers)
        response_final.raise_for_status()
        analysis = response_final.json()

        if "analyzeResult" in analysis:
            break
        if analysis.get("status") == "failed":
            break

        time.sleep(0.5)

    return analysis

def extract_overdraft_limits(pdf_bytes_list):
    for source in pdf_bytes_list:
        azure_json = process_read_layout(source, language='en')
        # print(f"azure_json, {azure_json}", flush=True)
        print("clock time",datetime.now().strftime("%A, %Y-%m-%d %H:%M:%S"))
        print("final_page_count_overdraft = ",len(azure_json['analyzeResult']['pages']))
        overdraft_data = cais(azure_json)
        if overdraft_data['is_unique']:
            return overdraft_data
    return overdraft_data
