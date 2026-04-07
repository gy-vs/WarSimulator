"""兵种匹配器"""
from typing import List, Tuple
from war_simulator.models import TroopForce, TroopType


class BattleMatcher:
    """战斗匹配器 - 实现兵种优先匹配算法"""
    
    @staticmethod
    def match_troops(
        attacker: TroopForce, 
        defender: TroopForce
    ) -> Tuple[List[Tuple[TroopType, TroopType]], TroopForce, TroopForce]:
        """
        执行兵种匹配
        
        Args:
            attacker: 进攻方兵力
            defender: 防守方兵力
            
        Returns:
            Tuple包含:
            - 匹配对列表 [(进攻方兵种, 防守方兵种), ...]
            - 进攻方剩余兵力
            - 防守方剩余兵力
        """
        matches: List[Tuple[TroopType, TroopType]] = []
        
        # 复制兵力用于计算
        atk = attacker.copy()
        dfd = defender.copy()
        
        # 1. 克制匹配：骑兵 vs 步兵
        count = min(atk.cavalry, dfd.infantry)
        matches.extend([(TroopType.CAVALRY, TroopType.INFANTRY)] * count)
        atk.cavalry -= count
        dfd.infantry -= count
        
        # 2. 克制匹配：步兵 vs 装甲
        count = min(atk.infantry, dfd.armor)
        matches.extend([(TroopType.INFANTRY, TroopType.ARMOR)] * count)
        atk.infantry -= count
        dfd.armor -= count
        
        # 3. 克制匹配：装甲 vs 骑兵
        count = min(atk.armor, dfd.cavalry)
        matches.extend([(TroopType.ARMOR, TroopType.CAVALRY)] * count)
        atk.armor -= count
        dfd.cavalry -= count
        
        # 4. 相同兵种匹配
        for troop_type in TroopType:
            atk_count = atk.get_by_type(troop_type)
            dfd_count = dfd.get_by_type(troop_type)
            count = min(atk_count, dfd_count)
            matches.extend([(troop_type, troop_type)] * count)
            atk.subtract_by_type(troop_type, count)
            dfd.subtract_by_type(troop_type, count)
        
        # 5. 剩余兵力匹配（被克制匹配）
        # 骑兵 vs 装甲（骑兵被克）
        count = min(atk.cavalry, dfd.armor)
        matches.extend([(TroopType.CAVALRY, TroopType.ARMOR)] * count)
        atk.cavalry -= count
        dfd.armor -= count
        
        # 步兵 vs 骑兵（步兵被克）
        count = min(atk.infantry, dfd.cavalry)
        matches.extend([(TroopType.INFANTRY, TroopType.CAVALRY)] * count)
        atk.infantry -= count
        dfd.cavalry -= count
        
        # 装甲 vs 步兵（装甲被克）
        count = min(atk.armor, dfd.infantry)
        matches.extend([(TroopType.ARMOR, TroopType.INFANTRY)] * count)
        atk.armor -= count
        dfd.infantry -= count
        
        return matches, atk, dfd
    
    @staticmethod
    def calculate_damage(atk_type: TroopType, dfd_type: TroopType) -> Tuple[int, int]:
        """
        计算单次匹配的伤害
        返回: (进攻方损失, 防守方损失)
        """
        if TroopType.is_counter(atk_type, dfd_type):
            # 进攻方克制防守方
            return (1, 2)
        elif TroopType.is_counter(dfd_type, atk_type):
            # 防守方克制进攻方
            return (2, 1)
        else:
            # 相同兵种
            return (1, 1)
