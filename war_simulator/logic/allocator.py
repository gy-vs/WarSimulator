"""兵力分配器"""
import random
import logging
from typing import List, Dict
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType

logger = logging.getLogger(__name__)


class AllocationError(Exception):
    """兵力分配错误"""
    pass


class TroopAllocator:
    """兵力随机分配器"""
    
    @staticmethod
    def random_split(total: int, parts: int) -> List[int]:
        """
        将总数随机分成指定份数
        
        Args:
            total: 要分配的总数
            parts: 分成的份数
            
        Returns:
            分配结果列表，保证总和等于total
            
        Raises:
            ValueError: 当parts为负数时
            AllocationError: 当分配失败时
        """
        if parts < 0:
            raise ValueError(f"份数不能为负数: {parts}")
        if parts == 0:
            return []
        if parts == 1:
            return [max(0, total)]
        if total <= 0:
            return [0] * parts
        
        # 当 total 较小时，使用简单的逐个分配
        if total < parts:
            result = [0] * parts
            indices = random.sample(range(parts), total)
            for idx in indices:
                result[idx] = 1
            return result
        
        # 使用分割点算法
        split_points = sorted([random.randint(0, total) for _ in range(parts - 1)])
        split_points = [0] + split_points + [total]
        
        result = [split_points[i + 1] - split_points[i] for i in range(parts)]
        
        # 验证并修正
        actual_sum = sum(result)
        if actual_sum != total:
            result[-1] += (total - actual_sum)
        
        # 最终验证
        if sum(result) != total:
            raise AllocationError(f"分配失败: 期望{total}, 实际{sum(result)}")
        
        return result
    
    @staticmethod
    def allocate_troops_to_towns(faction: Faction) -> None:
        """将势力总兵力分配到各城镇"""
        town_count = len(faction.towns)
        if town_count == 0:
            logger.warning(f"势力{faction.id}没有城镇，跳过分配")
            return
        
        for troop_type in TroopType:
            total = faction.total_troops.get_by_type(troop_type)
            splits = TroopAllocator.random_split(total, town_count)
            
            for i, town in enumerate(faction.towns):
                town.troops.add_by_type(troop_type, splits[i])
        
        # 验证分配结果
        total_allocated = TroopForce()
        for town in faction.towns:
            total_allocated.cavalry += town.troops.cavalry
            total_allocated.infantry += town.troops.infantry
            total_allocated.armor += town.troops.armor
        
        if total_allocated.total() != faction.total_troops.total():
            raise AllocationError(
                f"势力{faction.id}兵力分配不一致: "
                f"期望{faction.total_troops.total()}, 实际{total_allocated.total()}"
            )
    
    @staticmethod
    def allocate_town_troops_to_roads(town: Town, enemy_roads: List[Road]) -> None:
        """将城镇兵力分配到敌对道路"""
        road_count = len(enemy_roads)
        if road_count == 0:
            return
        
        for troop_type in TroopType:
            total = town.troops.get_by_type(troop_type)
            splits = TroopAllocator.random_split(total, road_count)
            
            for i, road in enumerate(enemy_roads):
                alloc = TroopForce()
                alloc.set_by_type(troop_type, splits[i])
                town.allocate_to_road(road.id, alloc)
    
    @staticmethod
    def allocate_all(factions: Dict[str, Faction], roads: List[Road]) -> None:
        """执行完整的兵力分配流程"""
        town_map: Dict[int, Town] = {}
        
        try:
            # 1. 将势力总兵力分配到城镇
            for faction in factions.values():
                TroopAllocator.allocate_troops_to_towns(faction)
            
            # 2. 建立城镇映射
            for faction in factions.values():
                for town in faction.towns:
                    town_map[town.id] = town
            
            # 3. 将城镇兵力分配到敌对道路
            for faction in factions.values():
                for town in faction.towns:
                    enemy_roads = [
                        road for road in roads
                        if road.is_cross_faction and (road.town1_id == town.id or road.town2_id == town.id)
                    ]
                    TroopAllocator.allocate_town_troops_to_roads(town, enemy_roads)
            
            # 4. 汇总各道路上各势力的兵力
            for road in roads:
                if not road.is_cross_faction:
                    continue
                
                town1 = town_map.get(road.town1_id)
                town2 = town_map.get(road.town2_id)
                
                if not town1 or not town2:
                    raise AllocationError(f"道路{road.id}的城镇不存在: town1={road.town1_id}, town2={road.town2_id}")
                
                road.set_faction_troops(town1.faction_id, town1.get_road_allocation(road.id))
                road.set_faction_troops(town2.faction_id, town2.get_road_allocation(road.id))
                
        except AllocationError:
            # 清理已分配的数据
            for faction in factions.values():
                for town in faction.towns:
                    town.troops = TroopForce()
                    town.road_allocations.clear()
            for road in roads:
                road.faction_troops.clear()
            raise
        except Exception as e:
            # 清理并包装异常
            for faction in factions.values():
                for town in faction.towns:
                    town.troops = TroopForce()
                    town.road_allocations.clear()
            for road in roads:
                road.faction_troops.clear()
            raise AllocationError(f"兵力分配失败: {e}") from e
