# 战争模拟器 Dockerfile
# 基础镜像：python:3.11-slim 官方镜像，支持多架构（AMD64/ARM64）
# 验证命令：docker pull --platform linux/arm64 python:3.11-slim

FROM python:3.11-slim

LABEL maintainer="War Simulator"
LABEL description="War Simulator - Python tkinter GUI Application"

# 设置工作目录
WORKDIR /app

# 安装 tkinter 依赖
# 使用 apt-get 安装系统级依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-tk \
    tk \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 复制项目文件
COPY run.py ./
COPY war_simulator/ ./war_simulator/
COPY assets/ ./assets/

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:0
ENV PYTHONPATH=/app

# 暴露端口（用于可能的 HTTP 服务扩展）
EXPOSE 8081

# 运行程序
CMD ["python", "run.py"]
