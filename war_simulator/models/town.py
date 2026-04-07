"""城镇类"""
from dataclasses import dataclass, field
from typing import Dict, Tuple
from war_simulator.models.troops import TroopForce


@dataclass
class Town:
    """
    城镇实体
    
    Attributes:
        id: 城镇唯一标识
        faction_id: 所属势力 ("A" 或 "B")
        position: 地图上的坐标位置
        troops: 城镇当前兵力 (也可通过 total_troops 访问)
        road_allocations: 分配到各道路的兵力
    """
    id: int
    faction_id: str  # "A" 或 "B"
    position: Tuple[float, float] = (0, 0)
    troops: TroopForce = field(default_factory=TroopForce)
    road_allocations: Dict[int, TroopForce] = field(default_factory=dict)
    
    @property
    def total_troops(self) -> TroopForce:
        """兼容规范的别名，返回城镇总兵力"""
        return self.troops
    
    @total_troops.setter
    def total_troops(self, value: TroopForce) -> None:
        """设置城镇总兵力"""
        self.troops = value
    
    def allocate_to_road(self, road_id: int, troops: TroopForce) -> None:
        """分配兵力到道路"""
        if road_id not in self.road_allocations:
            self.road_allocations[road_id] = TroopForce()
        
        alloc = self.road_allocations[road_id]
        alloc.cavalry += troops.cavalry
        alloc.infantry += troops.infantry
        alloc.armor += troops.armor
    
    def get_road_allocation(self, road_id: int) -> TroopForce:
        """获取分配到某道路的兵力"""
        return self.road_allocations.get(road_id, TroopForce())
    
    def get_total_allocated(self) -> TroopForce:
        """获取已分配的总兵力"""
        total = TroopForce()
        for alloc in self.road_allocations.values():
            total.cavalry += alloc.cavalry
            total.infantry += alloc.infantry
            total.armor += alloc.armor
        return total
    
    def __str__(self) -> str:
        return f"城镇{self.id}({self.faction_id}军) - {self.troops}"
