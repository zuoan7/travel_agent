import time
import sqlite3
from datetime import datetime
from typing import Dict, Optional

class MonitoringService:
    def __init__(self, db_path: str = "data/monitoring.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化监控数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 创建工具调用监控表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tool_calls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tool_name TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    duration REAL,
                    success INTEGER,
                    error_message TEXT,
                    timestamp TEXT
                )
            ''')
            # 创建Agent性能监控表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS agent_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    duration REAL,
                    success INTEGER,
                    error_message TEXT,
                    timestamp TEXT
                )
            ''')
            # 创建系统健康状态表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_health (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    component TEXT,
                    status TEXT,
                    message TEXT,
                    timestamp TEXT
                )
            ''')
            conn.commit()
    
    def record_tool_call(self, tool_name: str, start_time: float, end_time: float, success: bool, error_message: Optional[str] = None):
        """记录工具调用信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            duration = end_time - start_time
            cursor.execute(
                "INSERT INTO tool_calls (tool_name, start_time, end_time, duration, success, error_message, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (tool_name, str(start_time), str(end_time), duration, 1 if success else 0, error_message, timestamp)
            )
            conn.commit()
    
    def record_agent_performance(self, query: str, start_time: float, end_time: float, success: bool, error_message: Optional[str] = None):
        """记录Agent性能信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            duration = end_time - start_time
            cursor.execute(
                "INSERT INTO agent_performance (query, start_time, end_time, duration, success, error_message, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (query, str(start_time), str(end_time), duration, 1 if success else 0, error_message, timestamp)
            )
            conn.commit()
    
    def record_system_health(self, component: str, status: str, message: str):
        """记录系统健康状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            cursor.execute(
                "INSERT INTO system_health (component, status, message, timestamp) VALUES (?, ?, ?, ?)",
                (component, status, message, timestamp)
            )
            conn.commit()
    
    def get_tool_stats(self, hours: int = 24) -> Dict:
        """获取工具调用统计信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 计算时间范围
            cutoff_time = datetime.now().timestamp() - (hours * 3600)
            cursor.execute(
                "SELECT tool_name, COUNT(*) as total, SUM(success) as successful, AVG(duration) as avg_duration FROM tool_calls WHERE CAST(start_time AS REAL) > ? GROUP BY tool_name",
                (cutoff_time,)
            )
            rows = cursor.fetchall()
            stats = {}
            for row in rows:
                tool_name, total, successful, avg_duration = row
                stats[tool_name] = {
                    "total": total,
                    "successful": successful,
                    "failed": total - successful,
                    "success_rate": (successful / total) * 100 if total > 0 else 0,
                    "avg_duration": avg_duration or 0
                }
            return stats
    
    def get_agent_stats(self, hours: int = 24) -> Dict:
        """获取Agent性能统计信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 计算时间范围
            cutoff_time = datetime.now().timestamp() - (hours * 3600)
            cursor.execute(
                "SELECT COUNT(*) as total, SUM(success) as successful, AVG(duration) as avg_duration FROM agent_performance WHERE CAST(start_time AS REAL) > ?",
                (cutoff_time,)
            )
            row = cursor.fetchone()
            if row:
                total, successful, avg_duration = row
                return {
                    "total_queries": total,
                    "successful_queries": successful,
                    "failed_queries": total - successful,
                    "success_rate": (successful / total) * 100 if total > 0 else 0,
                    "avg_response_time": avg_duration or 0
                }
            return {
                "total_queries": 0,
                "successful_queries": 0,
                "failed_queries": 0,
                "success_rate": 0,
                "avg_response_time": 0
            }


# 单例实例
monitoring_service = MonitoringService()