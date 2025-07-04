from loguru import logger
import sys

request_start_times = {} #used to calculate and display actual elapsed time for request in logs
MAX_STORED_REQUESTS = 500

#Argument for logger 'format' parameter in loguru
def logger_format(record):
    current_elapsed = record['elapsed'].total_seconds()
    req_id = record.get("extra", {}).get("req_id", "")


    if req_id:
        main_req_id = req_id.split('_')[0] #only calculate based on main req_ids, not sub req_ids (eg-12345 is main, 12345_0 is sub)
        
        if main_req_id not in request_start_times:

            if len(request_start_times) >= MAX_STORED_REQUESTS:
                #Removing oldest half of entries for maintaining space
                old_keys = list(request_start_times.keys())[:MAX_STORED_REQUESTS // 2]
                for key in old_keys:
                    del request_start_times[key]

            request_start_times[main_req_id] = current_elapsed
            relative_elapsed = 0.0
        else:
            relative_elapsed = current_elapsed - request_start_times[main_req_id]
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