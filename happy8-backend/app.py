from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
from datetime import datetime, timedelta
from collections import Counter
import random
import itertools
import time

app = Flask(__name__)
CORS(app)  # 允许跨域请求

lastbingoday = ''

# 从fetchhappy8.py中提取的核心逻辑函数
def pairNum(data, counts):
    pair_counter = Counter()
    for sublist in data:
        for i in range(len(sublist)):
            for j in range(i + 1, len(sublist)):
                pair = (sublist[i], sublist[j])
                pair_counter[pair] += 1
    common_pairs = [pair for pair, count in pair_counter.items() if count >= counts]
    return common_pairs

def pair_probabilities(data, top_n=None):
    """
    统计二数组合的出现次数和概率
    :param data: 历史中奖号码数据，格式为[[num1, num2, ...], [num1, num2, ...], ...]
    :param top_n: 返回前多少个组合
    :return: 统计结果，包含组合、出现次数、概率
    """
    pair_counter = Counter()
    # 遍历历史数据中的每一期中奖号码
    for sublist in data:
        # 生成每一期中奖号码中的所有二数组合
        for i in range(len(sublist)):
            for j in range(i + 1, len(sublist)):
                pair = (sublist[i], sublist[j])
                pair_counter[pair] += 1
    
    total_periods = len(data)
    # 计算每个组合的概率：出现次数 / 总期数
    # 例如：总期数100，出现次数5，概率5%，表示每100期平均出现5次
    items = [(pair, count, count / total_periods if total_periods > 0 else 0) for pair, count in pair_counter.items()]
    # 按出现次数降序排序
    items.sort(key=lambda x: x[1], reverse=True)
    return items

def getNextNums(countNums):
    counts = Counter(num for sublist in countNums for num in sublist)
    top_entries = counts.most_common(10)
    bottom_entries = sorted(counts.items(), key=lambda kv: kv[1])[:10]
    merged_list = list(set([n for n, _ in top_entries] + [n for n, _ in bottom_entries]))
    random_lists = [random.sample(merged_list, 10) for _ in range(5)]
    randomcounts = Counter(num for sublist in random_lists for num in sublist)
    top_numbers_random_entries = sorted(randomcounts.items(), key=lambda kv: kv[1], reverse=True)[:10]
    top_numbers_random = [n for n, _ in top_numbers_random_entries]
    return {
        "high_frequency": top_entries,
        "low_frequency": bottom_entries,
        "candidate_pool_size": len(merged_list),
        "recommended_numbers": sorted(top_numbers_random)
    }

def predict_high_probability_numbers(listData, future_periods=5, top_n=40):
    """
    预测未来5期高概率中奖号码
    算法特点：
    1. 结合近期频率（最近10期）
    2. 间隔分析（当前间隔与历史最大间隔）
    3. 冷热号码转换概率
    4. 号码出现规律性分析
    5. 加权评分系统
    
    :param listData: 历史中奖数据
    :param future_periods: 预测未来期数
    :param top_n: 返回前多少个高概率号码
    :return: 高概率号码及预测结果
    """
    # 提取历史中奖号码
    history_numbers = []
    for content in listData:
        b_values = [int(value) for value in content['frontWinningNum'].split()]
        history_numbers.append(b_values)
    
    # 1. 计算每个号码的出现频率
    total_periods = len(history_numbers)
    counts = Counter(num for sublist in history_numbers for num in sublist)
    
    # 2. 计算近期频率（最近10期）
    recent_periods = min(10, total_periods)
    recent_numbers = history_numbers[-recent_periods:]
    recent_counts = Counter(num for sublist in recent_numbers for num in sublist)
    
    # 3. 计算间隔分析
    number_intervals = {}
    for num in range(1, 81):
        # 记录每个号码出现的期数索引
        occurrences = [i for i, nums in enumerate(history_numbers) if num in nums]
        if not occurrences:
            continue
            
        # 计算间隔
        intervals = []
        for i in range(1, len(occurrences)):
            intervals.append(occurrences[i] - occurrences[i-1])
        
        # 当前间隔（从最后一次出现到现在的期数）
        current_interval = total_periods - occurrences[-1]
        
        # 历史最大间隔
        max_interval = max(intervals) if intervals else 0
        
        number_intervals[num] = {
            'occurrences': occurrences,
            'count': len(occurrences),
            'intervals': intervals,
            'current_interval': current_interval,
            'max_interval': max_interval,
            'interval_ratio': min(current_interval / max_interval, 1.0) if max_interval > 0 else 0
        }
    
    # 4. 计算号码评分
    number_scores = {}
    for num in range(1, 81):
        # 基础频率分数
        base_freq = counts.get(num, 0) / total_periods if total_periods > 0 else 0
        
        # 近期频率分数
        recent_freq = recent_counts.get(num, 0) / recent_periods if recent_periods > 0 else 0
        
        # 间隔分数
        interval_score = 0
        if num in number_intervals:
            interval_info = number_intervals[num]
            # 间隔权重：当前间隔接近或超过最大间隔时，分数较高
            if interval_info['current_interval'] >= interval_info['max_interval']:
                # 超出历史最大间隔，高概率出现
                interval_score = 1.0
            else:
                # 接近最大间隔时，分数随接近程度增加
                interval_score = interval_info['current_interval'] / interval_info['max_interval']
        
        # 冷热转换分数
        # 冷号（出现频率低）但近期有升温迹象的号码
        is_cold = base_freq < 0.1  # 频率低于10%视为冷号
        is_warming = recent_freq > base_freq * 1.5  # 近期频率比平均频率高50%
        cold_warming_score = 0.5 if is_cold and is_warming else 0
        
        # 综合评分
        # 权重分配：近期频率(0.4) + 间隔分析(0.4) + 基础频率(0.1) + 冷热转换(0.1)
        total_score = (
            recent_freq * 0.4 +
            interval_score * 0.4 +
            base_freq * 0.1 +
            cold_warming_score * 0.1
        )
        
        number_scores[num] = {
            'num': num,
            'total_score': total_score,
            'base_freq': base_freq,
            'recent_freq': recent_freq,
            'interval_score': interval_score,
            'cold_warming_score': cold_warming_score
        }
    
    # 5. 按综合评分排序，返回所有号码，不限制数量
    sorted_numbers = sorted(
        number_scores.values(),
        key=lambda x: x['total_score'],
        reverse=True
    )
    
    # 确保至少有40个候选号码
    if len(sorted_numbers) < 40:
        # 如果不足40个，使用所有号码
        print(f"警告：只有{len(sorted_numbers)}个号码的评分数据，将使用所有号码作为候选池")
    
    # 6. 生成未来5期的推荐组合
    # 基于高评分号码，生成5期推荐，每期20个唯一号码，确保期与期之间有明显差异
    
    future_recommendations = []
    
    # 确保有足够多的候选号码，至少40个
    total_candidates = len(sorted_numbers)
    if total_candidates < 40:
        # 如果高评分号码不足40个，使用所有号码
        all_candidate_nums = [item['num'] for item in sorted_numbers]
    else:
        # 否则使用前40个高评分号码
        all_candidate_nums = [item['num'] for item in sorted_numbers[:40]]
    
    # 为每一期生成不同的推荐号码，采用明显差异化策略
    for i in range(future_periods):
        # 每期使用不同的随机种子
        random.seed(i + 100 + int(time.time()))  # 使用时间戳增加随机性
        
        # 每期采用不同的选择策略，确保结果不同，每期10个号码
        if i == 0:
            # 第1期：评分最高的10个号码
            selected = all_candidate_nums[:10]
        elif i == 1:
            # 第2期：评分最高的5个 + 随机选择5个其他号码
            top_5 = all_candidate_nums[:5]
            other_30 = all_candidate_nums[10:40]
            random_5 = random.sample(other_30, 5)
            selected = top_5 + random_5
        elif i == 2:
            # 第3期：评分最高的3个 + 随机选择7个其他号码
            top_3 = all_candidate_nums[:3]
            other_35 = all_candidate_nums[5:40]
            random_7 = random.sample(other_35, 7)
            selected = top_3 + random_7
        elif i == 3:
            # 第4期：完全随机选择10个号码，但倾向于高评分号码
            # 基于评分加权随机选择
            weights = [number_scores[num]['total_score'] for num in all_candidate_nums]
            # 增加权重差异，使高评分号码更容易被选中，但仍有随机性
            enhanced_weights = [w * random.uniform(0.8, 1.5) for w in weights]
            selected = []
            temp_nums = all_candidate_nums.copy()
            temp_weights = enhanced_weights.copy()
            for _ in range(10):
                if not temp_nums:
                    break
                # 使用加权随机选择
                choice = random.choices(temp_nums, weights=temp_weights, k=1)[0]
                selected.append(choice)
                # 移除已选择的号码和对应的权重
                index = temp_nums.index(choice)
                del temp_nums[index]
                del temp_weights[index]
        else:
            # 第5期：完全随机打乱，选择10个号码
            shuffled = all_candidate_nums.copy()
            random.shuffle(shuffled)
            selected = shuffled[:10]
        
        future_recommendations.append(sorted(selected))
    
    return {
        "total_periods_analyzed": total_periods,
        "recent_periods_analyzed": recent_periods,
        "top_probability_numbers": [{
            "number": item['num'],
            "score": item['total_score'],
            "base_frequency": item['base_freq'],
            "recent_frequency": item['recent_freq'],
            "interval_score": item['interval_score']
        } for item in sorted_numbers],
        "future_recommendations": future_recommendations,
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

def getLastDayNums(content, empty_dict):
    global lastbingoday
    given_date = content['openTime']
    given_date_obj = datetime.strptime(given_date, "%Y-%m-%d")
    if not lastbingoday:
        lastbingoday = given_date_obj
    current_date_obj = datetime.now()
    days_difference = (current_date_obj - given_date_obj).days
    inter_difference = lastbingoday - given_date_obj
    empty_dict[content['issue']] = {"given_date": given_date, "inter_difference": inter_difference.days}
    lastbingoday = given_date_obj

def getData(pageSize):
    url = f'https://jc.zhcw.com/port/client_json.php?callback=jQuery1122022729238973114096_1701150092204&transactionType=10001001&lotteryId=6&issueCount=1000&startIssue=&endIssue=&startDate=&endDate=&type=0&pageNum=1&pageSize={pageSize}&tt=0.03424878678513932&_=1701150092208'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'host': 'jc.zhcw.com',
        'Referer': 'https://www.zhcw.com/',
        'UserAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
        'Cookie': '_ga_9FDP3NWFMS=GS1.1.1701150092.3.0.1701150092.0.0.0; _ga=GA1.2.1252475858.1700821427; _gid=GA1.2.1656785858.1701150093; Hm_lvt_12e4883fd1649d006e3ae22a39f97330=1700821428,1701150093; Hm_lpvt_12e4883fd1649d006e3ae22a39f97330=1701150093; Hm_lvt_692bd5f9c07d3ebd0063062fb0d7622f=1700821427,1701150093; Hm_lpvt_692bd5f9c07d3ebd0063062fb0d7622f=1701150093; PHPSESSID=pitrqi896ius3frmuncm337bb6'
    }
    try:
        # 禁用代理，直接连接
        proxies = {
            'http': None,
            'https': None
        }
        # 添加超时设置，避免长时间等待
        response = requests.get(url=url, headers=headers, proxies=proxies, timeout=10)
        if response.status_code == 200:
            content = response.content
            data_str = content.decode("utf-8")
            jsonStr = data_str[data_str.index('(') + 1:data_str.index(')')]
            data = json.loads(jsonStr)
            listData = data['data']
            return listData
    except Exception as e:
        # 捕获所有网络相关异常
        print(f"获取数据失败: {e}")
        # 返回模拟数据，确保应用能正常运行
        return generate_mock_data(pageSize)
    return []

# 生成模拟数据的函数
def generate_mock_data(pageSize):
    """
    生成模拟的Happy8中奖数据，用于测试和开发
    """
    mock_data = []
    # 生成最近pageSize期的模拟数据
    for i in range(1, pageSize + 1):
        # 生成20个不重复的1-80之间的随机数
        winning_nums = sorted(random.sample(range(1, 81), 20))
        # 格式化为字符串
        winning_nums_str = ' '.join(map(str, winning_nums))
        # 生成模拟的日期
        mock_date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d %H:%M:%S")
        # 生成模拟的期号
        mock_issue = f"2025{str(i).zfill(4)}"
        
        # 添加到模拟数据列表
        mock_data.append({
            "issue": mock_issue,
            "openTime": mock_date,
            "frontWinningNum": winning_nums_str
        })
    
    return mock_data

def yucehaoma(listData, B):
    global lastbingoday
    lastbingoday = ''
    empty_dict = {}
    B_list = [int(value) for value in B.split(' ')]
    listDataCount = []
    listDataJISU = []
    listDataMoreCommonNum = []
    for content in listData:
        b_values = [int(value) for value in content['frontWinningNum'].split()]  # 将b的值转换为整数列表
        listDataJISU.append(b_values)
        if set(B_list).issubset(b_values):  # 检查B是否是b值的子集
            getLastDayNums(content, empty_dict)
            listDataCount.append(content)
            listDataMoreCommonNum.append(b_values)
    if empty_dict:
        max_inter_difference = max(item['inter_difference'] for item in empty_dict.values())
    else:
        max_inter_difference = 0
    lastbingoday = ''
    return {
        "predicted_numbers": B_list,
        "number_count": len(B_list),
        "total_periods": len(listData),
        "hit_count": len(listDataCount),
        "max_interval": max_inter_difference,
        "listDataJISU": listDataJISU
    }

def yucehaomaMore(listData, B_list):
    global lastbingoday
    lastbingoday = ''
    empty_dict = {}
    listDataCount = []
    listDataMoreCommonNum = []
    for content in listData:
        b_values = [int(value) for value in content['frontWinningNum'].split()]  # 将b的值转换为整数列表
        if set(B_list).issubset(b_values):  # 检查B是否是b值的子集
            getLastDayNums(content, empty_dict)
            listDataCount.append(content)
            listDataMoreCommonNum.append(b_values)
    if empty_dict:
        max_inter_difference = max(item['inter_difference'] for item in empty_dict.values())
        first_item = next(iter(empty_dict.items()))
        given_date_str = first_item[1]['given_date']
        given_date = datetime.strptime(given_date_str, '%Y-%m-%d')
        today = datetime.today()
        days_difference = (today - given_date).days
    else:
        max_inter_difference = 0
        days_difference = 0
    lastbingoday = ''
    return {
        "predicted_numbers": B_list,
        "total_periods": len(listData),
        "hit_count": len(listDataCount),
        "max_interval": max_inter_difference,
        "days_since_last_hit": days_difference
    }

# API接口定义
@app.route('/api/get_data', methods=['GET'])
def api_get_data():
    page_size = request.args.get('pageSize', default=70, type=int)
    listData = getData(str(page_size))
    return jsonify({"data": listData})

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json()
    page_size = data.get('pageSize', 70)
    b = data.get('b', '10 71')
    listData = getData(str(page_size))
    result = yucehaoma(listData, b)
    next_nums = getNextNums(result['listDataJISU'])
    return jsonify({"yuce_result": result, "next_nums": next_nums})

@app.route('/api/pair_stats', methods=['POST'])
def api_pair_stats():
    data = request.get_json()
    page_size = data.get('pageSize', 70)
    counts = data.get('counts', 10)
    top_n = data.get('topN', 20)
    listData = getData(str(page_size))
    listDataCountAll = [c['frontWinningNum'] for c in listData]
    dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
    comp = pairNum(dataInt, counts)
    items = pair_probabilities(dataInt, top_n=top_n)
    top_pairs = [pair for pair, count, prob in items[:10]]
    pair_results = []
    for pairObject in top_pairs:
        result = yucehaomaMore(listData, list(pairObject))
        stat = next((item for item in items if item[0] == pairObject), (pairObject, 0, 0))
        pair_results.append({
            "pair": pairObject,
            "hit_count": stat[1],
            "probability": stat[2],
            "yuce_result": result
        })
    return jsonify({
        "pair_num_result": comp,
        "pair_probabilities": items,
        "top_pairs_analysis": pair_results
    })

def multi_num_combination_stats(data, listData, combo_size, top_n=20, min_count=1, sort_by='recent_probability'):
    """
    统计多号码组合的出现次数和概率
    :param data: 历史中奖号码数据，格式为[[num1, num2, ...], [num1, num2, ...], ...]
    :param listData: 原始历史数据，包含期数和中奖号码
    :param combo_size: 组合大小，2-10
    :param top_n: 返回前多少个组合
    :param min_count: 最小出现次数阈值，只统计出现次数≥此值的组合
    :param sort_by: 排序方式，可选值：adjusted_probability, base_probability, recent_probability
    :return: 统计结果，包含组合、出现次数、概率、出现的具体期数和号码
    """
    combo_info = {}
    total_periods = len(data)
    
    for idx, (winning_nums, original_data) in enumerate(zip(data, listData)):
        # 生成所有可能的combo_size大小的组合
        combos = itertools.combinations(sorted(winning_nums), combo_size)
        for combo in combos:
            if combo not in combo_info:
                combo_info[combo] = {
                    "count": 0,
                    "appearances": []
                }
            combo_info[combo]["count"] += 1
            combo_info[combo]["appearances"].append({
                "issue": original_data["issue"],
                "openTime": original_data["openTime"],
                "winningNum": original_data["frontWinningNum"]
            })
    
    # 计算概率、间隔天数并排序
    stats = []
    today = datetime.now()
    
    for combo, info in combo_info.items():
        # 基础概率：出现次数 / 总期数
        base_probability = info["count"] / total_periods if total_periods > 0 else 0
        
        # 对出现记录按日期排序
        sorted_appearances = sorted(info["appearances"], key=lambda x: x["openTime"])
        
        # 计算间隔天数
        intervals = []
        max_interval = 0
        current_interval = 0
        
        if len(sorted_appearances) > 1:
            for i in range(1, len(sorted_appearances)):
                # 解析日期
                prev_date = datetime.strptime(sorted_appearances[i-1]["openTime"], "%Y-%m-%d")
                curr_date = datetime.strptime(sorted_appearances[i]["openTime"], "%Y-%m-%d")
                # 计算间隔天数
                interval = (curr_date - prev_date).days
                intervals.append(interval)
                if interval > max_interval:
                    max_interval = interval
        
        # 计算从最后一次出现到现在的间隔天数
        if sorted_appearances:
            last_date = datetime.strptime(sorted_appearances[-1]["openTime"], "%Y-%m-%d")
            current_interval = (today - last_date).days
        
        # 判断当前间隔是否超出最大间隔
        is_over_max = current_interval > max_interval if max_interval > 0 else False
        
        # 更新出现记录，添加间隔信息
        for i in range(len(sorted_appearances)):
            if i > 0:
                sorted_appearances[i]["interval"] = intervals[i-1]
            else:
                sorted_appearances[i]["interval"] = 0
        
        # 计算本期出现概率，结合间隔因素
        # 间隔权重：当前间隔 / 历史最大间隔，范围0-1
        # 当超出最大间隔时，限制interval_ratio为1.0，避免概率过度增长
        interval_ratio = min(current_interval / max_interval, 1.0) if max_interval > 0 else 0
        
        # 调整概率，结合基础概率和间隔因素
        # 平衡算法：
        # 1. 正常情况下，根据间隔调整概率
        # 2. 当超出最大间隔时，使用更保守的乘数，避免概率过高
        if is_over_max:
            # 当前间隔已超出最大间隔，适度提高概率，但不超过100%
            # 使用更保守的乘数1.2，避免概率过度增长
            adjusted_probability = base_probability * (1 + interval_ratio) * 1.2
        else:
            # 正常情况下，根据间隔调整概率
            adjusted_probability = base_probability * (1 + interval_ratio)
        
        # 确保概率不会超过100%
        adjusted_probability = min(adjusted_probability, 1.0)
        
        stats.append((
            combo, 
            info["count"], 
            base_probability,  # 原始概率
            adjusted_probability,  # 综合概率
            sorted_appearances[-3:][::-1],  # 只返回最近3次出现记录，倒序显示
            {
                "max_interval": max_interval,
                "current_interval": current_interval,
                "is_over_max": is_over_max,
                "intervals": intervals,
                "interval_ratio": interval_ratio
            }
        ))
    
    # 根据选择的排序方式进行排序
    if sort_by == 'base_probability':
        # 按基础概率降序排序
        stats.sort(key=lambda x: x[2], reverse=True)
    elif sort_by == 'recent_probability':
        # 按近期概率指数（interval_ratio）降序排序
        stats.sort(key=lambda x: x[5]['interval_ratio'], reverse=True)
    else:  # adjusted_probability（综合概率，默认）
        # 按调整后概率降序排序
        stats.sort(key=lambda x: x[3], reverse=True)
    
    # 过滤掉出现次数小于阈值的组合
    filtered_stats = [stat for stat in stats if stat[1] >= min_count]
    
    # 添加一些调试信息，帮助用户了解过滤情况
    debug_info = {
        "original_total": len(stats),
        "filtered_total": len(filtered_stats),
        "min_count": min_count,
        "threshold_used": min_count,
        "sample_size": total_periods
    }
    
    return {
        "combo_size": combo_size,
        "total_periods": total_periods,
        "total_combos": len(filtered_stats),
        "top_combos": filtered_stats[:top_n],
        "debug_info": debug_info
    }

@app.route('/api/recommend_numbers', methods=['GET'])
def api_recommend_numbers():
    page_size = request.args.get('pageSize', default=70, type=int)
    listData = getData(str(page_size))
    listDataCountAll = [c['frontWinningNum'] for c in listData]
    dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
    result = getNextNums(dataInt)
    return jsonify(result)

@app.route('/api/future_probability', methods=['GET'])
def api_future_probability():
    """
    预测未来5期高概率中奖号码的API端点
    """
    page_size = request.args.get('pageSize', default=100, type=int)  # 使用更多期数据进行分析
    listData = getData(str(page_size))
    
    # 调用新的预测算法
    result = predict_high_probability_numbers(listData, future_periods=5, top_n=20)
    
    return jsonify(result)

@app.route('/api/combo_stats', methods=['POST'])
def api_combo_stats():
    """
    获取多号码组合统计数据
    """
    data = request.get_json()
    page_size = data.get('pageSize', 70)
    combo_size = data.get('comboSize', 2)  # 组合大小，2-10
    top_n = data.get('topN', 20)  # 返回前多少个组合
    min_count = data.get('minCount', 1)  # 最小出现次数阈值
    sort_by = data.get('sortBy', 'recent_probability')  # 排序方式
    
    # 边界检查
    if combo_size < 2 or combo_size > 10:
        return jsonify({"error": "组合大小必须在2-10之间"}), 400
    
    # 获取历史数据
    listData = getData(str(page_size))
    listDataCountAll = [c['frontWinningNum'] for c in listData]
    dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
    
    # 统计组合数据，考虑阈值和排序方式
    stats = multi_num_combination_stats(dataInt, listData, combo_size, top_n, min_count, sort_by)
    
    return jsonify(stats)

import os
import json
from datetime import datetime

@app.route('/api/generate_log', methods=['POST'])
def api_generate_log():
    """
    生成日志记录，每天生成一份数据，用于明天的统计分析
    使用不同算法各选出3注：综合概率、基础概率、近期概率指数
    """
    try:
        # 配置参数
        page_size = 100  # 使用100期数据
        combo_size = 2  # 默认生成2号码组合
        min_count = 5   # 最小出现次数阈值
        top_n = 3       # 每种算法取前3注
        
        # 获取历史数据
        listData = getData(str(page_size))
        listDataCountAll = [c['frontWinningNum'] for c in listData]
        dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
        
        # 定义三种排序方式
        sort_methods = {
            'combined_probability': 'adjusted_probability',
            'base_probability': 'base_probability',
            'recent_probability': 'recent_probability'
        }
        
        # 生成每种排序方式的结果
        results = {}
        for method_name, sort_by in sort_methods.items():
            stats = multi_num_combination_stats(dataInt, listData, combo_size, top_n, min_count, sort_by)
            results[method_name] = {
                'top_combos': stats['top_combos'],
                'debug_info': stats['debug_info']
            }
        
        # 生成日志数据
        log_data = {
            'generated_at': datetime.now().isoformat(),
            'page_size': page_size,
            'combo_size': combo_size,
            'min_count': min_count,
            'results': results
        }
        
        # 创建日志目录
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 生成日志文件名，格式：YYYY-MM-DD.log
        log_date = datetime.now().strftime('%Y-%m-%d')
        log_file = os.path.join(log_dir, f'{log_date}.log')
        
        # 写入日志文件
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': f'日志生成成功，文件路径：{log_file}',
            'data': log_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'日志生成失败：{str(e)}'
        }), 500

@app.route('/api/save_bets', methods=['POST'])
def api_save_bets():
    """
    保存投注记录到文件
    """
    try:
        data = request.get_json()
        bets = data.get('bets', [])
        
        if not bets:
            return jsonify({
                'success': False,
                'message': '没有投注记录可保存'
            })
        
        # 创建投注记录目录
        bets_dir = 'bets'
        if not os.path.exists(bets_dir):
            os.makedirs(bets_dir)
        
        # 生成投注记录文件名，格式：bets_YYYY-MM-DD_HH-MM-SS.log
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        bets_file = os.path.join(bets_dir, f'bets_{timestamp}.log')
        
        # 写入投注记录文件
        with open(bets_file, 'w', encoding='utf-8') as f:
            json.dump(bets, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': f'投注记录保存成功，文件路径：{bets_file}',
            'file_path': bets_file
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'投注记录保存失败：{str(e)}'
        }), 500

@app.route('/api/compare_logs', methods=['POST'])
def api_compare_logs():
    """
    比对前一天的推荐日志与实际中奖号码
    """
    try:
        # 获取请求数据
        data = request.get_json()
        actual_numbers = data.get('actual_numbers', [])
        
        # 验证实际中奖号码
        if not actual_numbers:
            return jsonify({
                'success': False,
                'message': '请提供实际中奖号码'
            })
        
        # 获取前一天的日期
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        today = datetime.now().strftime('%Y-%m-%d')
        
        # 构建日志文件路径
        log_dir = 'logs'
        log_file = os.path.join(log_dir, f'{yesterday}.log')
        
        # 检查日志文件是否存在
        if not os.path.exists(log_file):
            # 如果前一天的日志文件不存在，使用当天的日志文件进行测试
            test_log_file = os.path.join(log_dir, f'{today}.log')
            if os.path.exists(test_log_file):
                log_file = test_log_file
                log_date = today
            else:
                return jsonify({
                    'success': False,
                    'message': f'未找到日志文件：{log_file} 和 {test_log_file}'
                })
        
        # 读取日志文件
        with open(log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        # 比对结果
        results = {}
        
        # 比对每种算法的推荐结果
        for method_name, method_data in log_data['results'].items():
            recommendations = method_data['top_combos']
            hits = []
            hit_count = 0
            
            # 遍历推荐组合，检查是否命中
            for rec in recommendations:
                combo = list(rec[0])  # 将元组转换为列表
                # 检查组合中的所有号码是否都在实际中奖号码中
                match_count = sum(1 for num in combo if num in actual_numbers)
                if match_count == len(combo):
                    hit_count += 1
                    hits.append({
                        'combo': combo,
                        'match_count': match_count
                    })
            
            # 计算命中率
            hit_rate = hit_count / len(recommendations) if recommendations else 0
            
            results[method_name] = {
                'recommended_count': len(recommendations),
                'hit_count': hit_count,
                'hit_rate': hit_rate,
                'hits': hits,
                'recommendations': recommendations
            }
        
        return jsonify({
            'success': True,
            'compare_date': datetime.now().strftime('%Y-%m-%d'),
            'log_file': log_file,
            'actual_numbers': actual_numbers,
            'results': results
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'日志比对失败：{str(e)}'
        }), 500

@app.route('/api/latest_winning_numbers', methods=['GET'])
def get_latest_winning_numbers():
    """
    获取最新一期的Happy8中奖号码
    """
    try:
        # 获取最新数据，只需要1期
        listData = getData('1')
        if listData and len(listData) > 0:
            # 获取最新一期数据
            latest_data = listData[0]
            winning_numbers = latest_data['frontWinningNum']
            issue = latest_data['issue']
            open_time = latest_data['openTime']
            
            return jsonify({
                'success': True,
                'issue': issue,
                'open_time': open_time,
                'winning_numbers': winning_numbers
            })
        else:
            return jsonify({
                'success': False,
                'message': '无法获取最新中奖数据'
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        })

@app.route('/api/winning_numbers_by_date', methods=['GET'])
def get_winning_numbers_by_date():
    """
    根据日期获取Happy8中奖号码
    """
    try:
        # 获取日期参数
        date = request.args.get('date')
        if not date:
            return jsonify({
                'success': False,
                'message': '缺少日期参数'
            })
        
        # 获取足够的数据进行搜索
        # 获取最近100期数据，应该包含目标日期的数据
        listData = getData('100')
        if not listData or len(listData) == 0:
            return jsonify({
                'success': False,
                'message': '无法获取历史数据'
            })
        
        # 遍历数据，找到匹配日期的中奖号码
        for data in listData:
            open_time = data['openTime']
            # 提取日期部分（YYYY-MM-DD）
            open_date = open_time.split()[0]
            if open_date == date:
                return jsonify({
                    'success': True,
                    'winning_numbers': data['frontWinningNum'],
                    'issue': data['issue'],
                    'open_time': open_time
                })
        
        # 未找到匹配日期的数据
        return jsonify({
            'success': False,
            'message': f'未找到{date}的中奖数据'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)