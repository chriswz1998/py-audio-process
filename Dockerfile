# 使用官方 Python 轻量镜像
FROM python:3.10-slim

# 1. 安装 librosa 需要的系统级依赖 (libsndfile)
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 2. 复制依赖文件并安装 (利用 Docker 缓存层)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. 复制剩余代码
COPY . .

# 暴露端口 (Render 默认使用 PORT 环境变量，通常是 10000，但在 Dockerfile 里我们先暴露 8000)
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]