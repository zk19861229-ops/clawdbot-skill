#!/usr/bin/env python3
"""
高德地图路线规划工具
支持：步行、公交、驾车、骑行路线规划
"""

import requests
import json
import sys
import argparse
import io

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 高德地图 API Key
AMAP_KEY = "98e2998d5719d877ec03fea29d432344"

# API 端点
API_ENDPOINTS = {
    "geocode": "https://restapi.amap.com/v3/geocode/geo",
    "walking": "https://restapi.amap.com/v3/direction/walking",
    "transit": "https://restapi.amap.com/v3/direction/transit/integrated",
    "driving": "https://restapi.amap.com/v3/direction/driving",
    "bicycling": "https://restapi.amap.com/v4/direction/bicycling",
}


def geocode(address: str, city: str = None) -> dict:
    """地址转坐标"""
    params = {
        "key": AMAP_KEY,
        "address": address,
    }
    if city:
        params["city"] = city
    
    resp = requests.get(API_ENDPOINTS["geocode"], params=params)
    data = resp.json()
    
    if data["status"] == "1" and data["geocodes"]:
        geo = data["geocodes"][0]
        return {
            "location": geo["location"],
            "formatted_address": geo["formatted_address"],
            "city": geo.get("city", ""),
            "district": geo.get("district", ""),
        }
    return None


def walking_route(origin: str, destination: str) -> dict:
    """步行路线规划"""
    params = {
        "key": AMAP_KEY,
        "origin": origin,
        "destination": destination,
    }
    
    resp = requests.get(API_ENDPOINTS["walking"], params=params)
    return resp.json()


def transit_route(origin: str, destination: str, city: str, city_d: str = None, strategy: int = 0) -> dict:
    """
    公交路线规划
    strategy: 0-最快捷, 1-最经济, 2-最少换乘, 3-最少步行, 5-不乘地铁
    """
    params = {
        "key": AMAP_KEY,
        "origin": origin,
        "destination": destination,
        "city": city,
        "strategy": strategy,
        "extensions": "all",
    }
    if city_d:
        params["cityd"] = city_d
    
    resp = requests.get(API_ENDPOINTS["transit"], params=params)
    return resp.json()


def driving_route(origin: str, destination: str, strategy: int = 10) -> dict:
    """
    驾车路线规划
    strategy: 10-默认(躲避拥堵), 12-躲避拥堵, 13-不走高速, 14-避免收费
    """
    params = {
        "key": AMAP_KEY,
        "origin": origin,
        "destination": destination,
        "strategy": strategy,
        "extensions": "all",
    }
    
    resp = requests.get(API_ENDPOINTS["driving"], params=params)
    return resp.json()


def bicycling_route(origin: str, destination: str) -> dict:
    """骑行路线规划"""
    params = {
        "key": AMAP_KEY,
        "origin": origin,
        "destination": destination,
    }
    
    resp = requests.get(API_ENDPOINTS["bicycling"], params=params)
    return resp.json()


def format_duration(seconds: int) -> str:
    """格式化时间"""
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}秒"
    elif seconds < 3600:
        return f"{seconds // 60}分钟"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}小时{minutes}分钟"


def format_distance(meters: int) -> str:
    """格式化距离"""
    meters = int(meters)
    if meters < 1000:
        return f"{meters}米"
    else:
        return f"{meters / 1000:.1f}公里"


def format_walking_result(data: dict) -> str:
    """格式化步行结果"""
    if data["status"] != "1":
        return f"查询失败: {data.get('info', '未知错误')}"
    
    route = data["route"]
    paths = route["paths"]
    
    result = ["## 🚶 步行路线\n"]
    
    for i, path in enumerate(paths):
        result.append(f"### 方案 {i+1}")
        result.append(f"- **总距离**: {format_distance(path['distance'])}")
        result.append(f"- **预计时间**: {format_duration(path['duration'])}\n")
        
        result.append("**详细步骤:**\n")
        for j, step in enumerate(path["steps"]):
            result.append(f"{j+1}. {step['instruction']}")
        result.append("")
    
    return "\n".join(result)


def format_transit_result(data: dict) -> str:
    """格式化公交结果"""
    if data["status"] != "1":
        return f"查询失败: {data.get('info', '未知错误')}"
    
    route = data["route"]
    transits = route.get("transits", [])
    
    if not transits:
        return "未找到公交路线"
    
    result = ["## 🚌 公交路线\n"]
    result.append(f"- **起点**: {route['origin']}")
    result.append(f"- **终点**: {route['destination']}")
    if route.get("taxi_cost"):
        result.append(f"- **打车费用约**: {route['taxi_cost']}元\n")
    
    for i, transit in enumerate(transits[:3]):  # 最多显示3条路线
        result.append(f"### 方案 {i+1}")
        result.append(f"- **总时间**: {format_duration(transit['duration'])}")
        result.append(f"- **步行距离**: {format_distance(transit['walking_distance'])}")
        result.append(f"- **费用**: {transit.get('cost', '未知')}元")
        
        if transit.get("nightflag") == "1":
            result.append("- ⚠️ 包含夜班车")
        
        result.append("\n**换乘详情:**\n")
        
        for segment in transit["segments"]:
            # 步行段
            if segment.get("walking") and segment["walking"].get("distance", "0") != "0":
                walking = segment["walking"]
                result.append(f"🚶 步行 {format_distance(walking['distance'])}")
            
            # 公交段
            if segment.get("bus") and segment["bus"].get("buslines"):
                for busline in segment["bus"]["buslines"]:
                    bus_name = busline["name"]
                    departure = busline["departure_stop"]["name"]
                    arrival = busline["arrival_stop"]["name"]
                    via_num = busline.get("via_num", 0)
                    result.append(f"🚌 **{bus_name}**")
                    result.append(f"   {departure} → {arrival} (经{via_num}站)")
            
            # 地铁入口/出口
            if segment.get("entrance"):
                result.append(f"   🚇 入口: {segment['entrance'].get('name', '')}")
            if segment.get("exit"):
                result.append(f"   🚇 出口: {segment['exit'].get('name', '')}")
        
        result.append("")
    
    return "\n".join(result)


def format_driving_result(data: dict) -> str:
    """格式化驾车结果"""
    if data["status"] != "1":
        return f"查询失败: {data.get('info', '未知错误')}"
    
    route = data["route"]
    paths = route.get("paths", [])
    
    if not paths:
        return "未找到驾车路线"
    
    result = ["## 🚗 驾车路线\n"]
    result.append(f"- **起点**: {route['origin']}")
    result.append(f"- **终点**: {route['destination']}")
    if route.get("taxi_cost"):
        result.append(f"- **打车费用约**: {route['taxi_cost']}元\n")
    
    for i, path in enumerate(paths[:3]):
        result.append(f"### 方案 {i+1}: {path.get('strategy', '推荐路线')}")
        result.append(f"- **总距离**: {format_distance(path['distance'])}")
        result.append(f"- **预计时间**: {format_duration(path['duration'])}")
        
        if path.get("tolls"):
            result.append(f"- **过路费**: {path['tolls']}元")
        if path.get("toll_distance"):
            result.append(f"- **收费路段**: {format_distance(path['toll_distance'])}")
        if path.get("traffic_lights"):
            result.append(f"- **红绿灯**: {path['traffic_lights']}个")
        
        result.append("\n**主要路段:**\n")
        
        steps = path.get("steps", [])
        for j, step in enumerate(steps[:10]):  # 最多显示10步
            road = step.get("road", "")
            instruction = step.get("instruction", "")
            distance = format_distance(step.get("distance", 0))
            result.append(f"{j+1}. {instruction} ({distance})")
        
        if len(steps) > 10:
            result.append(f"... 还有 {len(steps) - 10} 个路段")
        
        result.append("")
    
    return "\n".join(result)


def format_bicycling_result(data: dict) -> str:
    """格式化骑行结果"""
    if data.get("errcode") != 0:
        return f"查询失败: {data.get('errmsg', '未知错误')}"
    
    paths = data.get("data", {}).get("paths", [])
    
    if not paths:
        return "未找到骑行路线"
    
    result = ["## 🚴 骑行路线\n"]
    
    for i, path in enumerate(paths):
        result.append(f"### 方案 {i+1}")
        result.append(f"- **总距离**: {format_distance(path['distance'])}")
        result.append(f"- **预计时间**: {format_duration(path['duration'])}")
        
        steps = path.get("steps", [])
        if steps:
            result.append("\n**详细步骤:**\n")
            for j, step in enumerate(steps[:10]):
                instruction = step.get("instruction", "")
                result.append(f"{j+1}. {instruction}")
            
            if len(steps) > 10:
                result.append(f"... 还有 {len(steps) - 10} 个步骤")
        
        result.append("")
    
    return "\n".join(result)


def plan_route(origin_addr: str, dest_addr: str, mode: str = "transit", city: str = None, strategy: int = None):
    """
    规划路线
    
    Args:
        origin_addr: 起点地址
        dest_addr: 终点地址  
        mode: 出行方式 (walking/transit/driving/bicycling)
        city: 城市名称 (公交必填)
        strategy: 策略 (可选)
    """
    # 地理编码
    print(f"正在解析地址...\n")
    
    origin_geo = geocode(origin_addr, city)
    if not origin_geo:
        return f"无法解析起点地址: {origin_addr}"
    
    dest_geo = geocode(dest_addr, city)
    if not dest_geo:
        return f"无法解析终点地址: {dest_addr}"
    
    print(f"起点: {origin_geo['formatted_address']}")
    print(f"终点: {dest_geo['formatted_address']}\n")
    
    origin = origin_geo["location"]
    destination = dest_geo["location"]
    
    # 自动检测城市
    if not city:
        city = origin_geo.get("city") or "北京"
    
    # 路线规划
    if mode == "walking":
        data = walking_route(origin, destination)
        return format_walking_result(data)
    
    elif mode == "transit":
        strat = strategy if strategy is not None else 0
        data = transit_route(origin, destination, city, strategy=strat)
        return format_transit_result(data)
    
    elif mode == "driving":
        strat = strategy if strategy is not None else 10
        data = driving_route(origin, destination, strategy=strat)
        return format_driving_result(data)
    
    elif mode == "bicycling":
        data = bicycling_route(origin, destination)
        return format_bicycling_result(data)
    
    else:
        return f"不支持的出行方式: {mode}"


def main():
    parser = argparse.ArgumentParser(description="高德地图路线规划")
    parser.add_argument("origin", help="起点地址")
    parser.add_argument("destination", help="终点地址")
    parser.add_argument("-m", "--mode", choices=["walking", "transit", "driving", "bicycling"],
                        default="transit", help="出行方式 (默认: transit)")
    parser.add_argument("-c", "--city", help="城市名称")
    parser.add_argument("-s", "--strategy", type=int, help="路线策略")
    
    args = parser.parse_args()
    
    result = plan_route(
        origin_addr=args.origin,
        dest_addr=args.destination,
        mode=args.mode,
        city=args.city,
        strategy=args.strategy
    )
    
    print(result)


if __name__ == "__main__":
    main()
