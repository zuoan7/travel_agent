from langchain.agents import create_agent
from langchain_classic.memory import ConversationBufferMemory
import time

from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import rag_summarize, get_weather, get_tickets, get_hotel, get_attractions, plan_itinerary, get_transportation
from agent.tools.middleware import monitor_tool, log_before_model
from utils.persistence import persistence_service
from utils.monitoring import monitoring_service


class ReactAgent:
    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        # 初始化短期记忆组件
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",  # 对应提示词中的{chat_history}变量
            return_messages=True,  # 返回消息对象
            output_key="output"  # 匹配Agent输出的key
        )

        # 初始化Agent（向量库已在工具定义阶段加载一次）
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=[rag_summarize, get_weather, get_tickets, get_hotel, get_attractions, plan_itinerary, get_transportation],
            middleware=[monitor_tool, log_before_model],
        )

    def execute_stream(self, query: str):
        start_time = time.time()
        # 保存用户查询到持久化存储
        persistence_service.save_message(self.user_id, "user", query)
        
        # 加载历史对话并格式化为消息列表
        chat_history = self.memory.load_memory_variables({})["chat_history"]
        history_messages = []
        for msg in chat_history:
            # 核心修复：用type属性判断（HumanMessage/AIMessage的原生属性）
            # HumanMessage.type = "human"，AIMessage.type = "ai"
            history_messages.append({
                "role": "user" if msg.type == "human" else "assistant",
                "content": msg.content
            })

        # 构造输入：历史对话 + 本次用户查询
        input_dict = {
            "messages": [
                *history_messages,
                {"role": "user", "content": query},
            ]
        }

        # 临时存储完整回答（用于更新记忆）
        full_response = ""
        success = True
        error_message = None
        try:
            # 流式调用Agent（用最初的values模式，保证能输出）
            for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
                latest_message = chunk["messages"][-1]
                # 只要有内容就输出（不做任何过滤，保证能运行）
                if latest_message.content:
                    chunk_content = latest_message.content.strip() + "\n"
                    full_response += chunk_content
                    yield chunk_content
        except Exception as e:
            success = False
            error_message = str(e)
            raise
        finally:
            end_time = time.time()
            # 记录Agent性能监控信息
            monitoring_service.record_agent_performance(query, start_time, end_time, success, error_message)

        # 更新记忆（保存本次问答）
        self.memory.save_context(
            inputs={"input": query},
            outputs={"output": full_response.strip()}
        )
        
        # 保存Agent回答到持久化存储
        persistence_service.save_message(self.user_id, "assistant", full_response.strip())


if __name__ == '__main__':
    # 初始化Agent（仅一次，记忆保存在内存中）
    user_id = "test_user"
    agent = ReactAgent(user_id=user_id)
    print("===== 旅行Agent多轮对话测试（输入'exit'退出）=====")

    # 多轮对话循环
    while True:
        user_query = input("\n请输入您的查询：").strip()
        # 退出条件
        if user_query.lower() in ["exit", "退出", "q"]:
            print("Agent：再见！")
            break
        # 空输入处理
        if not user_query:
            print("Agent：请输入有效的问题哦～")
            continue

        # 调用Agent并流式输出
        print("Agent：", end="", flush=True)
        try:
            # 加异常捕获，避免单轮报错导致程序崩溃
            for chunk in agent.execute_stream(user_query):
                print(chunk, end="", flush=True)
        except Exception as e:
            print(f"\n【出错了】{e}")
        # 每轮回答结束后换行
        print()