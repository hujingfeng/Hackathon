#!/bin/bash
# API接口curl测试命令集合
# 使用方法：直接复制需要的命令到终端执行

BASE_URL="http://localhost:5001"

echo "=================================================="
echo "  LLM Agent API - cURL 测试命令"
echo "=================================================="
echo ""

# ==================== 1. 健康检查 ====================
echo "【1. 健康检查】"
echo "curl -X GET $BASE_URL/health"
echo ""

# ==================== 2. 普通对话 ====================
echo "【2. 普通对话】"
echo "curl -X POST $BASE_URL/chat \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"message\": \"你好，介绍一下自己\","
echo "    \"session_id\": \"test-session-1\""
echo "  }'"
echo ""

# ==================== 3. 上下文对话 ====================
echo "【3. 上下文对话（记住上一次的对话）】"
echo "curl -X POST $BASE_URL/chat \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"message\": \"我刚才问了什么？\","
echo "    \"session_id\": \"test-session-1\""
echo "  }'"
echo ""

# ==================== 4. 自定义系统提示 ====================
echo "【4. 自定义系统提示】"
echo "curl -X POST $BASE_URL/chat \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"message\": \"今天天气怎么样？\","
echo "    \"session_id\": \"test-session-2\","
echo "    \"system_prompt\": \"你是一个友善的天气助手\""
echo "  }'"
echo ""

# ==================== 5. 流式对话 ====================
echo "【5. 流式对话】"
echo "curl -X POST $BASE_URL/chat/stream \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"message\": \"讲一个笑话\","
echo "    \"session_id\": \"test-stream\""
echo "  }'"
echo ""

# ==================== 6. 添加弹幕 ====================
echo "【6. 添加单条弹幕】"
echo "curl -X POST $BASE_URL/danmaku \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"content\": \"这个番太好看了！\","
echo "    \"user\": \"用户A\""
echo "  }'"
echo ""

# ==================== 7. 批量添加弹幕 ====================
echo "【7. 批量添加弹幕】"
echo "curl -X POST $BASE_URL/danmaku/batch \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"danmakus\": ["
echo "      {\"content\": \"画质真不错\", \"user\": \"用户B\"},"
echo "      {\"content\": \"声优配音好评\", \"user\": \"用户C\"},"
echo "      {\"content\": \"剧情有点拖沓\", \"user\": \"用户D\"},"
echo "      {\"content\": \"这集太精彩了！\", \"user\": \"用户E\"}"
echo "    ]"
echo "  }'"
echo ""

# ==================== 8. 获取弹幕上下文 ====================
echo "【8. 获取弹幕上下文（用于LLM）】"
echo "curl -X GET '$BASE_URL/danmaku/context?limit=5'"
echo ""

# ==================== 9. 获取弹幕摘要 ====================
echo "【9. 获取弹幕摘要】"
echo "curl -X GET '$BASE_URL/danmaku/summary?limit=10'"
echo ""

# ==================== 10. 获取弹幕统计 ====================
echo "【10. 获取弹幕统计】"
echo "curl -X GET $BASE_URL/danmaku/statistics"
echo ""

# ==================== 11. 带弹幕的对话 ====================
echo "【11. 带弹幕上下文的对话】"
echo "curl -X POST $BASE_URL/chat \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"message\": \"观众对这个视频的评价怎么样？\","
echo "    \"session_id\": \"test-danmaku-chat\","
echo "    \"include_danmaku\": true,"
echo "    \"danmaku_limit\": 10"
echo "  }'"
echo ""

# ==================== 12. 获取会话上下文 ====================
echo "【12. 获取会话上下文】"
echo "curl -X GET $BASE_URL/context/test-session-1"
echo ""

# ==================== 13. 列出所有会话 ====================
echo "【13. 列出所有会话】"
echo "curl -X GET $BASE_URL/contexts"
echo ""

# ==================== 14. 清空会话历史 ====================
echo "【14. 清空会话历史】"
echo "curl -X POST $BASE_URL/context/test-session-1/clear"
echo ""

# ==================== 15. 删除会话 ====================
echo "【15. 删除会话】"
echo "curl -X DELETE $BASE_URL/context/test-session-1"
echo ""

# ==================== 16. 清空所有弹幕 ====================
echo "【16. 清空所有弹幕】"
echo "curl -X POST $BASE_URL/danmaku/clear"
echo ""

echo "=================================================="
echo "  提示：直接复制上面的命令到终端执行即可"
echo "=================================================="
