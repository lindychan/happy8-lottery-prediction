import requests
import json

# 测试不同组合大小和阈值的情况
test_cases = [
    # 测试用例：组合大小，阈值，预期结果（是否应该有结果）
    (3, 11, False),  # 3号码组合，阈值11，预期无结果
    (3, 2, True),    # 3号码组合，阈值2，预期有结果
    (2, 11, True),   # 2号码组合，阈值11，预期有结果
    (2, 20, False),  # 2号码组合，阈值20，预期无结果
    (4, 5, False),   # 4号码组合，阈值5，预期无结果
    (4, 1, True),    # 4号码组合，阈值1，预期有结果
]

for combo_size, min_count, should_have_results in test_cases:
    print(f"\n=== 测试：组合大小={combo_size}，阈值={min_count} ===")
    
    # 发送请求
    url = "http://localhost:5000/api/combo_stats"
    headers = {"Content-Type": "application/json"}
    data = {
        "pageSize": 100,
        "comboSize": combo_size,
        "topN": 10,
        "minCount": min_count,
        "sortBy": "adjusted_probability"
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        
        # 输出结果
        print(f"状态码: {response.status_code}")
        print(f"原始组合数: {result['debug_info']['original_total']}")
        print(f"过滤后组合数: {result['debug_info']['filtered_total']}")
        print(f"样本期数: {result['debug_info']['sample_size']}")
        print(f"Top组合数: {len(result['top_combos'])}")
        
        # 检查结果是否符合预期
        has_results = len(result['top_combos']) > 0
        if has_results == should_have_results:
            print(f"✅ 测试通过：{'找到结果' if has_results else '无结果'}，符合预期")
        else:
            print(f"❌ 测试失败：预期{'有结果' if should_have_results else '无结果'}，但{'找到结果' if has_results else '无结果'}")
        
        # 如果有结果，显示前3个组合
        if has_results:
            print(f"前3个组合:")
            for i, combo in enumerate(result['top_combos'][:3]):
                print(f"  {i+1}. {combo[0]} 次数: {combo[1]} 概率: {(combo[3] * 100):.2f}%")
    
    except Exception as e:
        print(f"❌ 请求失败: {e}")

print("\n=== 测试完成 ===")
