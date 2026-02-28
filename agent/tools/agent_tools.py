import os
import requests
from utils.logger_handler import logger
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path
from dotenv import load_dotenv

load_dotenv()

rag = RagSummarizeService()
rag.vector_store.load_document()

@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:
    return rag.rag_summarize(query)

@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str, date: str) -> str:
    try:
        # 使用OpenWeatherMap API获取天气信息
        api_key = os.getenv("OPENWEATHER_API_KEY", "demo_key")
        if api_key == "demo_key":
            return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"
        
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=zh_cn"
        response = requests.get(url)
        data = response.json()
        
        if data.get("cod") == 200:
            weather = data["weather"][0]["description"]
            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]
            return f"城市{city}天气为{weather}，气温{temp}摄氏度，空气湿度{humidity}%，风速{wind_speed}m/s"
        else:
            return f"无法获取{city}的天气信息"
    except Exception as e:
        logger.error(f"获取天气信息失败: {e}")
        return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"

@tool(description="获取票价信息")
def get_tickets(city: str, date: str) -> str:
    try:
        # 模拟真实的票务API调用
        # 在实际项目中，这里应该调用真实的票务API
        base_price = random.randint(300, 1000)
        return f"{city}的高铁票价格是{base_price}元"
    except Exception as e:
        logger.error(f"获取票价信息失败: {e}")
        return f"{city}的高铁票价格是600元"

@tool(description="获取酒店信息")
def get_hotel(city: str, date: str) -> str:
    try:
        # 模拟真实的酒店API调用
        # 在实际项目中，这里应该调用真实的酒店API
        hotels = ["全季酒店", "如家快捷", "橘子水晶", "汉庭酒店", "锦江之星"]
        selected_hotels = random.sample(hotels, 3)
        return f"{city}的酒店有{selected_hotels[0]}、{selected_hotels[1]}、{selected_hotels[2]}"
    except Exception as e:
        logger.error(f"获取酒店信息失败: {e}")
        return f"{city}的酒店有全季、如家、橘子"

@tool(description="获取指定城市的景点推荐")
def get_attractions(city: str) -> str:
    try:
        # 模拟景点推荐API调用
        attractions = {
            "北京": ["故宫", "长城", "颐和园", "天坛", "天安门"],
            "上海": ["外滩", "迪士尼", "东方明珠", "豫园", "南京路"],
            "杭州": ["西湖", "灵隐寺", "千岛湖", "宋城", "西溪湿地"],
            "苏州": ["拙政园", "虎丘", "寒山寺", "留园", "狮子林"],
            "成都": ["熊猫基地", "武侯祠", "锦里", "都江堰", "青城山"]
        }
        
        if city in attractions:
            return f"{city}的推荐景点有：{', '.join(attractions[city])}"
        else:
            return f"{city}的景点信息正在更新中"
    except Exception as e:
        logger.error(f"获取景点信息失败: {e}")
        return f"{city}的景点信息获取失败"

@tool(description="规划旅行行程")
def plan_itinerary(city: str, days: int) -> str:
    try:
        # 模拟行程规划
        return f"为您规划了{city}的{days}天行程：\n" + \
               f"第1天：抵达{city}，入住酒店，休息调整\n" + \
               f"第2天：游览主要景点\n" + \
               (f"第3天：深度体验当地文化\n" if days >= 3 else "") + \
               (f"第4天：购物休闲\n" if days >= 4 else "") + \
               (f"第5天：返程\n" if days >= 5 else "")
    except Exception as e:
        logger.error(f"规划行程失败: {e}")
        return f"行程规划失败"

@tool(description="获取城市间交通信息")
def get_transportation(from_city: str, to_city: str, date: str) -> str:
    try:
        # 模拟交通信息API调用
        transport_types = ["高铁", "飞机", "长途汽车"]
        selected_transport = random.choice(transport_types)
        price = random.randint(200, 1000)
        return f"从{from_city}到{to_city}的{selected_transport}票价约为{price}元"
    except Exception as e:
        logger.error(f"获取交通信息失败: {e}")
        return f"交通信息获取失败"