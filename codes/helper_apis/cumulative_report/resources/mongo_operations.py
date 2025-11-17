import traceback
from pymongo import MongoClient
from collections import defaultdict
from typing import Any
from loguru import logger
from fastapi import HTTPException

def fetch_document(ref_id):
    #fetches document from transactions database
    log = logger.bind(req_id=ref_id)
    try:
        # connecting with mongodb transactions db
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection_transaction = db["transactions"]
        document = collection_transaction.find_one({"ref_id": ref_id , "reqIds" : "cumulative"})

        # base document validation
        if not document:
            log.error(f"No document found with ref_id: {ref_id}")
            raise HTTPException(status_code=404, detail=f"No document found with ref_id: {ref_id}")

        non_true_transactions = document.get("combined_transactions", {}).get("result", {}).get("data", {}).get("Non True Transactions", [])
        log.success(f"Document fetched from db for for ref_id={ref_id}")
        return non_true_transactions
    except Exception as e:
        log.error(f"Error fetching document for ref_id={ref_id}: {e}", exc_info=True)
        traceback.print_exc()
        return {}

def find_multiple_accounts1(ref_id, non_true_transactions):
    # seperating transactions based on account number
    log = logger.bind(req_id=ref_id)
    accounts = defaultdict(dict)

    # for key,value in non_true_transactions.items():
    #     # key would be month_year: "sep 2024"
    #     # value would be {"Transactions":[],"basic_info":{}} also a dict:
    #     acc_number = value.get("basic_info", {}).get("Account Number", "")
    #     accounts[acc_number][key] = value

    for transaction in non_true_transactions:
        
        # key would be month_year: "sep 2024"
        # value would be {"Transactions":[],"basic_info":{}} also a dict:
        # acc_number = value.get("basic_info", {}).get("Account Number", "")
        acc_number = next(iter(transaction.values()))["basic_info"]["Account Number"]
        key, value = next(iter(transaction.items()))
        accounts[acc_number][key] = value

    # print(f"accounts: {accounts}")

    # so accounts will look like:
    '''
    accounts = {
        "1234567890":{
            "sep 2024":{"Transactions":[],"basic_info":{}},
            "oct 2024":{"Transactions":[],"basic_info":{}}
        },
        "new":{
            "sep 2024":{"Transactions":[],"basic_info":{}},
            "oct 2024":{"Transactions":[],"basic_info":{}}
        }
    }
    '''
    log.success(f"Seperated transactions account wise successfully")
    return accounts

def find_multiple_accounts(ref_id, non_true_transactions):
    log = logger.bind(req_id=ref_id)
    accounts = defaultdict(dict)

    for index, transaction in enumerate(non_true_transactions):
        try:
            key, value = next(iter(transaction.items()))
            acc_number = value.get("basic_info", {}).get("Account Number", "UNKNOWN")

            if key in accounts[acc_number]:
                existing = accounts[acc_number][key]

                if isinstance(existing.get("transactions"), list) and isinstance(value.get("transactions"), list):
                    existing["transactions"].extend(value["transactions"])
                elif "transactions" in value:
                    existing["transactions"] = list(value.get("transactions") or [])

                if not existing.get("basic_info"):
                    existing["basic_info"] = value.get("basic_info", {})

                for k, v in value.items():
                    if k in ("transactions", "basic_info"):
                        continue
                    existing[k] = v
            else:
                accounts[acc_number][f"{key}_{str(index)}"] = {
                    "transactions": list(value.get("transactions", [])),
                    "basic_info": value.get("basic_info", {})
                }
                for k, v in value.items():
                    if k not in ("transactions", "basic_info"):
                        accounts[acc_number][f"{key}_{str(index)}"][k] = v

        except Exception as e:
            log.error(f"Error processing transaction: {e}")

    log.success("Separated transactions account wise successfully")
    return accounts
 

def delete_cumulative_record(ref_id):
    # deletes cumulative record for given ref_id
    log = logger.bind(req_id=ref_id)
    try:
        # connecting with mongodb applications db
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection_applications = db["applications"]

        # Delete old cumulative records
        delete_result = collection_applications.delete_many({"ref_id": ref_id, "reqIds": "cumulative"})
        log.info(f"Deleted {delete_result.deleted_count} old cumulative records for ref_id={ref_id}")
    except Exception as e:
        log.error(f"Error in mongo_operations for ref_id={ref_id}")
        traceback.print_exc()
        return



def mongo_operations(ref_id:str, acc_number:str ,result_:dict) -> None:
    # updates or inserts cumulative transaction data in MongoDB.
    log = logger.bind(req_id=ref_id)
    try:
        # connecting with mongodb applications db
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection_applications = db["applications"]
        username_document = collection_applications.find_one({"ref_id": ref_id})

        # base document validation
        if not username_document:
            log.error(f"No document found with ref_id: {ref_id}")
            raise HTTPException(status_code=404, detail=f"No document found with ref_id: {ref_id}")

        username = username_document.get("username")
        account_holder = result_.get("data", {}).get("Basic Information", {}).get("Account Holder's Name", "")
        result_nested = {"ref_id": ref_id, "req_id": "cumulative", "results": [{"req_id": "cumulative", "result": result_}], "success": result_.get("success", True), "error_message": result_.get("error_message", "")}

        # query = {"ref_id": ref_id, "reqIds": "cumulative", "account_number": acc_number}
        # update = {"$set": {"file_json": result_}}

        # if collection_applications.find_one(query):
        #     # Update existing cumulative report
        #     log.info(f"Cumulative report found for ref_id: {ref_id} and account_number: {acc_number}")
        #     collection_applications.update_one(query, update)
        #     log.success(f"Updated existing record for ref_id={ref_id}, account={acc_number}")

        # else:
        #     # no cumulative report exists, create a new report
        #     log.info(f"No cumulative report found for ref_id: {ref_id} and account_number: {acc_number}, creating a new one")
        #     collection_applications.insert_one({
        #         "ref_id": ref_id,
        #         "reqIds": "cumulative",
        #         "account_number": acc_number,
        #         "username": username,
        #         "sesId": f"{ref_id}_cumulative",
        #         "file_json": result_,
        #     })

        collection_applications.insert_one({
                "ref_id": ref_id,
                "reqIds": "cumulative",
                "report_generated": True,
                "account_number": acc_number,
                "username": username,
                "sesId": f"{ref_id}_cumulative",
                "file_json": result_nested,
                "accountHolderName": account_holder
            })
        log.success(f"Inserted new record for ref_id={ref_id}, account={acc_number}")
    except Exception as e:
        log.error(f"Error in mongo_operations for ref_id={ref_id}, account={acc_number}: {e}", exc_info=True)
        traceback.print_exc()
        return
        

