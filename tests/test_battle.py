import pytest
from war_simulator.logic.battle import BattleManager, BattleResult
from war_simulator.logic.matcher import BattleMatcher
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType


class TestBattleImmediateWin:
    
    @pytest.mark.parametrize("a_troops, b_troops", [
        ((0, 0, 0), (5, 3, 2)),
        ((10, 0, 0), (0, 0, 0)),
        ((0, 0, 0), (1, 1, 1)),
        ((0, 0, 0), (0, 0, 0)),
    ])
    def test_zero_troops_immediate_win(self, a_troops, b_troops):
        factions = {
            "A": Faction(id="A", name="势力A", color="#FF0000"),
            "B": Faction(id="B", name="势力B", color="#0000FF"),
        }
        
        a_cav, a_inf, a_arm = a_troops
        b_cav, b_inf, b_arm = b_troops
        
        road = Road(
            id=1,
            town1_id=1,
            town2_id=2,
            town1_faction="A",
            town2_faction="B"
        )
        road.set_faction_troops("A", TroopForce(a_cav, a_inf, a_arm))
        road.set_faction_troops("B", TroopForce(b_cav, b_inf, b_arm))
        
        roads = [road]
        battle_manager = BattleManager(factions, roads)
        
        result = battle_manager.execute_next_battle()
        
        assert result is not None
        
        a_total = sum(a_troops)
        b_total = sum(b_troops)
        
        if a_total == 0 and b_total == 0:
            assert result.winner is None, "双方兵力都为零时应该是平局"
        elif a_total == 0:
            assert result.winner == "B", f"A方兵力为零时，B方应获胜，但实际胜者是: {result.winner}"
        elif b_total == 0:
            assert result.winner == "A", f"B方兵力为零时，A方应获胜，但实际胜者是: {result.winner}"


class TestDamageMultiplier:
    
    @pytest.mark.parametrize("atk_type, dfd_type, expected_atk_loss, expected_dfd_loss", [
        (TroopType.CAVALRY, TroopType.INFANTRY, 1, 2),
        (TroopType.INFANTRY, TroopType.ARMOR, 1, 2),
        (TroopType.ARMOR, TroopType.CAVALRY, 1, 2),
        (TroopType.INFANTRY, TroopType.CAVALRY, 2, 1),
        (TroopType.ARMOR, TroopType.INFANTRY, 2, 1),
        (TroopType.CAVALRY, TroopType.ARMOR, 2, 1),
    ])
    def test_counter_damage_multiplier(
        self, atk_type, dfd_type, expected_atk_loss, expected_dfd_loss
    ):
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        
        if TroopType.is_counter(atk_type, dfd_type):
            assert dfd_loss == 2 * atk_loss, \
                f"当{atk_type}克制{dfd_type}时，防守方应受到双倍伤害"
        
        elif TroopType.is_counter(dfd_type, atk_type):
            assert atk_loss == 2 * dfd_loss, \
                f"当{atk_type}被{dfd_type}克制时，进攻方应受到双倍伤害"


class TestCalculateEffectivePower:
    
    def test_calculate_effective_power_mixed_enemy(self):
        battle_manager = BattleManager({}, [])
        
        own = TroopForce(cavalry=10, infantry=10, armor=10)
        
        enemy_mixed = TroopForce(cavalry=5, infantry=5, armor=5)
        power_mixed = battle_manager._calculate_effective_power(own, enemy_mixed)
        
        assert power_mixed > 0
        
        enemy_only_cav = TroopForce(cavalry=15, infantry=0, armor=0)
        power_vs_cav = battle_manager._calculate_effective_power(own, enemy_only_cav)
        
        enemy_only_inf = TroopForce(cavalry=0, infantry=15, armor=0)
        power_vs_inf = battle_manager._calculate_effective_power(own, enemy_only_inf)
        
        enemy_only_arm = TroopForce(cavalry=0, infantry=0, armor=15)
        power_vs_arm = battle_manager._calculate_effective_power(own, enemy_only_arm)
        
        print(f"vs骑兵: {power_vs_cav}, vs步兵: {power_vs_inf}, vs装甲: {power_vs_arm}")
    
    @pytest.mark.parametrize("own_troops, enemy_troops, expected_relation", [
        ((10, 0, 0), (0, 10, 0), "greater"),
        ((10, 0, 0), (0, 0, 10), "less"),
        ((0, 10, 0), (0, 0, 10), "greater"),
        ((0, 10, 0), (10, 0, 0), "less"),
        ((0, 0, 10), (10, 0, 0), "greater"),
        ((0, 0, 10), (0, 10, 0), "less"),
    ])
    def test_calculate_effective_power_counter_relations(
        self, own_troops, enemy_troops, expected_relation
    ):
        battle_manager = BattleManager({}, [])
        
        cav1, inf1, arm1 = own_troops
        cav2, inf2, arm2 = enemy_troops
        
        own = TroopForce(cavalry=cav1, infantry=inf1, armor=arm1)
        enemy = TroopForce(cavalry=cav2, infantry=inf2, armor=arm2)
        
        power = battle_manager._calculate_effective_power(own, enemy)
        base_power = 10.0
        
        if expected_relation == "greater":
            assert power > base_power, \
                f"当存在克制关系时有效战力应大于基础值10，但实际为{power}"
        elif expected_relation == "less":
            assert power < base_power, \
                f"当被克制时有效战力应小于基础值10，但实际为{power}"
    
    def test_calculate_effective_power_with_mixed_enemy(self):
        battle_manager = BattleManager({}, [])
        
        own = TroopForce(cavalry=10, infantry=0, armor=0)
        enemy_inf = TroopForce(cavalry=0, infantry=5, armor=0)
        power_vs_inf = battle_manager._calculate_effective_power(own, enemy_inf)
        
        own = TroopForce(cavalry=10, infantry=0, armor=0)
        enemy_arm = TroopForce(cavalry=0, infantry=0, armor=5)
        power_vs_arm = battle_manager._calculate_effective_power(own, enemy_arm)
        
        assert power_vs_inf > power_vs_arm, \
            f"骑兵对步兵的有效战力应高于对装甲的有效战力: vs步兵={power_vs_inf}, vs装甲={power_vs_arm}"
