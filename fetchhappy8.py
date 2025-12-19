import requests
import json
from datetime import datetime, timedelta
from collections import Counter
import random
import sys
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
import io

lastbingoday=''

# data = [
#         [1, 4, 18, 19, 21, 22, 23, 24, 29, 30, 35, 40, 44, 45, 48, 52, 58, 63, 64, 78],
#         [1, 7, 11, 13, 14, 16, 19, 23, 32, 33, 37, 41, 48, 53, 55, 56, 58, 66, 67, 80],
#         [8, 12, 15, 18, 19, 28, 32, 33, 34, 40, 45, 48, 51, 58, 59, 63, 67, 77, 79, 80,
#         [1, 18, 19, 23, 40, 45, 48, 58, 63, 32, 33, 67, 80],
#         [3, 11, 19, 23, 41, 46, 48, 57, 64, 31, 33, 67, 79]         ]
#     ] 两个数字为一组,哪几组数组至少出现在两个子列表中 python
# 两个数字为一组

# def threeNum(data):
# TODO

# 两个数字为一组,哪几组数组至少出现在两个子列表中 python
def pairNum(data,counts):
    # 创建一个计数器来跟踪每对数字出现的次数
    pair_counter = Counter()

    # 遍历每个子列表
    for sublist in data:
        # 遍历子列表中的每对数字
        for i in range(len(sublist)):
            for j in range(i + 1, len(sublist)):
                # 将数字对转换为元组，并添加到计数器中
                pair = (sublist[i], sublist[j])
                pair_counter[pair] += 1

            # 找出至少出现在两个子列表中的数字对
            # count >= 78  3 < count < 9
    common_pairs = [pair for pair, count in pair_counter.items() if  count >= counts  ]
    print('\033[91m' + f"共有多少对======= {len(common_pairs)}" + '\033[0m')

    # 输出结果
    # for pair in common_pairs:
    #     print(pair)
    #
    return common_pairs

def pair_probabilities(data, top_n=None):
    print('\033[92m' + "二数组合命中频次统计" + '\033[0m')
    pair_counter = Counter()
    for sublist in data:
        for i in range(len(sublist)):
            for j in range(i + 1, len(sublist)):
                pair = (sublist[i], sublist[j])
                pair_counter[pair] += 1
    total = len(data)
    items = [(pair, count, count / total) for pair, count in pair_counter.items()]
    items.sort(key=lambda x: x[1], reverse=True)
    print(f"样本期数: {total}")
    print(f"共计组合数: {len(items)}")
    show_n = top_n if top_n else 10
    print(f"Top{show_n} 组合按命中次数排序")
    for pair, count, prob in items[:show_n]:
        print(f"{pair[0]} {pair[1]} 次数 {count} 概率 {prob:.2%}")
    return items


def sameNumDisappear(data):
    # 将每个子列表转换为集合
    sets = [set(sublist) for sublist in data]

    # 找出所有集合的交集
    intersection = sets[0]
    for set_ in sets[1:]:
        intersection &= set_  # 取交集

    # 交集中的元素就是至少出现在两个子列表中的数字
    common_numbers = intersection

    print("至少同时出现在两个子列表中的数字有:", common_numbers)


# data =[[1, 4, 18, 19, 21, 22, 23, 24, 29, 30, 35, 40, 44, 45, 48, 52, 58, 63, 64, 78], [1, 7, 11, 13, 14, 16, 19, 23, 32, 33, 37, 41, 48, 53, 55, 56, 58, 66, 67, 80], [8, 12, 15, 18, 19, 28, 32, 33, 34, 40, 45, 48, 51, 58, 59, 63, 67, 77, 79, 80]]哪几个数同时出现在对象里 python
def sameNum(data):
    print('\033[91m' + f"数据集长度=== {len(data)}" + '\033[0m')
    # 将每个列表转换为集合
    sets_of_lists = [set(lst) for lst in data]

    # 求所有集合的交集
    common_numbers = sets_of_lists[0]  # 使用第一个集合作为起始点
    for s in sets_of_lists[1:]:
        common_numbers &= s  # 逐个与后面的集合求交集

    print('\033[91m' + f"对象同时出现在集合里的结果为=== {common_numbers}"+ '\033[0m')

def getNextNums(countNums):
    print('\033[92m' + "预测下一期号码 - 数据统计" + '\033[0m')
    print(f"样本期数: {len(countNums)}")
    counts = Counter(num for sublist in countNums for num in sublist)
    print(f"号码总量: {len(counts)}")
    top_entries = counts.most_common(10)
    bottom_entries = sorted(counts.items(), key=lambda kv: kv[1])[:10]
    print("高频前10: " + ' '.join(f"{n}({c})" for n, c in top_entries))
    print("低频前10: " + ' '.join(f"{n}({c})" for n, c in bottom_entries))
    merged_list = list(set([n for n, _ in top_entries] + [n for n, _ in bottom_entries]))
    print(f"候选池大小: {len(merged_list)}")
    random_list1 = random.sample(merged_list, 10)
    random_list2 = random.sample(merged_list, 10)
    random_list3 = random.sample(merged_list, 10)
    random_list4 = random.sample(merged_list, 10)
    random_list5 = random.sample(merged_list, 10)
    random_lists = [random_list1, random_list2, random_list3, random_list4, random_list5]
    randomcounts = Counter(num for sublist in random_lists for num in sublist)
    top_numbers_random_entries = sorted(randomcounts.items(), key=lambda kv: kv[1], reverse=True)[:10]
    print("样本频次Top10: " + ' '.join(f"{n}({c})" for n, c in top_numbers_random_entries))
    top_numbers_random = [n for n, _ in top_numbers_random_entries]
    print('\033[93m' + f"推荐号码(10个): {sorted(top_numbers_random)}" + '\033[0m')


# 获取上一期的中奖issue数据
def getLastDayNums(content,empty_dict):
    # 定义给定日期
    given_date = content['openTime']


    # 将字符串转换为datetime对象
    given_date_obj = datetime.strptime(given_date, "%Y-%m-%d")
    global lastbingoday
    if lastbingoday:
        pass
    else:
        lastbingoday = given_date_obj
    # 获取当前日期
    current_date_obj = datetime.now()

    # 计算时间差
    time_difference = current_date_obj - given_date_obj

    # 计算总天数
    days_difference = time_difference.days

    # 计算上次时间差
    inter_difference =    lastbingoday-given_date_obj
    # print('\033[91m' + f"{content['issue']} {given_date}   已经{days_difference}天  间隔{inter_difference.days}天"+ '\033[0m')
    empty_dict[content['issue']] = {"given_date":given_date, "inter_difference":inter_difference.days}

    lastbingoday = given_date_obj

def getData(pageSize):
    """
    分页爬取历史得奖数据,存进数据库
    """
    print("开始爬取历史数据")

    url = 'https://jc.zhcw.com/port/client_json.php?callback=jQuery1122022729238973114096_1701150092204&transactionType=10001001&lotteryId=6&issueCount=1000&startIssue=&endIssue=&startDate=&endDate=&type=0&pageNum=' + \
          str(1) + '&pageSize='+pageSize+'&tt=0.03424878678513932&_=1701150092208'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'host': 'jc.zhcw.com',
        'Referer': 'https://www.zhcw.com/',
        'UserAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
        'Cookie': '_ga_9FDP3NWFMS=GS1.1.1701150092.3.0.1701150092.0.0.0; _ga=GA1.2.1252475858.1700821427; _gid=GA1.2.1656785858.1701150093; Hm_lvt_12e4883fd1649d006e3ae22a39f97330=1700821428,1701150093; Hm_lpvt_12e4883fd1649d006e3ae22a39f97330=1701150093; Hm_lvt_692bd5f9c07d3ebd0063062fb0d7622f=1700821427,1701150093; Hm_lpvt_692bd5f9c07d3ebd0063062fb0d7622f=1701150093; PHPSESSID=pitrqi896ius3frmuncm337bb6'
    }
    response = requests.get(url=url, headers=headers)
    # B = '71,78,44,41' 40 41 42 44 63 64 65


    if response.status_code == 200:
        content = response.content
        data_str = content.decode("utf-8")
        jsonStr = data_str[data_str.index('(') + 1:data_str.index(')')]
        data = json.loads(jsonStr)
        listData = data['data']
        pages = int(data['pages'])
        print(f"总共期数===== {len(listData)} =====.")
        # print(f"总共期数===== {listData} =====.")

        return listData




def yucehaoma(listData,B):
    empty_dict = {}
    B_list = [int(value) for value in B.split(' ')]
    print(f"预测号码===== {B_list} =====.")
    print(f"预测号码个数选===== {len(B_list)} =====.")

    listDataCount = []
    listDataJISU = []
    listDataMoreCommonNum =[]


    for content in listData:

        b_values = [int(value) for value in content['frontWinningNum'].split()]  # 将b的值转换为整数列表
        listDataJISU.append(b_values)

        if set(B_list).issubset(b_values):  # 检查B是否是b值的子集
            getLastDayNums(content,empty_dict)
            print(f" {content['issue']} {content['openTime']} {content['frontWinningNum']} .")
            listDataCount.append(content)
            listDataMoreCommonNum.append(b_values)
    print('\033[91m' + f" 过去的  {len(listData)} 期总中次数===== {len(listDataCount)} =====."+ '\033[0m')
    print(' '.join(str(data['inter_difference']) for data in empty_dict.values()), end='')
    print(' ')
    # sameNum(listDataMoreCommonNum) 其中哪几个数都同时出现在这个对像里，不对 重新计算
    max_inter_difference = max(item['inter_difference'] for item in empty_dict.values())
    print(
        '\033[91m' + f" 对象 {B_list} ==最大间隔=== {max_inter_difference}:{getLastInterDays(next(iter(empty_dict.items())))} 过去的  {len(listData)}:{len(listDataCount)}" + '\033[0m')
    # print('\033[91m' + f" 过去的  {len(listData)} 期总中次数===== {len(listDataCount)} =====."+ '\033[0m')
    global lastbingoday
    lastbingoday = ''
    print(" ")

    return listDataJISU

def getLastInterDays(first_item):
    # 解包键值对获取键和值
    first_key, first_data = first_item

    # 获取given_date的值，并将其转换为datetime对象
    given_date_str = first_data['given_date']
    given_date = datetime.strptime(given_date_str, '%Y-%m-%d')

    # 获取今天的日期
    today = datetime.today()

    # 计算与今天相差的天数
    days_difference = (today - given_date).days

    # 打印结果
    # print("第一条数据的given_date值:", given_date_str)
    # print("与今天相差的天数:", days_difference)

    return days_difference

def yucehaomaMore(listData,B_list):
    # print(f"预测号码===== {B_list} =====.")

    listDataCount = []
    listDataMoreCommonNum =[]
    empty_dict = {}
    for content in listData:
        b_values = [int(value) for value in content['frontWinningNum'].split()]  # 将b的值转换为整数列表
        if set(B_list).issubset(b_values):  # 检查B是否是b值的子集
            getLastDayNums(content,empty_dict)
            listDataCount.append(content)
            listDataMoreCommonNum.append(b_values)
    # print(empty_dict)
    # inter_difference
    # [print(data['inter_difference']) for data in empty_dict.values()]
    # print(' '.join(data['inter_difference'] for data in empty_dict.values()), end='')
    print(' '.join(str(data['inter_difference']) for data in empty_dict.values()), end='')
    print(' ')
    # 提取所有inter_difference的值并找出最大值
    max_inter_difference = max(item['inter_difference'] for item in empty_dict.values())
    print('\033[91m' + f" 对象 {B_list} ==最大间隔=== {max_inter_difference}: 距离上次中的天数 {getLastInterDays(next(iter(empty_dict.items()))) } 。过去的  {len(listData)}: 中了 {len(listDataCount)} 次"+ '\033[0m' )
    # print('\033[91m' + f" 过去的  {len(listData)} 期总中次数===== {len(listDataCount)} =====."+ '\033[0m')
    global lastbingoday
    lastbingoday = ''
    print(" ")

# 函数：根据热号温号策略选择号码
def select_numbers_by_hot_warm(dataInt):

    # 合并所有子列表的号码
    all_numbers = [num for sublist in dataInt for num in sublist]

    # 统计每个号码出现的次数
    number_counts = Counter(all_numbers)

    # 选择出现次数最多的前五个号码作为热号
    hot_numbers = random.sample(number_counts.most_common(5), 5)
    hot_numbers = [number for number, count in hot_numbers]
    print("根据热号:", hot_numbers)

    # 从总数中移除已经选择的热号
    remaining_numbers = [num for num in all_numbers if num not in hot_numbers]

    # 选择剩余号码中出现次数最多的前五个作为温号
    warm_numbers = random.sample(Counter(remaining_numbers).most_common(5), 5)
    warm_numbers = [number for number, count in warm_numbers]
    print("根据温号:", warm_numbers)

    # 合并热号和温号
    selected_numbers = hot_numbers + warm_numbers

    # 随机打乱顺序
    random.shuffle(selected_numbers)

    # 打印选出的号码
    print("根据热号温号策略选出的下一组数据:", sorted(selected_numbers))


class TextRedirector:
    def __init__(self, widget):
        self.widget = widget
    def write(self, s):
        self.widget.insert(tk.END, s)
        self.widget.see(tk.END)
    def flush(self):
        pass

def run_cli_demo():
    df = getData('70')
    listDataCountAll = []
    for content in df:
        listDataCountAll.append(content['frontWinningNum'])
    dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
    listDataJISU = yucehaoma(df,'10 71')
    compairObject = pairNum(dataInt,10)
    ListOfLists = [[x, y] for (x, y) in compairObject]
    pair_stats_all = pair_probabilities(dataInt, top_n=20)
    stat_map = {tuple(sorted(pair)): (count, prob) for pair, count, prob in pair_stats_all}
    for pairObject in ListOfLists:
        key = tuple(sorted(pairObject))
        stat = stat_map.get(key, (0, 0))
        print(f"组合 {pairObject} 历史命中次数 {stat[0]} 概率 {stat[1]:.2%}")
        yucehaomaMore(df,pairObject)
    getNextNums(listDataJISU)

def start_gui():
    root = tk.Tk()
    root.title('快乐8选号工具')
    frm = ttk.Frame(root, padding=8)
    frm.grid(row=0, column=0, sticky='nsew')
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    ttk.Label(frm, text='样本期数(pageSize)').grid(row=0, column=0, sticky='w')
    page_var = tk.StringVar(value='70')
    page_entry = ttk.Entry(frm, textvariable=page_var, width=8)
    page_entry.grid(row=0, column=1, sticky='w')
    ttk.Label(frm, text='选号(B, 空格分隔)').grid(row=1, column=0, sticky='w')
    b_var = tk.StringVar(value='10 71')
    b_entry = ttk.Entry(frm, textvariable=b_var, width=24)
    b_entry.grid(row=1, column=1, sticky='w')
    ttk.Label(frm, text='二数组合阈值(counts)').grid(row=2, column=0, sticky='w')
    counts_var = tk.StringVar(value='10')
    counts_entry = ttk.Entry(frm, textvariable=counts_var, width=8)
    counts_entry.grid(row=2, column=1, sticky='w')
    ttk.Label(frm, text='TopN').grid(row=3, column=0, sticky='w')
    topn_var = tk.StringVar(value='20')
    topn_entry = ttk.Entry(frm, textvariable=topn_var, width=8)
    topn_entry.grid(row=3, column=1, sticky='w')
    text = ScrolledText(frm, width=90, height=28)
    text.grid(row=4, column=0, columnspan=3, sticky='nsew', pady=(6,0))
    frm.rowconfigure(4, weight=1)
    frm.columnconfigure(2, weight=1)

    def run_predict():
        text.delete('1.0', tk.END)
        backup = sys.stdout
        sys.stdout = TextRedirector(text)
        try:
            df = getData(page_var.get())
            listDataCountAll = [c['frontWinningNum'] for c in df]
            dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
            listDataJISU = yucehaoma(df, b_var.get())
            getNextNums(listDataJISU)
        finally:
            sys.stdout = backup

    def run_pairs():
        text.delete('1.0', tk.END)
        backup = sys.stdout
        sys.stdout = TextRedirector(text)
        try:
            df = getData(page_var.get())
            listDataCountAll = [c['frontWinningNum'] for c in df]
            dataInt = [[int(num) for num in s.split()] for s in listDataCountAll]
            comp = pairNum(dataInt, int(counts_var.get()))
            items = pair_probabilities(dataInt, top_n=int(topn_var.get()))
            top_pairs = [pair for pair, count, prob in items[:10]]
            for pairObject in top_pairs:
                yucehaomaMore(df, list(pairObject))
        finally:
            sys.stdout = backup

    def clear_output():
        text.delete('1.0', tk.END)

    btn1 = ttk.Button(frm, text='预测下一期', command=run_predict)
    btn1.grid(row=0, column=2, sticky='e')
    btn2 = ttk.Button(frm, text='统计二数组合', command=run_pairs)
    btn2.grid(row=1, column=2, sticky='e')
    btn3 = ttk.Button(frm, text='清空', command=clear_output)
    btn3.grid(row=2, column=2, sticky='e')
    root.mainloop()

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--cli-demo' in args:
        run_cli_demo()
    else:
        start_gui()

