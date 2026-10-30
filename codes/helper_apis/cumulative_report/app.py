from asyncio import tasks
from asyncore import loop
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from pymongo import MongoClient
from helper_apis.cumulative_report.resources import ai_process
from typing import Union,Any,Dict
import utils.config_logger as config_logger
from loguru import logger
from helper_apis.cumulative_report.resources.mongo_operations import mongo_operations, fetch_document, find_multiple_accounts, delete_cumulative_record
from pydantic import RootModel
from fastapi.middleware.cors import CORSMiddleware
from concurrent.futures import ThreadPoolExecutor
import asyncio
import traceback
import utils.config_logger as config_logger

import requests
from utils.logs_webhook import update_logs
import json,time

app = FastAPI()

# CORS Configuration
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

class RequestModel(BaseModel):
    ref_id: str

# Optimized for performance - if multiple accounts are there , each of them will be processes concurrently
executor = ThreadPoolExecutor(max_workers=8)  

def process_account_sync(ref_id, acc_number, acc_data):
    log = logger.bind(req_id=ref_id)
    log.info(f"Processing account: {acc_number}")
    result = ai_process.ProcessClass.run(ref_id, acc_data)
    return{
        "acc_number": acc_number,
        **result
    }
        

@app.post("/api/v1/generate_cumulative_report") 
async def cumulative_report(request: RequestModel):
    try:
        timecal = time.time()
        config_logger.reset_test_timer()
        ref_id = request.ref_id
        log = logger.bind(req_id=ref_id)

        # print("logs_output","Request received for report generation")

        event_logs = "Request received for report generation"
        update_logs(event_logs,ref_id)

        # Step 1: Fetch transactions
        non_true_transactions = fetch_document(ref_id)
        
        # print("logs_output","Successfully fetched Transactions from database")
        event_logs =  "Successfully fetched Transactions from database"
        update_logs(event_logs,ref_id)

        if not non_true_transactions:
            # print("logs_output","Failed to fetched Transactions from database")
            event_logs =  "Failed to fetched Transactions from database"
            update_logs(event_logs,ref_id)

            log.warning(f"No Non True Transactions found")
            return JSONResponse(
                content={
                    "ref_id": ref_id,
                    "success": False,
                    "data": {},
                    "error_message": "No Transactions data found"
                },
                status_code=400
            )
        
        # Step 2: Organize into accounts
        accounts = find_multiple_accounts(ref_id, non_true_transactions)
        # print(f"account: {accounts['72521032'].keys()}")

        if not accounts:
            log.warning(f"No accounts found in Non True Transactions for ref_id={ref_id}")
            return JSONResponse(
                content={
                    "ref_id": ref_id,
                    "success": False,
                    "data": {},
                    "error_message": "No accounts found in Transactions data"
                },
                status_code=400
            )

        # Step 3: Process concurrently
        loop = asyncio.get_running_loop()
        tasks = []
        for acc_number, acc_data in accounts.items():
            tasks.append(
                loop.run_in_executor(
                    executor,
                    process_account_sync,
                    ref_id,
                    acc_number,
                    acc_data
                )
            )
        results = await asyncio.gather(*tasks, return_exceptions=True)
        log.info("Finished processing all accounts", extra={"ref_id": ref_id})

        # print("logs_output","Finished processing report")
        event_logs =  "Finished processing report"
        update_logs(event_logs,ref_id)


        delete_cumulative_record(ref_id)

        # Step 4: Save results
        success_flags, error_messages = [], []
        for result in results:
            if result["success"] == True:
                acc_number = result["acc_number"]
                result_ = {k:v for k,v in result.items() if k!="acc_number"}
                mongo_operations(ref_id, acc_number, result_)

                log.info(f"DB updated for account={acc_number}", extra={"ref_id": ref_id})

                # print("logs_output","Finished updating report to database for account number "+str(acc_number))

                event_logs = "Finished updating report to database for account number "+str(acc_number)
                update_logs(event_logs,ref_id)



            else:
                acc_number = result["acc_number"]
                log.error(f"Skipping db entry as received error for account number {acc_number}")

                # print("logs_output",f"Error while updating database for account number {acc_number}")
                event_logs =  f"Error while updating database for account number {acc_number}"
                update_logs(event_logs,ref_id)

            success_flags.append(result["success"])
            error_messages.append(result["error_message"])

        # Step 5: Final response
        final_success = all(success_flags)
        final_error_message = "; ".join([msg for msg in error_messages if msg])

        log.info(
            f"Completed cumulative report | success={final_success} | errors={len(error_messages)}"
        )

        # print("logs_output",f"Completed report generation sucessfully")

        event_logs =  "Completed report generation sucessfully"
        update_logs(event_logs,ref_id)
        print(f"statement processing time {ref_id} = ", time.time() - timecal)

        return JSONResponse(
            content={
                "ref_id": ref_id,
                "data": {"results": results,"All_Non_True_Transactions": non_true_transactions},
                "success": final_success,
                "error_message": final_error_message,
            },
            status_code=200 if final_success else 500,
        )

    except Exception as e:
        traceback.print_exc()
        print(e)
        raise HTTPException(status_code=500, detail="Bad Request!")
