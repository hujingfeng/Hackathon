"""
大模型客户端封装，支持多个LLM提供商
"""
from typing import Iterator, List, Dict, Any
import requests
from config import Config


class LLMClient:
    """大模型客户端基类"""

    def __init__(self, config: Config):
        self.config = config

    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> Any:
        """
        发送聊天请求

        Args:
            messages: 消息列表，格式为 [{"role": "user/assistant", "content": "..."}]
            stream: 是否使用流式输出

        Returns:
            流式输出时返回生成器，否则返回完整响应
        """
        raise NotImplementedError

    def _create_messages_payload(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """创建消息payload"""
        return messages


class OpenAIClient(LLMClient):
    """OpenAI客户端"""

    def __init__(self, config: Config):
        super().__init__(config)
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=config.OPENAI_API_KEY,
                base_url=config.OPENAI_BASE_URL
            )
        except ImportError:
            raise ImportError("请安装openai库: pip install openai")

    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> Any:
        """OpenAI聊天接口"""
        response = self.client.chat.completions.create(
            model=self.config.OPENAI_MODEL,
            messages=messages,
            temperature=self.config.TEMPERATURE,
            max_tokens=self.config.MAX_TOKENS,
            stream=stream
        )

        if stream:
            return self._stream_response(response)
        else:
            return response.choices[0].message.content

    def _stream_response(self, response) -> Iterator[str]:
        """处理流式响应"""
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content


class AnthropicClient(LLMClient):
    """Anthropic Claude客户端"""

    def __init__(self, config: Config):
        super().__init__(config)
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
        except ImportError:
            raise ImportError("请安装anthropic库: pip install anthropic")

    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> Any:
        """Anthropic聊天接口"""
        # 提取系统消息
        system_message = ""
        chat_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                chat_messages.append(msg)

        kwargs = {
            "model": self.config.ANTHROPIC_MODEL,
            "max_tokens": self.config.MAX_TOKENS,
            "temperature": self.config.TEMPERATURE,
            "messages": chat_messages,
        }

        if system_message:
            kwargs["system"] = system_message

        if stream:
            kwargs["stream"] = True
            response = self.client.messages.create(**kwargs)
            return self._stream_response(response)
        else:
            response = self.client.messages.create(**kwargs)
            return response.content[0].text

    def _stream_response(self, response) -> Iterator[str]:
        """处理流式响应"""
        for event in response:
            if event.type == "content_block_delta":
                if hasattr(event.delta, 'text'):
                    yield event.delta.text


class CustomAPIClient(LLMClient):
    """自定义API客户端"""

    def __init__(self, config: Config):
        super().__init__(config)
        self.api_url = config.CUSTOM_API_URL
        self.api_key = config.CUSTOM_API_KEY
        self.model = config.CUSTOM_MODEL

    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> Any:
        """自定义API聊天接口"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.config.TEMPERATURE,
            "max_tokens": self.config.MAX_TOKENS,
            "stream": stream
        }

        response = requests.post(
            self.api_url,
            json=payload,
            headers=headers,
            stream=stream
        )

        if stream:
            return self._stream_response(response)
        else:
            return response.json()["choices"][0]["message"]["content"]

    def _stream_response(self, response) -> Iterator[str]:
        """处理流式响应"""
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data_str = line_str[6:]
                    if data_str == '[DONE]':
                        break
                    try:
                        import json
                        data = json.loads(data_str)
                        if 'choices' in data and len(data['choices']) > 0:
                            delta = data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                yield delta['content']
                    except json.JSONDecodeError:
                        continue


def get_llm_client(config: Config = None) -> LLMClient:
    """
    获取LLM客户端实例

    Args:
        config: 配置对象，如果为None则使用默认配置

    Returns:
        LLM客户端实例
    """
    if config is None:
        config = Config()

    provider = config.LLM_PROVIDER.lower()

    if provider == 'openai':
        return OpenAIClient(config)
    elif provider == 'anthropic':
        return AnthropicClient(config)
    elif provider == 'custom':
        return CustomAPIClient(config)
    else:
        raise ValueError(f"不支持的LLM提供商: {provider}")
