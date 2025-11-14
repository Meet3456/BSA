import base64
import helper_apis.experian_info_extraction.get_non_true_keywords as get_non_true_keywords
import helper_apis.experian_info_extraction.get_overdraft_limit as get_overdraft_limit
import ast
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
        try:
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
                error_message = "Failed To Process PDFs"
                FLAG = False
            try:
                non_true_keywords = get_non_true_keywords.extract_keywords(pdf_bytes_list, req_id)
                if isinstance(non_true_keywords, str):
                    try:
                        non_true_keywords = ast.literal_eval(non_true_keywords.strip())
                    except:
                        non_true_keywords = []
            except Exception as e:
                error_message = "Failed To Extract Keywords "
                FLAG = False
            print("Non-true keywords extracted successfully")

            try:
                overdraft_data = get_overdraft_limit.extract_overdraft_limits(pdf_bytes_list)
                print("Overdraft limits extracted successfully")
            except Exception as e:
                print(f"Error in extracting overdraft limits: {e}", flush=True)
                overdraft_data = {}

            result['ref_id'] = ref_id
            result['req_id'] = req_id
            result['data'] = {"non_true_keywords": non_true_keywords, "overdraft_data": overdraft_data}
            result['error_message'] = error_message
            result['success'] = FLAG

            return result
        except Exception as e:
            response_data = {"error_message": "Invalid Request", "success": False}
            return response_data