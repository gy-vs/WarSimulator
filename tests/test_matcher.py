import pytest
from war_simulator.logic.matcher import BattleMatcher
from war_simulator.models import TroopForce, TroopType


class TestTroopCounter:
    def test_counter_relationship_completeness(self):
        all_types = list(TroopType)
        
        for troop_type in all_types:
            countered = TroopType.get_counter(troop_type)
            assert countered in all_types
    
    @pytest.mark.parametrize("a,b", [
        (TroopType.CAVALRY, TroopType.INFANTRY),
        (TroopType.INFANTRY, TroopType.ARMOR),
        (TroopType.ARMOR, TroopType.CAVALRY),
    ])
    def test_counter_relationship_asymmetry(self, a: TroopType, b: TroopType):
        assert TroopType.is_counter(a, b)
        assert not TroopType.is_counter(b, a)
    
    def test_no_self_counter(self):
        for troop_type in TroopType:
            assert not TroopType.is_counter(troop_type, troop_type)


class TestBattleMatching:
    @pytest.mark.parametrize("attacker,defender", [
        (TroopForce(cavalry=10, infantry=0, armor=0), TroopForce(cavalry=0, infantry=10, armor=0)),
        (TroopForce(cavalry=0, infantry=10, armor=0), TroopForce(cavalry=0, infantry=0, armor=10)),
        (TroopForce(cavalry=0, infantry=0, armor=10), TroopForce(cavalry=10, infantry=0, armor=0)),
        (TroopForce(cavalry=5, infantry=5, armor=5), TroopForce(cavalry=5, infantry=5, armor=5)),
    ])
    def test_counter_relationships_in_matching(self, attacker: TroopForce, defender: TroopForce):
        matches, _, _ = BattleMatcher.match_troops(attacker, defender)
        
        for atk_type, dfd_type in matches:
            assert atk_type in [TroopType.CAVALRY, TroopType.INFANTRY, TroopType.ARMOR]
            assert dfd_type in [TroopType.CAVALRY, TroopType.INFANTRY, TroopType.ARMOR]
    
    @pytest.mark.parametrize("atk_cavalry,atk_infantry,atk_armor,dfd_cavalry,dfd_infantry,dfd_armor", [
        (10, 0, 0, 10, 0, 0),
        (0, 10, 0, 0, 10, 0),
        (0, 0, 10, 0, 0, 10),
    ])
    def test_same_type_matching(self, atk_cavalry: int, atk_infantry: int, atk_armor: int,
                               dfd_cavalry: int, dfd_infantry: int, dfd_armor: int):
        attacker = TroopForce(cavalry=atk_cavalry, infantry=atk_infantry, armor=atk_armor)
        defender = TroopForce(cavalry=dfd_cavalry, infantry=dfd_infantry, armor=dfd_armor)
        
        matches, atk_remain, dfd_remain = BattleMatcher.match_troops(attacker, defender)
        
        same_type_matches = [(a, b) for a, b in matches if a == b]
        assert len(same_type_matches) > 0
        assert len(same_type_matches) == min(atk_cavalry + atk_infantry + atk_armor, 
                                              dfd_cavalry + dfd_infantry + dfd_armor)


class TestDamageCalculation:
    @pytest.mark.parametrize("atk_type,dfd_type,expected_atk_loss,expected_dfd_loss", [
        (TroopType.CAVALRY, TroopType.INFANTRY, 1, 2),
        (TroopType.INFANTRY, TroopType.ARMOR, 1, 2),
        (TroopType.ARMOR, TroopType.CAVALRY, 1, 2),
    ])
    def test_counter_damage_multiplier_attacker_advantage(self, atk_type: TroopType, dfd_type: TroopType,
                                                          expected_atk_loss: int, expected_dfd_loss: int):
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        assert atk_loss == expected_atk_loss
        assert dfd_loss == expected_dfd_loss
        assert dfd_loss == 2 * atk_loss
    
    @pytest.mark.parametrize("atk_type,dfd_type", [
        (TroopType.CAVALRY, TroopType.CAVALRY),
        (TroopType.INFANTRY, TroopType.INFANTRY),
        (TroopType.ARMOR, TroopType.ARMOR),
    ])
    def test_equal_damage_for_same_types(self, atk_type: TroopType, dfd_type: TroopType):
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        assert atk_loss == 1
        assert dfd_loss == 1
    
    @pytest.mark.parametrize("atk_type,dfd_type", [
        (TroopType.INFANTRY, TroopType.CAVALRY),
        (TroopType.ARMOR, TroopType.INFANTRY),
        (TroopType.CAVALRY, TroopType.ARMOR),
    ])
    def test_counter_damage_multiplier_defender_advantage(self, atk_type: TroopType, dfd_type: TroopType):
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        assert atk_loss == 2
        assert dfd_loss == 1
        assert atk_loss == 2 * dfd_loss
