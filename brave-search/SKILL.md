---
name: brave-search
description: 使用 Brave Search API 进行网页搜索和新闻查询。支持按关键词搜索网页内容、获取新闻资讯等。使用场景：(1) 搜索最新新闻 (2) 查询特定主题信息 (3) 获取实时热点 (4) 按类别筛选新闻（科技、财经、体育等）
---

# Brave Search

使用 Brave Search API 进行网络搜索和新闻查询。

## 快速开始

```bash
python skills/brave-search/scripts/brave_search.py "<搜索关键词>" [结果数量]
```

## 使用示例

| 命令 | 说明 |
|------|------|
| `python brave_search.py "最新科技新闻" 10` | 搜索科技新闻 |
| `python brave_search.py "2026年冬奥会" 5` | 搜索特定事件 |
| `python brave_search.py "中国股市" 10` | 财经新闻 |
| `python brave_search.py "人工智能" 8` | 技术话题 |

## 输出格式

返回格式化的搜索结果，包含：
- 序号 + 标题
- URL 链接
- 内容描述

## API 配置

- API Key: `BSALDnLxYOvY9kXSJ92ni-rIg4gG1sF`
- API 文档: https://brave.com/search/api/
