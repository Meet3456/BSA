from loguru import logger
import sys


request_start_times = {} #global variable used to calculate and display actual elapsed time for request in logs
MAX_STORED_REQUESTS = 500



def reset_test_timer():

    #Resets time for same request id repeated twice (only for testing purposes with 12345)
    if "12345" in request_start_times:
        del request_start_times["12345"]



def cleanup_old_requests():

    #Remove oldest half of stored request times to maintain memory limits
    if len(request_start_times) >= MAX_STORED_REQUESTS:
        old_keys = list(request_start_times.keys())[:MAX_STORED_REQUESTS // 2]
        for key in old_keys:
            del request_start_times[key]



def calculate_relative_elapsed_time(current_elapsed, main_req_id):

    #Calculate elapsed time relative to the main request start time
    if not main_req_id:
        return current_elapsed
    
    if main_req_id not in request_start_times:
        #First time seeing this main request ID
        cleanup_old_requests()
        request_start_times[main_req_id] = current_elapsed
        return 0.0
    else:
        #Calculate time since main request started
        return current_elapsed - request_start_times[main_req_id]
    

#Argument for logger 'format' parameter in loguru
def logger_format(record):
    current_elapsed = record['elapsed'].total_seconds()
    req_id = record.get("extra", {}).get("req_id", "")

    if req_id:
        main_req_id = req_id.split('_')[0] #only calculate based on main req_ids, not sub req_ids (eg-12345 is main, 12345_0 is sub)
        relative_elapsed = calculate_relative_elapsed_time(current_elapsed, main_req_id)
    else:
        relative_elapsed = current_elapsed
    
    return (
        "<level>{level: <8}</level> | "
        f"<c>({relative_elapsed:.2f}s)</c> | "
        f"<c>[{req_id}]</c> | "
        "{name}:{function}:{line} - <level>{message}</level>\n"
    ).format_map(record)



def setup_logger():
    
    logger.remove()
    logger.add(
        sys.stdout,
        format=logger_format,
        level="INFO",
        colorize=True
    )

setup_logger()