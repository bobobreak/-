from publicTool import *
import sys
import primary_markov

#计算第一个数组的数字在第二个数组中出现的概率
def calcularRete(deskList, srcList):
    if len(srcList) == 0:
        return -1
    count = 0
    for desk in deskList:
        if desk in srcList:
            count += 1

    return count / len(srcList) * 100
# 主函数入口
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "getNewData":
        print("重新爬取历史数据，放入history.csv文件中，正在获取数据...")
        getAllHistoryData()
    else:
        try:
            row_count = getCSVRowCount('history.csv')
            print(f"读取到history.csv文件内容，共有 {row_count} 条历史数据")
        except FileNotFoundError:
            print("history.csv文件不存在，正在获取数据...")
            getAllHistoryData()

    #创建一阶马尔科夫链模型并进行预测
    primary_markovEntity = primary_markov.MarkovChain("history.csv")
    
    '''
    #获取历史记录中，首次把所有数字都覆盖的那期的期数
    lotteryDrawNum = primary_markovEntity.GetAllNumberLotteryDrawNum()
    #获取所有的期数列表
    LotteryDrawNumList = primary_markovEntity.GetAllLotteryDrawNum()
    maxBlueLotteryDrawNum = ""#最大概率的篮球期数
    maxBlueConceptSum = 0     #最大概率值篮球
    maxRedConceptSum = 0      #最大概率值红球
    maxRedLotteryDrawNum = "" #最大概率的红球期数
    
    #从lotteryDrawNum开始，依次构造状态转移矩阵，并将矩阵应用于所有期号码，找出预测最大概率的期数，分红球和篮球
    for i in LotteryDrawNumList[LotteryDrawNumList.index(lotteryDrawNum):]:
        print(f"期号:{i}")
        primary_markovEntity.build_transition_matrix(i)         #构造转移矩阵
        result = primary_markovEntity.Analyse_History_Data()    #将所有期数据依次传入，计算预测概率

        #寻早最大概率和对应的期数
        if maxRedConceptSum < result["red"]:
            maxRedConceptSum = result["red"]
            maxRedLotteryDrawNum = i
        if maxBlueConceptSum < result["blue"]:
            maxBlueConceptSum = result["blue"]
            maxBlueLotteryDrawNum = i
    print(f"红方最大概率为{maxRedConceptSum}%, 期数{maxRedLotteryDrawNum}; 蓝方最大概率为{maxBlueConceptSum}%, 期数{maxBlueLotteryDrawNum} ")
    '''

    
    #构造一个本地的组合状态转移矩阵
    Transition_matrix = {"red1": {}, "red2": {}, "red3": {}, "red4": {}, "red5": {}, 
                                  "blue1": {}, "blue2": {}}
    #此为分析历史记录找到的最大概率对应的期数
    num = ["08042", "07031"]
    # print(f"期号:{num[0]}")
    #构造矩阵，抽取红球矩阵
    tempRed = primary_markovEntity.build_transition_matrix(str(num[0]))
    Transition_matrix["red1"] = tempRed["red1"]
    Transition_matrix["red2"] = tempRed["red2"]
    Transition_matrix["red3"] = tempRed["red3"]
    Transition_matrix["red4"] = tempRed["red4"]
    Transition_matrix["red5"] = tempRed["red5"]
    #抽取篮球矩阵
    # print(f"期号:{num[1]}")
    tempBlue = primary_markovEntity.build_transition_matrix(str(num[1]))
    Transition_matrix["blue1"] = tempBlue["blue1"]
    Transition_matrix["blue2"] = tempBlue["blue2"]

    #更新矩阵为组合矩阵，此时，矩阵已经是可以最大概率预测的状态
    primary_markovEntity.SetTransition_matrix(Transition_matrix)

    #使用最新转移矩阵输入一遍历史数据验证
    primary_markovEntity.Analyse_History_Data(processDisplay=False, resultDisplay=False)

    #预测下一期可能出现的数字
    cardidaList = [
        # ["04","11","12","13","25","04","08"],
        # ["10","13","19","21","30","04","05"],
        # ["06","16","18","19","28","07","11"],
        # ["03","11","12","21","22","06","10"],
        # ["12","19","21","24","29","03","10"],
        # ["04","05","15","21","32","02","11"]
    ]
    with open("history.csv", "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        # countfile = 0
        for row in reader:
            cardidaList.append(row[1:])
            # countfile += 1
            # if countfile >= 100:
            #     break
    cardidaList.reverse()
    for i in range(len(cardidaList)):
        gailRed = 0
        gailblue = 0
        predicted_state = primary_markovEntity.predict_nextState(cardidaList[i])
        predicted_state["red"] = sorted(predicted_state["red"])
        predicted_state["blue"] = sorted(predicted_state["blue"])

        if i + 1 == len(cardidaList):
            print(predicted_state)
            continue
        gailRed = calcularRete(predicted_state["red"], cardidaList[i+1][:5])
        gailblue = calcularRete(predicted_state["blue"], cardidaList[i+1][5:])

        if gailRed >= 80 and gailblue == 100:

            print(i, f"概率red：{gailRed}, 概率blue：{gailblue}")
    
    

main()