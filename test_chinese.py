#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试API中文显示
"""
import requests
import json

BASE_URL = "http://localhost:5001"

print("=" * 50)
print("测试API中文输出")
print("=" * 50)
print()

# 测试1: 健康检查
print("1. 测试健康检查:")
response = requests.get(f"{BASE_URL}/health")
print(f"状态码: {response.status_code}")
print(f"响应: {response.text}")
print()

# 测试2: 普通对话
print("2. 测试普通对话（中文）:")
response = requests.post(
    f"{BASE_URL}/chat",
    json={
        "message": "你好，请用中文回答：什么是人工智能？",
        "session_id": "test-chinese"
    },
    headers={"Content-Type": "application/json"}
)
print(f"状态码: {response.status_code}")
data = response.json()
print(f"响应内容: {data.get('response', '')[:200]}")
print()

# 测试3: 添加中文弹幕
print("3. 测试添加中文弹幕:")
response = requests.post(
    f"{BASE_URL}/danmaku",
    json={
        "content": "这个视频太精彩了！",
        "user": "测试用户"
    }
)
print(f"状态码: {response.status_code}")
print(f"响应: {response.text}")
print()

# 测试4: 获取弹幕摘要
print("4. 测试获取弹幕摘要:")
response = requests.get(f"{BASE_URL}/danmaku/summary?limit=10")
print(f"状态码: {response.status_code}")
# 使用json.dumps确保中文显示
print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
print()

# 测试5: 流式输出
print("5. 测试流式输出（中文）:")
response = requests.post(
    f"{BASE_URL}/chat/stream",
    json={
        "message": "用一句话介绍北京",
        "session_id": "test-stream"
    },
    stream=True
)
print(f"状态码: {response.status_code}")
print("流式内容:")
for line in response.iter_lines():
    if line:
        line_str = line.decode('utf-8')
        if line_str.startswith('data: '):
            data_str = line_str[6:]
            try:
                data = json.loads(data_str)
                if data.get('type') == 'content':
                    print(data.get('content', ''), end='', flush=True)
            except:
                pass
print()
print()

print("=" * 50)
print("测试完成！")
print("如果看到正常的中文，说明配置成功")
print("=" * 50)
