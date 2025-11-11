from polygon import RESTClient
import json

client = RESTClient("S_nhME1JibHQ_8XEG6l_ogjSDc7r1Eju")

aggs = []
for a in client.list_aggs(
    "AAPL",
    5,
    "minute",
    "2025-01-01",
    "2025-04-23",
    adjusted="true",
    sort="asc",
    limit=50000,
):
    aggs.append(a)

print(aggs)
