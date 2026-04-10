import pytest
from war_simulator.logic.matcher import BattleMatcher
from war_simulator.models import TroopForce, TroopType


class TestTroopTypeCounter:
    
    def test_counter_relationship_asymmetry(self):
        all_types = list(TroopType)
        
        for atk_type in all_types:
            for dfd_type in all_types:
                if atk_type != dfd_type:
                    atk_counters_dfd = TroopType.is_counter(atk_type, dfd_type)
                    dfd_counters_atk = TroopType.is_counter(dfd_type, atk_type)
                    
                    if atk_counters_dfd:
                        assert not dfd_counters_atk, \
                            f"兵种克制关系不对称: {atk_type}克制{dfd_type}，但{dfd_type}也克制{atk_type}"
    
    def test_all_counter_relationships_defined(self):
        assert TroopType.is_counter(TroopType.CAVALRY, TroopType.INFANTRY), \
            "骑兵应该克制步兵"
        assert TroopType.is_counter(TroopType.INFANTRY, TroopType.ARMOR), \
            "步兵应该克制装甲兵"
        assert TroopType.is_counter(TroopType.ARMOR, TroopType.CAVALRY), \
            "装甲兵应该克制骑兵"
        
        all_types = list(TroopType)
        for troop_type in all_types:
            countered = TroopType.get_counter(troop_type)
            assert countered in all_types
            assert countered != troop_type, f"兵种不应该克制自己: {troop_type}"


class TestBattleMatcher:
    
    def test_no_same_faction_matching_in_result(self):
        from itertools import product
        
        all_type_pairs = list(product(TroopType, TroopType))
        
        for atk_type, dfd_type in all_type_pairs:
            attacker = TroopForce()
            defender = TroopForce()
            attacker.set_by_type(atk_type, 10)
            defender.set_by_type(dfd_type, 10)
            
            matches, _, _ = BattleMatcher.match_troops(attacker, defender)
            
            for matched_atk, matched_dfd in matches:
                assert matched_atk in TroopType, f"匹配的进攻方兵种无效: {matched_atk}"
                assert matched_dfd in TroopType, f"匹配的防守方兵种无效: {matched_dfd}"
    
    def test_matches_only_contain_valid_troop_types(self):
        attacker = TroopForce(cavalry=5, infantry=3, armor=4)
        defender = TroopForce(cavalry=2, infantry=6, armor=3)
        
        matches, remaining_atk, remaining_dfd = BattleMatcher.match_troops(
            attacker, defender
        )
        
        for matched_atk, matched_dfd in matches:
            assert isinstance(matched_atk, TroopType)
            assert isinstance(matched_dfd, TroopType)
        
        total_atk_matched = len(matches)
        max_possible_matches = max(attacker.total(), defender.total())
        assert total_atk_matched <= max_possible_matches
        
        assert remaining_atk.total() + sum(1 for a, _ in matches) <= attacker.total()
        assert remaining_dfd.total() + sum(1 for _, d in matches) <= defender.total()
    
    @pytest.mark.parametrize("initial_atk, initial_dfd", [
        ((5, 0, 0), (0, 5, 0)),
        ((3, 3, 3), (3, 3, 3)),
        ((10, 0, 0), (0, 0, 10)),
        ((0, 10, 0), (10, 0, 0)),
    ])
    def test_matching_troop_conservation(self, initial_atk, initial_dfd):
        atk_cav, atk_inf, atk_arm = initial_atk
        dfd_cav, dfd_inf, dfd_arm = initial_dfd
        
        attacker = TroopForce(cavalry=atk_cav, infantry=atk_inf, armor=atk_arm)
        defender = TroopForce(cavalry=dfd_cav, infantry=dfd_inf, armor=dfd_arm)
        
        atk_initial_total = attacker.total()
        dfd_initial_total = defender.total()
        
        matches, remaining_atk, remaining_dfd = BattleMatcher.match_troops(
            attacker, defender
        )
        
        matched_atk_counts = {t: 0 for t in TroopType}
        matched_dfd_counts = {t: 0 for t in TroopType}
        for atk_type, dfd_type in matches:
            matched_atk_counts[atk_type] += 1
            matched_dfd_counts[dfd_type] += 1
        
        for t in TroopType:
            assert matched_atk_counts[t] + remaining_atk.get_by_type(t) == \
                   attacker.get_by_type(t), \
                   f"进攻方兵种{t}数量不守恒"
            assert matched_dfd_counts[t] + remaining_dfd.get_by_type(t) == \
                   defender.get_by_type(t), \
                   f"防守方兵种{t}数量不守恒"
    
    @pytest.mark.parametrize("atk_type, dfd_type, expected_damage", [
        (TroopType.CAVALRY, TroopType.INFANTRY, (1, 2)),
        (TroopType.INFANTRY, TroopType.ARMOR, (1, 2)),
        (TroopType.ARMOR, TroopType.CAVALRY, (1, 2)),
        (TroopType.INFANTRY, TroopType.CAVALRY, (2, 1)),
        (TroopType.ARMOR, TroopType.INFANTRY, (2, 1)),
        (TroopType.CAVALRY, TroopType.ARMOR, (2, 1)),
        (TroopType.CAVALRY, TroopType.CAVALRY, (1, 1)),
        (TroopType.INFANTRY, TroopType.INFANTRY, (1, 1)),
        (TroopType.ARMOR, TroopType.ARMOR, (1, 1)),
    ])
    def test_calculate_damage(self, atk_type, dfd_type, expected_damage):
        damage = BattleMatcher.calculate_damage(atk_type, dfd_type)
        assert damage == expected_damage, \
            f"{atk_type} vs {dfd_type} 伤害计算错误: 期望{expected_damage}, 实际{damage}"
