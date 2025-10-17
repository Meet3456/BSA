import calendar
import traceback
import pandas as pd
from pymongo import MongoClient
import copy
from fastapi import HTTPException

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
        # final_results_db = final_results.copy()
        final_results_db = copy.deepcopy(final_results)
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
            # Update existing cumulative report
            log.info(f"Cumulative report found for ref_id: {ref_id}")
            transactions_prev = document_cumulative.get("combined_transactions", {}).get("result", {}).get("data", {}).get("Non True Transactions", [])
            transactions_latest = final_results_db[-1].get("result", {}).get("data", {}).get("Non True Transactions", [])
            
            # transactions_combined = {**transactions_prev, **transactions_latest}
            transactions_combined = transactions_prev + transactions_latest

            months = [list(entry.keys())[0] for entry in transactions_combined]
            if len(months) != len(set(months)):
                print("Duplicate months found:", [month for month in months if months.count(month) > 1])
                try:
                    merged = {}
                    for entry in transactions_combined:  # your list
                        for month, data in entry.items():
                            if month not in merged:
                                merged[month] = {
                                    "transactions": data.get("transactions", []),
                                    "basic_info": data.get("basic_info", {})
                                }
                            else:
                                merged[month]["transactions"].extend(data.get("transactions", []))
                                # keep existing basic_info (or update if needed)
                                if not merged[month]["basic_info"]:
                                    merged[month]["basic_info"] = data.get("basic_info", {})

                    # convert back to original format
                    transactions_combined_merged = [{month: data} for month, data in merged.items()]

                    for month_dict in transactions_combined_merged:
                        month, data = next(iter(month_dict.items()))
                        transactions = data.get("transactions", [])
                        # Sort transactions by date within each month
                        transactions_df = pd.DataFrame(transactions)
                        transactions_df['date'] = pd.to_datetime(transactions_df['date'], errors='coerce')
                        transactions_df["date"] = data["date"].dt.strftime("%d %b %Y")
                        transactions_df = transactions_df.sort_values(by='date')
                        start_date = transactions_df.date.min().date().strftime(format="%d %b %Y")
                        end_date = transactions_df.date.max().date().strftime(format="%d %b %Y")
                        data['transactions'] = transactions_df.to_dict(orient='records')
                        data['basic_info']['Statement Start'] = start_date
                        data['basic_info']['Statement End'] = end_date
                except:
                    transactions_combined_merged = transactions_combined
            else:
                transactions_combined_merged = transactions_combined

            # transactions_combined_sorted = dict(sorted(transactions_combined.items(), key=sort_key))
            # print("transactions_combined", transactions_combined_merged)

            combined_response = {"req_id":request_id}
            combined_response["result"] = {
                "data": {"Non True Transactions": transactions_combined_merged},
                "success": True,
                "error_message": "" 
            }

            # update the document with the cumulative_final_json
            collection.update_one({"ref_id": ref_id, "reqIds": "cumulative"}, {"$set": {"combined_transactions": combined_response}})
            log.success("Cumulative report updated successfully")
        else:
            # No cumulative report exists, create a new report
            log.info(f"No cumulative report found for ref_id: {ref_id}, creating a new one")
            combined_response = final_results_db[-1]
            non_true_transactions = combined_response.get("result", {}).get("data", {}).get("Non True Transactions", [])
            nttxn_account_holder = non_true_transactions[0]
            account_holder = nttxn_account_holder[next(iter(nttxn_account_holder))].get("basic_info", {}).get("Account Holder's Name", "")
            # non_true_transactions_sorted = dict(sorted(non_true_transactions.items(), key=sort_key))
            # combined_response["result"]["data"]["Non True Transactions"] = non_true_transactions_sorted

            months = [list(entry.keys())[0] for entry in non_true_transactions]
            if len(months) != len(set(months)):
                print("Duplicate months found:", [month for month in months if months.count(month) > 1])
                try:
                    # print(abcd)
                    # print("entering try block for merging months")
                    merged = {}
                    for entry in non_true_transactions:  # your list
                        for month, data in entry.items():
                            if month not in merged:
                                merged[month] = {
                                    "transactions": data.get("transactions", []),
                                    "basic_info": data.get("basic_info", {})
                                }
                            else:
                                merged[month]["transactions"].extend(data.get("transactions", []))
                                # keep existing basic_info (or update if needed)
                                if not merged[month]["basic_info"]:
                                    merged[month]["basic_info"] = data.get("basic_info", {})

                    # convert back to original format
                    non_true_transactions_merged = [{month: data} for month, data in merged.items()]
                    # print("non_true_transactions_merged", non_true_transactions_merged.keys())

                    for month_dict in non_true_transactions_merged:
                        month, data = next(iter(month_dict.items()))
                        transactions = data.get("transactions", [])
                        # Sort transactions by date within each month
                        transactions_df = pd.DataFrame(transactions)
                        # print("test1")
                        transactions_df['date'] = pd.to_datetime(transactions_df['date'], errors='coerce')
                        # print("test2")
                        
                        transactions_df = transactions_df.sort_values(by='date')
                        start_date = transactions_df.date.min().date().strftime(format="%d %b %Y")
                        end_date = transactions_df.date.max().date().strftime(format="%d %b %Y")
                        transactions_df["date"] = transactions_df["date"].dt.strftime("%d %b %Y")
                        # print("test3")
                        data['transactions'] = transactions_df.to_dict(orient='records')
                        data['basic_info']['Statement Start'] = start_date
                        data['basic_info']['Statement End'] = end_date
                except:
                    non_true_transactions_merged = non_true_transactions
            else:
                non_true_transactions_merged = non_true_transactions


            combined_response["result"]["data"]["Non True Transactions"] = non_true_transactions_merged

            # print("non_true_transactions", non_true_transactions_merged)

            collection.insert_one({
                        "ref_id": ref_id,
                        "reqIds": "cumulative",
                        "combined_transactions": combined_response,
                        "sesId": f"{ref_id}_cumulative",
                        "username": username,
                        "accountHolderName": account_holder,
                    })
            log.success("Cumulative report inserted successfully")
    except Exception as e:
        log.error(f"Error fetching from MongoDB: {e}")
        traceback.print_exc()
