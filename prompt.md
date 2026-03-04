# Tool

* Coded with Codex GPT-5.3-medium

# Prompt used

create a FastAPI python 3 app 
include requirements.txt
	use requests library
add a single endpoint that will receive a GET request(uptimia_request) with this shape
{
    'id': 1,
    'monitor_type': 'uptime/fpl/transaction/ssl/rum/domain/virus',
    'monitor_name': 'Name',
    'monitor_unique_id': 'uptimia-to-nfty-monitor',
    'monitor_status': 'up/down',
    'severity': 'trouble/critical',
    'incident_start_time': '2023/10/31T17:11:09',
    'incident_end_time': '2023/10/31T17:11:09',
    'incident_duration_seconds': 10000,
    'message': 'Notification content'
}

And will perform a request,  library translating this curl into a requests library request
 curl \
  -d uptimia_request.message \
  ntfy.sh/$SUBSCRIPTION_CHANNEL



add a python equivalent of dotenv 
add a readme.md file with instructions on how to run it and an explanation of what is uptimia and what is nfty and
why a middle man like this needs to exist to bridge the gap between uptimia's webhook and the expected format by nfty
