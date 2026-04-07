# 战争模拟器

## How to Run

### 本地运行（推荐）
```bash
python run.py
```

### Docker 运行

#### Linux
```bash
# 允许 Docker 访问 X11
xhost +local:docker

# 构建并启动
docker-compose up --build -d

# 查看日志
docker-compose logs -f
```

#### Mac（Apple Silicon M1/M2/M3 或 Intel）
```bash
# 1. 安装 XQuartz（如未安装）
brew install --cask xquartz

# 2. 启动 XQuartz
open -a XQuartz

# 3. 配置 XQuartz 允许网络连接
#    XQuartz -> 偏好设置 -> 安全性 -> 勾选"允许从网络客户端连接"
#    然后重启 XQuartz

# 4. 允许本地连接
xhost +localhost

# 5. 设置 DISPLAY 环境变量
export DISPLAY=host.docker.internal:0

# 6. 构建并启动
docker-compose up --build -d

# 7. 查看日志
docker-compose logs -f
```

#### Windows
```bash
# Windows 建议直接本地运行，Docker GUI 支持较复杂
python run.py
```

#### 通用命令
```bash
# 停止服务
docker-compose down

# 重新构建
docker-compose up --build -d
```

## Services

| 服务 | 端口 | 说明 |
|------|------|------|
| war-simulator | 8081 | 战争模拟器（Python tkinter GUI） |


## 测试账号

本项目为单机 GUI 应用，无需账号。

## 项目介绍

战争模拟器是一个基于 Python tkinter 的图形化战争模拟程序。

### 主要特性

- 完全图战场：城镇圆形布局，所有城镇间有道路连接
- 兵种克制：骑兵→步兵→装甲兵→骑兵循环克制
- 随机战斗：随机选择进攻方，兵力随机分配
- 战斗可视化：道路高亮，显示双方兵力
- 报告导出：支持导出详细战斗报告

### 技术栈

- Python 3.8+
- tkinter（GUI 框架）
- 标准库（无额外依赖）

### 项目结构

```
├── run.py                  # 启动入口
├── Dockerfile              # Docker 构建文件
├── docker-compose.yml      # Docker Compose 配置
├── war_simulator/          # 主程序目录
│   ├── main.py            # 程序入口
│   ├── models/            # 数据模型
│   ├── logic/             # 业务逻辑
│   ├── ui/                # 界面层
│   └── utils/             # 工具类
├── assets/                 # 资源文件
└── docs/                   # 文档
    └── project_design.md  # 项目设计文档
```
