import os
from typing import Literal

import requests
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="uptimia-to-ntfy")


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


@app.get("/uptimia_request")
def uptimia_request(uptimia_request: UptimiaRequest = Depends()):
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
