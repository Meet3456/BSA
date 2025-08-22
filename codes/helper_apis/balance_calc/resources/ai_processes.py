from helper_apis.balance_calc.resources.get_dictionary import *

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
            ref_id = request_data["ref_id"]
            req_id = request_data["req_id"]
            opening_bal = request_data["opening_bal"]
            transactions = request_data["transactions"]

            if opening_bal is None:
                return{"ref_id":ref_id,"req_id":req_id,"success":True,"data":{}, "error_message": "Opening Balance is not provided"}
            
            if not transactions:
                return{"ref_id":ref_id,"req_id":req_id,"success":True,"data":{}, "error_message": "transactions are not provided"}

            try:
                df,total_non_true_credits,no_non_true_credits = process_transaction_dict(opening_bal,transactions)
                if df is not None:
                    data = daily_balances_json(df, opening_bal,total_non_true_credits,no_non_true_credits)
                else:
                    FLAG = False
                    error_message = "Failed to generate balance dataframe"
            
            except Exception as e:
                FLAG = False
                error_message = "Error occured in processing Transactions"

            result["ref_id"] = ref_id
            result["req_id"] = req_id
            result["success"] = FLAG
            result["data"] = data
            result["error_message"] = error_message

            response_data = result  
            return response_data

        except Exception as e:
            response_data = {"error_message": "Invalid Request", "success": False}
            return response_data
        


