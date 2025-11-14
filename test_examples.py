"""
测试示例脚本
演示如何使用 LLM Agent 服务端的各种功能
"""
import requests
import json
import time
from typing import Optional


class LLMAgentClient:
    """LLM Agent 客户端"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url.rstrip('/')

    def health_check(self):
        """健康检查"""
        response = requests.get(f"{self.base_url}/health")
        return response.json()

    def chat(self, message: str, session_id: Optional[str] = None,
             system_prompt: Optional[str] = None,
             include_danmaku: bool = False,
             danmaku_limit: int = 20):
        """发送对话（非流式）"""
        payload = {"message": message}

        if session_id:
            payload["session_id"] = session_id
        if system_prompt:
            payload["system_prompt"] = system_prompt
        if include_danmaku:
            payload["include_danmaku"] = include_danmaku
            payload["danmaku_limit"] = danmaku_limit

        response = requests.post(f"{self.base_url}/chat", json=payload)
        return response.json()

    def chat_stream(self, message: str, session_id: Optional[str] = None,
                    system_prompt: Optional[str] = None,
                    include_danmaku: bool = False,
                    danmaku_limit: int = 20):
        """发送对话（流式）"""
        payload = {"message": message}

        if session_id:
            payload["session_id"] = session_id
        if system_prompt:
            payload["system_prompt"] = system_prompt
        if include_danmaku:
            payload["include_danmaku"] = include_danmaku
            payload["danmaku_limit"] = danmaku_limit

        response = requests.post(
            f"{self.base_url}/chat/stream",
            json=payload,
            stream=True
        )

        session_id = None
        full_content = []

        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data = json.loads(line_str[6:])

                    if data['type'] == 'session':
                        session_id = data['session_id']
                    elif data['type'] == 'content':
                        content = data['content']
                        full_content.append(content)
                        print(content, end='', flush=True)
                    elif data['type'] == 'done':
                        print()  # 换行
                        break
                    elif data['type'] == 'error':
                        print(f"\n错误: {data['error']}")
                        break

        return {
            "session_id": session_id,
            "content": "".join(full_content)
        }

    def add_danmaku(self, content: str, user: str = "匿名"):
        """添加弹幕"""
        payload = {
            "content": content,
            "user": user
        }
        response = requests.post(f"{self.base_url}/danmaku", json=payload)
        return response.json()

    def add_danmakus_batch(self, danmakus: list):
        """批量添加弹幕"""
        payload = {"danmakus": danmakus}
        response = requests.post(f"{self.base_url}/danmaku/batch", json=payload)
        return response.json()

    def get_danmaku_context(self, limit: int = 20):
        """获取弹幕上下文"""
        response = requests.get(f"{self.base_url}/danmaku/context?limit={limit}")
        return response.json()

    def get_danmaku_summary(self, limit: int = 50):
        """获取弹幕摘要"""
        response = requests.get(f"{self.base_url}/danmaku/summary?limit={limit}")
        return response.json()

    def get_context(self, session_id: str):
        """获取会话上下文"""
        response = requests.get(f"{self.base_url}/context/{session_id}")
        return response.json()

    def clear_context(self, session_id: str):
        """清空会话历史"""
        response = requests.post(f"{self.base_url}/context/{session_id}/clear")
        return response.json()

    def delete_context(self, session_id: str):
        """删除会话"""
        response = requests.delete(f"{self.base_url}/context/{session_id}")
        return response.json()


def demo_basic_chat():
    """示例1: 基础对话"""
    print("=" * 50)
    print("示例1: 基础对话")
    print("=" * 50)

    client = LLMAgentClient()

    # 健康检查
    print("\n1. 健康检查:")
    health = client.health_check()
    print(json.dumps(health, indent=2, ensure_ascii=False))

    # 发送对话
    print("\n2. 发送对话:")
    response = client.chat("你好，请用一句话介绍你自己")
    print(f"回复: {response['response']}")
    print(f"会话ID: {response['session_id']}")


def demo_stream_chat():
    """示例2: 流式对话"""
    print("\n" + "=" * 50)
    print("示例2: 流式对话")
    print("=" * 50)

    client = LLMAgentClient()

    print("\n发送流式对话:")
    result = client.chat_stream("用3句话讲一个关于AI的故事")
    print(f"\n会话ID: {result['session_id']}")


def demo_context_management():
    """示例3: 上下文管理"""
    print("\n" + "=" * 50)
    print("示例3: 上下文管理")
    print("=" * 50)

    client = LLMAgentClient()

    # 创建一个会话
    print("\n1. 第一轮对话:")
    response1 = client.chat("我叫小明", session_id="context-demo")
    print(f"回复: {response1['response']}")

    # 使用上下文继续对话
    print("\n2. 第二轮对��（使用上下文）:")
    response2 = client.chat("我叫什么名字？", session_id="context-demo")
    print(f"回复: {response2['response']}")

    # 查看上下文
    print("\n3. 查看会话上下文:")
    context = client.get_context("context-demo")
    print(f"消息数量: {len(context['messages'])}")

    # 清空上下文
    print("\n4. 清空会话历史")
    client.clear_context("context-demo")
    print("���清空")


def demo_danmaku_filter():
    """示例4: 弹幕筛选"""
    print("\n" + "=" * 50)
    print("示例4: 弹幕筛选")
    print("=" * 50)

    client = LLMAgentClient()

    # 添加弹幕
    print("\n1. 添加弹幕:")
    danmakus = [
        {"content": "主播666", "user": "观众A"},
        {"content": "这个功能太棒了！", "user": "观众B"},
        {"content": "讲得很清楚", "user": "观众C"},
        {"content": "学到了", "user": "观众D"},
        {"content": "666666666", "user": "观众E"},
    ]

    result = client.add_danmakus_batch(danmakus)
    print(f"成功添加: {result['count']}/{result['total']} 条弹幕")

    # 获取弹幕摘要
    print("\n2. 弹幕摘要:")
    summary = client.get_danmaku_summary()
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    # 获取弹幕上下文
    print("\n3. 弹幕上下文:")
    context = client.get_danmaku_context(limit=10)
    print(context['context'])


def demo_danmaku_with_llm():
    """示例5: 结合弹幕和LLM"""
    print("\n" + "=" * 50)
    print("示例5: 结合弹幕和LLM")
    print("=" * 50)

    client = LLMAgentClient()

    # 添加一些弹幕
    print("\n1. 添加弹幕数据:")
    danmakus = [
        {"content": "这个教程太棒了", "user": "用户1"},
        {"content": "讲得很详细", "user": "用户2"},
        {"content": "666", "user": "用户3"},
        {"content": "学到了很多", "user": "用户4"},
        {"content": "期待下一期", "user": "用户5"},
    ]
    result = client.add_danmakus_batch(danmakus)
    print(f"添加了 {result['count']} 条弹幕")

    # 使用弹幕上下文进行对话
    print("\n2. 基于弹幕的对话（流式）:")
    client.chat_stream(
        "请分析观众的反馈，总结他们的主要观点",
        include_danmaku=True,
        danmaku_limit=10
    )


def demo_system_prompt():
    """示例6: 使用系统提示词"""
    print("\n" + "=" * 50)
    print("示例6: 使用系统提示词")
    print("=" * 50)

    client = LLMAgentClient()

    # 设置系统提示词
    system_prompt = "你是一个专业的Python编程助手，回答要简洁明了，并给出代码示例。"

    print("\n对话（带系统提示词）:")
    response = client.chat(
        "如何读取CSV文件？",
        system_prompt=system_prompt,
        session_id="python-helper"
    )
    print(f"回复:\n{response['response']}")


def main():
    """运行所有示例"""
    print("LLM Agent 服务端测试示例")
    print("请确保服务已启动在 http://localhost:5000")
    print()

    try:
        # 运行各个示例
        demo_basic_chat()
        time.sleep(1)

        demo_stream_chat()
        time.sleep(1)

        demo_context_management()
        time.sleep(1)

        demo_danmaku_filter()
        time.sleep(1)

        demo_danmaku_with_llm()
        time.sleep(1)

        demo_system_prompt()

        print("\n" + "=" * 50)
        print("所有示例执行完成！")
        print("=" * 50)

    except requests.exceptions.ConnectionError:
        print("\n❌ 错误: 无法连接到服务器")
        print("请确保服务已启动: python app.py")
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
