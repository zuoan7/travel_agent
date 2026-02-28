import os
from utils.logger_handler import logger
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path

rag = RagSummarizeService()
rag.vector_store.load_document()

@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:
    return rag.rag_summarize(query)

@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str, date: str) -> str:
    return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"

@tool(description="获取票价信息")
def get_tickets(city: str, date: str) -> str:
    return f"{city}的高铁票价格是600"

@tool(description="获取酒店信息")
def get_hotel(city: str, date: str) -> str:
    return f"{city}的酒店有全季、如家、橘子"