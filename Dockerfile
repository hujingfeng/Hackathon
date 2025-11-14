FROM --platform=linux/amd64 python:3.11-slim

WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖（包括gunicorn用于生产环境）
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# 复制项目文件
COPY . .

# 暴露端口
EXPOSE 5001

# 环境变量
ENV PYTHONUNBUFFERED=1

# 启动命令 - 使用gunicorn生产服务器
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5001", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
