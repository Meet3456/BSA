import asyncio
import base64
import os
import numpy as np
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
from api.mongo_db import update_db_record
from output_generators.bsa_json_app import get_combined_transactions

from utils.logs_webhook import update_logs
import json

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
    
    # print("logs_output",f"Total PDFs received: {num_pdfs}")
    event_logs= f"Total PDFs received: {num_pdfs}"
    update_logs(event_logs,ref_id)
    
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

                all_pdfs_base64.append(pdf_base64)
                log.info(f"PDF {i+1} saved and validated")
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

        
        processed_pdf_count = 0

        for res in results:
            if res.get("result", {}).get("success", False):
                processed_pdf_count += 1
        
        # print("logs_output",f"Total PDFs processed: {processed_pdf_count}")
        event_logs =  f"Total PDFs processed: {processed_pdf_count}"
        update_logs(event_logs,ref_id)
    
        # Build final response in the specified format
        final_results = []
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
            elif isinstance(result, bytes):
                item["result"] = {"data": "", "success": False, "error_message": result.decode("utf-8", errors="ignore")}
            elif isinstance(result, Exception):
                print(f"Error in processing PDF {idx+1}: {result}")
                item["result"] = {"data": "", "success": False, "error_message": str(result)}
            else:
                item["result"] = {"data": "", "success": False, "error_message": "Unknown result type"}
            final_results.append(item)


        log.success('All PDFs processed successfully')

        log.info("Processing for combined transactions")
        item_cumulative = {"req_id": f"{request_id}_{i+1}"}
        try:
            result_combined = get_combined_transactions(final_results)
            item_cumulative["result"] = {
                    "data": result_combined,
                    "success": True,
                    "error_message": "" 
                }
            
            # print("logs_output","Combined report generated successfully")
            event_logs =  f"Combined report generated successfully"
            update_logs(event_logs,ref_id)
    


            log.success("Combined report generated successfully")
        except Exception as e:
            log.error(f"Error in combined processing: {e}")
            traceback.print_exc()
            item_cumulative["result"] = {
                "data": "",
                "success": False,
                "error_message": "Error while generating combined report"
            }
            # print("logs_output","Error while generating combined report")
            event_logs =  f"Error while generating combined report"
            update_logs(event_logs,ref_id)
    
        final_results.append(item_cumulative)

        success_flags = [result_['result']['success'] for result_ in final_results]
        final_success_flag = all(success_flags)
        error_messages = [result_['result']['error_message'] for result_ in final_results]
        final_error_message = ''.join(error_messages)

        if ref_id:
            if final_results[-1].get("result", {}).get("data", {}).get("Non True Transactions", {}):
                update_db_record(ref_id, request_id, log, final_results)

                
            else:
                log.info("Did not update db record as Non Non True Transactions is empty")

        # print(f"ref_id: {ref_id}")
        # print(f"request_id: {request_id}")
        # print(f"final_success_flag: {final_success_flag}")
        # print(f"final_error_message: {final_error_message}")
        # print(f"final_results: {final_results}")

        def clean_for_json(obj):
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_for_json(v) for v in obj]
            elif isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
                return None
            else:
                return obj

        final_results = clean_for_json(final_results)
        return JSONResponse(content={"ref_id": ref_id, "req_id": request_id, "results": final_results, "success": final_success_flag, "error_message": final_error_message})
    except Exception as e:
        error_details = traceback.format_exc()
        print(f"Unexpected error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")