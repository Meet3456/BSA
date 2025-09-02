import asyncio
import base64
import os
import pandas as pd
import shutil
import traceback
import time

from datetime import datetime
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from api.ai_process import Analyzer 
from fastapi.middleware.cors import CORSMiddleware
from PyPDF2 import  PdfReader
from typing import List, Optional, Union
from concurrent.futures import ThreadPoolExecutor
import requests
import utils.config_logger as config_logger
from loguru import logger
from output_generators.bsa_json_app import send_bsa_json_app_cumulative
from output_generators.bsa_json_app import send_bsa_json_app_cumulative_combined
from output_generators.excel import excel_main_func_cumulative
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

def connect_mongo():
    try:
        uri = "mongodb://35.200.139.238:27017/"
        client = MongoClient(
            uri,
            username= "arya",
            password="admin@arya",
            authSource="admin",
            serverSelectionTimeoutMS=10000
        )
        client.admin.command('ping')
        MONGO_CLIENT = client
        return client
    except ConnectionFailure as e:
        logger.error(f"MongoDB connection error: {e}")
        sys.exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(e)
        logger.error("MongoDB ping error")
        sys.exit(1)

# Initialize FastAPI app
app = FastAPI(title='Bank-Statement-Analyser-United-Kingdom')

# Define the request model
class RequestModel(BaseModel):
    req_id: str
    docs_base64: List[Union[str, dict]]  # Accept multiple PDFs
    doc_type: Optional[str] = ""
    report_type: str
    non_true_txn_keywords: Optional[List[str]] = []
    start_page: Optional[int] = None
    end_page: Optional[int] = None
    start_date: Optional[str] = ""
    end_date: Optional[str] = ""
    app_id : Optional[str] = ""
    ref_id: Optional[str] = ""


# DummyRequest class to mimic the expected input for Analyzer.process
class DummyRequest:
    def __init__(self, req_id, doc_base64, doc_type, report_type, non_true_txn_keywords, start_page, end_page, start_date, end_date, start_time, app_id):
        self.req_id = req_id
        self.app_id = app_id
        self.doc_base64 = doc_base64  # Note: process() expects "doc_base64" (singular)
        self.doc_type = doc_type
        self.report_type = report_type
        self.non_true_txn_keywords = non_true_txn_keywords
        self.start_page = start_page
        self.end_page = end_page
        self.start_date = start_date
        self.end_date = end_date
        self.start_time = start_time

# CORS Configuration
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

MAX_FILE_SIZE_MB = 200  # Limit per PDF to 50MB
MAX_PDF_COUNT = 30      # Maximum number of PDFs user can upload
executor = ThreadPoolExecutor(max_workers=8)  # Optimized for performance

callback_wh_url = "http://localhost:8080/api/v1/receive-excel"

def run_excel_and_notify(start_time, callback_wh_url, req_id, df_list, non_true_txn_keywords, result_ocr):
    log = logger.bind(req_id=req_id)
    try:
        log.info("Running Excel generation for this request ID")
        result_cumulative_excel = excel_main_func_cumulative(
            df_list=df_list,
            non_true_txn_keywords=non_true_txn_keywords,
            result=result_ocr,
            start_time = start_time,
            req_id=f"{req_id}_excel"
        )
        message = {
            "req_id": req_id,
            "type": "excel",
            "base64": result_cumulative_excel 
            }
        log.success("Excel generation completed for this request ID")
    except Exception as e:
        message = {
            "req_id": req_id,
            "type": "excel",
            "base64": ""
        }

    try:
        # Plain synchronous HTTP call in background thread
        requests.post(callback_wh_url, json=message)
        log.success(f"Webhook sent for request ID: {req_id}")
    except Exception as e:
        traceback.print_exc()
        print(f"Failed to send Excel result to {callback_wh_url}: {e}")

def decode_bytes_in_obj(obj):
    """
    Recursively decode bytes objects in a data structure to strings.
    This now also handles tuples by converting them to lists.
    """
    if isinstance(obj, bytes):
        return obj.decode("utf-8", errors="ignore")
    elif isinstance(obj, dict):
        return {k: decode_bytes_in_obj(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [decode_bytes_in_obj(item) for item in obj]
    elif isinstance(obj, tuple):
        return [decode_bytes_in_obj(item) for item in obj]
    else:
        return obj

def process_pdf_sync(request_id, start_time, doc_base64, doc_type, report_type, non_true_txn_keywords, start_page, end_page, start_date, end_date, app_id):
    """Process a single PDF synchronously."""
    log = logger.bind(req_id=request_id)
    log.info("Processing PDF for this request ID")
    analyzer = Analyzer()
    try:
        # Create a dummy request to pass to analyzer.process.
        dummy_request = DummyRequest(
            req_id=request_id,
            doc_base64=doc_base64,  # Provide the individual PDF's base64
            doc_type=doc_type,
            report_type=report_type,
            non_true_txn_keywords=non_true_txn_keywords,
            start_page=start_page,
            end_page=end_page,
            start_date=start_date,
            end_date=end_date,
            start_time = start_time,
            app_id = app_id
        )
        result = analyzer.process(dummy_request)  # Now gets the full report with success, error_message, etc.
        log.success("Processing completed for this request ID")
        # result = decode_bytes_in_obj(result)
        return {"request_id": request_id, "result": result}
    except Exception as e:
        print(f"Error processing request ID {request_id}: {str(e)}")
        return {"request_id": request_id, "error": str(e)}

@app.post('/api/v1/bank_analyzer')
async def api(request_data: RequestModel, background_tasks: BackgroundTasks):
    """Handles the bank statement analysis request."""

    config_logger.reset_test_timer()
    request_id = request_data.req_id
    log = logger.bind(req_id=request_id)
    app_id = request_data.app_id
    ref_id = request_data.ref_id
    log.info(f'Request received at {str(datetime.now())} with request_id: {request_id}, app_id: {app_id}, ref_id: {ref_id}')
    log.info(f"Non true transaction keywords received: {request_data.non_true_txn_keywords[:5]}")
    
    # Validate input
    if not request_data.docs_base64:
        raise HTTPException(status_code=400, detail="No PDFs provided")
    
    if len(request_data.docs_base64) > MAX_PDF_COUNT:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_PDF_COUNT} PDFs allowed")
    
    num_pdfs = len(request_data.docs_base64)
    print(f"Total PDFs received: {num_pdfs}")
    
    # pdf_paths = []         # To track valid PDF file paths
    all_pdfs_base64 = []   # To track valid base64 strings
    internal_ids = []      # To track the internal request IDs for each PDF

    try:
        # Process each PDF from input
        for i, pdf_base64 in enumerate(request_data.docs_base64):
            try:
                if isinstance(pdf_base64, dict):
                    log.info("Detected json bank statement")
                    all_pdfs_base64.append(pdf_base64)
                    continue
                # pdf_bytes = base64.b64decode(pdf_base64)
                # if len(pdf_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
                #     raise HTTPException(status_code=413, detail=f"PDF {i+1} exceeds max size of {MAX_FILE_SIZE_MB}MB")
                
                # os.makedirs(f"tmp_{request_id}", exist_ok=True)
                # pdf_path = f"tmp_{request_id}/pdf_{i}.pdf"
                # with open(pdf_path, "wb") as pdf_file:
                #     pdf_file.write(pdf_bytes)
                
                # # Validate PDF integrity only after writing the file
                # PdfReader(pdf_path)
                
                # # Add to lists only after successful validation
                # pdf_paths.append(pdf_path)
                all_pdfs_base64.append(pdf_base64)
                log.info(f"PDF {i+1} saved and validated")
            # except base64.binascii.Error:
            #     print(f"Invalid base64 encoding for PDF {i+1}")
            #     raise HTTPException(status_code=400, detail=f"Invalid base64 encoding for PDF {i+1}")
            except Exception as pdf_error:
                print(f"Skipping invalid PDF {i+1}: {str(pdf_error)}")
                continue
        print(f"Total PDFs to process: {len(all_pdfs_base64)}")
        
        # Schedule tasks concurrently
        loop = asyncio.get_running_loop()
        tasks = []
        start_time = time.time()
        for i, doc_base64 in enumerate(all_pdfs_base64):
            # Create a unique internal request id for each PDF
            internal_request_id = f"{request_id}_{i}"
            internal_ids.append(internal_request_id)
            tasks.append(loop.run_in_executor(
                executor,
                process_pdf_sync,
                internal_request_id,
                start_time,
                doc_base64,
                request_data.doc_type,
                request_data.report_type,
                request_data.non_true_txn_keywords,
                request_data.start_page,
                request_data.end_page,
                request_data.start_date,
                request_data.end_date,
                request_data.app_id
            ))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Build final response in the specified format
        df_list = []
        result_ocr_list = []
        final_results = []
        basic_info_list = []
        for idx, result in enumerate(results):
            item = {"req_id": internal_ids[idx]}
            if isinstance(result, dict):
                # Assume analyzer.process returns a dict with keys "data", "success", and "error_message"
                r = result.get("result", {})
                item["result"] = {
                    "data": r.get("data", {}),
                    "success": r.get("success", True),
                    "error_message": r.get("error_message", "")
                }
                df = r.get("df", pd.DataFrame())
                result_ocr = r.get("result_ocr", "")
                basic_info = item["result"]["data"].get("Basic Information", "")
                
            elif isinstance(result, bytes):
                item["result"] = {"data": "", "success": False, "error_message": result.decode("utf-8", errors="ignore")}
            elif isinstance(result, Exception):
                print(f"Error in processing PDF {idx+1}: {result}")
                item["result"] = {"data": "", "success": False, "error_message": str(result)}
            else:
                item["result"] = {"data": "", "success": False, "error_message": "Unknown result type"}
            df_list.append(df)
            if result_ocr:
                result_ocr_list.append(result_ocr)
            if basic_info:
                basic_info_list.append(basic_info)
            final_results.append(item)
        
        log.success('All PDFs processed successfully')

        if len(all_pdfs_base64) > 1:
            log.info("Processing for cumulative report")
            item_cumulative = {"req_id": f"{request_id}_{i+1}"}
            try:
                result_cumulative = send_bsa_json_app_cumulative(df_list, start_time, request_data.non_true_txn_keywords, basic_info_list[0], request_id, app_id)
                item_cumulative["result"] = {
                        "data": result_cumulative,
                        "success": True,
                        "error_message": "" 
                    }
                
                log.success("Cumulative report generated successfully")
            except Exception as e:
                print(f"Error in cumulative processing: {e}")
                traceback.print_exc()
                item_cumulative["result"] = {
                    "data": "",
                    "success": False,
                    "error_message": "Error while generating cumulative report"
                }
            final_results.append(item_cumulative)
        
        if app_id:
            try:
                background_tasks.add_task(run_excel_and_notify, start_time, callback_wh_url, request_id, df_list, request_data.non_true_txn_keywords, result_ocr_list[0])
            except Exception as e:
                log.error(f"Error while sending for excel report")

        success_flags = [result_['result']['success'] for result_ in final_results]
        final_success_flag = all(success_flags)
        error_messages = [result_['result']['error_message'] for result_ in final_results]
        final_error_message = ''.join(error_messages)

        if ref_id:
            try:
                client = connect_mongo()
                bsa_uk_db = client["bsa_uk_db"]
                # collection = bsa_uk_db[ref_id]
                collection = bsa_uk_db['clients']
                collection.insert_one({"req_id": request_id, "ref_id": ref_id, "results": final_results, "success": final_success_flag, "error_message": final_error_message})
                log.success("Response stored in database successfully")
            except Exception as e:
                log.error("Error in storing response in database")
                traceback.print_exc()

            try:
                client = MongoClient("mongodb://localhost:27017/")
                db = client["bankStatement"]
                collection = db["applications"]

                # fetching the document with the given ref_id
                document = collection.find_one({"ref_id": ref_id})

                if not document:
                    log.error(f"No document found with ref_id: {ref_id}")
                    raise HTTPException(status_code=404, detail=f"No document found with ref_id: {ref_id}")
                
                # extract session_id and username from the found document
                username = document.get("username")
                # account_number = document.get("accountNumber")
                # account_holder = document.get("accountHolderName")
                account_number = basic_info_list[0].get("Account Number", "")
                account_holder = basic_info_list[0].get("Account Holder's Name", "")

                # further fetch doccument based in ref_id and req_id having cumulative in req_id eg req_id="cumulative_12345"
                log.info(f"Fetching cumulative report for ref_id: {ref_id} and reqIds: CUMULATIVE")
                document_cumulative = collection.find_one({"ref_id": ref_id, "reqIds": "CUMULATIVE"})

                if document_cumulative:
                    log.info(f"Cumulative report found for ref_id: {ref_id}")
                    # print(f"document_cumulative: {document_cumulative}")
                    cumulative_prev_json = document_cumulative.get("file_json")
                    # print(f"cumulative_prev_json: {cumulative_prev_json}")
                    cumulative_prev_json = cumulative_prev_json['results'][-1]
                    # print(f"cumulative_prev_json: {cumulative_prev_json}")
                    cumulative_latest_json = final_results[-1] 
                    cumulative_mongo_dict = {"req_id":request_id}
                    try:
                        cumulative_final_json = send_bsa_json_app_cumulative_combined(cumulative_prev_json,cumulative_latest_json,start_time,app_id,request_id)
                        cumulative_mongo_dict["result"] = {
                        "data": cumulative_final_json,
                        "success": True,
                        "error_message": "" 
                    }
                    except Exception as e:
                        print(f"Error in cumulative processing: {e}")
                        traceback.print_exc()
                        cumulative_mongo_dict["result"] = {
                            "data": {},
                            "success": False,
                            "error_message": "Error while generating cumulative report"
                        }


                    file_json_dict = {"ref_id": ref_id, "req_id": "cumulative", "results":[cumulative_mongo_dict]}

                    # code to update the document with the cumulative_final_json
                    collection.update_one({"ref_id": ref_id, "reqIds": "CUMULATIVE"}, {"$set": {"file_json": file_json_dict}})
                    log.success("Cumulative report updated successfully")

                else:
                    # if no cumulative report exists, create a new document
                    log.info(f"No cumulative report found for ref_id: {ref_id}, creating a new one")
                    cumulative_final_json = final_results[-1]
                    file_json_dict = {"ref_id": ref_id, "req_id": "cumulative", "results":[cumulative_final_json]}
                
                    collection.insert_one({
                                "ref_id": ref_id,
                                "reqIds": "CUMULATIVE",
                                "file_json": file_json_dict,
                                "sesId": f"{ref_id}_cumulative",
                                "username": username,
                                "accountNumber": account_number,
                                "accountHolderName": account_holder,
                            })
                    log.success("Cumulative report inserted successfully")

            except Exception as e:
                print(f"Error fetching from MongoDB: {e}")
                traceback.print_exc()

        return JSONResponse(content={"ref_id": ref_id, "req_id": request_id, "results": final_results, "success": final_success_flag, "error_message": final_error_message})
    
    except Exception as e:
        error_details = traceback.format_exc()
        print(f"Unexpected error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")