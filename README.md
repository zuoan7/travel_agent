# 旅行Agent项目

一个基于大模型的智能旅行规划Agent，用于帮助用户规划旅行行程、查询天气、票务和酒店信息等。

## 项目结构

```
├── agent/                # Agent核心代码
│   ├── tools/            # 工具定义
│   │   ├── agent_tools.py  # 工具实现
│   │   └── middleware.py   # 中间件
│   └── react_agent.py    # Agent主类
├── config/               # 配置文件
├── data/                 # 数据文件
├── logs/                 # 日志文件
├── model/                # 模型相关
├── prompts/              # 提示词模板
├── rag/                  # RAG相关
├── utils/                # 工具类
│   ├── persistence.py    # 持久化存储
│   ├── monitoring.py     # 监控系统
│   └── logger_handler.py # 日志处理
├── test_agent.py         # 测试文件
└── pyproject.toml        # 项目配置
```

## 功能特性

- **智能旅行规划**：根据用户需求定制个性化旅行计划
- **多工具集成**：天气查询、票务查询、酒店查询、景点推荐、行程规划、交通信息
- **RAG能力**：从知识库中检索相关信息
- **持久化存储**：保存对话历史和用户偏好
- **监控系统**：监控工具调用和Agent性能
- **流式输出**：实时返回Agent回答

## 快速开始

### 环境要求

- Python 3.10+
- 依赖包：
  - langchain
  - langchain-classic
  - requests
  - sqlite3
  - python-dotenv

### 安装

1. 克隆项目
2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
3. 配置环境变量：
   - 创建 `.env` 文件
   - 添加以下内容：
     ```
     DASHSCOPE_API_KEY=your_dashscope_api_key
     OPENWEATHER_API_KEY=your_openweather_api_key
     ```

### 运行

```bash
python agent/react_agent.py
```

## 工具说明

1. **rag_summarize**：从向量存储中检索参考资料
2. **get_weather**：获取指定城市的天气
3. **get_tickets**：获取票价信息
4. **get_hotel**：获取酒店信息
5. **get_attractions**：获取指定城市的景点推荐
6. **plan_itinerary**：规划旅行行程
7. **get_transportation**：获取城市间交通信息

## 测试

运行测试：

```bash
python test_agent.py
```

## 监控

监控系统会记录：
- 工具调用次数、成功率、响应时间
- Agent查询次数、成功率、响应时间
- 系统健康状态

## 扩展建议

1. 添加更多真实API集成
2. 增强RAG能力，添加更多旅行相关知识库
3. 实现用户认证系统
4. 添加前端界面
5. 部署到云服务器

## 技术栈

- **后端**：Python
- **大模型**：通义千问（DashScope）
- **向量存储**：ChromaDB
- **存储**：SQLite
- **工具集成**：LangChain

## 贡献

欢迎贡献代码和建议！

## 许可证

MIT License