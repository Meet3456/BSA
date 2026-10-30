"""
REST API Server for the module
"""
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from helper_apis.automation_api.resources.generic import Generic
import time
app = FastAPI()

class RequestSchema(BaseModel):
    ref_id: str

# Add the Wellness resource to '/endpoint' endpoint
@app.post("/api/v1/bsa_automation")
async def post(request: RequestSchema):
    try:
        timecal= time.time()
        ref_id =  request.ref_id
        request_dict = {"ref_id": ref_id}
        response = await Generic.run(request_dict)
        # print(response)
        print(f"statement processing time {ref_id} = ", time.time() - timecal)
        if response["error_message"] == "":
            return JSONResponse(content=response, status_code=200)
        else:
            return JSONResponse(content=response, status_code=400)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Bad Request!")