#!/usr/bin/env python
"""
战争模拟器启动脚本
直接运行此文件即可启动程序
"""
import sys
import os

# 确保项目根目录在路径中
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from war_simulator.main import main

if __name__ == "__main__":
    main()
