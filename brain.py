from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from chives_sovereign_core import SovereignCore

app = FastAPI(title="Chives Sovereign Daemon", version="2.2")
sovereign = SovereignCore()

class OperationRequest(BaseModel):
    action: str
    payload: Dict[str, Any] = {}

@app.get("/")
def read_root():
    return {
        "status": "online",
        "node": "master-quantum-architect-22",
        "engine": "Chives Sovereign Logic"
    }

@app.post("/execute")
def execute_sovereign_operation(request: OperationRequest):
    # Construct payload for sovereign validation
    data = {
        "action": request.action,
        **request.payload
    }
    
    # Run through deterministic sovereign core
    result = sovereign.execute_operation(request.action, data)
    
    if result["status"] == "REJECTED":
        raise HTTPException(status_code=400, detail=result["details"])
        
    return result
