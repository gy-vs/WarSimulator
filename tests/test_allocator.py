"""兵力分配器单元测试"""
import pytest
from war_simulator.logic.allocator import TroopAllocator, AllocationError
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType


class TestRandomSplit:
    """测试 random_split 方法"""

    @pytest.mark.parametrize("total,parts", [
        (0, 5),
        (3, 5),
        (4, 10),
        (1, 100),
    ])
    def test_random_split_total_less_than_parts(self, total, parts):
        """测试 total < parts 时的边界行为"""
        result = TroopAllocator.random_split(total, parts)
        
        # 结果长度应等于 parts
        assert len(result) == parts
        
        # 总和应等于 total
        assert sum(result) == total
        
        # 每个部分只能是 0 或 1（当 total < parts 时）
        for val in result:
            assert val in [0, 1]
        
        # 1 的个数应等于 total
        assert result.count(1) == total

    @pytest.mark.parametrize("total,parts", [
        (100, 5),
        (50, 3),
        (1000, 10),
        (7, 7),
        (10, 1),
        (0, 1),
        (0, 0),
    ])
    def test_random_split_sum_conservation(self, total, parts):
        """测试分配结果的总量守恒"""
        result = TroopAllocator.random_split(total, parts)
        
        # 结果长度应等于 parts
        assert len(result) == parts
        
        # 总和必须等于原始总量
        assert sum(result) == total

    @pytest.mark.parametrize("parts", [-1, -5, -100])
    def test_random_split_negative_parts_raises(self, parts):
        """测试负数份数应抛出 ValueError"""
        with pytest.raises(ValueError, match="份数不能为负数"):
            TroopAllocator.random_split(10, parts)


class TestAllocateTroopsToTowns:
    """测试 allocate_troops_to_towns 方法"""

    @pytest.mark.parametrize("town_count,cavalry,infantry,armor", [
        (1, 100, 50, 30),
        (3, 99, 99, 99),
        (5, 10, 20, 30),
        (10, 5, 5, 5),
    ])
    def test_all_towns_get_allocated(self, town_count, cavalry, infantry, armor):
        """测试城镇分配后每个城镇都被分配了兵力"""
        # 创建势力
        faction = Faction(id="A", name="测试势力", color="#FF0000")
        faction.total_troops = TroopForce(cavalry=cavalry, infantry=infantry, armor=armor)
        
        # 创建城镇
        for i in range(town_count):
            town = Town(id=i, faction_id="A")
            faction.add_town(town)
        
        # 执行分配
        TroopAllocator.allocate_troops_to_towns(faction)
        
        # 验证每个城镇都有兵力（总兵力不为零时）
        total_allocated = TroopForce()
        for town in faction.towns:
            total_allocated.cavalry += town.troops.cavalry
            total_allocated.infantry += town.troops.infantry
            total_allocated.armor += town.troops.armor
        
        # 验证总量守恒
        assert total_allocated.cavalry == cavalry
        assert total_allocated.infantry == infantry
        assert total_allocated.armor == armor

    def test_empty_faction_no_towns(self):
        """测试没有城镇的势力应正常处理"""
        faction = Faction(id="A", name="测试势力", color="#FF0000")
        faction.total_troops = TroopForce(cavalry=100, infantry=50, armor=30)
        
        # 不应抛出异常
        TroopAllocator.allocate_troops_to_towns(faction)
        
        # 兵力应保持不变
        assert faction.total_troops.total() == 180


class TestAllocateTownTroopsToRoads:
    """测试 allocate_town_troops_to_roads 方法"""

    @pytest.mark.parametrize("cavalry,infantry,armor,road_count", [
        (30, 30, 30, 2),
        (10, 20, 30, 3),
        (100, 0, 0, 2),
        (0, 100, 0, 1),
    ])
    def test_road_allocation_sum_conservation(self, cavalry, infantry, armor, road_count):
        """测试道路分配后各道路兵力之和等于城镇总兵力"""
        # 创建城镇
        town = Town(id=1, faction_id="A")
        town.troops = TroopForce(cavalry=cavalry, infantry=infantry, armor=armor)
        
        # 创建道路
        roads = [
            Road(id=i, town1_id=i, town2_id=i+10, town1_faction="A", town2_faction="B")
            for i in range(road_count)
        ]
        
        # 执行分配
        TroopAllocator.allocate_town_troops_to_roads(town, roads)
        
        # 验证各道路兵力之和
        total_allocated = TroopForce()
        for road in roads:
            alloc = town.get_road_allocation(road.id)
            total_allocated.cavalry += alloc.cavalry
            total_allocated.infantry += alloc.infantry
            total_allocated.armor += alloc.armor
        
        assert total_allocated.cavalry == cavalry
        assert total_allocated.infantry == infantry
        assert total_allocated.armor == armor


class TestAllocateAll:
    """测试 allocate_all 完整流程"""

    def test_allocate_all_integration(self):
        """测试完整的兵力分配流程"""
        # 创建势力
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_a.total_troops = TroopForce(cavalry=100, infantry=100, armor=100)

        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        faction_b.total_troops = TroopForce(cavalry=80, infantry=80, armor=80)
        
        # 创建城镇
        town_a1 = Town(id=1, faction_id="A")
        town_a2 = Town(id=2, faction_id="A")
        faction_a.add_town(town_a1)
        faction_a.add_town(town_a2)
        
        town_b1 = Town(id=3, faction_id="B")
        town_b2 = Town(id=4, faction_id="B")
        faction_b.add_town(town_b1)
        faction_b.add_town(town_b2)
        
        factions = {"A": faction_a, "B": faction_b}
        
        # 创建跨势力道路
        roads = [
            Road(id=1, town1_id=1, town2_id=3, town1_faction="A", town2_faction="B"),
            Road(id=2, town1_id=2, town2_id=4, town1_faction="A", town2_faction="B"),
        ]
        
        # 执行完整分配
        TroopAllocator.allocate_all(factions, roads)
        
        # 验证道路上有兵力分配
        for road in roads:
            assert "A" in road.faction_troops
            assert "B" in road.faction_troops
