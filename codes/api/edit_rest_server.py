from pymongo import MongoClient
from bson.objectid import ObjectId
from data_standardization import generalised_postprocess
import metrics
import pandas as pd
from pydantic import BaseModel
from fastapi import FastAPI

# 1. Connect to your local MongoDB server
client = MongoClient('mongodb://localhost:27017/')# Change this later

# function to update the transaction file in MongoDB
# Takes one string of reference to the document in MongoDB  
# returns a tuple of update status and boolean indicating if new anomalies were found
class RequestModel(BaseModel):
    ref_id: str

app = FastAPI()


@app.post('/api/v1/edit_bank_analyzer')
async def update_transaction_file(reference_id: RequestModel):
    db = client['bankStatement']
    collection = db['transactions']
    status = "Unsuccessful"
    New_Anomaly_months = []
    # 2. Find the document by its reference Id 
    # There are usually 2 docs in db with same ref_id but different Obj Id
    try:
        transaction_files = list(collection.find({"ref_id": reference_id.ref_id ,'reqIds': 'cumulative'}))
    except Exception as e:
        status = "Invalid reference id"
        return status ,None

    
    # Check if there are 2 docs in list
    try:
        # Take the second one and check for transactions
        transaction_file = transaction_files[0]
        if 'combined_transactions' not in transaction_file:
            status = f"Unsuccessful , No transactions found with given ref_id"
            return status, None
    except Exception as e:
        status  ="Couldn't find transactions in ref_id "

    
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
                    'End date': df_month['date'].max(),
                    'Total Credits': float(df_month['credit'].fillna(0).sum()),
                    'Total Debits': float(df_month['debit'].fillna(0).sum()),
                    'Opening Balance': float(df_month['balance'].iloc[0]),
                    'Closing Balance': float(df_month['balance'].iloc[-1]),
                }

                #8. month_data is a dictionary; update its nested dictionary directly.
                month_data.setdefault("basic_info", {}).update(update_field)
            except Exception as e:
                status =  f"Unsuccessful, {e}"

    #9. Save all per-month dictionary updates back to MongoDB.
    try:
        result = collection.replace_one(
            {"_id": ObjectId(transaction_file['_id'])},
            transaction_file,
        )
        if result.raw_result['n'] ==1:
            status = "Successful"
    except Exception as e:
        status = 'Unsuccessful, Unable to update mongo db'

    #10. Return the status and whether new anomalies were found
    if len(New_Anomaly_months) > 0:
        return status ,True
    else:
        return status ,False

