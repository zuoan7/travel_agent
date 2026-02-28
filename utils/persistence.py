import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class PersistenceService:
    def __init__(self, db_path: str = "data/agent.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 创建对话历史表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    role TEXT,
                    content TEXT,
                    timestamp TEXT
                )
            ''')
            # 创建用户偏好表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    preference_key TEXT,
                    preference_value TEXT,
                    timestamp TEXT
                )
            ''')
            conn.commit()
    
    def save_message(self, user_id: str, role: str, content: str):
        """保存消息到对话历史"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            cursor.execute(
                "INSERT INTO conversation_history (user_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (user_id, role, content, timestamp)
            )
            conn.commit()
    
    def get_conversation_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """获取用户对话历史"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content, timestamp FROM conversation_history WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?",
                (user_id, limit)
            )
            rows = cursor.fetchall()
            return [
                {"role": row[0], "content": row[1], "timestamp": row[2]}
                for row in reversed(rows)
            ]
    
    def save_user_preference(self, user_id: str, key: str, value: str):
        """保存用户偏好"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            # 先检查是否已存在该偏好
            cursor.execute(
                "SELECT id FROM user_preferences WHERE user_id = ? AND preference_key = ?",
                (user_id, key)
            )
            existing = cursor.fetchone()
            if existing:
                # 更新现有偏好
                cursor.execute(
                    "UPDATE user_preferences SET preference_value = ?, timestamp = ? WHERE id = ?",
                    (value, timestamp, existing[0])
                )
            else:
                # 插入新偏好
                cursor.execute(
                    "INSERT INTO user_preferences (user_id, preference_key, preference_value, timestamp) VALUES (?, ?, ?, ?)",
                    (user_id, key, value, timestamp)
                )
            conn.commit()
    
    def get_user_preferences(self, user_id: str) -> Dict[str, str]:
        """获取用户所有偏好"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT preference_key, preference_value FROM user_preferences WHERE user_id = ?",
                (user_id,)
            )
            rows = cursor.fetchall()
            return {row[0]: row[1] for row in rows}
    
    def clear_conversation(self, user_id: str):
        """清除用户对话历史"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM conversation_history WHERE user_id = ?",
                (user_id,)
            )
            conn.commit()


# 单例实例
persistence_service = PersistenceService()