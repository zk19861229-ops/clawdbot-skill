#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞书文件接收工具
功能：从飞书消息中接收和下载文件
"""

import sys
import io
import os
import json
import requests
from datetime import datetime

# 修复 Windows 下的 UTF-8 输出问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 飞书应用配置
APP_ID = "cli_a90759d13b38dbcc"
APP_SECRET = "uaFSms5M2JyhdPX9Cmu9Yg368eMtEofV"

# API 地址
BASE_URL = "https://open.feishu.cn/open-apis"
AUTH_URL = f"{BASE_URL}/auth/v3/tenant_access_token/internal"

# 工作区目录
WORKSPACE_DIR = r"C:\Users\Administrator\.nanobot\workspace"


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


def download_file(token, file_key, output_path=None):
    """根据 file_key 下载文件"""
    # 先获取文件信息
    url = f"{BASE_URL}/drive/v1/files/{file_key}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    response = requests.get(url, headers=headers)
    result = response.json()
    
    print(f"[DEBUG] 文件信息响应: {result}")
    
    if result.get("code") != 0:
        print(f"[错误] 获取文件信息失败: {result.get('msg')}")
        return False
    
    # 获取下载链接
    file_data = result.get("data", {})
    download_url = file_data.get("download_url")
    
    if not download_url:
        # 尝试临时上传方式
        print("[INFO] 尝试通过临时上传方式下载...")
        return download_temp_file(token, file_key, output_path)
    
    # 下载文件
    print(f"[INFO] 正在下载文件...")
    file_response = requests.get(download_url)
    
    if file_response.status_code == 200:
        # 生成文件名
        if not output_path:
            filename = file_data.get("name", f"file_{file_key}")
            output_path = os.path.join(WORKSPACE_DIR, filename)
        
        with open(output_path, 'wb') as f:
            f.write(file_response.content)
        
        print(f"[OK] 文件下载成功: {output_path}")
        return True
    else:
        print(f"[错误] 下载失败，状态码: {file_response.status_code}")
        return False


def download_temp_file(token, file_key, output_path=None):
    """通过临时上传接口下载文件"""
    # 尝试使用文件块下载接口
    url = f"{BASE_URL}/drive/v1/files/{file_key}/download"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers, stream=True)
    
    if response.status_code == 200:
        # 生成文件名
        if not output_path:
            output_path = os.path.join(WORKSPACE_DIR, f"file_{file_key}.xlsx")
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        print(f"[OK] 文件下载成功: {output_path}")
        return True
    else:
        print(f"[错误] 下载失败，状态码: {response.status_code}")
        print(f"[DEBUG] 响应内容: {response.text}")
        return False


def handle_webhook_event(event_data):
    """处理 Webhook 事件（飞书消息事件）"""
    print(f"[INFO] 收到飞书消息事件")
    print(f"[DEBUG] 事件内容: {json.dumps(event_data, ensure_ascii=False, indent=2)}")
    
    # 解析事件
    event_type = event_data.get("type")
    if event_type == "url_verification":
        # URL 验证
        return {"challenge": event_data.get("challenge")}
    
    if event_type == "im.message.receive_v1":
        # 消息事件
        message = event_data.get("event", {})
        message_type = message.get("message_type")
        
        print(f"[INFO] 收到消息类型: {message_type}")
        
        if message_type == "file":
            # 文件消息
            file_key = message.get("file", {}).get("file_key")
            if file_key:
                print(f"[INFO] 收到文件，file_key: {file_key}")
                # 下载文件
                token = get_tenant_access_token()
                if token:
                    success = download_file(token, file_key)
                    if success:
                        return {"status": "ok", "message": "文件已下载"}
                    else:
                        return {"status": "error", "message": "文件下载失败"}
        
        return {"status": "ok", "message": "消息已收到"}
    
    return {"status": "ok"}


def cmd_download(args):
    """下载文件命令"""
    print(f"[INFO] 正在下载文件，file_key: {args.file_key}")
    
    # 获取访问令牌
    token = get_tenant_access_token()
    if not token:
        sys.exit(1)
    
    # 下载文件
    output_path = args.output if args.output else None
    success = download_file(token, args.file_key, output_path)
    
    if success:
        print(f"[OK] 文件下载完成！")
    else:
        print(f"[错误] 文件下载失败")
        sys.exit(1)


def cmd_webhook(args):
    """处理 Webhook 事件"""
    # 读取事件数据
    if args.event_file:
        with open(args.event_file, 'r', encoding='utf-8') as f:
            event_data = json.load(f)
    else:
        # 从 stdin 读取
        event_data = json.load(sys.stdin)
    
    # 处理事件
    result = handle_webhook_event(event_data)
    print(f"[OK] 处理结果: {json.dumps(result, ensure_ascii=False)}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="飞书文件接收工具")
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # 下载文件
    download_parser = subparsers.add_parser("download", help="下载文件")
    download_parser.add_argument("--file_key", required=True, help="飞书文件key")
    download_parser.add_argument("--output", help="输出路径")
    download_parser.set_defaults(func=cmd_download)
    
    # 处理 Webhook
    webhook_parser = subparsers.add_parser("webhook", help="处理Webhook事件")
    webhook_parser.add_argument("--event_file", help="事件文件路径")
    webhook_parser.set_defaults(func=cmd_webhook)
    
    args = parser.parse_args()
    
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
