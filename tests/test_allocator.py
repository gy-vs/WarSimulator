import pytest
import random
from war_simulator.logic.allocator import TroopAllocator, AllocationError
from war_simulator.models import Faction, Town, TroopForce, TroopType


class TestRandomSplit:
    
    @pytest.mark.parametrize("total, parts", [
        (3, 5),
        (2, 10),
        (1, 3),
        (0, 5),
        (4, 10),
    ])
    def test_random_split_total_less_than_parts(self, total, parts):
        result = TroopAllocator.random_split(total, parts)
        
        assert len(result) == parts
        assert sum(result) == total
        
        if total > 0:
            non_zero_count = sum(1 for x in result if x > 0)
            assert non_zero_count == total
            for x in result:
                assert x in (0, 1)
    
    @pytest.mark.parametrize("total, parts", [
        (100, 3),
        (50, 5),
        (10, 2),
        (1, 1),
        (0, 3),
        (1000, 10),
        (7, 3),
    ])
    def test_random_split_sum_conservation(self, total, parts):
        result = TroopAllocator.random_split(total, parts)
        
        assert len(result) == parts
        assert sum(result) == max(0, total)
        
        for x in result:
            assert x >= 0
    
    def test_random_split_parts_zero(self):
        result = TroopAllocator.random_split(100, 0)
        assert result == []
    
    def test_random_split_parts_one(self):
        result = TroopAllocator.random_split(100, 1)
        assert result == [100]
        
        result = TroopAllocator.random_split(-5, 1)
        assert result == [0]
    
    def test_random_split_negative_parts(self):
        with pytest.raises(ValueError, match="份数不能为负数"):
            TroopAllocator.random_split(100, -1)


class TestTownAllocation:
    
    def test_allocate_troops_to_towns_each_town_gets_troops(self):
        faction = Faction(
            id="A",
            name="势力A",
            color="#FF0000",
            total_troops=TroopForce(cavalry=10, infantry=20, armor=15)
        )
        
        for i in range(3):
            faction.add_town(Town(id=i, faction_id="A"))
        
        TroopAllocator.allocate_troops_to_towns(faction)
        
        for town in faction.towns:
            total_troops = town.troops.total()
            assert total_troops > 0, f"城镇{town.name}没有分配到任何兵力"
        
        total_allocated = sum(town.troops.total() for town in faction.towns)
        assert total_allocated == faction.total_troops.total()
    
    def test_allocate_troops_to_towns_zero_towns(self):
        faction = Faction(
            id="A",
            name="势力A",
            color="#FF0000",
            total_troops=TroopForce(cavalry=10, infantry=20, armor=15)
        )
        
        TroopAllocator.allocate_troops_to_towns(faction)
        
        assert len(faction.towns) == 0
    
    @pytest.mark.parametrize("troop_counts", [
        (100, 200, 150),
        (10, 0, 5),
        (0, 0, 0),
        (1, 1, 1),
    ])
    def test_allocate_troops_sum_conservation_after_allocation(self, troop_counts):
        cav, inf, arm = troop_counts
        faction = Faction(
            id="A",
            name="势力A",
            color="#FF0000",
            total_troops=TroopForce(cavalry=cav, infantry=inf, armor=arm)
        )
        
        for i in range(5):
            faction.add_town(Town(id=i, faction_id="A"))
        
        TroopAllocator.allocate_troops_to_towns(faction)
        
        total_cav = sum(town.troops.cavalry for town in faction.towns)
        total_inf = sum(town.troops.infantry for town in faction.towns)
        total_arm = sum(town.troops.armor for town in faction.towns)
        
        assert total_cav == cav, f"骑兵分配不一致: 期望{cav}, 实际{total_cav}"
        assert total_inf == inf, f"步兵分配不一致: 期望{inf}, 实际{total_inf}"
        assert total_arm == arm, f"装甲分配不一致: 期望{arm}, 实际{total_arm}"
