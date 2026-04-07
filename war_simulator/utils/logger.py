"""战斗日志系统"""
import logging
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from war_simulator.logic.battle import BattleResult


class BattleLogger:
    """战斗日志记录器"""
    
    def __init__(self):
        self.logs: List[str] = []
        self._setup_file_logger()
    
    def _setup_file_logger(self):
        """设置文件日志"""
        self.file_logger = logging.getLogger('war_simulator')
        self.file_logger.setLevel(logging.INFO)
        
        # 避免重复添加handler
        if not self.file_logger.handlers:
            handler = logging.FileHandler('war_simulator.log', encoding='utf-8')
            handler.setFormatter(logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            ))
            self.file_logger.addHandler(handler)
    
    def log_info(self, message: str):
        """记录信息日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs.append(log_entry)
        self.file_logger.info(message)
    
    def log_battle_start(self, road_id: int, attacker: str, defender: str):
        """记录战斗开始"""
        self.log_info(f"道路{road_id}战斗开始: {attacker} vs {defender}")
    
    def log_battle_result(self, result: 'BattleResult'):
        """记录战斗结果"""
        winner_text = result.winner if result.winner else "平局"
        self.log_info(f"道路{result.road_id}战斗结束: {winner_text}获胜")
    
    def log_simulation_start(self, config: dict):
        """记录模拟开始"""
        self.log_info("=" * 50)
        self.log_info("战争模拟开始")
        self.log_info(f"势力A: {config.get('faction_a_name', 'A军')}")
        self.log_info(f"势力B: {config.get('faction_b_name', 'B军')}")
        self.log_info("=" * 50)
    
    def log_simulation_end(self, winner: Optional[str], wins: dict):
        """记录模拟结束"""
        self.log_info("=" * 50)
        self.log_info("战争模拟结束")
        for faction, win_count in wins.items():
            self.log_info(f"{faction}: {win_count}胜")
        if winner:
            self.log_info(f"最终胜者: {winner}")
        else:
            self.log_info("最终结果: 平局")
        self.log_info("=" * 50)
    
    def get_logs(self) -> List[str]:
        """获取所有日志"""
        return self.logs.copy()
    
    def clear(self):
        """清空日志"""
        self.logs.clear()
