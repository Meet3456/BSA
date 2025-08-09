"""
REST API Server for the module
"""
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from helper_apis.experian_info_extraction.ai_process import Analyzer
from typing import List, Optional, Union


app = FastAPI()

class RequestSchema(BaseModel):
    ref_id: str
    req_id: str
    docs_base64: List[str]

@app.post("/api/v1/experian_info_extraction")
async def post(request: RequestSchema):
    try:
        ref_id = request.ref_id
        req_id =  request.req_id
        docs_base64 = request.docs_base64
        print(f"Received request with ref_id: {ref_id}, req_id: {req_id}, number of documents: {len(docs_base64)}")
        request_dict = {"ref_id": ref_id, "req_id": req_id, "docs_base64": docs_base64}
        print("Request dictionary created successfully")
        response = await Analyzer.run(request_dict)
        if response["error_message"] is None:
            return JSONResponse(content=response, status_code=200)
        else:
            import traceback
            traceback.print_exc()
            return JSONResponse(content=response, status_code=400)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Bad Request!")