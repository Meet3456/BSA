import traceback
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from ai_process import Analyzer 
from fastapi.middleware.cors import CORSMiddleware
import sys
from typing import Optional

# Initialize FastAPI app
app = FastAPI(title='Bank-Statement-Analyser-United-Kingdom')

# Define the request model
class RequestModel(BaseModel):
    req_id: str
    doc_base64: str
    doc_type: str
    report_type: str
    non_true_txn_keywords: Optional[list] = []
    start_date: Optional[str] = ""
    end_date: Optional[str] = ""

# CORS Configuration
origins = [
    "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)
sys.path.append("../")

@app.post('/api/v1/bank_analyzer')
async def api(request_data: RequestModel):
    request_id = request_data.req_id
    print(f"{request_id} request received at {str(datetime.now())}", flush=True)

    ai_result = {}
    ai_result["data"] = {}

    try:
        analyzer = Analyzer()
        ai_result = analyzer.process(request_data)

    except Exception as e:
        print(f"Exception occurred while processing request: {e}", flush=True)
        traceback.print_exc()
        ai_result["success"] = False
        ai_result["error_message"] = 'Request failed'

    print(f"{request_id} response sent at {str(datetime.now())}", flush=True)
    return JSONResponse(content=ai_result) 