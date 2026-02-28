import unittest
from agent.react_agent import ReactAgent
from utils.persistence import persistence_service
from utils.monitoring import monitoring_service

class TestTravelAgent(unittest.TestCase):
    def setUp(self):
        """设置测试环境"""
        self.user_id = "test_user_123"
        self.agent = ReactAgent(user_id=self.user_id)
    
    def test_agent_initialization(self):
        """测试Agent初始化"""
        self.assertIsNotNone(self.agent)
        self.assertEqual(self.agent.user_id, self.user_id)
    
    def test_weather_tool(self):
        """测试天气工具"""
        # 由于我们使用了模拟数据，这里只是测试工具是否能正常调用
        # 实际项目中应该测试真实API调用
        from agent.tools.agent_tools import get_weather
        result = get_weather(city="北京", date="2026-03-01")
        self.assertIsInstance(result, str)
        self.assertIn("北京", result)
    
    def test_tickets_tool(self):
        """测试票务工具"""
        from agent.tools.agent_tools import get_tickets
        result = get_tickets(city="上海", date="2026-03-01")
        self.assertIsInstance(result, str)
        self.assertIn("上海", result)
    
    def test_hotel_tool(self):
        """测试酒店工具"""
        from agent.tools.agent_tools import get_hotel
        result = get_hotel(city="杭州", date="2026-03-01")
        self.assertIsInstance(result, str)
        self.assertIn("杭州", result)
    
    def test_attractions_tool(self):
        """测试景点推荐工具"""
        from agent.tools.agent_tools import get_attractions
        result = get_attractions(city="苏州")
        self.assertIsInstance(result, str)
        self.assertIn("苏州", result)
    
    def test_itinerary_tool(self):
        """测试行程规划工具"""
        from agent.tools.agent_tools import plan_itinerary
        result = plan_itinerary(city="成都", days=3)
        self.assertIsInstance(result, str)
        self.assertIn("成都", result)
        self.assertIn("3天", result)
    
    def test_transportation_tool(self):
        """测试交通信息工具"""
        from agent.tools.agent_tools import get_transportation
        result = get_transportation(from_city="北京", to_city="上海", date="2026-03-01")
        self.assertIsInstance(result, str)
        self.assertIn("北京", result)
        self.assertIn("上海", result)
    
    def test_persistence(self):
        """测试持久化存储"""
        # 保存测试消息
        test_query = "测试持久化存储"
        test_response = "这是测试响应"
        
        persistence_service.save_message(self.user_id, "user", test_query)
        persistence_service.save_message(self.user_id, "assistant", test_response)
        
        # 获取对话历史
        history = persistence_service.get_conversation_history(self.user_id)
        self.assertGreater(len(history), 0)
        
        # 测试用户偏好
        persistence_service.save_user_preference(self.user_id, "favorite_city", "杭州")
        preferences = persistence_service.get_user_preferences(self.user_id)
        self.assertEqual(preferences.get("favorite_city"), "杭州")
    
    def test_monitoring(self):
        """测试监控系统"""
        # 测试获取统计信息
        tool_stats = monitoring_service.get_tool_stats(hours=24)
        self.assertIsInstance(tool_stats, dict)
        
        agent_stats = monitoring_service.get_agent_stats(hours=24)
        self.assertIsInstance(agent_stats, dict)
        self.assertIn("total_queries", agent_stats)
        self.assertIn("success_rate", agent_stats)

if __name__ == '__main__':
    unittest.main()