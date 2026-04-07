"""
战争模拟器 - 程序入口
模拟两支军队在完全图式战场上的多线战斗
"""
import sys
import os
import logging
from typing import Dict, Any

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from war_simulator.ui.config_ui import ConfigWindow
from war_simulator.ui.simulation_ui import SimulationWindow


def setup_logging():
    """配置日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('war_simulator.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def start_simulation(config: Dict[str, Any]):
    """启动模拟界面"""
    logging.info(f"开始模拟: {config}")
    simulation = SimulationWindow(config)
    simulation.run()


def main():
    """主函数"""
    setup_logging()
    logging.info("战争模拟器启动")
    
    # 显示配置界面
    config_window = ConfigWindow(on_start=start_simulation)
    config_window.run()
    
    logging.info("战争模拟器退出")


if __name__ == "__main__":
    main()
