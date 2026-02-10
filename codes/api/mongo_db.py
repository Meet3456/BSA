import calendar
import traceback
from pymongo import MongoClient
from fastapi import HTTPException

# import logs_url.py file
from utils.logs_webhook import update_logs


def sort_key(item):
    # Sorting key for transactions by 'Month Year' format (e.g., 'Sep 2024').
    month_year = item[0]             
    month_str, year_str = month_year.split()
    year = int(year_str)
    month = list(calendar.month_abbr).index(month_str)
    return (year, month)

def update_db_record(ref_id, request_id, log, final_results):
    # Updates or inserts cumulative transaction data in MongoDB.
    try:
        # connecting with mongodb
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bankStatement"]
        collection = db["transactions"]
        document = collection.find_one({"ref_id": ref_id})

        # Base document validation
        if not document:
            log.error(f"No document found with ref_id: {ref_id}")
            raise HTTPException(status_code=404, detail=f"No document found with ref_id: {ref_id}")
        
        # extract username from the found document
        username = document.get("username")

        # further fetch doccument based in ref_id and req_id having cumulative in req_id eg req_id="cumulative_12345"
        log.info(f"Fetching cumulative report for ref_id: {ref_id} and reqIds: cumulative")
        document_cumulative = collection.find_one({"ref_id": ref_id, "reqIds": "cumulative"})

        if document_cumulative:
            #------------------------------------------------------ update total and working statements ------------------------------------------------------
            total_statements_db = document_cumulative.get("total_statements", 0)
            working_statements_db = document_cumulative.get("working_statements", 0)

            total_statements = len(final_results) - 1
            working_statements = 0
            for idxx,error_check in enumerate(final_results):
                if idxx==total_statements:
                    break
                elif error_check['result']['error_message']=="":
                    working_statements+=1

            total_statements += total_statements_db
            working_statements += working_statements_db
            #------------------------------------------------------ update total and working statements ------------------------------------------------------


            # Update existing cumulative report
            log.info(f"Cumulative report found for ref_id: {ref_id}")
            transactions_prev = document_cumulative.get("combined_transactions", {}).get("result", {}).get("data", {}).get("Non True Transactions", [])
            transactions_latest = final_results[-1].get("result", {}).get("data", {}).get("Non True Transactions", [])
            all_balances_check = final_results[-1].get("result", {}).get("data", {}).get("all_balances_check", False)
            
            # transactions_combined = {**transactions_prev, **transactions_latest}
            transactions_combined = transactions_prev + transactions_latest
            # transactions_combined_sorted = dict(sorted(transactions_combined.items(), key=sort_key))

            combined_response = {"req_id":request_id}
            combined_response["result"] = {
                "data": {"Non True Transactions": transactions_combined},
                "success": True,
                "error_message": "" 
            }

            # update the document with the cumulative_final_json
            #------------------------------------------------------ update total and working statements ------------------------------------------------------
            collection.update_one({"ref_id": ref_id, "reqIds": "cumulative"}, {"$set": {"combined_transactions": combined_response,
                                                                                        "total_statements": total_statements,
                                                                                        "working_statements": working_statements,
                                                                                        "all_balances_check": all_balances_check}})
            #------------------------------------------------------ update total and working statements ------------------------------------------------------
            log.success("Cumulative report updated successfully")
        else:
            # No cumulative report exists, create a new report
            log.info(f"No cumulative report found for ref_id: {ref_id}, creating a new one")
            combined_response = final_results[-1]
            non_true_transactions = combined_response.get("result", {}).get("data", {}).get("Non True Transactions", [])
            all_balances_check = combined_response.get("result", {}).get("data", {}).get("all_balances_check", False)
            nttxn_account_holder = non_true_transactions[0]
            account_holder = nttxn_account_holder[next(iter(nttxn_account_holder))].get("basic_info", {}).get("Account Holder's Name", "")
            # non_true_transactions_sorted = dict(sorted(non_true_transactions.items(), key=sort_key))
            # combined_response["result"]["data"]["Non True Transactions"] = non_true_transactions_sorted
            combined_response["result"]["data"]["Non True Transactions"] = non_true_transactions
            
            #------------------------------------------------------ update total and working statements ------------------------------------------------------
            total_statements = len(final_results) - 1
            working_statements = 0
            for idxx,error_check in enumerate(final_results):
                if idxx==total_statements:
                    break
                elif error_check['result']['error_message']=="":
                    working_statements+=1

            collection.insert_one({
                        "ref_id": ref_id,
                        "reqIds": "cumulative",
                        "combined_transactions": combined_response,
                        "sesId": f"{ref_id}_cumulative",
                        "username": username,
                        "accountHolderName": account_holder,
                        "total_statements": total_statements,
                        "working_statements": working_statements,
                        "all_balances_check": all_balances_check

                    })
            #------------------------------------------------------ update total and working statements ------------------------------------------------------
            
            # print("logs_output","DB record updated with combined report results")
            
            event_logs = "Database record updated with combined report results"
            update_logs(event_logs,ref_id)
            log.success("Cumulative report inserted successfully")
    except Exception as e:
        log.error(f"Error fetching from MongoDB: {e}")
        # print("logs_output","Error while updating report to database")

        event_logs = "Error while updating report to database"
        update_logs(event_logs,ref_id)
        traceback.print_exc()