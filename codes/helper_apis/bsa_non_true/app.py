import logging
from fastapi import FastAPI
from pydantic import BaseModel

# import extraction
from helper_apis.bsa_non_true import extraction
from utils.logs_webhook import update_logs



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


class RequestSchema(BaseModel):
    req_id: str
    ref_id: str
    json_owner_info: list

    class Config:
        json_schema_extra = {
            "example": {
                "req_id": "1234",
                "ref_id": "abc",
                "json_owner_info": []
        }}

class ResponseSchema(BaseModel):
    req_id: str
    ref_id: str
    success: bool
    data: list #non-true list
    error_message: str

    class Config:
        json_schema_extra = {
            "example": {
                "req_id": "1234",
                "ref_id" : "abc",
                "success": True,
                "data": ["first non-true keyword", "second non-true keyword"],
                "error_message": ""
            }
        }


@app.post('/extract_non_true', response_model=ResponseSchema)
async def post(request: RequestSchema):

    logger.info(f'Processing request: {request.req_id}')

    try:
        data = extraction.extract_non_true_main(request.json_owner_info)
        success = True
        error_message = ""
    except:
        data = []
        success = False
        error_message = 'Could not extract non-true keywords'

    if success:
        event_logs = "Successfully processed non-true files for req_id: {}".format(request.req_id)
        update_logs(event_logs,request.ref_id)
        logger.info(f"Successfully processed request {request.req_id}")
    else:
        event_logs = "Failed to process non-true files for req_id: {}".format(request.req_id)
        update_logs(event_logs,request.ref_id)
        logger.warning(f"Failed to process request {request.req_id}: {error_message}")

    response = ResponseSchema(
            req_id = request.req_id,
            ref_id = request.ref_id,
            success = success,
            data = data,
            error_message = error_message
        )
    
    return response