import requests
import json

# 测试组合统计API
def test_combo_stats():
    url = 'http://localhost:5000/api/combo_stats'
    data = {
        'combo_size': 3,
        'threshold': 10,
        'total_periods': 100
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(url, data=json.dumps(data), headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

# 测试多号码组合统计API
def test_multi_num_combo_stats():
    url = 'http://localhost:5000/api/multi_num_combo_stats'
    data = {
        'combo_size': 3,
        'threshold': 10,
        'total_periods': 100
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(url, data=json.dumps(data), headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Testing combo_stats API...")
    test_combo_stats()
    print("\nTesting multi_num_combo_stats API...")
    test_multi_num_combo_stats()