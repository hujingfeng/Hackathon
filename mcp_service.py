"""
弹幕筛选MCP (Model Context Protocol) 服务
用于处理和筛选直播弹幕，为大模型提供清洗后的上下文
"""
import re
from typing import List, Dict, Optional, Any
from datetime import datetime
from config import Config


class DanmakuFilter:
    """弹幕筛选器"""

    def __init__(self, config: Config = None):
        """
        初始化弹幕筛选器

        Args:
            config: 配置对象
        """
        if config is None:
            config = Config()

        self.config = config
        self.min_length = config.DANMAKU_MIN_LENGTH
        self.max_length = config.DANMAKU_MAX_LENGTH
        self.forbidden_words = [word.strip() for word in config.DANMAKU_FORBIDDEN_WORDS if word.strip()]

        # 编译违禁词正则表达式
        self.forbidden_pattern = None
        if self.forbidden_words:
            pattern = '|'.join(re.escape(word) for word in self.forbidden_words)
            self.forbidden_pattern = re.compile(pattern, re.IGNORECASE)

    def filter_single(self, danmaku: str) -> Optional[str]:
        """
        筛选单条弹幕

        Args:
            danmaku: 弹幕内容

        Returns:
            筛选后的弹幕，如果不通过返回None
        """
        if not danmaku or not isinstance(danmaku, str):
            return None

        # 去除首尾空格
        danmaku = danmaku.strip()

        # 长度检查
        if len(danmaku) < self.min_length or len(danmaku) > self.max_length:
            return None

        # 违禁词检查
        if self.forbidden_pattern and self.forbidden_pattern.search(danmaku):
            return None

        # 去除重复字符（例如：哈哈哈哈哈 -> 哈哈哈）
        danmaku = self._remove_excessive_repetition(danmaku)

        return danmaku

    def filter_batch(self, danmakus: List[str]) -> List[str]:
        """
        批量筛选弹幕

        Args:
            danmakus: 弹幕列表

        Returns:
            筛选后的弹幕列表
        """
        filtered = []
        for danmaku in danmakus:
            result = self.filter_single(danmaku)
            if result:
                filtered.append(result)
        return filtered

    def _remove_excessive_repetition(self, text: str, max_repeat: int = 3) -> str:
        """
        去除过度重复的字符

        Args:
            text: 输入文本
            max_repeat: 最大重复次数

        Returns:
            处理后的文本
        """
        if not text:
            return text

        result = []
        prev_char = None
        repeat_count = 0

        for char in text:
            if char == prev_char:
                repeat_count += 1
                if repeat_count < max_repeat:
                    result.append(char)
            else:
                result.append(char)
                prev_char = char
                repeat_count = 0

        return ''.join(result)


class DanmakuProcessor:
    """弹幕处理器"""

    def __init__(self, config: Config = None):
        """
        初始化弹幕处理器

        Args:
            config: 配置对象
        """
        self.config = config if config else Config()
        self.filter = DanmakuFilter(self.config)
        self.danmaku_cache = []
        self.max_cache_size = 100

    def process_danmaku(self, danmaku_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        处理单条弹幕数据

        Args:
            danmaku_data: 弹幕数据，格式：
                {
                    "content": "弹幕内容",
                    "user": "用户名",
                    "timestamp": "时间戳",
                    "extra": {...}  # 其他额外信息
                }

        Returns:
            处理后的弹幕数据，如果不通过返回None
        """
        if not danmaku_data or "content" not in danmaku_data:
            return None

        # 筛选弹幕内容
        filtered_content = self.filter.filter_single(danmaku_data["content"])

        if not filtered_content:
            return None

        # 构建处理后的数据
        processed = {
            "content": filtered_content,
            "user": danmaku_data.get("user", "匿名"),
            "timestamp": danmaku_data.get("timestamp", datetime.now().isoformat()),
            "extra": danmaku_data.get("extra", {})
        }

        # 添加到缓存
        self._add_to_cache(processed)

        return processed

    def process_batch(self, danmaku_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量处理弹幕

        Args:
            danmaku_list: 弹幕数据列表

        Returns:
            处理后的弹幕列表
        """
        processed_list = []
        for danmaku_data in danmaku_list:
            processed = self.process_danmaku(danmaku_data)
            if processed:
                processed_list.append(processed)
        return processed_list

    def _add_to_cache(self, danmaku: Dict[str, Any]):
        """添加弹幕到缓存"""
        self.danmaku_cache.append(danmaku)
        if len(self.danmaku_cache) > self.max_cache_size:
            self.danmaku_cache.pop(0)

    def get_cached_danmakus(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        获取缓存的弹幕

        Args:
            limit: 获取数量限制

        Returns:
            弹幕列表
        """
        if limit:
            return self.danmaku_cache[-limit:]
        return self.danmaku_cache.copy()

    def clear_cache(self):
        """清空缓存"""
        self.danmaku_cache.clear()

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息

        Returns:
            统计信息字典
        """
        return {
            "total_cached": len(self.danmaku_cache),
            "cache_size": self.max_cache_size,
            "filter_config": {
                "min_length": self.filter.min_length,
                "max_length": self.filter.max_length,
                "forbidden_words_count": len(self.filter.forbidden_words)
            }
        }


class DanmakuMCPService:
    """弹幕MCP服务 - 为大模型提供弹幕上下文"""

    def __init__(self, config: Config = None):
        """
        初始化MCP服务

        Args:
            config: 配置对象
        """
        self.processor = DanmakuProcessor(config)

    def add_danmaku(self, danmaku_data: Dict[str, Any]) -> bool:
        """
        添加弹幕

        Args:
            danmaku_data: 弹幕数据

        Returns:
            是否添加成功
        """
        result = self.processor.process_danmaku(danmaku_data)
        return result is not None

    def add_danmakus_batch(self, danmaku_list: List[Dict[str, Any]]) -> int:
        """
        批量添加弹幕

        Args:
            danmaku_list: 弹幕数据列表

        Returns:
            成功添加的数量
        """
        processed = self.processor.process_batch(danmaku_list)
        return len(processed)

    def get_context_for_llm(self, limit: int = 20) -> str:
        """
        获取用于LLM的上下文文本

        Args:
            limit: 获取的弹幕数量

        Returns:
            格式化的上下文文本
        """
        danmakus = self.processor.get_cached_danmakus(limit)

        if not danmakus:
            return "当前没有弹幕数据。"

        # 格式化弹幕为文本
        lines = ["最近的弹幕内容："]
        for i, danmaku in enumerate(danmakus, 1):
            user = danmaku.get("user", "匿名")
            content = danmaku.get("content", "")
            lines.append(f"{i}. [{user}]: {content}")

        return "\n".join(lines)

    def get_danmaku_summary(self, limit: int = 50) -> Dict[str, Any]:
        """
        获取弹幕摘要

        Args:
            limit: 分析的弹幕数量

        Returns:
            摘要信息
        """
        danmakus = self.processor.get_cached_danmakus(limit)

        if not danmakus:
            return {
                "total": 0,
                "users": [],
                "keywords": [],
                "summary": "暂无弹幕"
            }

        # 统计用户
        users = {}
        all_content = []

        for danmaku in danmakus:
            user = danmaku.get("user", "匿名")
            users[user] = users.get(user, 0) + 1
            all_content.append(danmaku.get("content", ""))

        # 找出高频词（简单实现）
        words = {}
        for content in all_content:
            for char in content:
                if len(char.strip()) > 0 and not char.isdigit():
                    words[char] = words.get(char, 0) + 1

        # 排序获取top关键词
        top_words = sorted(words.items(), key=lambda x: x[1], reverse=True)[:10]

        return {
            "total": len(danmakus),
            "users": [{"user": k, "count": v} for k, v in sorted(users.items(), key=lambda x: x[1], reverse=True)[:10]],
            "keywords": [{"word": k, "count": v} for k, v in top_words],
            "summary": f"共 {len(danmakus)} 条弹幕，来自 {len(users)} 位用户"
        }

    def clear(self):
        """清空所有数据"""
        self.processor.clear_cache()

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.processor.get_statistics()
