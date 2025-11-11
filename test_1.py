import pandas as pd
import numpy as np
import os
from jqdatasdk import get_price, auth

# 登录聚宽数据平台，需要替换为你的用户名和密码
# auth('your_username', 'your_password')

#%%% 获取5分钟收盘价：自定义函数get_price_5m, 沪深300指数及其成份股，保存为'ClosePrice5m.csv',下载到本地硬盘
def get_price_5m(StockList, DateStart, DateEnd):
    Price = pd.DataFrame()
    for i in range(0,len(StockList)):
        ClosePrice=get_price(StockList[i], start_date=DateStart, end_date=DateEnd, frequency='5m',fields='close')
        ClosePrice=ClosePrice.rename(columns={'close':StockList[i]})
        Price=pd.concat([Price,ClosePrice],axis=1) #进行合并
    return Price

DateStart='2010-01-01' #开始日期
DateEnd='2024-12-31' #结束日期 
StockList = ['000300.XSHG']
ClosePrice5m = get_price_5m(StockList, DateStart, DateEnd)
ClosePrice5m.to_csv('ClosePrice5m.csv')
