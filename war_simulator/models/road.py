"""道路类"""
from dataclasses import dataclass, field
from typing import Tuple, Dict, Optional, List
from war_simulator.models.troops import TroopForce


@dataclass
class Road:
    """道路实体 - 连接两个城镇"""
    id: int
    town1_id: int
    town2_id: int
    town1_faction: str
    town2_faction: str
    
    # 各势力在此道路上的兵力
    faction_troops: Dict[str, TroopForce] = field(default_factory=dict)
    
    # 战斗结果
    winner: Optional[str] = None
    battle_log: List[str] = field(default_factory=list)
    attacker: Optional[str] = None
    
    @property
    def is_cross_faction(self) -> bool:
        """是否跨势力道路"""
        return self.town1_faction != self.town2_faction
    
    def set_faction_troops(self, faction: str, troops: TroopForce):
        """设置某势力在此道路的兵力"""
        self.faction_troops[faction] = troops.copy()
    
    def get_faction_troops(self, faction: str) -> TroopForce:
        """获取某势力在此道路的兵力"""
        return self.faction_troops.get(faction, TroopForce())
    
    def add_log(self, log: str):
        """添加战斗日志"""
        self.battle_log.append(log)
    
    def get_towns(self) -> Tuple[int, int]:
        """获取连接的城镇ID"""
        return (self.town1_id, self.town2_id)
    
    def __str__(self) -> str:
        status = f"胜者:{self.winner}" if self.winner else "未战斗"
        return f"道路{self.id}(城镇{self.town1_id}-城镇{self.town2_id}) [{status}]"
