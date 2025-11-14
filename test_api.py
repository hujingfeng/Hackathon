#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的API接口测试用例
"""
import requests
import json
import time

BASE_URL = "http://localhost:5001"

def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_test(test_name, response):
    """打印测试结果"""
    print(f"\n【{test_name}】")
    print(f"状态码: {response.status_code}")
    try:
        data = response.json()
        print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
    except:
        print(f"响应: {response.text}")
    return response

def test_health():
    """测试1: 健康检查"""
    print_section("测试1: 健康检查")
    response = requests.get(f"{BASE_URL}/health")
    print_test("健康检查", response)

def test_chat():
    """测试2: 普通对话"""
    print_section("测试2: 普通对话接口")

    # 2.1 简单对话
    response = requests.post(
        f"{BASE_URL}/chat",
        json={
            "message": "你好，介绍一下自己",
            "session_id": "test-session-1"
        }
    )
    print_test("2.1 简单对话", response)

    # 2.2 上下文对话
    response = requests.post(
        f"{BASE_URL}/chat",
        json={
            "message": "我刚才问了什么问题？",
            "session_id": "test-session-1"
        }
    )
    print_test("2.2 上下文对话", response)

    # 2.3 自定义系统提示
    response = requests.post(
        f"{BASE_URL}/chat",
        json={
            "message": "今天天气怎么样？",
            "session_id": "test-session-2",
            "system_prompt": "你是一个友善的天气助手，总是很有活力。"
        }
    )
    print_test("2.3 自定义系统提示", response)

def test_chat_stream():
    """测试3: 流式对话"""
    print_section("测试3: 流式对话接口")

    response = requests.post(
        f"{BASE_URL}/chat/stream",
        json={
            "message": "请讲一个简短的笑话",
            "session_id": "test-stream-session"
        },
        stream=True
    )

    print(f"\n【3.1 流式输出】")
    print(f"状态码: {response.status_code}")
    print("实时内容: ", end="", flush=True)

    full_content = []
    for line in response.iter_lines():
        if line:
            line_str = line.decode('utf-8')
            if line_str.startswith('data: '):
                data_str = line_str[6:]
                try:
                    data = json.loads(data_str)
                    if data.get('type') == 'content':
                        content = data.get('content', '')
                        full_content.append(content)
                        print(content, end='', flush=True)
                    elif data.get('type') == 'done':
                        print(f"\n✅ 完成")
                except:
                    pass

    print(f"\n总字符数: {len(''.join(full_content))}")

def test_danmaku():
    """测试4: 弹幕接口"""
    print_section("测试4: 弹幕管理接口")

    # 4.1 添加单条弹幕
    response = requests.post(
        f"{BASE_URL}/danmaku",
        json={
            "content": "这个番太好看了！",
            "user": "用户A"
        }
    )
    print_test("4.1 添加单条弹幕", response)

    # 4.2 批量添加弹幕
    response = requests.post(
        f"{BASE_URL}/danmaku/batch",
        json={
            "danmakus": [
                {"content": "画质真不错", "user": "用户B"},
                {"content": "声优配音好评", "user": "用户C"},
                {"content": "剧情有点拖沓", "user": "用户D"},
                {"content": "这集太精彩了！", "user": "用户E"},
                {"content": "期待下一集", "user": "用户F"}
            ]
        }
    )
    print_test("4.2 批量添加弹幕", response)

    # 4.3 获取弹幕上下文
    response = requests.get(f"{BASE_URL}/danmaku/context?limit=5")
    print_test("4.3 获取弹幕上下文（用于LLM）", response)

    # 4.4 获取弹幕摘要
    response = requests.get(f"{BASE_URL}/danmaku/summary?limit=10")
    print_test("4.4 获取弹幕摘要", response)

    # 4.5 获取统计信息
    response = requests.get(f"{BASE_URL}/danmaku/statistics")
    print_test("4.5 获取弹幕统计", response)

def test_chat_with_danmaku():
    """测试5: 带弹幕上下文的对话"""
    print_section("测试5: 带弹幕上下文的对话")

    response = requests.post(
        f"{BASE_URL}/chat",
        json={
            "message": "观众对这个视频的评价怎么样？",
            "session_id": "test-danmaku-session",
            "include_danmaku": True,
            "danmaku_limit": 10
        }
    )
    print_test("5.1 分析弹幕情感", response)

def test_context_management():
    """测试6: 上下文管理"""
    print_section("测试6: 上下文管理接口")

    # 6.1 创建对话
    session_id = "test-context-session"
    requests.post(
        f"{BASE_URL}/chat",
        json={
            "message": "我喜欢看科幻片",
            "session_id": session_id
        }
    )

    # 6.2 获取上下文
    response = requests.get(f"{BASE_URL}/context/{session_id}")
    print_test("6.1 获取会话上下文", response)

    # 6.3 列出所有会话
    response = requests.get(f"{BASE_URL}/contexts")
    print_test("6.2 列出所有会话", response)

    # 6.4 清空会话历史
    response = requests.post(f"{BASE_URL}/context/{session_id}/clear")
    print_test("6.3 清空会话历史", response)

    # 6.5 删除会话
    response = requests.delete(f"{BASE_URL}/context/{session_id}")
    print_test("6.4 删除会话", response)

def test_filter():
    """测试7: 弹幕过滤"""
    print_section("测试7: 弹幕过滤功能")

    # 7.1 正常弹幕
    response = requests.post(
        f"{BASE_URL}/danmaku",
        json={
            "content": "这个动画真不错",
            "user": "正常用户"
        }
    )
    print_test("7.1 正常弹幕", response)

    # 7.2 过短的弹幕
    response = requests.post(
        f"{BASE_URL}/danmaku",
        json={
            "content": "1",
            "user": "测试用户"
        }
    )
    print_test("7.2 过短弹幕（应被过滤）", response)

    # 7.3 包含禁用词的弹幕
    response = requests.post(
        f"{BASE_URL}/danmaku",
        json={
            "content": "这是广告内容",
            "user": "测试用户"
        }
    )
    print_test("7.3 包含禁用词（应被过滤）", response)

def test_error_handling():
    """测试8: 错误处理"""
    print_section("测试8: 错误处理")

    # 8.1 缺少必需参数
    response = requests.post(
        f"{BASE_URL}/chat",
        json={}
    )
    print_test("8.1 缺少message参数", response)

    # 8.2 获取不存在的会话
    response = requests.get(f"{BASE_URL}/context/non-existent-session")
    print_test("8.2 获取不存在的会话", response)

    # 8.3 访问不存在的接口
    response = requests.get(f"{BASE_URL}/non-existent-endpoint")
    print_test("8.3 访问不存在的接口", response)

def test_long_conversation():
    """测试9: 长对话测试"""
    print_section("测试9: 长对话与上下文管理")

    session_id = "test-long-conversation"

    questions = [
        "我想了解一部动画",
        "那《进击的巨人》怎么样？",
        "它有几季？",
        "第一季大概讲了什么？",
        "主角是谁？"
    ]

    for i, question in enumerate(questions, 1):
        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "message": question,
                "session_id": session_id
            }
        )
        print(f"\n【9.{i} 第{i}轮对话】")
        print(f"问题: {question}")
        data = response.json()
        print(f"回答: {data.get('response', '')[:100]}...")
        time.sleep(0.5)

    # 查看上下文
    response = requests.get(f"{BASE_URL}/context/{session_id}")
    print_test("9.6 最终上下文状态", response)

def test_concurrent_sessions():
    """测试10: 并发会话"""
    print_section("测试10: 多会话并发测试")

    sessions = ["session-A", "session-B", "session-C"]

    for session_id in sessions:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "message": f"我是{session_id}的用户",
                "session_id": session_id
            }
        )
        print(f"\n【{session_id}】")
        data = response.json()
        print(f"响应: {data.get('response', '')[:80]}...")

    # 列出所有会话
    response = requests.get(f"{BASE_URL}/contexts")
    print_test("10.4 所有活跃会话", response)

def run_all_tests():
    """运行所有测试"""
    print("\n" + "🚀" * 30)
    print("     LLM Agent 服务端 - 完整接口测试")
    print("🚀" * 30)

    tests = [
        ("健康检查", test_health),
        ("普通对话", test_chat),
        ("流式对话", test_chat_stream),
        ("弹幕管理", test_danmaku),
        ("弹幕上下文对话", test_chat_with_danmaku),
        ("上下文管理", test_context_management),
        ("弹幕过滤", test_filter),
        ("错误处理", test_error_handling),
        ("长对话", test_long_conversation),
        ("并发会话", test_concurrent_sessions),
    ]

    for name, test_func in tests:
        try:
            test_func()
        except Exception as e:
            print(f"\n❌ 测试 '{name}' 失败: {str(e)}")
            import traceback
            traceback.print_exc()

    print("\n" + "🎉" * 30)
    print("     测试完成！")
    print("🎉" * 30 + "\n")

if __name__ == "__main__":
    run_all_tests()
