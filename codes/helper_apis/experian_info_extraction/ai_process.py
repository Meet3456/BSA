import base64
import helper_apis.experian_info_extraction.get_non_true_keywords as get_non_true_keywords
import helper_apis.experian_info_extraction.get_overdraft_limit as get_overdraft_limit
import ast
from pymongo import MongoClient



class Analyzer:
    def __init__(self):
        pass

    @staticmethod
    def covert_base64_to_bytes(docs_base64):
        pdf_bytes_list = []
        for doc_base64 in docs_base64:
            pdf_bytes_list.append(base64.b64decode(doc_base64))
        return pdf_bytes_list

     
    @staticmethod


    async def run(request):
        # print("Analyzer.run() called with request:", request)
        try:

            import asyncio

            import traceback

            FLAG = True

            error_message = None

            request_data = request

            ref_id = request_data['ref_id']

            req_id = request_data['req_id']

            docs_base64 = request_data['docs_base64']

            result = {}

            try:

                pdf_bytes_list = Analyzer.covert_base64_to_bytes(docs_base64)

                print("PDFs converted to bytes successfully")

            except Exception as e:

                return {

                    "ref_id": ref_id,

                    "req_id": req_id,

                    "data": {"non_true_keywords": [], "overdraft_data": {}},

                    "error_message": "Failed To Process PDFs: {}".format(str(e)),

                    "success": False

                }

            loop = asyncio.get_event_loop()

            keywords_task = loop.run_in_executor(

                None,

                get_non_true_keywords.extract_keywords,

                pdf_bytes_list,

                req_id

            )

            overdraft_task = loop.run_in_executor(

                None,

                get_overdraft_limit.extract_overdraft_limits,

                pdf_bytes_list

            )

            non_true_keywords, overdraft_data = await asyncio.gather(

                keywords_task,

                overdraft_task,

                return_exceptions=True

            )

            if isinstance(non_true_keywords, Exception):

                traceback.print_exception(

                    type(non_true_keywords),

                    non_true_keywords,

                    non_true_keywords.__traceback__

                )

                non_true_keywords = []

                FLAG = False

                error_message = "Failed To Extract Keywords: {}".format(str(non_true_keywords))

            else:

                if isinstance(non_true_keywords, str):

                    try:

                        non_true_keywords = ast.literal_eval(non_true_keywords.strip())

                    except Exception:

                        non_true_keywords = []


            if isinstance(overdraft_data, Exception):

                traceback.print_exception(

                    type(overdraft_data),

                    overdraft_data,

                    overdraft_data.__traceback__

                )

                overdraft_data = {"error": str(overdraft_data)}
               

            result['ref_id'] = ref_id

            result['req_id'] = req_id

            result['data'] = {"non_true_keywords": non_true_keywords, "overdraft_data": overdraft_data}

            result['error_message'] = error_message

            result['success'] = FLAG
            # print(f"[DEBUG] success={result['success']}, all_lines count={len(all_lines)}, blocks count={len(blocks)}", flush=True)
            try:
                client = MongoClient("mongodb://localhost:27017/")
                db = client["bankStatement"]
                collection = db["non_true_transactions"]
                
                if non_true_keywords or (
                    isinstance(overdraft_data, dict)
                    and overdraft_data.get("credit_limit") is not None
                ):


                    if non_true_keywords:
                        collection.update_one(
                            {"ref_id": ref_id},
                            {"$set": {"non_true_keywords": non_true_keywords}},
                            upsert=True,
                        )

                    if overdraft_data.get("credit_limit") is not None:
                        collection.update_one(
                            {"ref_id": ref_id},
                            {"$set": {"overdraft_data": overdraft_data}},
                            upsert=True,
                        )

                        # Update the overdraft limit in basic_info for every
                        # statement month in the cumulative transactions record.
                        overdraft_limit = overdraft_data.get("credit_limit")
                        transactions_collection = db["transactions"]
                        transactions_collection.update_many(
                            {"ref_id": ref_id, "reqIds": "cumulative"},
                            [
                                {
                                    "$set": {
                                        "combined_transactions.result.data.Non True Transactions": {
                                            "$map": {
                                                "input": {
                                                    "$ifNull": [
                                                        "$combined_transactions.result.data.Non True Transactions",
                                                        [],
                                                    ]
                                                },
                                                "as": "statement_month",
                                                "in": {
                                                    "$arrayToObject": {
                                                        "$map": {
                                                            "input": {"$objectToArray": "$$statement_month"},
                                                            "as": "month_entry",
                                                            "in": {
                                                                "k": "$$month_entry.k",
                                                                "v": {
                                                                    "$mergeObjects": [
                                                                        "$$month_entry.v",
                                                                        {
                                                                            "basic_info": {
                                                                                "$mergeObjects": [
                                                                                    {
                                                                                        "$ifNull": [
                                                                                            "$$month_entry.v.basic_info",
                                                                                            {},
                                                                                        ]
                                                                                    },
                                                                                    {"Overdraft Limit": float(overdraft_limit)},
                                                                                ]
                                                                            }
                                                                        },
                                                                    ]
                                                                },
                                                            },
                                                        }
                                                    }
                                                },
                                            }
                                        }
                                    }
                                }
                            ],
                        )
                client.close()
            except Exception as e:
                print(f"Failed to store results in MongoDB: {e}")
            return result

        except Exception as e:

            return {"error_message": "Invalid Request: {}".format(str(e)), "success": False}
    
