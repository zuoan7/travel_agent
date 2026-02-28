#!/usr/bin/env python3
"""
旅行Agent演示案例
展示Agent的主要功能和使用场景
"""
from agent.react_agent import ReactAgent

def demo_basic_query():
    """测试基本查询功能"""
    print("===== 基本查询功能演示 =====")
    agent = ReactAgent(user_id="demo_user")
    
    queries = [
        "北京的天气如何？",
        "上海有哪些好玩的景点？",
        "从北京到上海的交通方式有哪些？"
    ]
    
    for query in queries:
        print(f"\n用户：{query}")
        print("Agent：", end="", flush=True)
        try:
            for chunk in agent.execute_stream(query):
                print(chunk, end="", flush=True)
        except Exception as e:
            print(f"\n【出错了】{e}")
        print()

def demo_itinerary_planning():
    """测试行程规划功能"""
    print("\n===== 行程规划功能演示 =====")
    agent = ReactAgent(user_id="demo_user")
    
    query = "帮我规划一个3天的杭州旅行行程"
    print(f"用户：{query}")
    print("Agent：", end="", flush=True)
    try:
        for chunk in agent.execute_stream(query):
            print(chunk, end="", flush=True)
    except Exception as e:
        print(f"\n【出错了】{e}")
    print()

def demo_multi_tool_use():
    """测试多工具使用功能"""
    print("\n===== 多工具使用功能演示 =====")
    agent = ReactAgent(user_id="demo_user")
    
    query = "我计划3月1日去苏州旅游，需要了解天气、景点和酒店信息"
    print(f"用户：{query}")
    print("Agent：", end="", flush=True)
    try:
        for chunk in agent.execute_stream(query):
            print(chunk, end="", flush=True)
    except Exception as e:
        print(f"\n【出错了】{e}")
    print()

def demo_conversation():
    """测试多轮对话功能"""
    print("\n===== 多轮对话功能演示 =====")
    agent = ReactAgent(user_id="demo_user")
    
    queries = [
        "我想去成都旅游",
        "那里有什么好玩的？",
        "帮我规划一个2天的行程",
        "天气怎么样？"
    ]
    
    for query in queries:
        print(f"\n用户：{query}")
        print("Agent：", end="", flush=True)
        try:
            for chunk in agent.execute_stream(query):
                print(chunk, end="", flush=True)
        except Exception as e:
            print(f"\n【出错了】{e}")
        print()

if __name__ == "__main__":
    print("旅行Agent功能演示")
    print("=" * 50)
    
    # 运行各个演示场景
    demo_basic_query()
    demo_itinerary_planning()
    demo_multi_tool_use()
    demo_conversation()
    
    print("\n演示完成！")
    print("=" * 50)