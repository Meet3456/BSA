import logging
import traceback
from fastapi import FastAPI
from pydantic import BaseModel

import helper_apis.date_trim_api.date_trim_main as date_trim_main



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


class RequestSchema(BaseModel):
    req_id: str
    app_id: str
    ref_id: str
    start_date: str
    end_date: str
    full_response: dict

    class Config:
        json_schema_extra = {
            "example": {
                "req_id": "1234",
                "app_id": "",
                "ref_id": "",
                "start_date": "DD-MM-YYYY",
                "end_date": "DD-MM-YYYY",
                "full_response": {}
        }}

class ResponseSchema(BaseModel):
    req_id: str
    ref_id: str
    success: bool
    data: dict
    error_message: str

    class Config:
        json_schema_extra = {
            "example": {
                "req_id": "1234",
                "success": True,
                "data": {},
                "error_message": ""
            }
        }


@app.post('/trim_with_dates', response_model=ResponseSchema)
async def post(request: RequestSchema):

    logger.info(f'Processing request: {request.req_id}')

    try:
        data = date_trim_main.create_trimmed_json(request)
        success = True
        error_message = ""
    except:
        data = {}
        success = False
        error_message = 'Could not trim dataframe'
        traceback.print_exc()

    if success:
        logger.info(f"Successfully processed request {request.req_id}")
    else:
        logger.warning(f"Failed to process request {request.req_id}: {error_message}")

    response = ResponseSchema(
            req_id = request.req_id,
            ref_id = request.ref_id,
            success = success,
            data = data,
            error_message = error_message
        )
    
    return response