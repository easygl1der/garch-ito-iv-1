import requests

# replace the "demo" apikey below with your own key from https://www.alphavantage.co/support/#api-key
# url = 'https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol=IBM&interval=5min&month=2012-01&apikey=YRCGB8URAVB7LEX6'
url = 'https://data.nasdaq.com/api/v3/datatables/AS/SP500/metadata?api_key=zJV59WjsxLEXGdoqk1_B'

r = requests.get(url)
data = r.json()

print(data)

