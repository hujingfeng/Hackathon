"""
配置管理模块
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """应用配置类"""

    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))

    # 大模型配置
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai')  # openai, anthropic, custom
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')

    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
    ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-sonnet-20240229')

    # 自定义API配置
    CUSTOM_API_URL = os.getenv('CUSTOM_API_URL', '')
    CUSTOM_API_KEY = os.getenv('CUSTOM_API_KEY', '')
    CUSTOM_MODEL = os.getenv('CUSTOM_MODEL', '')

    # 对话上下文配置
    MAX_CONTEXT_LENGTH = int(os.getenv('MAX_CONTEXT_LENGTH', 10))  # 最大保留消息数
    MAX_TOKENS = int(os.getenv('MAX_TOKENS', 2000))
    TEMPERATURE = float(os.getenv('TEMPERATURE', 0.7))

    # 弹幕筛选配置
    DANMAKU_FILTER_ENABLED = os.getenv('DANMAKU_FILTER_ENABLED', 'True').lower() == 'true'
    DANMAKU_MIN_LENGTH = int(os.getenv('DANMAKU_MIN_LENGTH', 2))
    DANMAKU_MAX_LENGTH = int(os.getenv('DANMAKU_MAX_LENGTH', 100))
    DANMAKU_FORBIDDEN_WORDS = os.getenv('DANMAKU_FORBIDDEN_WORDS', '').split(',')
