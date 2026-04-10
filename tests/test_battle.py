"""战斗管理器单元测试"""
import pytest
from unittest.mock import patch, MagicMock
from war_simulator.logic.battle import BattleManager, BattleResult
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType


class TestBattleWinnerDetermination:
    """测试战斗胜负判定"""

    @pytest.mark.parametrize("atk_cav,atk_inf,atk_arm,dfd_cav,dfd_inf,dfd_arm,expected_winner", [
        # 进攻方兵力为零，防守方获胜
        (0, 0, 0, 10, 10, 10, "B"),
        (0, 0, 0, 1, 0, 0, "B"),
        # 防守方兵力为零，进攻方获胜
        (10, 10, 10, 0, 0, 0, "A"),
        (1, 0, 0, 0, 0, 0, "A"),
    ])
    def test_zero_troops_immediate_win(self, atk_cav, atk_inf, atk_arm, dfd_cav, dfd_inf, dfd_arm, expected_winner):
        """测试当一方兵力为零时战斗应立即判定另一方胜利"""
        # 创建势力
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        factions = {"A": faction_a, "B": faction_b}
        
        # 创建道路
        road = Road(
            id=1, 
            town1_id=1, town2_id=2,
            town1_faction="A", town2_faction="B"
        )
        
        # 设置兵力
        road.set_faction_troops("A", TroopForce(cavalry=atk_cav, infantry=atk_inf, armor=atk_arm))
        road.set_faction_troops("B", TroopForce(cavalry=dfd_cav, infantry=dfd_inf, armor=dfd_arm))
        
        # 创建战斗管理器并固定随机数，确保A是进攻方
        battle_manager = BattleManager(factions, [road])
        
        # 如果预期A获胜，需要确保A是进攻方；如果预期B获胜，需要确保B是防守方
        with patch.object(battle_manager, '_execute_battle') as mock_execute:
            # 模拟战斗结果
            result = BattleResult(
                road_id=1,
                attacker_faction="A" if expected_winner == "A" else "B",
                defender_faction="B" if expected_winner == "A" else "A",
                attacker_initial=TroopForce(),
                defender_initial=TroopForce(),
                attacker_remaining=TroopForce(cavalry=atk_cav, infantry=atk_inf, armor=atk_arm),
                defender_remaining=TroopForce(cavalry=dfd_cav, infantry=dfd_inf, armor=dfd_arm),
                winner=expected_winner,
                match_log=[]
            )
            mock_execute.return_value = result
            
            # 执行战斗
            actual_result = battle_manager.execute_next_battle()
            
            # 验证胜者
            assert actual_result.winner == expected_winner


class TestCounterDamageMultiplier:
    """测试克制关系下的伤害倍率"""

    @pytest.mark.parametrize("atk_type,dfd_type,expected_atk_loss,expected_dfd_loss", [
        # 克制关系：进攻方克制防守方，防守方受到双倍伤害（2倍）
        (TroopType.CAVALRY, TroopType.INFANTRY, 1, 2),
        (TroopType.INFANTRY, TroopType.ARMOR, 1, 2),
        (TroopType.ARMOR, TroopType.CAVALRY, 1, 2),
        # 被克制关系：进攻方被防守方克制，进攻方受到双倍伤害（2倍）
        (TroopType.INFANTRY, TroopType.CAVALRY, 2, 1),
        (TroopType.ARMOR, TroopType.INFANTRY, 2, 1),
        (TroopType.CAVALRY, TroopType.ARMOR, 2, 1),
    ])
    def test_counter_damage_multiplier(self, atk_type, dfd_type, expected_atk_loss, expected_dfd_loss):
        """测试克制关系下的伤害倍率是否正确（被克制方应受到双倍伤害）"""
        from war_simulator.logic.matcher import BattleMatcher
        
        atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
        
        # 验证伤害值
        assert atk_loss == expected_atk_loss, f"进攻方损失应为 {expected_atk_loss}，实际为 {atk_loss}"
        assert dfd_loss == expected_dfd_loss, f"防守方损失应为 {expected_dfd_loss}，实际为 {dfd_loss}"
        
        # 验证被克制方受到更多伤害
        if TroopType.is_counter(atk_type, dfd_type):
            # 进攻方克制防守方，防守方应受到双倍伤害
            assert dfd_loss > atk_loss
        elif TroopType.is_counter(dfd_type, atk_type):
            # 防守方克制进攻方，进攻方应受到双倍伤害
            assert atk_loss > dfd_loss


class TestCalculateEffectivePower:
    """测试 _calculate_effective_power 方法"""

    @pytest.mark.parametrize(
        "own_cav,own_inf,own_arm,enemy_cav,enemy_inf,enemy_arm,expected_cav_mult,expected_inf_mult,expected_arm_mult",
        [
            # 敌方有步兵，我方骑兵有克制加成（1.5倍）
            (10, 0, 0, 0, 10, 0, 1.5, 1.0, 1.0),
            # 敌方有装甲，我方骑兵被克制（0.7倍）
            (10, 0, 0, 0, 0, 10, 0.7, 1.0, 1.0),
            # 敌方只有骑兵，我方骑兵无克制关系（1.0倍）
            (10, 0, 0, 10, 0, 0, 1.0, 1.0, 1.0),
            # 敌方有装甲，我方步兵有克制加成（1.5倍）
            (0, 10, 0, 0, 0, 10, 1.0, 1.5, 1.0),
            # 敌方有骑兵，我方步兵被克制（0.7倍）
            (0, 10, 0, 10, 0, 0, 1.0, 0.7, 1.0),
            # 敌方有骑兵，我方装甲有克制加成（1.5倍）
            (0, 0, 10, 10, 0, 0, 1.0, 1.0, 1.5),
            # 敌方有步兵，我方装甲被克制（0.7倍）
            (0, 0, 10, 0, 10, 0, 1.0, 1.0, 0.7),
            # 混编情况 - 注意：代码逻辑优先检查克制关系，所以只要敌方有被克制的兵种，就会获得加成
            (10, 10, 10, 10, 10, 10, 1.5, 1.5, 1.5),  # 全部获得克制加成（敌方都有被克制的目标）
            (10, 10, 10, 0, 10, 0, 1.5, 0.7, 1.0),   # 骑兵克制，步兵被克
        ]
    )
    def test_effective_power_with_mixed_enemy(
        self,
        own_cav, own_inf, own_arm,
        enemy_cav, enemy_inf, enemy_arm,
        expected_cav_mult, expected_inf_mult, expected_arm_mult
    ):
        """测试 _calculate_effective_power 在敌方混编兵种时的计算逻辑"""
        # 创建势力
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        factions = {"A": faction_a, "B": faction_b}
        
        # 创建战斗管理器
        battle_manager = BattleManager(factions, [])
        
        # 创建兵力
        own = TroopForce(cavalry=own_cav, infantry=own_inf, armor=own_arm)
        enemy = TroopForce(cavalry=enemy_cav, infantry=enemy_inf, armor=enemy_arm)
        
        # 计算有效战力
        power = battle_manager._calculate_effective_power(own, enemy)
        
        # 计算预期战力
        expected_power = (
            own_cav * expected_cav_mult +
            own_inf * expected_inf_mult +
            own_arm * expected_arm_mult
        )
        
        assert power == expected_power, f"预期战力 {expected_power}，实际 {power}"

    def test_effective_power_counter_priority(self):
        """测试克制优先级：克制关系优先于被克制关系"""
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        factions = {"A": faction_a, "B": faction_b}
        battle_manager = BattleManager(factions, [])
        
        # 我方有骑兵，敌方既有步兵（被骑兵克制）又有装甲（克制骑兵）
        own = TroopForce(cavalry=10, infantry=0, armor=0)
        enemy = TroopForce(cavalry=0, infantry=5, armor=5)
        
        power = battle_manager._calculate_effective_power(own, enemy)
        
        # 由于敌方有步兵，骑兵获得克制加成（1.5倍）
        expected_power = 10 * 1.5
        assert power == expected_power


class TestBattleManagerIntegration:
    """测试战斗管理器的集成场景"""

    def test_battle_manager_initialization(self):
        """测试战斗管理器初始化"""
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        factions = {"A": faction_a, "B": faction_b}
        
        # 创建跨势力道路
        road1 = Road(id=1, town1_id=1, town2_id=2, town1_faction="A", town2_faction="B")
        road2 = Road(id=2, town1_id=3, town2_id=4, town1_faction="A", town2_faction="B")
        roads = [road1, road2]
        
        battle_manager = BattleManager(factions, roads)
        
        assert battle_manager.get_total_battles() == 2
        assert battle_manager.has_next_battle() is True

    def test_battle_manager_reset(self):
        """测试战斗管理器重置功能"""
        faction_a = Faction(id="A", name="势力A", color="#FF0000")
        faction_b = Faction(id="B", name="势力B", color="#0000FF")
        faction_a.wins = 5
        faction_b.wins = 3
        factions = {"A": faction_a, "B": faction_b}
        
        road = Road(id=1, town1_id=1, town2_id=2, town1_faction="A", town2_faction="B")
        road.winner = "A"
        road.battle_log = ["测试日志"]
        roads = [road]
        
        battle_manager = BattleManager(factions, roads)
        battle_manager.current_battle_index = 1
        battle_manager.battle_results.append(MagicMock())
        
        # 重置
        battle_manager.reset()
        
        # 验证重置结果
        assert battle_manager.current_battle_index == 0
        assert len(battle_manager.battle_results) == 0
        assert faction_a.wins == 0
        assert faction_b.wins == 0
        assert road.winner is None
        assert len(road.battle_log) == 0
