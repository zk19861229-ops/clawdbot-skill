#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞书日历管理工具
功能：创建日程、查询日程、同步到飞书日历
"""

import sys
import io

# 修复 Windows 下的 UTF-8 输出问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import requests
import json
from datetime import datetime, timedelta
import argparse

# 飞书应用配置
APP_ID = "cli_a90759d13b38dbcc"
APP_SECRET = "uaFSms5M2JyhdPX9Cmu9Yg368eMtEofV"

# API 地址
BASE_URL = "https://open.feishu.cn/open-apis"
AUTH_URL = f"{BASE_URL}/auth/v3/tenant_access_token/internal"

def get_tenant_access_token():
    """获取飞书应用访问令牌"""
    headers = {"Content-Type": "application/json; charset=utf-8"}
    data = {
        "app_id": APP_ID,
        "app_secret": APP_SECRET
    }
    response = requests.post(AUTH_URL, headers=headers, json=data)
    result = response.json()
    
    if result.get("code") == 0:
        return result.get("tenant_access_token")
    else:
        print(f"[错误] 获取令牌失败: {result.get('msg')}")
        return None

def get_primary_calendar(token):
    """获取用户的主日历"""
    url = f"{BASE_URL}/calendar/v4/calendars"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    response = requests.get(url, headers=headers)
    result = response.json()
    
    if result.get("code") == 0:
        calendars = result.get("data", {}).get("calendar_list", [])
        # 优先查找主日历，如果没有就找第一个
        for cal in calendars:
            if cal.get("type") == "primary":
                return cal.get("calendar_id")
        # 如果没有主日历，返回第一个
        if calendars:
            return calendars[0].get("calendar_id")
    return "primary"  # 默认使用 "primary"

def create_calendar_event(token, title, start_time, end_time, description="", reminders=None, calendar_id=None):
    """创建日历日程"""
    # 如果没有指定日历ID，获取用户的主日历
    if not calendar_id:
        calendar_id = get_primary_calendar(token)
        if not calendar_id:
            return False, "无法获取主日历"
    
    url = f"{BASE_URL}/calendar/v4/calendars/{calendar_id}/events"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    # 构建日程数据 - 使用飞书 API v4 格式
    event_data = {
        "summary": title,
        "description": description,
        "start_time": {"time_zone": "Asia/Shanghai", "timestamp": str(start_time)},
        "end_time": {"time_zone": "Asia/Shanghai", "timestamp": str(end_time)},
        "attendees": [],
        "reminders": reminders or [{"minutes": 10}]
    }
    
    response = requests.post(url, headers=headers, json=event_data)
    result = response.json()
    
    if result.get("code") == 0:
        return True, result.get("data", {}).get("event", {}).get("event_id")
    else:
        return False, result.get("msg")

def list_calendars(token):
    """获取用户的日历列表"""
    url = f"{BASE_URL}/calendar/v4/calendars"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    response = requests.get(url, headers=headers)
    result = response.json()
    
    print(f"[DEBUG] Calendars Response: {result}")
    return result

def list_calendar_events(token, calendar_id, start_date, end_date):
    """查询日历日程"""
    url = f"{BASE_URL}/calendar/v4/calendars/{calendar_id}/events"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    params = {
        "start_time": int(start_date),
        "end_time": int(end_date)
    }
    
    response = requests.get(url, headers=headers, params=params)
    result = response.json()
    
    if result.get("code") == 0:
        return True, result.get("data", {}).get("items", [])
    else:
        return False, result.get("msg")

def parse_time(time_str):
    """解析时间字符串"""
    formats = [
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]
    
    for fmt in formats:
        try:
            return int(datetime.strptime(time_str, fmt).timestamp())
        except ValueError:
            continue
    
    raise ValueError(f"无法解析时间格式: {time_str}")

def parse_reminder(reminder_str):
    """解析提醒时间"""
    if not reminder_str:
        return [{"minutes": 10}]
    
    try:
        minutes = int(reminder_str)
        return [{"minutes": minutes}]
    except ValueError:
        pass
    
    # 解析 "10m", "1h", "1d" 等格式
    if reminder_str.endswith("m"):
        return [{"minutes": int(reminder_str[:-1])}]
    elif reminder_str.endswith("h"):
        return [{"minutes": int(reminder_str[:-1]) * 60}]
    elif reminder_str.endswith("d"):
        return [{"minutes": int(reminder_str[:-1]) * 1440}]
    
    return [{"minutes": 10}]

def cmd_create(args):
    """创建日程命令"""
    print(f"[INFO] 正在创建日程: {args.title}")
    
    # 获取访问令牌
    token = get_tenant_access_token()
    if not token:
        sys.exit(1)
    
    # 解析时间
    try:
        start_timestamp = parse_time(args.start)
        end_timestamp = parse_time(args.end)
    except ValueError as e:
        print(f"[错误] 时间格式错误: {e}")
        sys.exit(1)
    
    # 解析提醒
    reminders = parse_reminder(args.reminder)
    
    # 创建日程
    success, msg = create_calendar_event(
        token, 
        args.title, 
        start_timestamp, 
        end_timestamp, 
        args.description or "",
        reminders
    )
    
    if success:
        print(f"[OK] 日程创建成功！")
        print(f"   标题: {args.title}")
        print(f"   开始: {args.start}")
        print(f"   结束: {args.end}")
        print(f"   提醒: {args.reminder or '10分钟前'}")
        print(f"   [日历] 已同步到飞书日历")
    else:
        print(f"[错误] 创建失败: {msg}")
        sys.exit(1)

def cmd_list(args):
    """查看日程命令"""
    print("[INFO] 正在查询日程...")
    
    # 获取访问令牌
    token = get_tenant_access_token()
    if not token:
        sys.exit(1)
    
    # 先获取日历列表
    calendars_result = list_calendars(token)
    if calendars_result.get("code") != 0:
        print(f"[错误] 获取日历列表失败: {calendars_result.get('msg')}")
        sys.exit(1)
    
    calendars = calendars_result.get("data", {}).get("calendar_list", [])
    
    # 找到主日历 (type == "primary")
    calendar_id = None
    calendar_name = None
    for cal in calendars:
        if cal.get("type") == "primary":
            calendar_id = cal.get("calendar_id")
            calendar_name = cal.get("summary")
            break
    
    # 如果没找到主日历，使用第一个日历
    if not calendar_id and calendars:
        calendar_id = calendars[0].get("calendar_id")
        calendar_name = calendars[0].get("summary")
    
    if not calendar_id:
        print("[错误] 没有找到日历")
        sys.exit(1)
    
    print(f"[DEBUG] 日历: {calendar_name} (ID: {calendar_id})")
    
    # 计算时间范围
    now = datetime.now()
    if args.days:
        start_date = now.timestamp()
        end_date = (now + timedelta(days=args.days)).timestamp()
    else:
        start_date = now.timestamp()
        end_date = (now + timedelta(days=7)).timestamp()
    
    # 查询日程
    success, items = list_calendar_events(token, calendar_id, int(start_date), int(end_date))
    
    if success:
        if not items:
            print("[INFO] 暂无日程安排")
        else:
            print(f"\n[日历] 接下来 {args.days or 7} 天的日程:\n")
            for i, event in enumerate(items, 1):
                # 兼容不同格式的返回数据
                start_ts = event.get("start_time", {}).get("timestamp") or event.get("start", {}).get("timestamp")
                end_ts = event.get("end_time", {}).get("timestamp") or event.get("end", {}).get("timestamp")
                start = datetime.fromtimestamp(int(start_ts))
                end = datetime.fromtimestamp(int(end_ts))
                print(f"{i}. {event['summary']}")
                print(f"   时间: {start.strftime('%Y-%m-%d %H:%M')} - {end.strftime('%H:%M')}")
                if event.get("description"):
                    print(f"   描述: {event['description']}")
                print()
    else:
        print(f"[错误] 查询失败: {items}")

def main():
    parser = argparse.ArgumentParser(description="飞书日历管理工具")
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # 创建日程
    create_parser = subparsers.add_parser("create", help="创建日程")
    create_parser.add_argument("-t", "--title", required=True, help="日程标题")
    create_parser.add_argument("-s", "--start", required=True, help="开始时间 (如: 2026-02-13 09:00)")
    create_parser.add_argument("-e", "--end", required=True, help="结束时间 (如: 2026-02-13 10:00)")
    create_parser.add_argument("-d", "--description", help="日程描述")
    create_parser.add_argument("-r", "--reminder", help="提醒时间 (如: 10m, 1h, 30m)")
    create_parser.set_defaults(func=cmd_create)
    
    # 查看日程
    list_parser = subparsers.add_parser("list", help="查看日程")
    list_parser.add_argument("--days", type=int, default=7, help="查看未来几天的日程")
    list_parser.set_defaults(func=cmd_list)
    
    args = parser.parse_args()
    
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
