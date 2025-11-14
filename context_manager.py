"""
对话上下文管理模块
"""
from typing import List, Dict, Optional
from datetime import datetime
import threading
from collections import defaultdict
from config import Config


class ConversationContext:
    """单个会话的上下文管理"""

    def __init__(self, session_id: str, max_length: int = 10, system_prompt: Optional[str] = None):
        """
        初始化会话上下文

        Args:
            session_id: 会话ID
            max_length: 最大保留消息数
            system_prompt: 系统提示词
        """
        self.session_id = session_id
        self.max_length = max_length
        self.system_prompt = system_prompt
        self.messages: List[Dict[str, str]] = []
        self.created_at = datetime.now()
        self.last_active = datetime.now()
        self.metadata: Dict = {}

        # 如果有系统提示词，添加到消息列表
        if system_prompt:
            self.messages.append({
                "role": "system",
                "content": system_prompt
            })

    def add_message(self, role: str, content: str):
        """
        添加消息到上下文

        Args:
            role: 角色 (user/assistant/system)
            content: 消息内容
        """
        self.messages.append({
            "role": role,
            "content": content
        })
        self.last_active = datetime.now()

        # 保持消息数量在限制内（但保留system消息）
        self._trim_messages()

    def _trim_messages(self):
        """裁剪消息，保持在最大长度内"""
        # 分离系统消息和其他消息
        system_messages = [msg for msg in self.messages if msg["role"] == "system"]
        other_messages = [msg for msg in self.messages if msg["role"] != "system"]

        # 如果其他消息超过限制，只保留最新的
        if len(other_messages) > self.max_length:
            other_messages = other_messages[-self.max_length:]

        # 重新组合
        self.messages = system_messages + other_messages

    def get_messages(self) -> List[Dict[str, str]]:
        """获取所有消息"""
        return self.messages.copy()

    def clear(self):
        """清空对话历史（保留系统消息）"""
        system_messages = [msg for msg in self.messages if msg["role"] == "system"]
        self.messages = system_messages
        self.last_active = datetime.now()

    def set_metadata(self, key: str, value):
        """设置元数据"""
        self.metadata[key] = value
        self.last_active = datetime.now()

    def get_metadata(self, key: str, default=None):
        """获取元数据"""
        return self.metadata.get(key, default)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "session_id": self.session_id,
            "messages": self.messages,
            "created_at": self.created_at.isoformat(),
            "last_active": self.last_active.isoformat(),
            "metadata": self.metadata
        }


class ContextManager:
    """全局上下文管理器"""

    def __init__(self, config: Config = None):
        """
        初始化上下文管理器

        Args:
            config: 配置对象
        """
        if config is None:
            config = Config()

        self.config = config
        self.contexts: Dict[str, ConversationContext] = {}
        self.lock = threading.Lock()

    def get_or_create_context(
            self,
            session_id: str,
            system_prompt: Optional[str] = None
    ) -> ConversationContext:
        """
        获取或创建会话上下文

        Args:
            session_id: 会话ID
            system_prompt: 系统提示词

        Returns:
            会话上下文对象
        """
        with self.lock:
            if session_id not in self.contexts:
                self.contexts[session_id] = ConversationContext(
                    session_id=session_id,
                    max_length=self.config.MAX_CONTEXT_LENGTH,
                    system_prompt=system_prompt
                )
            return self.contexts[session_id]

    def get_context(self, session_id: str) -> Optional[ConversationContext]:
        """
        获取会话上下文

        Args:
            session_id: 会话ID

        Returns:
            会话上下文对象，如果不存在返回None
        """
        with self.lock:
            return self.contexts.get(session_id)

    def delete_context(self, session_id: str) -> bool:
        """
        删除会话上下文

        Args:
            session_id: 会话ID

        Returns:
            是否删除成功
        """
        with self.lock:
            if session_id in self.contexts:
                del self.contexts[session_id]
                return True
            return False

    def clear_context(self, session_id: str) -> bool:
        """
        清空会话历史

        Args:
            session_id: 会话ID

        Returns:
            是否清空成功
        """
        context = self.get_context(session_id)
        if context:
            context.clear()
            return True
        return False

    def list_sessions(self) -> List[str]:
        """列出所有会话ID"""
        with self.lock:
            return list(self.contexts.keys())

    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """
        获取会话信息

        Args:
            session_id: 会话ID

        Returns:
            会话信息字典
        """
        context = self.get_context(session_id)
        if context:
            return context.to_dict()
        return None

    def cleanup_inactive_sessions(self, max_inactive_minutes: int = 30):
        """
        清理不活跃的会话

        Args:
            max_inactive_minutes: 最大不活跃时间（分钟）
        """
        with self.lock:
            current_time = datetime.now()
            inactive_sessions = []

            for session_id, context in self.contexts.items():
                inactive_duration = (current_time - context.last_active).total_seconds() / 60
                if inactive_duration > max_inactive_minutes:
                    inactive_sessions.append(session_id)

            for session_id in inactive_sessions:
                del self.contexts[session_id]

            return len(inactive_sessions)
