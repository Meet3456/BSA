from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from helper_apis.balance_calc.resources.ai_processes import ProcessClass
from typing import Optional
from typing import Union

app = FastAPI()


class RequestSchema(BaseModel):
    ref_id: str
    req_id: str
    opening_bal : Union[float, None]
    transactions : Union[list, None]


@app.post("/balance_calculator")
async def extract(request: RequestSchema):
    try:
        ref_id = request.ref_id
        req_id = request.req_id
        opening_bal = request.opening_bal
        transactions = request.transactions
        request_dict = {"ref_id":ref_id,"req_id": req_id, "opening_bal": opening_bal, "transactions":transactions}
        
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
