# 高德地图 API 参考

## API 端点

| 功能 | URL |
|------|-----|
| 地理编码 | https://restapi.amap.com/v3/geocode/geo |
| 步行路线 | https://restapi.amap.com/v3/direction/walking |
| 公交路线 | https://restapi.amap.com/v3/direction/transit/integrated |
| 驾车路线 | https://restapi.amap.com/v3/direction/driving |
| 骑行路线 | https://restapi.amap.com/v4/direction/bicycling |

## 地理编码 API

将地址转换为经纬度坐标。

**请求参数:**
- `key`: API密钥 (必填)
- `address`: 地址文本 (必填)
- `city`: 城市名称 (可选，提高准确性)

**返回示例:**
```json
{
  "status": "1",
  "geocodes": [{
    "location": "116.397499,39.908722",
    "formatted_address": "北京市东城区天安门",
    "city": "北京市",
    "district": "东城区"
  }]
}
```

## 步行路线 API

规划100km以内的步行路线。

**请求参数:**
- `key`: API密钥 (必填)
- `origin`: 起点坐标 lon,lat (必填)
- `destination`: 终点坐标 lon,lat (必填)

## 公交路线 API

规划公交、地铁、火车等公共交通路线。

**请求参数:**
- `key`: API密钥 (必填)
- `origin`: 起点坐标 (必填)
- `destination`: 终点坐标 (必填)
- `city`: 起点城市 (必填)
- `cityd`: 终点城市 (跨城必填)
- `strategy`: 策略 0-最快捷 1-最经济 2-最少换乘 3-最少步行 5-不乘地铁
- `extensions`: base/all

## 驾车路线 API

规划小客车驾驶路线。

**请求参数:**
- `key`: API密钥 (必填)
- `origin`: 起点坐标 (必填)
- `destination`: 终点坐标 (必填)
- `strategy`: 策略 (见下表)
- `waypoints`: 途经点，用;分隔，最多16个
- `extensions`: base/all

**驾车策略 (返回多条路线):**
| 值 | 说明 |
|----|------|
| 10 | 默认，躲避拥堵，路程较短 |
| 11 | 返回三条：时间最短、距离最短、躲避拥堵 |
| 12 | 躲避拥堵 |
| 13 | 不走高速 |
| 14 | 避免收费 |
| 15 | 躲避拥堵 + 不走高速 |
| 16 | 避免收费 + 不走高速 |
| 17 | 躲避拥堵 + 避免收费 |
| 18 | 躲避拥堵 + 避免收费 + 不走高速 |
| 19 | 高速优先 |
| 20 | 躲避拥堵 + 高速优先 |

## 骑行路线 API

规划骑行路线。

**请求参数:**
- `key`: API密钥 (必填)
- `origin`: 起点坐标 (必填)
- `destination`: 终点坐标 (必填)

## 错误码

| status | info | 说明 |
|--------|------|------|
| 0 | INVALID_USER_KEY | 无效的Key |
| 0 | SERVICE_NOT_AVAILABLE | 服务不可用 |
| 0 | DAILY_QUERY_OVER_LIMIT | 日请求量超限 |
| 0 | INVALID_PARAMS | 参数错误 |
| 1 | OK | 成功 |
