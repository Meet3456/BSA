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

from pymongo import MongoClient
from bson.objectid import ObjectId
from data_standardization import generalised_postprocess
import metrics
import pandas as pd




# Initialize FastAPI app
app = FastAPI(title='Bank-Statement-Analyser-United-Kingdom')

# Define the request model
class RequestModel(BaseModel):
    req_id: str
    docs_base64: List[Union[str, dict]]  # Accept multiple PDFs
    doc_type: Optional[str] = ""
    report_type: str
    non_true_txn_keywords: Optional[List[str]] = []
    customer_name: Optional[str] = ""
    start_page: Optional[int] = None
    end_page: Optional[int] = None
    start_date: Optional[str] = ""
    end_date: Optional[str] = ""
    app_id : Optional[str] = ""
    ref_id: Optional[str] = ""
    doc_json: Optional[dict] = None  


# DummyRequest class to mimic the expected input for Analyzer.process
class DummyRequest:
    def __init__(self, req_id, doc_base64, doc_type, report_type, non_true_txn_keywords, start_page, end_page, start_date, end_date, start_time, app_id,ref_id,customer_name):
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
        self.ref_id = ref_id 
        self.customer_name = customer_name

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

def process_pdf_sync(request_id, start_time, doc_base64, doc_type, report_type, non_true_txn_keywords, start_page, end_page, start_date, end_date, app_id,ref_id,customer_name):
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
            app_id = app_id,
            ref_id = ref_id,
            customer_name = customer_name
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

    timecal = time.time()

    if request_data.doc_type == "json" and request_data.report_type == "json_app":
        request_data.docs_base64 = [request_data.doc_json]  # Wrap the JSON in a list for uniform processing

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
                request_data.app_id,
                request_data.ref_id,
                request_data.customer_name
            ))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)

        
        processed_pdf_count = 0
        print("results",results)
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
    
        final_results.append(item_cumulative)

        success_flags = [result_['result']['success'] for result_ in final_results]
        final_success_flag = all(success_flags)
        error_messages = [result_['result']['error_message'] for result_ in final_results]
        final_error_message = ''.join(error_messages)

        if ref_id:
            if final_results[-1].get("result", {}).get("data", {}).get("Non True Transactions", {}):
                update_db_record(ref_id, request_id, log, final_results)
                event_logs =  f"Bank statement processed successfully. req_id: {request_id}"
                update_logs(event_logs,ref_id)

                
            else:
                log.info("Did not update db record as Non Non True Transactions is empty")
                event_logs =  f"Error while processing bank statement. req_id: {request_id}"
                update_logs(event_logs,ref_id)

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
        print(f"statement processing time {request_id} || {ref_id} = ", time.time() - timecal)
        return JSONResponse(content={"ref_id": ref_id, "req_id": request_id, "results": final_results, "success": final_success_flag, "error_message": final_error_message})
    except Exception as e:
        error_details = traceback.format_exc()
        print(f"Unexpected error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    



class RequestModelEdit(BaseModel):
    ref_id: str

@app.post('/api/v1/edit_bank_analyzer')
async def update_transaction_file(reference_id: RequestModelEdit):
    client = MongoClient('mongodb://localhost:27017/')# Change this later
    db = client['bankStatement']
    collection = db['transactions']
    # status = "Unsuccessful"
    New_Anomaly_months = []
    # 2. Find the document by its reference Id 
    # There are usually 2 docs in db with same ref_id but different Obj Id
    try:
        transaction_files = list(collection.find({"ref_id": reference_id.ref_id ,'reqIds': 'cumulative'}))
    except Exception as e:
        return {
                    "status": False,
                    "error_message": "Invalid reference ID"
                }

    # Check if there are 2 docs in list
    try:
        # Take the second one and check for transactions
        transaction_file = transaction_files[0]
        if 'combined_transactions' not in transaction_file:
            status = f"Unsuccessful , No transactions found with given ref_id"
            return {
            "status": False,
            "error_message": "Couldn't find transactions in ref_id "
            }
    except Exception as e:
        
        return {
            "status": False,
            "error_message": "Couldn't find transactions in ref_id "
        }

    
    #3. Iterate through each page of transactions and update the necessary fields
    
    for page_number, page in enumerate(
        transaction_file['combined_transactions']['result']['data']['Non True Transactions']
    ):
        for month, month_data in page.items():
            try:
                #3. Convert the list of transactions for the month into a DataFrame for easier processing
                df_month = pd.DataFrame(month_data.get("transactions", []))
                if df_month.empty:
                    continue

                #4. Access required columns and bank name, then perform post-processing and anomaly detection
                transaction_columns = ['date', 'particulars', 'credit', 'debit', 'balance']
                bank_name = transaction_file['combined_transactions']['result']['data']['Non True Transactions'][page_number][month]['basic_info']['Bank Name']

                #5. Perform generalised post-processing and check for amount-balance inconsistencies
                df, drop_dict = generalised_postprocess.generalised_postprocess_main(
                    df_month[transaction_columns], bank_name
                )
                check_result = metrics.metrics_rules_v2.amount_balance_inconsistency(df)

                
                #6. If anomalies are found, update the month_data dictionary with the relevant transactions
                fraud_analysis = month_data.setdefault("fraud_analysis", {})
                if len(check_result[2]) != 0:
                    
                    anomaly_indexes = check_result[2].index

                    anomaly_transactions = [
                        month_data.get("transactions", [])[index]
                        for index in anomaly_indexes
                    ]
                    
                    if 'message' in fraud_analysis:
                        # Remove it from the in-memory document so replace_one does not restore it.
                        del fraud_analysis['message']

                    if 'Amount Tallying Inconsistency' in fraud_analysis:
                        fraud_analysis = month_data.setdefault("fraud_analysis", {})
                        # Remove previous anomaly data and message.
                        fraud_analysis.pop("Amount Tallying Inconsistency", None)
                        # Store thse newly detected anomalies.
                        fraud_analysis["Amount Tallying Inconsistency"] = anomaly_transactions
                        New_Anomaly_months.append(month)
                    elif 'Amount Tallying Inconsistency' not in fraud_analysis:
                        New_Anomaly_months += [month]

                    month_data.setdefault("fraud_analysis", {}).update({
                        "Amount Tallying Inconsistency": anomaly_transactions,
                    })
                elif len(check_result[2]) == 0 and 'message' not in fraud_analysis:
                    fraud_analysis.pop("Amount Tallying Inconsistency", None)
                    fraud_analysis["message"] = (
                        "This statement period does not contain any anomalies"
                    )

                #7. Update the basic_info fields for the month 
                update_field = {
                    'Statement Start': df_month['date'].min(),
                    'Statement End': df_month['date'].max(),
                    'Total Credits': round(float(df_month['credit'].fillna(0).sum()),2),
                    'Total Debits': round(float(df_month['debit'].fillna(0).sum()),2),
                    'Opening Balance': float(df_month['balance'].iloc[0]),
                    'Closing Balance': float(df_month['balance'].iloc[-1]),
                }

                #8. month_data is a dictionary; update its nested dictionary directly.
                month_data.setdefault("basic_info", {}).update(update_field)

            except Exception as e:
                # If code fails to perfrom any operation on data
                return {
                        "status": False,
                        "error_message": f"Unsuccessful, Unable to process data"
                    }

    #9. Save all per-month dictionary updates back to MongoDB.
    try:
        result = collection.replace_one(
            {"_id": ObjectId(transaction_file['_id'])},
            transaction_file,
        )
        # Database is successfully updated with latest changes
        if result.raw_result['n'] ==1:
            return {
                "status": True,
                "error_message": ""
            }
        
    except Exception as e:
        # If database is not updates for any reason
        return {
                        "status": False,
                        "error_message": f"Unsuccessful, Unable to update database"
                    }

