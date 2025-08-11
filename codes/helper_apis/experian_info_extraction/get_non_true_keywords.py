import helper_apis.experian_info_extraction.config as config
import requests
import json
import time
import utils.setup_openai as setup_openai
import io
from PyPDF2 import PdfReader, PdfWriter
# from config import SYSTEM_PROMPT, openapi_key
import openai


def process_read_layout(image_data, language='en'):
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
    text = ""
    result_json = process_read_layout(input_data, language)
    # print(f"Result JSON: {result_json}")

    print("Response obtained from Azure")
    if result_json['status'] == 'succeeded':
        for page_number, para in enumerate(result_json['analyzeResult']['pages']):
            for line_number, line in enumerate(para['lines']):
                # print(f"Page {page_number}, Line {line_number}: {line['content']}")
                text = text + "\n" + line['content']
    return text

def save_first_page(source_pdf_bytes, req_id, index):
    # six_page_pdf_saved = False
    # first_page_saved = False

    if type(source_pdf_bytes) == str:  # For running in Jupyter
        with open(source_pdf_bytes, "rb") as file:
            source_pdf_bytes = file.read()

    # Creating file-like stream for bytes to pass to PdfReader()
    stream = io.BytesIO(source_pdf_bytes)
    reader = PdfReader(stream)

    # Writing first 2 and last 2 pages to PdfWriter() and saving them in a file
    writer = PdfWriter()
    writer.add_page(reader.pages[0])
    # writer.write(f'first_page_{req_id}_{index}.pdf')
    # first_page_saved = True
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

    text = get_layout_general(source, 'en')
    print("Text extracted from Azure")
    return text


def get_keywords_from_openai(text:str):
    response = openai.Completion.create(
    engine="model_002",
    prompt=config.SYSTEM_PROMPT + text,
    max_tokens= 1000,
    temperature=0,
    n=1,
    top_p=1,
    )
    extracted_info = response.choices[0].text
    return extracted_info


def extract_keywords(pdf_bytes_list, req_id):
    text_total = ""
    for index, source in enumerate(pdf_bytes_list):
        print(f'Processing pdf {index}...')
        first_page_bytes = save_first_page(source, req_id, index)
        print(f'First page of pdf {index} saved')
        text = get_text_from_azure(first_page_bytes)
        print(f'Text extracted from pdf {index}')
        text_total += text + "\n"
    keywords = get_keywords_from_openai(text_total)
    
    return keywords


    