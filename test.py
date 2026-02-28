import requests

key = "e080601a0183de5cf38367fdd5d40e90"  # 改成你的Key
city = "铁岭"

url = f"https://restapi.amap.com/v3/weather/weatherInfo?key={key}&city={city}"
response = requests.get(url)
data = response.json()

if data['status'] == '1':
    live = data['lives'][0]
    print(f"{live['city']}天气：{live['weather']}，{live['temperature']}℃")
else:
    print(f"错误：{data.get('info')}")