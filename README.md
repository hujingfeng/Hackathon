# LLM Agent 服务端

基于 Flask 的大模型 Agent 服务端，支持上下文对话管理、流式输出和弹幕筛选 MCP 服务。

## 功能特性

- ✅ **多LLM支持**: OpenAI、Anthropic Claude、自定义API
- ✅ **上下文管理**: 自动管理会话上下文，支持多会话
- ✅ **流式输出**: 支持 Server-Sent Events (SSE) 流式响应
- ✅ **弹幕筛选**: 内置弹幕筛选和处理的 MCP 服务
- ✅ **RESTful API**: 完整的 REST 接口设计
- ✅ **CORS支持**: 支持跨域请求

## 项目结构

```
.
├── app.py                 # Flask 主应用
├── config.py              # 配置管理
├── llm_client.py          # 大模型客户端封装
├── context_manager.py     # 上下文对话管理
├── mcp_service.py         # 弹幕筛选 MCP 服务
├── requirements.txt       # 项目依赖
├── .env.example           # 环境变量示例
└── README.md              # 项目文档
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，配置你的 API 密钥
# 例如使用 OpenAI:
# LLM_PROVIDER=openai
# OPENAI_API_KEY=your-api-key-here
```

### 3. 启动服务

```bash
python app.py
```

服务将在 `http://0.0.0.0:5000` 启动。

## API 接口文档

### 健康检查

```http
GET /health
```

响应示例:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00",
  "service": "LLM Agent Server"
}
```

### 对话接口

#### 非流式对话

```http
POST /chat
Content-Type: application/json

{
  "message": "你好，请介绍一下自己",
  "session_id": "optional-session-id",
  "system_prompt": "你是一个友好的助手",
  "include_danmaku": false,
  "danmaku_limit": 20
}
```

响应示例:
```json
{
  "response": "你好！我是AI助手...",
  "session_id": "session-123",
  "timestamp": "2024-01-01T12:00:00"
}
```

#### 流式对话

```http
POST /chat/stream
Content-Type: application/json

{
  "message": "讲一个故事",
  "session_id": "optional-session-id"
}
```

响应 (Server-Sent Events):
```
data: {"session_id": "session-123", "type": "session"}

data: {"content": "从前", "type": "content"}

data: {"content": "有一个", "type": "content"}

data: {"type": "done", "timestamp": "2024-01-01T12:00:00"}
```

### 上下文管理

#### 获取会话上下文

```http
GET /context/{session_id}
```

#### 删除会话

```http
DELETE /context/{session_id}
```

#### 清空会话历史

```http
POST /context/{session_id}/clear
```

#### 列出所有会话

```http
GET /contexts
```

### 弹幕 MCP 接口

#### 添加单条弹幕

```http
POST /danmaku
Content-Type: application/json

{
  "content": "这个主播好有趣！",
  "user": "用户名",
  "timestamp": "2024-01-01T12:00:00"
}
```

#### 批量添加弹幕

```http
POST /danmaku/batch
Content-Type: application/json

{
  "danmakus": [
    {"content": "666", "user": "用户1"},
    {"content": "主播加油", "user": "用户2"}
  ]
}
```

#### 获取弹幕上下文

```http
GET /danmaku/context?limit=20
```

#### 获取弹幕摘要

```http
GET /danmaku/summary?limit=50
```

响应示例:
```json
{
  "total": 50,
  "users": [
    {"user": "用户1", "count": 10},
    {"user": "用户2", "count": 8}
  ],
  "keywords": [
    {"word": "666", "count": 15}
  ],
  "summary": "共 50 条弹幕，来自 20 位用户"
}
```

#### 获取统计信息

```http
GET /danmaku/statistics
```

#### 清空弹幕

```http
POST /danmaku/clear
```

## 使用示例

### Python 客户端示例

```python
import requests
import json

# 服务器地址
BASE_URL = "http://localhost:5000"

# 1. 发送普通对话
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "你好",
    "session_id": "my-session"
})
print(response.json())

# 2. 使用流式对话
response = requests.post(
    f"{BASE_URL}/chat/stream",
    json={"message": "讲一个故事"},
    stream=True
)

for line in response.iter_lines():
    if line:
        line_str = line.decode('utf-8')
        if line_str.startswith('data: '):
            data = json.loads(line_str[6:])
            if data['type'] == 'content':
                print(data['content'], end='', flush=True)

# 3. 添加弹幕
requests.post(f"{BASE_URL}/danmaku", json={
    "content": "主播太棒了！",
    "user": "观众A"
})

# 4. 带弹幕上下文的对话
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "总结一下观众的反馈",
    "include_danmaku": True,
    "danmaku_limit": 30
})
print(response.json())
```

### JavaScript 客户端示例

```javascript
// 流式对话
async function streamChat(message) {
  const response = await fetch('http://localhost:5000/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ message })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    const lines = chunk.split('\n');

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6));
        if (data.type === 'content') {
          console.log(data.content);
        }
      }
    }
  }
}

streamChat("你好");
```

### curl 示例

```bash
# 健康检查
curl http://localhost:5000/health

# 发送对话
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "你好",
    "session_id": "test-session"
  }'

# 添加弹幕
curl -X POST http://localhost:5000/danmaku \
  -H "Content-Type: application/json" \
  -d '{
    "content": "666",
    "user": "观众A"
  }'

# 获取弹幕摘要
curl http://localhost:5000/danmaku/summary?limit=50
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `LLM_PROVIDER` | LLM提供商 (openai/anthropic/custom) | openai |
| `OPENAI_API_KEY` | OpenAI API密钥 | - |
| `OPENAI_BASE_URL` | OpenAI API地址 | https://api.openai.com/v1 |
| `OPENAI_MODEL` | OpenAI模型 | gpt-4-turbo-preview |
| `ANTHROPIC_API_KEY` | Anthropic API密钥 | - |
| `ANTHROPIC_MODEL` | Anthropic模型 | claude-3-sonnet-20240229 |
| `MAX_CONTEXT_LENGTH` | 最大上下文消息数 | 10 |
| `MAX_TOKENS` | 最大生成token数 | 2000 |
| `TEMPERATURE` | 温度参数 | 0.7 |
| `DANMAKU_FILTER_ENABLED` | 是否启用弹幕筛选 | True |
| `DANMAKU_MIN_LENGTH` | 弹幕最小长度 | 2 |
| `DANMAKU_MAX_LENGTH` | 弹幕最大长度 | 100 |
| `DANMAKU_FORBIDDEN_WORDS` | 违禁词列表(逗号分隔) | - |

## 弹幕筛选规则

弹幕筛选器会自动过滤：

1. 长度不符合要求的弹幕
2. 包含违禁词的弹幕
3. 过度重复的字符（如：哈哈哈哈哈 -> 哈哈哈）

## 开发建议

### 生产环境部署

建议使用 Gunicorn 运行:

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 使用 Docker

创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

构建和运行:

```bash
docker build -t llm-agent-server .
docker run -p 5000:5000 --env-file .env llm-agent-server
```

## 故障排查

### 问题: 无法导入 openai 或 anthropic

解决: 确保已安装对应的库
```bash
pip install openai anthropic
```

### 问题: 流式输出不工作

解决: 确保客户端支持 Server-Sent Events (SSE)，并且没有中间代理缓存响应。

### 问题: CORS 错误

解决: 已启用 CORS，如需自定义配置，修改 `app.py` 中的 CORS 设置。

## 许可证

MIT

## 贡献

欢迎提交 Issue 和 Pull Request！
