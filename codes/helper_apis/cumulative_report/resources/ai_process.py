from pymongo import MongoClient
from helper_apis.cumulative_report.resources import generate_cumulative_report
import traceback
import logging
from loguru import logger

# logger = logging.getLogger("ai_process")

class ProcessClass:

    def __init__(self):
        pass

    @staticmethod
    def run(ref_id, acc_data):
        log = logger.bind(req_id = ref_id)
        input_json = acc_data
        result = {
             "success":False, 
             "data":{}, 
             "error_message":""
        }

        try:
            if not input_json or input_json == {}:
                result["error_message"] = "Input JSON is empty"
                return result            
            log.info("Running cumulative report generation...")

            try:
                data = generate_cumulative_report.generate_cumulative_report(ref_id, input_json)
                log.success("Cumulative report generated successfully")
                result["success"] = True
                result["data"] = data

            except Exception as e:
                result["error_message"] = "Error occured while generating cumulative report"
                log.error(result["error_message"], exc_info=True)
                traceback.print_exc()

        except Exception as e:
            result["error_message"] = f"Error occurred in processing the request: {str(e)}"
            log.error(f"Unhandled error in ProcessClass.run: {e}", exc_info=True)

        return result
            
