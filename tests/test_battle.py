import pytest
from war_simulator.logic.battle import BattleManager
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType


class TestEffectivePowerCalculation:
    @pytest.fixture
    def battle_manager(self) -> BattleManager:
        faction_a = Faction(id="A", name="红军", color="#FF0000")
        faction_b = Faction(id="B", name="蓝军", color="#0000FF")
        factions = {"A": faction_a, "B": faction_b}
        return BattleManager(factions, [])
    
    @pytest.mark.parametrize("own,enemy,expected_power_range", [
        ((10, 0, 0), (0, 10, 0), (14.0, 16.0)),
        ((0, 10, 0), (0, 0, 10), (14.0, 16.0)),
        ((0, 0, 10), (10, 0, 0), (14.0, 16.0)),
    ])
    def test_counter_power_bonus(self, own: tuple, enemy: tuple, 
                                  expected_power_range: tuple, battle_manager: BattleManager):
        own_force = TroopForce(cavalry=own[0], infantry=own[1], armor=own[2])
        enemy_force = TroopForce(cavalry=enemy[0], infantry=enemy[1], armor=enemy[2])
        
        power = battle_manager._calculate_effective_power(own_force, enemy_force)
        
        min_p, max_p = expected_power_range
        assert min_p <= power <= max_p
    
    @pytest.mark.parametrize("own,enemy,expected_power_range", [
        ((10, 0, 0), (0, 0, 10), (6.0, 8.0)),
        ((0, 10, 0), (10, 0, 0), (6.0, 8.0)),
        ((0, 0, 10), (0, 10, 0), (6.0, 8.0)),
    ])
    def test_counter_penalty(self, own: tuple, enemy: tuple, 
                              expected_power_range: tuple, battle_manager: BattleManager):
        own_force = TroopForce(cavalry=own[0], infantry=own[1], armor=own[2])
        enemy_force = TroopForce(cavalry=enemy[0], infantry=enemy[1], armor=enemy[2])
        
        power = battle_manager._calculate_effective_power(own_force, enemy_force)
        
        min_p, max_p = expected_power_range
        assert min_p <= power <= max_p
    
    @pytest.mark.parametrize("own,enemy", [
        ((10, 10, 0), (5, 5, 5)),
        ((5, 5, 5), (10, 0, 10)),
        ((10, 0, 10), (0, 10, 0)),
    ])
    def test_mixed_enemy_troops_calculation(self, own: tuple, enemy: tuple, 
                                             battle_manager: BattleManager):
        own_force = TroopForce(cavalry=own[0], infantry=own[1], armor=own[2])
        enemy_force = TroopForce(cavalry=enemy[0], infantry=enemy[1], armor=enemy[2])
        
        power = battle_manager._calculate_effective_power(own_force, enemy_force)
        
        assert power >= 0
        expected_base = own[0] + own[1] + own[2]
        assert power > 0 if expected_base > 0 else True


class TestImmediateVictory:
    @pytest.fixture
    def factions(self) -> dict:
        return {
            "A": Faction(id="A", name="红军", color="#FF0000"),
            "B": Faction(id="B", name="蓝军", color="#0000FF"),
        }
    
    def create_road_with_troops(self, town1_alloc: TroopForce, town2_alloc: TroopForce) -> Road:
        road = Road(
            id=1,
            town1_id=1,
            town2_id=2,
            town1_faction="A",
            town2_faction="B"
        )
        road.set_faction_troops("A", town1_alloc)
        road.set_faction_troops("B", town2_alloc)
        return road
    
    @pytest.mark.parametrize("a_troops,b_troops,expected_winner", [
        ((0, 0, 0), (10, 10, 10), "B"),
        ((10, 10, 10), (0, 0, 0), "A"),
        ((0, 0, 0), (1, 0, 0), "B"),
        ((0, 1, 0), (0, 0, 0), "A"),
    ])
    def test_zero_force_immediate_victory(self, a_troops: tuple, b_troops: tuple, 
                                           expected_winner: str, factions: dict):
        a_force = TroopForce(cavalry=a_troops[0], infantry=a_troops[1], armor=a_troops[2])
        b_force = TroopForce(cavalry=b_troops[0], infantry=b_troops[1], armor=b_troops[2])
        
        road = self.create_road_with_troops(a_force, b_force)
        manager = BattleManager(factions, [road])
        result = manager.execute_next_battle()
        
        assert result is not None
        assert result.winner == expected_winner
        
        if expected_winner == "A":
            assert (result.attacker_faction == "A" and result.attacker_remaining.total() > 0) or \
                   (result.defender_faction == "A" and result.defender_remaining.total() > 0)
        else:
            assert (result.attacker_faction == "B" and result.attacker_remaining.total() > 0) or \
                   (result.defender_faction == "B" and result.defender_remaining.total() > 0)


class TestDamageMultipliers:
    @pytest.fixture
    def factions(self) -> dict:
        return {
            "A": Faction(id="A", name="红军", color="#FF0000"),
            "B": Faction(id="B", name="蓝军", color="#0000FF"),
        }
    
    def create_road_with_troops(self, town1_alloc: TroopForce, town2_alloc: TroopForce) -> Road:
        road = Road(
            id=1,
            town1_id=1,
            town2_id=2,
            town1_faction="A",
            town2_faction="B"
        )
        road.set_faction_troops("A", town1_alloc)
        road.set_faction_troops("B", town2_alloc)
        return road
    
    @pytest.mark.parametrize("attacker_troops,defender_troops", [
        ((5, 0, 0), (0, 5, 0)),
        ((0, 5, 0), (0, 0, 5)),
        ((0, 0, 5), (5, 0, 0)),
    ])
    def test_counter_damage_effect(self, attacker_troops: tuple, defender_troops: tuple, factions: dict):
        atk_force = TroopForce(
            cavalry=attacker_troops[0],
            infantry=attacker_troops[1],
            armor=attacker_troops[2]
        )
        dfd_force = TroopForce(
            cavalry=defender_troops[0],
            infantry=defender_troops[1],
            armor=defender_troops[2]
        )
        
        road = self.create_road_with_troops(atk_force, dfd_force)
        
        manager = BattleManager(factions, [road])
        result = manager.execute_next_battle()
        
        assert result is not None
        initial_attacker_total = result.attacker_initial.total()
        initial_defender_total = result.defender_initial.total()
        attacker_loss = initial_attacker_total - result.attacker_remaining.total()
        defender_loss = initial_defender_total - result.defender_remaining.total()
        
        assert attacker_loss >= 0
        assert defender_loss >= 0
        assert defender_loss >= attacker_loss if initial_attacker_total > 0 else True
