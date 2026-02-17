---
name: amap-route
description: 高德地图路线规划工具。支持步行、公交/地铁、驾车、骑行四种出行方式的路线查询和规划。使用场景：(1) 查询两地之间的路线 (2) 公交/地铁换乘方案 (3) 驾车导航路线 (4) 步行或骑行路线 (5) 出行时间和距离估算
---

# 高德地图路线规划

基于高德地图 Web API 的路线规划工具。

## 快速使用

```bash
python scripts/amap_route.py "起点地址" "终点地址" -m 出行方式 -c 城市
```

### 示例

```bash
# 公交路线 (默认)
python scripts/amap_route.py "回龙观" "北京朝阳站" -c 北京

# 驾车路线
python scripts/amap_route.py "回龙观" "北京朝阳站" -m driving

# 步行路线
python scripts/amap_route.py "天安门" "故宫" -m walking -c 北京

# 骑行路线
python scripts/amap_route.py "中关村" "五道口" -m bicycling -c 北京
```

## 参数说明

| 参数 | 说明 | 可选值 |
|------|------|--------|
| origin | 起点地址 | 任意地址文本 |
| destination | 终点地址 | 任意地址文本 |
| -m, --mode | 出行方式 | walking, transit, driving, bicycling |
| -c, --city | 城市名称 | 公交查询时建议填写 |
| -s, --strategy | 路线策略 | 见下方策略说明 |

## 路线策略

### 公交策略 (-s)
- 0: 最快捷 (默认)
- 1: 最经济
- 2: 最少换乘
- 3: 最少步行
- 5: 不乘地铁

### 驾车策略 (-s)
- 10: 默认，躲避拥堵 (推荐)
- 12: 躲避拥堵
- 13: 不走高速
- 14: 避免收费
- 19: 高速优先

## Python 调用

```python
from scripts.amap_route import plan_route, geocode

# 路线规划
result = plan_route("回龙观", "北京朝阳站", mode="transit", city="北京")
print(result)

# 地址转坐标
geo = geocode("天安门", city="北京")
print(geo)  # {'location': '116.397499,39.908722', 'formatted_address': '...'}
```

## API 参考

详细 API 文档见 [references/api.md](references/api.md)
