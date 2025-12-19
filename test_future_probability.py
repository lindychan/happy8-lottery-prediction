import requests
import json

# 测试未来5期高概率号码预测API
def test_future_probability():
    url = 'http://localhost:5000/api/future_probability'
    params = {
        'pageSize': 100  # 分析100期历史数据
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n=== 未来5期高概率号码预测 ===")
            print(f"分析的总期数: {result['total_periods_analyzed']}")
            print(f"分析的近期期数: {result['recent_periods_analyzed']}")
            print(f"\n算法信息: {result['algorithm_info']['name']} v{result['algorithm_info']['version']}")
            print(f"算法特点: {', '.join(result['algorithm_info']['features'])}")
            
            print(f"\n=== 前10个高概率号码 ===")
            for i, num_info in enumerate(result['top_probability_numbers'][:10]):
                print(f"{i+1}. 号码: {num_info['number']}, 综合评分: {num_info['score']:.4f}, \\n      近期频率: {num_info['recent_frequency']:.2%}, 间隔评分: {num_info['interval_score']:.2f}")
            
            print(f"\n=== 未来5期推荐号码 ===")
            for i, nums in enumerate(result['future_recommendations']):
                print(f"第{i+1}期推荐: {' '.join(map(str, nums))}")
        else:
            print(f"API调用失败: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_future_probability()