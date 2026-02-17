# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import requests
import json
from datetime import datetime

APP_ID = 'cli_a90759d13b38dbcc'
APP_SECRET = 'uaFSms5M2JyhdPX9Cmu9Yg368eMtEofV'
BASE_URL = 'https://open.feishu.cn/open-apis'

# Get token
resp = requests.post(f'{BASE_URL}/auth/v3/tenant_access_token/internal', 
                     json={'app_id': APP_ID, 'app_secret': APP_SECRET},
                     headers={'Content-Type': 'application/json'})
token = resp.json()['tenant_access_token']

# Get primary calendar
resp = requests.get(f'{BASE_URL}/calendar/v4/calendars',
                    headers={'Authorization': f'Bearer {token}'})
cals = resp.json()['data']['calendar_list']
primary_cal = [c['calendar_id'] for c in cals if c['type'] == 'primary'][0]

# Create event - using correct format
start_ts = "1778895000"  # 2026-02-13 22:50:00
end_ts = "1778899200"    # 2026-02-13 23:59:00

url = f'{BASE_URL}/calendar/v4/calendars/{primary_cal}/events'
headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json; charset=utf-8'}

data = {
    'summary': 'K1565 Lie Che',
    'description': 'Shenyang Station',
    'start_time': {
        'time_zone': 'Asia/Shanghai',
        'timestamp': start_ts
    },
    'end_time': {
        'time_zone': 'Asia/Shanghai', 
        'timestamp': end_ts
    },
    'reminders': [{'minutes': 30}]
}

resp = requests.post(url, headers=headers, json=data)
result = resp.json()
print(f'Result: {json.dumps(result, indent=2)}')
