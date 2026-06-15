from time import sleep
import os
import requests
import json
import csv

indexSum = 1
# 从网络获取大乐透历史数据
headers = {
        'X_Forwarded-For': '172.20.10.2',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.lottery.gov.cn/',
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    }
url1 = "https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry"
params1 = {
    'gameNo': '85',  # 大乐透的游戏代码
    'provinceId': '0',
    'pageSize': '100',  # 每页数量
    'pageNo': f'{indexSum}',
    'isVerify': '1'
    }

#获取指定csv文件的行数
def getCSVRowCount(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        return len(rows)

# 爬取所有大乐透历史数据并写入history.CSV文件
def getAllHistoryData():
    global indexSum, params1
    sumreport = 0
    # 获取总页数
    if response := getNetworkRequest():
        with open('data.json', 'w', encoding='utf-8', newline="\n") as f:
            json.dump(response.json(), f, index = 4)
        indexSum = response.json()['value']["pages"]

        # 将数据写入CSV文件
        with open('history.csv', 'w', encoding='utf-8', newline="\n") as f:
            csv_writer = csv.DictWriter(f, fieldnames=['lotteryDrawNum', 'red1', 'red2', 'red3', 'red4', 'red5', 'blue1', 'blue2'])
            csv_writer.writeheader()
            for i in range(2):
                params1["pageNo"] = f"{i + 1}"
                print(f"正在处理第 {i + 1} 页数据，已写入 {sumreport} 条...")
                if response := getNetworkRequest():
                    dataList = response.json()['value']["list"]
                    for data in dataList:
                        sumreport += 1
                        datastr = "lotteryDrawResult"
                        csv_writer.writerow({'lotteryDrawNum': data["lotteryDrawNum"], 
                                            'red1': data[datastr].split(' ')[0],
                                            'red2': data[datastr].split(' ')[1],
                                            'red3': data[datastr].split(' ')[2],
                                            'red4': data[datastr].split(' ')[3],
                                            'red5': data[datastr].split(' ')[4],
                                            'blue1': data[datastr].split(' ')[5],
                                            'blue2': data[datastr].split(' ')[6]
                                            })
                    
                sleep(1)  # 避免过于频繁的请求，适当休息一下
                if (i + 1) % 3 == 0:  # 每10页输出一次进度
                    print(f"进度：{i / indexSum * 100:.2f}% 已写入 {sumreport} 条数据。")
                
        print(f"进度：100%。共写入 {sumreport} 条数据到 history.csv")

# 获取网络请求的函数
def getNetworkRequest():
    global headers, params1, url1
    response = requests.get(
        url1,
        params1,
        headers=headers,
        timeout=10
    )
    if response.status_code == 200:
        return response
    else:
        print(f"请求失败，状态码: {response.status_code}")
        return None
    
def test():
    global params1
    i = 15
    while i <= 29:
        params1["pageNo"] = f"{i + 1}"
        if response := getNetworkRequest():
            dataList = response.json()['value']["list"]
            for data in dataList:
                if len(data["lotteryUnsortDrawresult"].split(' ')) != 7:
                    print(data["lotteryUnsortDrawresult"], i+1)
                    print(data["lotteryDrawResult"], data["lotteryDrawNum"])


        
        sleep(1)  # 避免过于频繁的请求，适当休息一下
        i += 1


def main():
    test()

if __name__ == "__main__":    
    main()





