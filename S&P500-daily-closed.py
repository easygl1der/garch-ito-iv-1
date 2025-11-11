import yfinance as yf
import pandas as pd

# 标普500指数在Yahoo Finance上的代码是 '^GSPC'
symbol = '^GSPC'

# 定义你需要的数据日期范围
start_date = '2003-01-02'
end_date = '2012-12-31' # 或者留空以获取到最近的数据

try:
    # 下载历史数据
    sp500_data = yf.download(symbol, start=start_date, end=end_date)

    # 每日收盘价在 'Close' 列
    daily_close_prices = sp500_data['Close']

    print(f"成功获取 {symbol} 从 {start_date} 到 {end_date} 的每日收盘价数据。")
    print(daily_close_prices.head()) # 打印前5行
    print(daily_close_prices.tail()) # 打印后5行

    # 你可以将数据保存到 CSV 文件
    # daily_close_prices.to_csv('sp500_daily_close_2003_2012.csv')
    # print("数据已保存到 sp500_daily_close_2003_2012.csv")

except Exception as e:
    print(f"获取数据时发生错误: {e}")