# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import requests
from datetime import datetime
import json

APP_ID = 'cli_a90759d13b38dbcc'
APP_SECRET = 'uaFSms5M2JyhdPX9Cmu9Yg368eMtEofV'

resp = requests.post('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal', 
                     json={'app_id': APP_ID, 'app_secret': APP_SECRET})
token = resp.json().get('tenant_access_token')

resp = requests.get('https://open.feishu.cn/open-apis/calendar/v4/calendars',
                    headers={'Authorization': f'Bearer {token}'})
calendars = resp.json().get('data', {}).get('calendar_list', [])

now = datetime.now()
start_ts = int(now.timestamp())
end_ts = int((now.timestamp() + 14*24*3600))

all_events = []
for cal in calendars:
    cal_id = cal.get('calendar_id')
    cal_name = cal.get('summary')
    cal_type = cal.get('type')
    
    resp = requests.get(f'https://open.feishu.cn/open-apis/calendar/v4/calendars/{cal_id}/events',
                        headers={'Authorization': f'Bearer {token}'},
                        params={'start_time': start_ts, 'end_time': end_ts})
    
    items = resp.json().get('data', {}).get('items', [])
    for event in items:
        event['calendar_name'] = cal_name
        event['calendar_type'] = cal_type
        all_events.append(event)

# Write to file
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write(f'Total: {len(all_events)} events\n')
    for i, event in enumerate(all_events, 1):
        start = datetime.fromtimestamp(event['start_time']['timestamp'])
        end = datetime.fromtimestamp(event['end_time']['timestamp'])
        f.write(f'{i}. {event["summary"]} | {event.get("calendar_name")} | {start.strftime("%Y-%m-%d %H:%M")}-{end.strftime("%H:%M")}\n')
print('Done')
