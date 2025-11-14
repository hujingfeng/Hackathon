# 明确指定x86_64架构
FROM --platform=linux/amd64 python:3.11-slim

WORKDIR /app

# 配置国内镜像源 - 加速安装
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ && \
    pip config set install.trusted-host mirrors.aliyun.com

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

# 启动命令 - 改用python模块方式启动gunicorn（避免二进制架构问题）
CMD ["python", "-m", "gunicorn", "-w", "2", "-b", "0.0.0.0:5001", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
