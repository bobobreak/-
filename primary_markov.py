import csv

class MarkovChain:
    def __init__(self, filename):
        self.filename = filename
        self.m_dictList = []
        self._transition_matrix = {"red1": {}, "red2": {}, "red3": {}, "red4": {}, "red5": {}, 
                                  "blue1": {}, "blue2": {}}

    @property
    def transition_matrix(self):
        return self._transition_matrix
    
    @transition_matrix.setter
    def transition_matrix(self, value):
        pass

    #设置转移矩阵
    def SetTransition_matrix(self, transition_matrix):
        self._transition_matrix = transition_matrix

    #根据当前状态和下一个状态更新转移矩阵
    def UpdateTransition_matrix(self, current_state, next_state):
        # 对每一个位置的状态进行统计，构建转移矩阵
        try:
            for j in range(len(current_state)):
                curr_value = current_state[j]
                next_value = next_state[j]
                if curr_value not in self.transition_matrix[list(self.transition_matrix.keys())[j]]:
                    self.transition_matrix[list(self.transition_matrix.keys())[j]][curr_value] = {}
                if next_value not in self.transition_matrix[list(self.transition_matrix.keys())[j]][curr_value]:
                    self.transition_matrix[list(self.transition_matrix.keys())[j]][curr_value][next_value] = 1
                
                self.transition_matrix[list(self.transition_matrix.keys())[j]][curr_value][next_value] += 1
        except IndexError:
            print(list(self.transition_matrix.keys()))
            return 

    #根据前lotteryDrawNum期号码，构造转移矩阵，并返回
    def build_transition_matrix(self, lotteryDrawNum):
        if len(self.m_dictList) == 0:
            with open(self.filename, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.m_dictList.append(row)
            # 根据lotteryDrawNum对数据进行排序，确保数据的顺序正确
            self.m_dictList = sorted(self.m_dictList, key=lambda x: x["lotteryDrawNum"])
        
        #每次调整矩阵先清空矩阵
        self._transition_matrix = {"red1": {}, "red2": {}, "red3": {}, "red4": {}, "red5": {}, 
                                  "blue1": {}, "blue2": {}}
        for i in range(len(self.m_dictList) - 1):
            #通过前lotteryDrawNum期构造马尔科夫链
            if self.m_dictList[i]["lotteryDrawNum"] < lotteryDrawNum:
                # 获取当前状态和下一个状态
                current_state = (self.m_dictList[i]["red1"], self.m_dictList[i]["red2"], self.m_dictList[i]["red3"], self.m_dictList[i]["red4"], self.m_dictList[i]["red5"],
                                self.m_dictList[i]["blue1"], self.m_dictList[i]["blue2"])
                next_state = (self.m_dictList[i + 1]["red1"], self.m_dictList[i + 1]["red2"], self.m_dictList[i + 1]["red3"], self.m_dictList[i + 1]["red4"], self.m_dictList[i + 1]["red5"],
                            self.m_dictList[i + 1]["blue1"], self.m_dictList[i + 1]["blue2"])
                # 对每一个位置的状态进行统计，构建转移矩阵
                self.UpdateTransition_matrix(current_state, next_state)
        # 输出转移矩阵
        # print("状态转移矩阵：", str(self.transition_matrix))
        return self.transition_matrix
    
    #通过输入字符串数组[red1, red2, red3, red4, red5, blue1, blue2]，根据状态矩阵，返回预测结果，在调用前确保状态转移矩阵已经创建
    def predict_nextState(self, input):
        if len(input) != 7:
            return []
        #预测状态
        predicted_state = {"red":[], "blue":[]}
        for j in range(len(input)):
            curr_value = input[j]
            if curr_value in self.transition_matrix[list(self.transition_matrix.keys())[j]]:
                # 通过转移矩阵预测下一个状态，选择出现频率最高的状态作为预测结果
                scores = self.transition_matrix[list(self.transition_matrix.keys())[j]][curr_value]
                max_value = max(scores.values())
                # 找出所有值为最大值的 key形成一个列表
                max_keys = [key for key, value in scores.items() if value == max_value]
                predicted_state["red" if j < 5 else "blue"] += max_keys  # 如果有多个状态出现频率相同，返回所有这些状态
            else:
                # 如果没有足够的信息，可以随机选择或使用默认值
                predicted_state["red" if j < 5 else "blue"].append("0")  # 这里使用0作为默认值，表示无法预测
        predicted_state["red"] = list(set(predicted_state["red"]))
        predicted_state["blue"] = list(set(predicted_state["blue"]))
        return predicted_state
    

    # 通过状态转移矩阵，将所有期号分别注入矩阵，求取预测状态, 调用前确保状态转移矩阵已经创建
    def Analyse_History_Data(self, processDisplay = False, resultDisplay = True):
        redConceptSum = 0
        blueConceptSum = 0
        countSum = 0
        #依次遍历所有历史数据
        for i in range(len(self.m_dictList) - 1):
            countSum += 1
            predicted_state = {"red":[], "blue":[]}
            current_state = list(self.m_dictList[i].values())[1:]
            next_state = list(self.m_dictList[i + 1].values())[1:]

            #预测下一个状态
            predicted_state = self.predict_nextState(current_state)
            #计算概率输出预测值
            redConcept = 0
            blueConcept = 0

            for num in predicted_state["red"]:
                if num in next_state[0:5]:
                    redConcept += 1
            for num in predicted_state["blue"]:
                if num in next_state[5:]:
                    blueConcept += 1
            redConceptSum += redConcept / 5
            blueConceptSum += blueConcept / 2
            if processDisplay:
                print(f"期号：{self.m_dictList[i + 1]["lotteryDrawNum"]}", "输入列表：", current_state, "实际出数列表：", next_state, "预测数字列表：", predicted_state, "红球概率：", str(redConcept / 5 * 100) + "%", "篮球概率：", str(blueConcept / 2 * 100) + "%")
        if resultDisplay:
            print("红方总概率：", str(redConceptSum / countSum * 100) + "%", "蓝方总概率：", str(blueConceptSum / countSum * 100) + "%")
        return {"red" : redConceptSum / countSum * 100, "blue" : blueConceptSum / countSum * 100}
                

    #获取所有期号
    def GetAllLotteryDrawNum(self):
        LotteryDrawNumList = []
        if len(self.m_dictList) == 0:
            with open(self.filename, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.m_dictList.append(row)
            # 根据lotteryDrawNum对数据进行排序，确保数据的顺序正确
            self.m_dictList = sorted(self.m_dictList, key=lambda x: x["lotteryDrawNum"])
        for num in self.m_dictList:
            LotteryDrawNumList.append(num["lotteryDrawNum"])
        return LotteryDrawNumList

    #获取第一次全部数字都存在的期数
    def GetAllNumberLotteryDrawNum(self):
        dictList = []
        compareRedList = [0 for i in range(36)]
        compareBlueList = [0 for i in range(13)]
        with open(self.filename, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                dictList.append(row)
        
        # 根据lotteryDrawNum对数据进行排序，确保数据的顺序正确
        dictList = sorted(dictList, key=lambda x: x["lotteryDrawNum"])

        for dict in dictList:
            compareRedList[int(dict['red1'])] = 1
            compareRedList[int(dict['red2'])] = 1
            compareRedList[int(dict['red3'])] = 1
            compareRedList[int(dict['red4'])] = 1
            compareRedList[int(dict['red5'])] = 1
            compareBlueList[int(dict['blue1'])] = 1
            compareBlueList[int(dict['blue2'])] = 1

            if self.IsAllNumber(compareRedList, compareBlueList):
                return dict["lotteryDrawNum"]
                

    #判断参数一和参数二是否全部为1
    @staticmethod
    def IsAllNumber(compareRedList, compareBlueList):
        for num in compareRedList[1:]:
            if num == 0:
                return False
        for num in compareBlueList[1:]:
            if num == 0:
                return False
        
        return True
