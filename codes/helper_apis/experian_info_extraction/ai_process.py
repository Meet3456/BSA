import base64
import helper_apis.experian_info_extraction.get_non_true_keywords as get_non_true_keywords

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
            request_data = request
            ref_id = request_data['ref_id']
            req_id = request_data['req_id']
            docs_base64 = request_data['docs_base64']

            result = {}
            pdf_bytes_list = Analyzer.covert_base64_to_bytes(docs_base64)
            print("PDFs converted to bytes successfully")
            non_true_keywords = get_non_true_keywords.extract_keywords(pdf_bytes_list, req_id)
            print("Non-true keywords extracted successfully")

            result['ref_id'] = ref_id
            result['req_id'] = req_id
            result['data'] = {"non_true_keywords": non_true_keywords}
            result['error_message'] = None
            result['success'] = True

            return result
        except Exception as e:
            response_data = {"error_message": "Invalid Request", "success": False}
            return response_data