from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from helper_apis.balance_calc.resources.ai_processes import ProcessClass
from typing import List, Dict, Any, Optional
from typing import Union

app = FastAPI()


class RequestSchema(BaseModel):
    req_id: str
    non_true_transactions : List
    basic_information_list : List


@app.post("/balance_calculator")
async def extract(request: RequestSchema):
    try:
        req_id = request.req_id
        non_true_transactions = request.non_true_transactions
        basic_information_list = request.basic_information_list
        request_dict = {"req_id": req_id, "non_true_transactions": non_true_transactions, "basic_information_list": basic_information_list}

        response = await ProcessClass.run(request_dict)
        
        if response["error_message"] is None:
            return JSONResponse(content=response, status_code=200)
        else:
            return JSONResponse(content=response, status_code=400)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(e)
        raise HTTPException(status_code=500, detail="Bad Request!")
