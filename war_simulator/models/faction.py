"""势力类"""
from dataclasses import dataclass, field
from typing import List, Dict
from war_simulator.models.troops import TroopForce
from war_simulator.models.town import Town


@dataclass
class Faction:
    """势力实体"""
    id: str  # "A" 或 "B"
    name: str  # 显示名称
    color: str  # 颜色代码
    total_troops: TroopForce = field(default_factory=TroopForce)
    towns: List[Town] = field(default_factory=list)
    wins: int = 0
    
    def add_town(self, town: Town):
        """添加城镇"""
        self.towns.append(town)
    
    def get_town_count(self) -> int:
        """获取城镇数量"""
        return len(self.towns)
    
    def get_town_ids(self) -> List[int]:
        """获取所有城镇ID"""
        return [t.id for t in self.towns]
    
    def add_win(self):
        """增加胜场"""
        self.wins += 1
    
    def __str__(self) -> str:
        return f"{self.name}({self.id}) - 城镇:{len(self.towns)} 胜场:{self.wins}"
