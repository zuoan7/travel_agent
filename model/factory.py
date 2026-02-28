from abc import ABC, abstractmethod
from typing import Optional
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from utils.config_handler import rag_conf
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("DASHSCOPE_API_KEY")

class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        pass


class ChatModelFactory(BaseModelFactory):
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        return ChatTongyi(model=rag_conf["chat_model_name"], dashscope_api_key=API_KEY)


class EmbeddingsFactory(BaseModelFactory):
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        return DashScopeEmbeddings(model=rag_conf["embedding_model_name"], dashscope_api_key=API_KEY)


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingsFactory().generator()
if __name__ == '__main__':
    # 1. 创建消息
    from langchain_core.messages import HumanMessage

    messages = [
        HumanMessage(content="你好，请简单介绍一下你自己")
    ]

    # 2. 调用模型（使用 invoke 方法）
    response = chat_model.invoke(messages)

    # 3. 输出结果
    print("\n" + "=" * 50)
    print("模型回复：")
    print(response.content)
