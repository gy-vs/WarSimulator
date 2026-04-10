"""战斗配对器单元测试"""
import pytest
from war_simulator.logic.matcher import BattleMatcher
from war_simulator.models import TroopForce, TroopType


class TestCounterRelationships:
    """测试兵种克制关系"""

    @pytest.mark.parametrize("attacker,defender", [
        (TroopType.CAVALRY, TroopType.INFANTRY),
        (TroopType.INFANTRY, TroopType.ARMOR),
        (TroopType.ARMOR, TroopType.CAVALRY),
    ])
    def test_counter_asymmetry(self, attacker, defender):
        """测试克制关系的非对称性：如果 A 克 B，B 不应同时克 A"""
        # attacker 克制 defender
        assert TroopType.is_counter(attacker, defender) is True
        
        # defender 不应克制 attacker
        assert TroopType.is_counter(defender, attacker) is False

    @pytest.mark.parametrize("troop_type", [
        TroopType.CAVALRY,
        TroopType.INFANTRY,
        TroopType.ARMOR,
    ])
    def test_no_self_counter(self, troop_type):
        """测试兵种不克制自己"""
        assert TroopType.is_counter(troop_type, troop_type) is False

    def test_counter_completeness(self):
        """测试克制关系的完整性：每个兵种都有且仅有一个被克制目标"""
        all_types = list(TroopType)
        
        for troop_type in all_types:
            counter = TroopType.get_counter(troop_type)
            # 每个兵种都有被克制的目标
            assert counter in all_types
            # 被克制的目标不是自己
            assert counter != troop_type


class TestMatchTroops:
    """测试 match_troops 方法"""

    @pytest.mark.parametrize("atk_cav,atk_inf,atk_arm,dfd_cav,dfd_inf,dfd_arm", [
        (10, 0, 0, 0, 10, 0),   # 骑兵 vs 步兵（克制）
        (0, 10, 0, 0, 0, 10),   # 步兵 vs 装甲（克制）
        (0, 0, 10, 10, 0, 0),   # 装甲 vs 骑兵（克制）
        (5, 5, 5, 5, 5, 5),     # 混编
        (10, 10, 10, 5, 5, 5),  # 进攻方优势
        (5, 5, 5, 10, 10, 10),  # 防守方优势
    ])
    def test_no_same_faction_match(self, atk_cav, atk_inf, atk_arm, dfd_cav, dfd_inf, dfd_arm):
        """测试配对结果中不应出现同阵营的兵种互相配对（即进攻方和防守方必须有兵种）"""
        attacker = TroopForce(cavalry=atk_cav, infantry=atk_inf, armor=atk_arm)
        defender = TroopForce(cavalry=dfd_cav, infantry=dfd_inf, armor=dfd_arm)
        
        matches, atk_remain, dfd_remain = BattleMatcher.match_troops(attacker, defender)
        
        # 每个配对都应该是 (进攻方兵种, 防守方兵种)
        for atk_type, dfd_type in matches:
            # 进攻方和防守方都必须有有效的兵种类型
            assert isinstance(atk_type, TroopType)
            assert isinstance(dfd_type, TroopType)

    @pytest.mark.parametrize("atk_cav,atk_inf,atk_arm,dfd_cav,dfd_inf,dfd_arm", [
        (10, 10, 10, 10, 10, 10),
        (5, 0, 0, 0, 5, 0),
        (0, 0, 0, 10, 10, 10),
        (100, 50, 25, 25, 50, 100),
    ])
    def test_match_conservation(self, atk_cav, atk_inf, atk_arm, dfd_cav, dfd_inf, dfd_arm):
        """测试配对后兵力守恒：匹配数 + 剩余 = 原始兵力"""
        attacker = TroopForce(cavalry=atk_cav, infantry=atk_inf, armor=atk_arm)
        defender = TroopForce(cavalry=dfd_cav, infantry=dfd_inf, armor=dfd_arm)
        
        atk_total_before = attacker.total()
        dfd_total_before = defender.total()
        
        matches, atk_remain, dfd_remain = BattleMatcher.match_troops(attacker, defender)
        
        # 计算匹配消耗的兵力
        atk_matched = len(matches)
        dfd_matched = len(matches)
        
        # 进攻方：匹配数 + 剩余 = 原始
        assert atk_matched + atk_remain.total() == atk_total_before
        
        # 防守方：匹配数 + 剩余 = 原始
        assert dfd_matched + dfd_remain.total() == dfd_total_before


class TestCalculateDamage:
    """测试 calculate_damage 方法"""

    @pytest.mark.parametrize("atk_type,dfd_type,expected_atk_loss,expected_dfd_loss", [
        # 克制关系：进攻方克制防守方，防守方受到双倍伤害
        (TroopType.CAVALRY, TroopType.INFANTRY, 1, 2),
        (TroopType.INFANTRY, TroopType.ARMOR, 1, 2),
        (TroopType.ARMOR, TroopType.CAVALRY, 1, 2),
        # 被克制关系：进攻方被防守方克制，进攻方受到双倍伤害
        (TroopType.INFANTRY, TroopType.CAVALRY, 2, 1),
        (TroopType.ARMOR, TroopType.INFANTRY, 2, 1),
        (TroopType.CAVALRY, TroopType.ARMOR, 2, 1),
        # 相同兵种：双方受到相同伤害
        (TroopType.CAVALRY, TroopType.CAVALRY, 1, 1),
        (TroopType.INFANTRY, TroopType.INFANTRY, 1, 1),
        (TroopType.ARMOR, TroopType.ARMOR, 1, 1),
    ])
    def test_damage_calculation(self, atk_type, dfd_type, expected_atk_loss, expected_dfd_loss):
        """测试伤害计算的正确性"""
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        
        assert atk_loss == expected_atk_loss
        assert dfd_loss == expected_dfd_loss

    def test_counter_damage_multiplier(self):
        """测试克制关系下的伤害倍率：被克制方应受到更多伤害"""
        # 骑兵克制步兵
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(TroopType.CAVALRY, TroopType.INFANTRY)
        # 防守方（步兵）受到双倍伤害
        assert dfd_loss == 2
        assert atk_loss == 1
        
        # 步兵克制装甲
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(TroopType.INFANTRY, TroopType.ARMOR)
        assert dfd_loss == 2
        assert atk_loss == 1
        
        # 装甲克制骑兵
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(TroopType.ARMOR, TroopType.CAVALRY)
        assert dfd_loss == 2
        assert atk_loss == 1
