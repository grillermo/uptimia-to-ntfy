# uptimia-to-ntfy

A small FastAPI bridge that receives Uptimia webhook payload fields and forwards the alert message to an ntfy topic.

## What this project does

- Exposes one endpoint: `GET /uptimia_request`
- Accepts the following request shape (as query parameters):

```json
{
  "id": 1,
  "monitor_type": "uptime/fpl/transaction/ssl/rum/domain/virus",
  "monitor_name": "Name",
  "monitor_unique_id": "uptimia-to-nfty-monitor",
  "monitor_status": "up/down",
  "severity": "trouble/critical",
  "incident_start_time": "2023/10/31T17:11:09",
  "incident_end_time": "2023/10/31T17:11:09",
  "incident_duration_seconds": 10000,
  "message": "Notification content"
}
```

- Sends `message` to ntfy with the equivalent of:

```bash
curl -d "Notification content" https://ntfy.sh/$SUBSCRIPTION_CHANNEL
```

Internally this is done via Python `requests.post(...)`.

## Why this bridge exists

### Uptimia
Uptimia is an uptime and monitoring platform that can notify external systems via webhooks.

### ntfy (sometimes misspelled as nfty)
ntfy is a pub/sub notification service where clients publish plain text (or JSON) messages to a topic URL like `https://ntfy.sh/<topic>`.

### The format gap
Uptimia sends a structured webhook payload with many fields (`monitor_type`, `severity`, timestamps, etc.), while ntfy expects a direct publish request to a topic endpoint with the message content as the request body.

This app is the middle layer that:

1. Receives Uptimia data in the webhook shape.
2. Extracts the `message` field.
3. Publishes that message to ntfy in the format ntfy expects.

## Requirements

- Python 3
- `pip`

Dependencies are listed in `requirements.txt`.

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:

```bash
SUBSCRIPTION_CHANNEL=your_ntfy_topic_name
```

`python-dotenv` is used to load this variable automatically.

## Run the app

```bash
uvicorn main:app --reload
```

Server default URL: `http://127.0.0.1:8000`

## Example request

```bash
curl "http://127.0.0.1:8000/uptimia_request?id=1&monitor_type=uptime&monitor_name=Name&monitor_unique_id=uptimia-to-nfty-monitor&monitor_status=down&severity=critical&incident_start_time=2023/10/31T17:11:09&incident_end_time=2023/10/31T17:11:09&incident_duration_seconds=10000&message=Notification%20content"
```

If successful, the endpoint returns a JSON response indicating the publish status and HTTP status code from ntfy.
