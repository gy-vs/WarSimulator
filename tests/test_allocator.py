import pytest
from typing import List
from war_simulator.logic.allocator import TroopAllocator, AllocationError
from war_simulator.models import Faction, Town, TroopForce, TroopType


class TestRandomSplit:
    @pytest.mark.parametrize("total,parts", [
        (3, 5),
        (2, 10),
        (1, 3),
        (0, 5),
        (4, 10),
    ])
    def test_random_split_total_less_than_parts(self, total: int, parts: int):
        result = TroopAllocator.random_split(total, parts)
        
        assert len(result) == parts
        
        if total > 0:
            assert sum(1 for x in result if x == 1) == total
            assert sum(1 for x in result if x == 0) == parts - total
        else:
            assert all(x == 0 for x in result)
    
    @pytest.mark.parametrize("total,parts", [
        (100, 3),
        (50, 5),
        (10, 10),
        (1, 1),
        (0, 3),
        (5, 2),
        (7, 4),
        (1000, 10),
    ])
    def test_split_sum_conservation(self, total: int, parts: int):
        for _ in range(10):
            result = TroopAllocator.random_split(total, parts)
            assert sum(result) == max(0, total)
            assert len(result) == parts
            assert all(x >= 0 for x in result)


class TestTroopAllocation:
    @pytest.fixture
    def sample_faction(self) -> Faction:
        faction = Faction(
            id="A",
            name="红军",
            color="#FF0000",
            total_troops=TroopForce(cavalry=100, infantry=100, armor=100)
        )
        faction.add_town(Town(id=1, faction_id="A", position=(0.2, 0.3)))
        faction.add_town(Town(id=2, faction_id="A", position=(0.5, 0.3)))
        faction.add_town(Town(id=3, faction_id="A", position=(0.8, 0.3)))
        return faction
    
    def test_allocate_troops_to_towns_all_towns_have_troops(self, sample_faction: Faction):
        TroopAllocator.allocate_troops_to_towns(sample_faction)
        
        for town in sample_faction.towns:
            assert town.troops.total() > 0
            assert town.troops.cavalry >= 0
            assert town.troops.infantry >= 0
            assert town.troops.armor >= 0
    
    def test_allocate_troops_sum_conservation(self, sample_faction: Faction):
        expected_cavalry = sample_faction.total_troops.cavalry
        expected_infantry = sample_faction.total_troops.infantry
        expected_armor = sample_faction.total_troops.armor
        
        TroopAllocator.allocate_troops_to_towns(sample_faction)
        
        actual_cavalry = sum(t.troops.cavalry for t in sample_faction.towns)
        actual_infantry = sum(t.troops.infantry for t in sample_faction.towns)
        actual_armor = sum(t.troops.armor for t in sample_faction.towns)
        
        assert actual_cavalry == expected_cavalry
        assert actual_infantry == expected_infantry
        assert actual_armor == expected_armor
    
    @pytest.mark.parametrize("troop_counts", [
        (10, 10, 10),
        (50, 0, 50),
        (0, 100, 0),
        (1, 1, 1),
    ])
    def test_allocate_different_troop_combinations(self, troop_counts: tuple):
        cavalry, infantry, armor = troop_counts
        faction = Faction(
            id="B",
            name="蓝军",
            color="#0000FF",
            total_troops=TroopForce(cavalry=cavalry, infantry=infantry, armor=armor)
        )
        faction.add_town(Town(id=1, faction_id="B", position=(0.2, 0.3)))
        faction.add_town(Town(id=2, faction_id="B", position=(0.5, 0.3)))
        
        if cavalry + infantry + armor > 0:
            TroopAllocator.allocate_troops_to_towns(faction)
            
            actual_cavalry = sum(t.troops.cavalry for t in faction.towns)
            actual_infantry = sum(t.troops.infantry for t in faction.towns)
            actual_armor = sum(t.troops.armor for t in faction.towns)
            
            assert actual_cavalry == cavalry
            assert actual_infantry == infantry
            assert actual_armor == armor
