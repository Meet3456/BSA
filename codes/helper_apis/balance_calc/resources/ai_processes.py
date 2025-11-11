from output_generators.bsa_json_app import daily_balances_json
import pandas as pd

class ProcessClass:
    def __init__(self):
        pass 

    @staticmethod
    async def run(request):
        try:
            result= dict()
            data = dict()
            FLAG = True
            error_message = None

            request_data = request

            req_id = request_data["req_id"]
            non_true_transactions = request_data["non_true_transactions"]
            basic_information_list = request_data["basic_information_list"]

            if not basic_information_list or not non_true_transactions:
                return {"req_id": req_id, "success": True, "data": {}, "error_message": "transactions are not provided"}

            try:
                if non_true_transactions is not None:
                    non_true_transactions = pd.DataFrame(non_true_transactions)
                    non_true_transactions["date"] = pd.to_datetime(non_true_transactions["date"])
                    data = daily_balances_json(non_true_transactions, basic_information_list)
                else:
                    FLAG = False
                    error_message = "Failed to generate balance dataframe"
            
            except Exception as e:
                FLAG = False
                error_message = "Error occured in processing Transactions"

            result["req_id"] = req_id
            result["success"] = FLAG
            result["data"] = data
            result["error_message"] = error_message

            response_data = result  
            return response_data

        except Exception as e:
            response_data = {"error_message": "Invalid Request", "success": False}
            return response_data
        


