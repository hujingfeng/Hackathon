"""
Flask服务端主应用
支持上下文对话、流式输出、弹幕筛选MCP服务
"""
from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import json
import uuid
from typing import Iterator
from datetime import datetime

from config import Config
from llm_client import get_llm_client
from context_manager import ContextManager
from mcp_service import DanmakuMCPService

# 初始化Flask应用
app = Flask(__name__)
config = Config()
app.config.from_object(config)

# 配置JSON中文输出
app.config['JSON_AS_ASCII'] = False
app.config['JSON_SORT_KEYS'] = False
app.json.ensure_ascii = False

CORS(app)  # 启用CORS

# 初始化核心服务
llm_client = get_llm_client(config)
context_manager = ContextManager(config)
mcp_service = DanmakuMCPService(config)


# ==================== 健康检查 ====================

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "LLM Agent Server"
    })


# ==================== 对话接口 ====================

@app.route('/chat', methods=['POST'])
def chat():
    """
    对话接口（非流式）

    请求体：
    {
        "message": "用户消息",
        "session_id": "会话ID（可选）",
        "system_prompt": "系统提示词（可选）",
        "include_danmaku": true/false,  # 是否包含弹幕上下文
        "danmaku_limit": 20  # 弹幕数量限制
    }
    """
    try:
        data = request.json

        if not data or "message" not in data:
            return jsonify({"error": "缺少必需参数: message"}), 400

        user_message = data["message"]
        session_id = data.get("session_id", str(uuid.uuid4()))
        system_prompt = data.get("system_prompt")
        include_danmaku = data.get("include_danmaku", False)
        danmaku_limit = data.get("danmaku_limit", 20)

        # 获取或创建会话上下文
        context = context_manager.get_or_create_context(
            session_id=session_id,
            system_prompt=system_prompt
        )

        # 如果需要包含弹幕上下文
        if include_danmaku:
            danmaku_context = mcp_service.get_context_for_llm(limit=danmaku_limit)
            enhanced_message = f"{danmaku_context}\n\n用户问题: {user_message}"
            context.add_message("user", enhanced_message)
        else:
            context.add_message("user", user_message)

        # 调用LLM
        messages = context.get_messages()
        response_content = llm_client.chat(messages=messages, stream=False)

        # 保存助手回复到上下文
        context.add_message("assistant", response_content)

        return jsonify({
            "response": response_content,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        app.logger.error(f"聊天错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/chat/stream', methods=['POST'])
def chat_stream():
    """
    流式对话接口

    请求体格式同 /chat
    返回 Server-Sent Events (SSE) 流
    """
    try:
        data = request.json

        if not data or "message" not in data:
            return jsonify({"error": "缺少必需参数: message"}), 400

        user_message = data["message"]
        session_id = data.get("session_id", str(uuid.uuid4()))
        system_prompt = data.get("system_prompt")
        include_danmaku = data.get("include_danmaku", False)
        danmaku_limit = data.get("danmaku_limit", 20)

        # 获取或创建会话上下文
        context = context_manager.get_or_create_context(
            session_id=session_id,
            system_prompt=system_prompt
        )

        # 如果需要包含弹幕上下文
        if include_danmaku:
            danmaku_context = mcp_service.get_context_for_llm(limit=danmaku_limit)
            enhanced_message = f"{danmaku_context}\n\n用户问题: {user_message}"
            context.add_message("user", enhanced_message)
        else:
            context.add_message("user", user_message)

        # 流式生成响应
        def generate():
            try:
                messages = context.get_messages()
                stream = llm_client.chat(messages=messages, stream=True)

                full_response = []

                # 发送会话ID
                yield f"data: {json.dumps({'session_id': session_id, 'type': 'session'}, ensure_ascii=False)}\n\n"

                # 流式发送内容
                for chunk in stream:
                    full_response.append(chunk)
                    yield f"data: {json.dumps({'content': chunk, 'type': 'content'}, ensure_ascii=False)}\n\n"

                # 保存完整回复到上下文
                complete_response = "".join(full_response)
                context.add_message("assistant", complete_response)

                # 发送结束标记
                yield f"data: {json.dumps({'type': 'done', 'timestamp': datetime.now().isoformat()}, ensure_ascii=False)}\n\n"

            except Exception as e:
                app.logger.error(f"流式生成错误: {str(e)}", exc_info=True)
                yield f"data: {json.dumps({'type': 'error', 'error': str(e)}, ensure_ascii=False)}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'X-Accel-Buffering': 'no'
            }
        )

    except Exception as e:
        app.logger.error(f"流式聊天错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


# ==================== 上下文管理接口 ====================

@app.route('/context/<session_id>', methods=['GET'])
def get_context(session_id):
    """获取会话上下文"""
    info = context_manager.get_session_info(session_id)
    if info:
        return jsonify(info)
    return jsonify({"error": "会话不存在"}), 404


@app.route('/context/<session_id>', methods=['DELETE'])
def delete_context(session_id):
    """删除会话上下文"""
    success = context_manager.delete_context(session_id)
    if success:
        return jsonify({"message": "会话已删除"})
    return jsonify({"error": "会话不存在"}), 404


@app.route('/context/<session_id>/clear', methods=['POST'])
def clear_context(session_id):
    """清空会话历史"""
    success = context_manager.clear_context(session_id)
    if success:
        return jsonify({"message": "会话历史已清空"})
    return jsonify({"error": "会话不存在"}), 404


@app.route('/contexts', methods=['GET'])
def list_contexts():
    """列出所有会话"""
    sessions = context_manager.list_sessions()
    return jsonify({"sessions": sessions, "total": len(sessions)})


# ==================== 弹幕MCP接口 ====================

@app.route('/danmaku', methods=['POST'])
def add_danmaku():
    """
    添加弹幕

    请求体：
    {
        "content": "弹幕内容",
        "user": "用户名",
        "timestamp": "时间戳（可选）",
        "extra": {}  # 额外信息（可选）
    }
    """
    try:
        data = request.json

        if not data or "content" not in data:
            return jsonify({"error": "缺少必需参数: content"}), 400

        success = mcp_service.add_danmaku(data)

        if success:
            return jsonify({"message": "弹幕已添加", "success": True})
        else:
            return jsonify({"message": "弹幕被过滤", "success": False})

    except Exception as e:
        app.logger.error(f"添加弹幕错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/batch', methods=['POST'])
def add_danmaku_batch():
    """
    批量添加弹幕

    请求体：
    {
        "danmakus": [
            {"content": "弹幕1", "user": "用户1"},
            {"content": "弹幕2", "user": "用户2"}
        ]
    }
    """
    try:
        data = request.json

        if not data or "danmakus" not in data:
            return jsonify({"error": "缺少必需参数: danmakus"}), 400

        count = mcp_service.add_danmakus_batch(data["danmakus"])

        return jsonify({
            "message": f"成功添加 {count} 条弹幕",
            "count": count,
            "total": len(data["danmakus"])
        })

    except Exception as e:
        app.logger.error(f"批量添加弹幕错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/context', methods=['GET'])
def get_danmaku_context():
    """
    获取弹幕上下文（用于LLM）

    查询参数：
    - limit: 数量限制（默认20）
    """
    try:
        limit = request.args.get('limit', 20, type=int)
        context = mcp_service.get_context_for_llm(limit=limit)

        return jsonify({
            "context": context,
            "limit": limit
        })

    except Exception as e:
        app.logger.error(f"获取弹幕上下文错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/summary', methods=['GET'])
def get_danmaku_summary():
    """
    获取弹幕摘要

    查询参数：
    - limit: 分析数量（默认50）
    """
    try:
        limit = request.args.get('limit', 50, type=int)
        summary = mcp_service.get_danmaku_summary(limit=limit)

        return jsonify(summary)

    except Exception as e:
        app.logger.error(f"获取弹幕摘要错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/statistics', methods=['GET'])
def get_danmaku_statistics():
    """获取弹幕统计信息"""
    try:
        stats = mcp_service.get_statistics()
        return jsonify(stats)

    except Exception as e:
        app.logger.error(f"获取统计信息错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/clear', methods=['POST'])
def clear_danmaku():
    """清空所有弹幕"""
    try:
        mcp_service.clear()
        return jsonify({"message": "弹幕已清空"})

    except Exception as e:
        app.logger.error(f"清空弹幕错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/danmaku/filter', methods=['POST'])
def filter_danmaku_by_llm():
    """
    使用LLM智能筛选弹幕

    请求体：
    {
        "query": "筛选条件，例如：找出所有正面评价的弹幕",
        "limit": 50  # 要分析的弹幕数量（可选）
    }
    """
    try:
        data = request.json

        if not data or "query" not in data:
            return jsonify({"error": "缺少必需参数: query"}), 400

        user_query = data["query"]
        limit = data.get("limit", 50)

        # 获取弹幕数据
        stats = mcp_service.get_statistics()
        if stats['total'] == 0:
            return jsonify({
                "query": user_query,
                "filtered_danmakus": [],
                "total": 0,
                "message": "当前没有弹幕数据"
            })

        # 获取最近的弹幕
        recent_danmakus = mcp_service.danmakus[-limit:] if len(mcp_service.danmakus) > limit else mcp_service.danmakus

        # 构建给LLM的prompt
        danmaku_list = "\n".join([
            f"{i+1}. [{d.get('user', '匿名')}]: {d.get('content', '')}"
            for i, d in enumerate(recent_danmakus)
        ])

        prompt = f"""你是一个弹幕分析助手。请根据用户的筛选条件，从以下弹幕中筛选出符合要求的内容。

弹幕列表：
{danmaku_list}

用户筛选条件：{user_query}

请返回符合条件的弹幕编号列表（用逗号分隔的数字），如果没有符合的返回"无"。
只返回编号，不要其他解释。例如：1,3,5,7"""

        # 调用LLM
        messages = [{"role": "user", "content": prompt}]
        llm_response = llm_client.chat(messages=messages, stream=False)

        # 解析LLM返回的编号
        filtered_indices = []
        if llm_response.strip() != "无":
            try:
                # 提取数字
                import re
                numbers = re.findall(r'\d+', llm_response)
                filtered_indices = [int(n) - 1 for n in numbers if 0 < int(n) <= len(recent_danmakus)]
            except:
                pass

        # 获取筛选后的弹幕
        filtered_danmakus = [recent_danmakus[i] for i in filtered_indices]

        return jsonify({
            "query": user_query,
            "filtered_danmakus": filtered_danmakus,
            "total": len(filtered_danmakus),
            "analyzed_total": len(recent_danmakus),
            "llm_response": llm_response
        })

    except Exception as e:
        app.logger.error(f"LLM筛选弹幕错误: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


# ==================== 错误处理 ====================

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({"error": "接口不存在"}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({"error": "服务器内部错误"}), 500


# ==================== 启动服务 ====================

if __name__ == '__main__':
    print(f"🚀 LLM Agent服务器启动中...")
    print(f"📍 地址: http://{config.HOST}:{config.PORT}")
    print(f"🤖 LLM提供商: {config.LLM_PROVIDER}")
    print(f"💬 最大上下文长度: {config.MAX_CONTEXT_LENGTH}")
    print(f"🎯 弹幕筛选: {'启用' if config.DANMAKU_FILTER_ENABLED else '禁用'}")
    print("")
    print("可用接口:")
    print("  GET  /health                    - 健康检查")
    print("  POST /chat                      - 对话（非流式）")
    print("  POST /chat/stream               - 对话（流式）")
    print("  GET  /context/<session_id>      - 获取会话上下文")
    print("  DELETE /context/<session_id>    - 删除会话")
    print("  POST /context/<session_id>/clear - 清空会话历史")
    print("  GET  /contexts                  - 列出所有会话")
    print("  POST /danmaku                   - 添加弹幕")
    print("  POST /danmaku/batch             - 批量添加弹幕")
    print("  GET  /danmaku/context           - 获取弹幕上下文")
    print("  GET  /danmaku/summary           - 获取弹幕摘要")
    print("  GET  /danmaku/statistics        - 获取统计信息")
    print("  POST /danmaku/filter            - LLM智能筛选弹幕")
    print("  POST /danmaku/clear             - 清空弹幕")
    print("")

    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
