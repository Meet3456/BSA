from helper_apis.automation_api.resources.auto_checks import send_auto_json
import json

class Generic:
    def __init__(self):
        pass

    @staticmethod
    async def run(request):
        try:
            result = {}
            result["data"] = {}
            FLAG = True
            error_message = ""

            request_data = request
            ref_id = request_data['ref_id']
            result["ref_id"] = ref_id

            try:
                response_data = send_auto_json(ref_id)
                result["data"] = response_data
            except ValueError as e:
                FLAG = False
                error_message = str(e)
            except Exception as e:
                print(f"Error in generating automated response: {e}")
                FLAG = False
                error_message = "Error while generating automated response"

            result["success"] = FLAG
            result["error_message"] = error_message

            # with open("automation.json", "w") as f:
            #     json.dump(result, f)

            return result
        except Exception as e:
            result = {"error_message": "Invalid Request", "success": False}
            return result