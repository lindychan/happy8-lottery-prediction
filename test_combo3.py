import requests
import json

# 测试组合大小3且阈值>10的数据
def test_combo_size_3():
    url = 'http://localhost:5000/api/combo_stats'
    data = {
        'comboSize': 3,
        'minCount': 10,
        'pageSize': 100
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(url, data=json.dumps(data), headers=headers)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        # 分析结果
        print(f"\nAnalysis:")
        print(f"  Requested comboSize: 3")
        print(f"  Returned comboSize: {result.get('combo_size')}")
        print(f"  Total periods: {result.get('total_periods')}")
        print(f"  Total combos: {result.get('total_combos')}")
        print(f"  Debug info: {json.dumps(result.get('debug_info'), indent=2)}")
        
        # 检查是否有数据
        if result.get('top_combos'):
            print(f"\nTop 5 combos:")
            for i, combo in enumerate(result['top_combos'][:5]):
                print(f"  {i+1}. {combo[0]} - Count: {combo[1]}, Probability: {combo[3]:.2%}")
        else:
            print(f"\nNo combos found!")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Testing combo size 3 with threshold >10...")
    test_combo_size_3()