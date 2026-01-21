# Happy8 彩票预测系统 API 文档

## 1. 概述

Happy8 彩票预测系统提供了一系列 RESTful API，用于获取彩票历史数据、预测未来号码、统计号码组合等功能。

### 1.1 基本信息

- **API 基础 URL**: `http://localhost:5000/api`
- **请求格式**: JSON
- **响应格式**: JSON
- **跨域支持**: 支持 CORS

### 1.2 通用响应结构

所有 API 响应都遵循以下结构：

```json
{
  "success": true,          // 布尔值，表示请求是否成功
  "message": "成功",        // 字符串，描述请求结果
  "data": {}                // 具体响应数据，根据接口不同而变化
}
```

## 2. API 列表

### 2.1 获取历史数据

**接口地址**: `/api/get_data`
**请求方式**: GET
**功能描述**: 获取 Happy8 彩票的历史中奖数据

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 70 | 要获取的历史数据期数 |

#### 响应示例

```json
{
  "data": [
    {
      "issue": "20250001",
      "openTime": "2025-01-01 20:00:00",
      "frontWinningNum": "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20"
    },
    // 更多历史数据...
  ]
}
```

### 2.2 号码预测

**接口地址**: `/api/predict`
**请求方式**: POST
**功能描述**: 根据历史数据预测未来号码

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 70 | 用于预测的历史数据期数 |
| b | string | 否 | "10 71" | 要预测的号码组合，用空格分隔 |

#### 响应示例

```json
{
  "yuce_result": {
    "predicted_numbers": [10, 71],
    "number_count": 2,
    "total_periods": 70,
    "hit_count": 5,
    "max_interval": 15,
    "listDataJISU": [/* 历史数据列表 */]
  },
  "next_nums": {
    "high_frequency": [(10, 5), (71, 4)],
    "low_frequency": [(5, 1), (15, 1)],
    "candidate_pool_size": 20,
    "recommended_numbers": [10, 71, 3, 17, 28, 39, 45, 56, 61, 67]
  }
}
```

### 2.3 二数组合统计

**接口地址**: `/api/pair_stats`
**请求方式**: POST
**功能描述**: 统计二数组合的出现次数和概率

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 70 | 用于统计的历史数据期数 |
| counts | int | 否 | 10 | 统计出现次数≥此值的组合 |
| topN | int | 否 | 10 | 返回前多少个组合 |

#### 响应示例

```json
{
  "pair_num_result": [/* 出现次数≥counts的二数组合列表 */],
  "pair_probabilities": [/* 二数组合的出现次数和概率列表 */],
  "top_pairs_analysis": [/* 前10个组合的详细分析 */]
}
```

### 2.4 推荐号码

**接口地址**: `/api/recommend_numbers`
**请求方式**: GET
**功能描述**: 获取系统推荐的号码

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 70 | 用于推荐的历史数据期数 |

#### 响应示例

```json
{
  "high_frequency": [(10, 5), (71, 4), (3, 3)],
  "low_frequency": [(5, 1), (15, 1), (25, 1)],
  "candidate_pool_size": 20,
  "recommended_numbers": [10, 71, 3, 17, 28, 39, 45, 56, 61, 67]
}
```

### 2.5 未来5期预测

**接口地址**: `/api/future_probability`
**请求方式**: GET
**功能描述**: 预测未来5期的高概率中奖号码

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 100 | 用于预测的历史数据期数 |

#### 响应示例

```json
{
  "total_periods_analyzed": 100,
  "recent_periods_analyzed": 10,
  "top_probability_numbers": [
    {
      "number": 10,
      "score": 0.85,
      "base_frequency": 0.05,
      "recent_frequency": 0.15,
      "interval_score": 0.9
    },
    // 更多号码...
  ],
  "future_recommendations": [
    [10, 71, 3, 17, 28, 39, 45, 56, 61, 67],
    [10, 71, 3, 17, 28, 39, 45, 56, 61, 67],
    [10, 71, 3, 17, 28, 39, 45, 56, 61, 67],
    [10, 71, 3, 17, 28, 39, 45, 56, 61, 67],
    [10, 71, 3, 17, 28, 39, 45, 56, 61, 67]
  ],
  "algorithm_info": {
    "name": "五期高概率预测算法",
    "version": "1.0",
    "features": [
      "近期频率分析",
      "间隔分析",
      "冷热转换检测",
      "加权评分系统"
    ]
  }
}
```

### 2.6 多号码组合统计

**接口地址**: `/api/combo_stats`
**请求方式**: POST
**功能描述**: 统计多号码组合的出现次数和概率

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| pageSize | int | 否 | 70 | 用于统计的历史数据期数 |
| comboSize | int | 否 | 2 | 组合大小，范围2-10 |
| topN | int | 否 | 10 | 返回前多少个组合 |
| minCount | int | 否 | 1 | 最小出现次数阈值 |
| sortBy | string | 否 | "recent_probability" | 排序方式：base_probability, recent_probability, adjusted_probability |

#### 响应示例

```json
{
  "combo_size": 2,
  "total_periods": 70,
  "total_combos": 10,
  "top_combos": [
    {
      "combo": (10, 71),
      "count": 5,
      "base_probability": 0.0714,
      "adjusted_probability": 0.1071,
      "appearances": [/* 最近3次出现记录 */],
      "interval_info": {
        "max_interval": 15,
        "current_interval": 5,
        "is_over_max": false,
        "intervals": [10, 15, 5, 8],
        "interval_ratio": 0.3333
      }
    },
    // 更多组合...
  ],
  "debug_info": {
    "original_total": 100,
    "filtered_total": 10,
    "min_count": 1,
    "threshold_used": 1,
    "sample_size": 70
  }
}
```

### 2.7 保存投注记录

**接口地址**: `/api/save_bets`
**请求方式**: POST
**功能描述**: 保存投注记录到文件

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| bets | array | 是 | - | 投注记录数组 |

#### 响应示例

```json
{
  "success": true,
  "message": "投注记录保存成功，文件路径：bets/bets_2025-01-01_20-00-00.log",
  "file_path": "bets/bets_2025-01-01_20-00-00.log"
}
```

### 2.8 获取最新中奖号码

**接口地址**: `/api/latest_winning_numbers`
**请求方式**: GET
**功能描述**: 获取最新一期的Happy8中奖号码

#### 请求参数

无

#### 响应示例

```json
{
  "success": true,
  "issue": "20250001",
  "open_time": "2025-01-01 20:00:00",
  "winning_numbers": "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20"
}
```

### 2.9 根据日期获取中奖号码

**接口地址**: `/api/winning_numbers_by_date`
**请求方式**: GET
**功能描述**: 根据日期获取Happy8中奖号码

#### 请求参数

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
|--------|------|------|--------|------|
| date | string | 是 | - | 要查询的日期，格式：YYYY-MM-DD |

#### 响应示例

```json
{
  "success": true,
  "issue": "20250001",
  "open_time": "2025-01-01 20:00:00",
  "winning_numbers": "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20"
}
```

## 3. 错误处理

### 3.1 常见错误码

| 错误码 | 描述 |
|--------|------|
| 400 | 请求参数错误 |
| 404 | 请求的资源不存在 |
| 500 | 服务器内部错误 |

### 3.2 错误响应示例

```json
{
  "success": false,
  "message": "缺少日期参数",
  "data": null
}
```

## 4. 算法说明

### 4.1 预测算法

系统使用的预测算法基于以下几个维度：

1. **近期频率分析**：分析最近10期的号码出现频率
2. **间隔分析**：统计号码出现的间隔时间，计算当前间隔与历史最大间隔的比值
3. **冷热转换检测**：识别冷号升温的迹象
4. **加权评分系统**：
   - 近期频率：权重0.4
   - 间隔分析：权重0.4
   - 基础频率：权重0.1
   - 冷热转换：权重0.1

### 4.2 组合统计算法

1. **二数组合统计**：统计所有二数组合的出现次数和概率
2. **多号码组合统计**：支持2-10个号码的组合统计
3. **概率调整**：根据当前间隔调整组合的出现概率
4. **多种排序方式**：支持按基础概率、近期概率指数、综合概率排序

## 5. API 使用示例

### 5.1 使用 Python 请求 API

```python
import requests
import json

# 获取推荐号码
def get_recommended_numbers():
    url = "http://localhost:5000/api/recommend_numbers"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        return None

# 预测未来5期号码
def predict_future_numbers():
    url = "http://localhost:5000/api/future_probability"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        return None

# 调用示例
recommended = get_recommended_numbers()
future = predict_future_numbers()
print("推荐号码:", recommended["recommended_numbers"])
print("未来5期预测:", future["future_recommendations"])
```

### 5.2 使用 JavaScript 请求 API

```javascript
// 使用 Fetch API 获取推荐号码
fetch('http://localhost:5000/api/recommend_numbers')
  .then(response => response.json())
  .then(data => {
    console.log('推荐号码:', data.recommended_numbers);
  })
  .catch(error => {
    console.error('获取推荐号码失败:', error);
  });

// 使用 Axios 请求 API
axios.get('http://localhost:5000/api/future_probability')
  .then(response => {
    console.log('未来5期预测:', response.data.future_recommendations);
  })
  .catch(error => {
    console.error('预测未来号码失败:', error);
  });
```

## 6. 性能优化建议

1. **减少请求频率**：避免频繁请求 API，建议缓存结果
2. **合理设置 pageSize**：根据实际需求调整历史数据期数
3. **使用异步请求**：在前端使用异步请求，避免阻塞主线程
4. **优化参数**：根据实际需求调整请求参数，如 comboSize、topN 等

## 7. 版本更新

| 版本 | 更新日期 | 更新内容 |
|------|----------|----------|
| 1.0 | 2025-01-01 | 初始版本，包含基础 API |
| 1.1 | 2025-01-15 | 新增多号码组合统计 API |
| 1.2 | 2025-02-01 | 新增未来5期预测 API |
| 1.3 | 2025-03-01 | 优化预测算法，增加冷热转换检测 |

## 8. 联系方式

如有问题或建议，欢迎通过以下方式联系：

- Gitee Issues：https://gitee.com/chenlin556666/happy8-lottery-prediction/issues
- 作者：小鲁班

---

**最后更新时间**：2026-01-21
**文档版本**：1.3