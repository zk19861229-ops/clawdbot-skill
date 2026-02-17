# Brave Search API Wrapper

import requests
import json
import sys
import io

# 设置输出编码为 UTF-8
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

API_KEY = "BSALDnLxYOvY9kXSJ92ni-rIg4gG1sF"
BASE_URL = "https://api.search.brave.com/res/v1/web/search"

def search(query, count=10, offset=0):
    """
    执行 Brave Search 查询
    
    Args:
        query: 搜索关键词
        count: 返回结果数量 (1-20)
        offset: 结果偏移量
    
    Returns:
        dict: 搜索结果
    """
    headers = {
        "X-Subscription-Token": API_KEY,
        "Accept": "application/json"
    }
    
    params = {
        "q": query,
        "count": min(count, 20),
        "offset": offset
    }
    
    try:
        response = requests.get(BASE_URL, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}", file=sys.stderr)
        return None

def format_results(data):
    """格式化搜索结果为易读的文本"""
    if not data or "web" not in data:
        return "未找到结果"
    
    results = data["web"]["results"]
    if not results:
        return "未找到结果"
    
    output = []
    for i, result in enumerate(results, 1):
        title = result.get("title", "无标题")
        url = result.get("url", "")
        description = result.get("description", "无描述")
        
        output.append(f"{i}. **{title}**")
        output.append(f"   🔗 {url}")
        output.append(f"   {description}")
        output.append("")
    
    return "\n".join(output)

def main():
    if len(sys.argv) < 2:
        print("用法: python brave_search.py <搜索关键词> [结果数量]", file=sys.stderr)
        sys.exit(1)
    
    query = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    print(f"🔍 搜索: {query}", file=sys.stderr)
    results = search(query, count)
    
    if results:
        print(format_results(results))
    else:
        print("搜索失败")

if __name__ == "__main__":
    main()
