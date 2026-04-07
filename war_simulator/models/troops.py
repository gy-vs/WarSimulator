"""兵种类型和兵力数据结构"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict
import copy


class TroopType(Enum):
    """兵种枚举 - 克制关系: CAVALRY→INFANTRY→ARMOR→CAVALRY"""
    CAVALRY = "骑兵"
    INFANTRY = "步兵"
    ARMOR = "装甲兵"
    
    @staticmethod
    def get_counter(troop_type: 'TroopType') -> 'TroopType':
        """获取被克制的兵种"""
        counter_map = {
            TroopType.CAVALRY: TroopType.INFANTRY,
            TroopType.INFANTRY: TroopType.ARMOR,
            TroopType.ARMOR: TroopType.CAVALRY
        }
        return counter_map[troop_type]
    
    @staticmethod
    def is_counter(attacker: 'TroopType', defender: 'TroopType') -> bool:
        """判断attacker是否克制defender"""
        return TroopType.get_counter(attacker) == defender


@dataclass
class TroopForce:
    """兵力数据结构"""
    cavalry: int = 0
    infantry: int = 0
    armor: int = 0
    
    def total(self) -> int:
        """总兵力"""
        return self.cavalry + self.infantry + self.armor
    
    def is_empty(self) -> bool:
        """是否无兵力"""
        return self.total() == 0
    
    def get_by_type(self, troop_type: TroopType) -> int:
        """按兵种获取数量"""
        mapping = {
            TroopType.CAVALRY: self.cavalry,
            TroopType.INFANTRY: self.infantry,
            TroopType.ARMOR: self.armor
        }
        return mapping[troop_type]
    
    def set_by_type(self, troop_type: TroopType, value: int):
        """按兵种设置数量"""
        if troop_type == TroopType.CAVALRY:
            self.cavalry = value
        elif troop_type == TroopType.INFANTRY:
            self.infantry = value
        elif troop_type == TroopType.ARMOR:
            self.armor = value
    
    def add_by_type(self, troop_type: TroopType, value: int):
        """按兵种增加数量"""
        current = self.get_by_type(troop_type)
        self.set_by_type(troop_type, current + value)
    
    def subtract_by_type(self, troop_type: TroopType, value: int):
        """按兵种减少数量"""
        current = self.get_by_type(troop_type)
        self.set_by_type(troop_type, max(0, current - value))
    
    def copy(self) -> 'TroopForce':
        """深拷贝"""
        return TroopForce(self.cavalry, self.infantry, self.armor)
    
    def to_dict(self) -> Dict[TroopType, int]:
        """转换为字典"""
        return {
            TroopType.CAVALRY: self.cavalry,
            TroopType.INFANTRY: self.infantry,
            TroopType.ARMOR: self.armor
        }
    
    def __str__(self) -> str:
        return f"骑兵:{self.cavalry} 步兵:{self.infantry} 装甲:{self.armor}"
    
    def __repr__(self) -> str:
        return self.__str__()
