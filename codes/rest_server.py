import traceback
import asyncio
import base64
import os
import sys
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from ai_process import Analyzer 
from fastapi.middleware.cors import CORSMiddleware
from PyPDF2 import PdfMerger, PdfReader
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor
from bsa_json_app import send_bsa_json_app_cumulative
from excel import excel_main_func_cumulative
from report import create_pdf_report_cumulative

# Initialize FastAPI app
app = FastAPI(title='Bank-Statement-Analyser-United-Kingdom')

# Define the request model
class RequestModel(BaseModel):
    req_id: str
    docs_base64: List[str]  # Accept multiple PDFs
    doc_type: str
    report_type: str
    non_true_txn_keywords: Optional[List[str]] = []
    start_date: Optional[str] = ""
    end_date: Optional[str] = ""

# DummyRequest class to mimic the expected input for Analyzer.process
class DummyRequest:
    def __init__(self, req_id, doc_base64, doc_type, report_type, non_true_txn_keywords, start_date, end_date):
        self.req_id = req_id
        self.doc_base64 = doc_base64  # Note: process() expects "doc_base64" (singular)
        self.doc_type = doc_type
        self.report_type = report_type
        self.non_true_txn_keywords = non_true_txn_keywords
        self.start_date = start_date
        self.end_date = end_date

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
executor = ThreadPoolExecutor(max_workers=3)  # Optimized for performance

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

def process_pdf_sync(request_id, doc_base64, doc_type, report_type, non_true_txn_keywords, start_date, end_date):
    """Process a single PDF synchronously."""
    analyzer = Analyzer()
    try:
        print(f"Processing PDF for request ID: {request_id}")
        # Create a dummy request to pass to analyzer.process.
        dummy_request = DummyRequest(
            req_id=request_id,
            doc_base64=doc_base64,  # Provide the individual PDF's base64
            doc_type=doc_type,
            report_type=report_type,
            non_true_txn_keywords=non_true_txn_keywords,
            start_date=start_date,
            end_date=end_date,
        )
        result = analyzer.process(dummy_request)  # Now gets the full report with success, error_message, etc.
        print(f"Processing completed for request ID: {request_id}")
        # result = decode_bytes_in_obj(result)
        return {"request_id": request_id, "result": result}
    except Exception as e:
        print(f"Error processing request ID {request_id}: {str(e)}")
        return {"request_id": request_id, "error": str(e)}

@app.post('/api/v1/bank_analyzer')
async def api(request_data: RequestModel):
    """Handles the bank statement analysis request."""
    request_id = request_data.req_id
    print(f"{request_id} request received at {str(datetime.now())}")
    
    # Validate input
    if not request_data.docs_base64:
        raise HTTPException(status_code=400, detail="No PDFs provided")
    
    if len(request_data.docs_base64) > MAX_PDF_COUNT:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_PDF_COUNT} PDFs allowed")
    
    num_pdfs = len(request_data.docs_base64)
    print(f"Total PDFs received: {num_pdfs}")
    
    pdf_paths = []         # To track valid PDF file paths
    all_pdfs_base64 = []   # To track valid base64 strings
    internal_ids = []      # To track the internal request IDs for each PDF

    try:
        # Process each PDF from input
        for i, pdf_base64 in enumerate(request_data.docs_base64):
            try:
                pdf_bytes = base64.b64decode(pdf_base64)
                if len(pdf_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
                    raise HTTPException(status_code=413, detail=f"PDF {i+1} exceeds max size of {MAX_FILE_SIZE_MB}MB")
                
                os.makedirs(f"tmp_{request_id}", exist_ok=True)
                pdf_path = f"tmp_{request_id}/pdf_{i}.pdf"
                with open(pdf_path, "wb") as pdf_file:
                    pdf_file.write(pdf_bytes)
                
                # Validate PDF integrity only after writing the file
                PdfReader(pdf_path)
                
                # Add to lists only after successful validation
                pdf_paths.append(pdf_path)
                all_pdfs_base64.append(pdf_base64)
                print(f"PDF {i+1} saved and validated")
            except base64.binascii.Error:
                print(f"Invalid base64 encoding for PDF {i+1}")
                raise HTTPException(status_code=400, detail=f"Invalid base64 encoding for PDF {i+1}")
            except Exception as pdf_error:
                print(f"Skipping invalid PDF {i+1}: {str(pdf_error)}")
                continue
        print(f"Total PDFs to process: {len(all_pdfs_base64)}")
        
        # Schedule tasks concurrently
        loop = asyncio.get_running_loop()
        tasks = []
        for i, doc_base64 in enumerate(all_pdfs_base64):
            # Create a unique internal request id for each PDF
            internal_request_id = f"{request_id}_{i}"
            internal_ids.append(internal_request_id)
            tasks.append(loop.run_in_executor(
                executor,
                process_pdf_sync,
                internal_request_id,
                doc_base64,
                request_data.doc_type,
                request_data.report_type,
                request_data.non_true_txn_keywords,
                request_data.start_date,
                request_data.end_date,
            ))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Build final response in the specified format
        df_list = []
        source_pdf_list = []
        result_ocr_list = []
        final_results = []
        for idx, result in enumerate(results):
            item = {"req_id": internal_ids[idx]}
            if isinstance(result, dict):
                # Assume analyzer.process returns a dict with keys "data", "success", and "error_message"
                r = result.get("result", {})
                item["result"] = {
                    "data": r.get("data", ""),
                    "success": r.get("success", True),
                    "error_message": r.get("error_message", "")
                }
                df = r.get("df", "")
                source_pdf = r.get("source_pdf", "")
                result_ocr = r.get("result_ocr", "")
                
            elif isinstance(result, bytes):
                item["result"] = {"data": "", "success": False, "error_message": result.decode("utf-8", errors="ignore")}
            elif isinstance(result, Exception):
                print(f"Error in processing PDF {idx+1}: {result}")
                item["result"] = {"data": "", "success": False, "error_message": str(result)}
            else:
                item["result"] = {"data": "", "success": False, "error_message": "Unknown result type"}
            df_list.append(df)
            source_pdf_list.append(source_pdf)
            result_ocr_list.append(result_ocr)
            final_results.append(item)
        
        print("All PDFs processed successfully")

        if len(all_pdfs_base64) > 1 and len(pdf_paths) > 1:
            print("Processing for cumulative report")
            item_cumulative = {"req_id": f"{request_id}_{i+1}"}
            try:
                result_cumulative = send_bsa_json_app_cumulative(df_list, source_pdf_list[0], request_data.non_true_txn_keywords, result_ocr_list[0], request_id)
                item_cumulative["result"] = {
                        "data": result_cumulative,
                        "success": True,
                        "error_message": ""
                    }
                
                print("Cumulative report generated successfully")
            except Exception as e:
                print(f"Error in cumulative processing: {e}")
                traceback.print_exc()
                item_cumulative["result"] = {
                    "data": "",
                    "success": False,
                    "error_message": "Error while generating cumulative report"
                }

            # item_cumulative_excel = {"req_id": f"{request_id}_{i+1}_excel"}
            # try:
            #     result_cumulative_excel = excel_main_func_cumulative(df_list=df_list, source_pdf=source_pdf_list[0], non_true_txn_keywords=request_data.non_true_txn_keywords, result=result_ocr_list[0], req_id=f"{request_id}_{i+1}_excel")
            #     item_cumulative_excel["result"] = {
            #             "data": result_cumulative_excel,
            #             "success": True,
            #             "error_message": ""
            #         }
                
            #     print("Cumulative excel report generated successfully")
            # except Exception as e:
            #     print(f"Error in excel cumulative processing: {e}")
            #     traceback.print_exc()
            #     item_cumulative_excel["result"] = {
            #         "data": "",
            #         "success": False,
            #         "error_message": "Error while generating cumulative excel report"
            #     }

            # item_cumulative_pdf = {"req_id": f"{request_id}_{i+1}_pdf"}
            # try:
            #     result_cumulative_pdf = create_pdf_report_cumulative(df_list=df_list, source_pdf=source_pdf_list[0], result=result_ocr_list[0], req_id=f"{request_id}_{i+1}_pdf")
            #     item_cumulative_pdf["result"] = {
            #             "data": result_cumulative_pdf,
            #             "success": True,
            #             "error_message": ""
            #         }
                
            #     print("Cumulative pdf report generated successfully")
            # except Exception as e:
            #     print(f"Error in pdf cumulative processing: {e}")
            #     traceback.print_exc()
            #     item_cumulative_pdf["result"] = {
            #         "data": "",
            #         "success": False,
            #         "error_message": "Error while generating cumulative pdf report"
            #     }

            final_results.append(item_cumulative)
            # final_results.append(item_cumulative_excel)
            # final_results.append(item_cumulative_pdf)

        else:
            # Only one statement is uploaded. Generating excel and pdf reports for the same
            # item_cumulative_excel = {"req_id": f"{request_id}_{i+1}_excel"}
            # try:
            #     result_cumulative_excel = excel_main_func_cumulative(df_list=df_list, source_pdf=source_pdf_list[0], non_true_txn_keywords=request_data.non_true_txn_keywords, result=result_ocr_list[0], req_id=f"{request_id}_{i+1}_excel")
            #     item_cumulative_excel["result"] = {
            #             "data": result_cumulative_excel,
            #             "success": True,
            #             "error_message": ""
            #         }
                
            #     print("Cumulative excel report generated successfully")
            # except Exception as e:
            #     print(f"Error in excel cumulative processing: {e}")
            #     traceback.print_exc()
            #     item_cumulative_excel["result"] = {
            #         "data": "",
            #         "success": False,
            #         "error_message": "Error while generating cumulative excel report"
            #     }

            # item_cumulative_pdf = {"req_id": f"{request_id}_{i+1}_pdf"}
            # try:
            #     result_cumulative_pdf = create_pdf_report_cumulative(df_list=df_list, source_pdf=source_pdf_list[0], result=result_ocr_list[0], req_id=f"{request_id}_{i+1}_pdf")
            #     item_cumulative_pdf["result"] = {
            #             "data": result_cumulative_pdf,
            #             "success": True,
            #             "error_message": ""
            #         }
                
            #     print("Cumulative pdf report generated successfully")
            # except Exception as e:
            #     print(f"Error in pdf cumulative processing: {e}")
            #     traceback.print_exc()
            #     item_cumulative_pdf["result"] = {
            #         "data": "",
            #         "success": False,
            #         "error_message": "Error while generating cumulative pdf report"
            #     }

            # final_results.append(item_cumulative_excel)
            # final_results.append(item_cumulative_pdf)
            pass
        return JSONResponse(content={"req_id": request_id, "results": final_results})
    
    except Exception as e:
        error_details = traceback.format_exc()
        print(f"Unexpected error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    
    finally:
        # Cleanup temporary PDF files
        for path in pdf_paths:
            try:
                os.remove(path)
                print(f"Deleted temporary file: {path}")
            except Exception as cleanup_error:
                print(f"Failed to delete {path}: {cleanup_error}")
        os.rmdir(f"tmp_{request_id}")