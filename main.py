import os
import logging
from typing import Literal

import requests
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="uptimia-to-ntfy")

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = await request.body()
    logger.error(f"Validation error: {exc.errors()}")
    logger.error(f"Request body: {body.decode()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": body.decode()},
    )


class UptimiaRequest(BaseModel):
    id: int
    monitor_type: Literal["uptime", "fpl", "transaction", "ssl", "rum", "domain", "virus"]
    monitor_name: str
    monitor_unique_id: str
    monitor_status: Literal["up", "down"]
    severity: Literal["trouble", "critical"]
    incident_start_time: str
    incident_end_time: str
    incident_duration_seconds: int
    message: str


async def parse_uptimia_request(request: Request) -> UptimiaRequest:
    data = {}
    content_type = request.headers.get("content-type", "")
    
    if "application/json" in content_type:
        try:
            data = await request.json()
        except Exception:
            pass
    elif "application/x-www-form-urlencoded" in content_type:
        form = await request.form()
        data = dict(form)
        
    if not data:
        data = dict(request.query_params)
        
    try:
        return UptimiaRequest(**data)
    except ValidationError as e:
        raise RequestValidationError(e.errors())


@app.post("/uptimia_request")
def uptimia_request(uptimia_request: UptimiaRequest = Depends(parse_uptimia_request)):
    logger.info(f"Received request: {uptimia_request}")
    subscription_channel = os.getenv("SUBSCRIPTION_CHANNEL")
    if not subscription_channel:
        raise HTTPException(
            status_code=500,
            detail="SUBSCRIPTION_CHANNEL environment variable is not set",
        )

    ntfy_url = f"https://ntfy.sh/{subscription_channel}"

    try:
        response = requests.post(
            ntfy_url,
            data=uptimia_request.message.encode("utf-8"),
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to send notification to ntfy: {exc}",
        ) from exc

    return {
        "status": "sent",
        "channel": subscription_channel,
        "ntfy_status_code": response.status_code,
        "monitor_unique_id": uptimia_request.monitor_unique_id,
    }
