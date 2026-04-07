"""战斗管理器"""
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from war_simulator.models import Faction, Town, Road, TroopForce, TroopType
from war_simulator.logic.matcher import BattleMatcher


@dataclass
class BattleResult:
    """单场战斗结果"""
    road_id: int
    attacker_faction: str
    defender_faction: str
    attacker_initial: TroopForce
    defender_initial: TroopForce
    attacker_remaining: TroopForce
    defender_remaining: TroopForce
    winner: Optional[str]
    match_log: List[str] = field(default_factory=list)
    
    def get_summary(self) -> str:
        """获取战斗摘要"""
        if self.winner:
            return f"道路{self.road_id}: {self.winner}军获胜"
        return f"道路{self.road_id}: 平局"


class BattleManager:
    """战斗管理器 - 控制整个战斗流程"""
    
    def __init__(self, factions: Dict[str, Faction], roads: List[Road]):
        self.factions = factions
        self.roads = roads
        self.battle_results: List[BattleResult] = []
        self.current_battle_index = 0
        self.cross_faction_roads: List[Road] = [r for r in roads if r.is_cross_faction]
    
    def get_total_battles(self) -> int:
        """获取总战斗数"""
        return len(self.cross_faction_roads)
    
    def has_next_battle(self) -> bool:
        """是否还有下一场战斗"""
        return self.current_battle_index < len(self.cross_faction_roads)
    
    def execute_next_battle(self) -> Optional[BattleResult]:
        """执行下一场战斗"""
        if not self.has_next_battle():
            return None
        
        road = self.cross_faction_roads[self.current_battle_index]
        result = self._execute_battle(road)
        self.battle_results.append(result)
        self.current_battle_index += 1
        
        # 更新势力胜场
        if result.winner:
            self.factions[result.winner].add_win()
        
        return result
    
    def execute_all_battles(self) -> List[BattleResult]:
        """执行所有战斗"""
        while self.has_next_battle():
            self.execute_next_battle()
        return self.battle_results
    
    def _execute_battle(self, road: Road) -> BattleResult:
        """执行单场战斗"""
        # 获取双方势力
        faction_a = road.town1_faction
        faction_b = road.town2_faction
        
        # 随机选择进攻方
        if random.random() < 0.5:
            attacker_faction = faction_a
            defender_faction = faction_b
        else:
            attacker_faction = faction_b
            defender_faction = faction_a
        
        road.attacker = attacker_faction
        
        # 获取双方兵力
        attacker_troops = road.get_faction_troops(attacker_faction).copy()
        defender_troops = road.get_faction_troops(defender_faction).copy()
        
        # 记录初始兵力
        attacker_initial = attacker_troops.copy()
        defender_initial = defender_troops.copy()
        
        match_log = []
        match_log.append(f"进攻方: {self.factions[attacker_faction].name} - {attacker_initial}")
        match_log.append(f"防守方: {self.factions[defender_faction].name} - {defender_initial}")
        
        # 战斗循环直到一方兵力归零
        round_num = 0
        # 最大回合数 = 双方总兵力，确保足够完成战斗
        max_rounds = max(attacker_initial.total() + defender_initial.total(), 10)
        
        while not attacker_troops.is_empty() and not defender_troops.is_empty() and round_num < max_rounds:
            round_num += 1
            
            # 执行匹配
            matches, atk_remain, dfd_remain = BattleMatcher.match_troops(
                attacker_troops, defender_troops
            )
            
            if not matches:
                # 无法匹配，使用剩余兵力判定
                match_log.append(f"第{round_num}轮: 无法匹配，进入剩余兵力判定")
                break
            
            # 计算伤害（优化：直接累加避免重复遍历）
            atk_damage = {t: 0 for t in TroopType}
            dfd_damage = {t: 0 for t in TroopType}
            
            for atk_type, dfd_type in matches:
                atk_loss, dfd_loss = BattleMatcher.calculate_damage(atk_type, dfd_type)
                atk_damage[atk_type] += atk_loss
                dfd_damage[dfd_type] += dfd_loss
            
            # 应用伤害
            for troop_type in TroopType:
                atk_loss = min(atk_damage[troop_type], attacker_troops.get_by_type(troop_type))
                dfd_loss = min(dfd_damage[troop_type], defender_troops.get_by_type(troop_type))
                attacker_troops.subtract_by_type(troop_type, atk_loss)
                defender_troops.subtract_by_type(troop_type, dfd_loss)
            
            match_log.append(f"第{round_num}轮: 匹配{len(matches)}对, "
                           f"进攻方剩余{attacker_troops.total()}, "
                           f"防守方剩余{defender_troops.total()}")
        
        if round_num >= max_rounds and not attacker_troops.is_empty() and not defender_troops.is_empty():
            match_log.append(f"警告: 达到最大回合数{max_rounds}，强制结束")
        
        # 判定胜负
        winner = self._determine_winner(
            attacker_troops, defender_troops,
            attacker_faction, defender_faction, match_log
        )
        
        road.winner = winner
        road.battle_log = match_log
        
        return BattleResult(
            road_id=road.id,
            attacker_faction=attacker_faction,
            defender_faction=defender_faction,
            attacker_initial=attacker_initial,
            defender_initial=defender_initial,
            attacker_remaining=attacker_troops,
            defender_remaining=defender_troops,
            winner=winner,
            match_log=match_log
        )
    
    def _determine_winner(
        self, 
        attacker_troops: TroopForce, 
        defender_troops: TroopForce,
        attacker_faction: str,
        defender_faction: str,
        match_log: List[str]
    ) -> Optional[str]:
        """判定胜负"""
        if attacker_troops.is_empty() and defender_troops.is_empty():
            match_log.append("结果: 双方同归于尽，平局")
            return None
        elif attacker_troops.is_empty():
            match_log.append(f"结果: {self.factions[defender_faction].name}获胜")
            return defender_faction
        elif defender_troops.is_empty():
            match_log.append(f"结果: {self.factions[attacker_faction].name}获胜")
            return attacker_faction
        else:
            # 双方都有剩余兵力，计算有效战力
            atk_power = self._calculate_effective_power(attacker_troops, defender_troops)
            dfd_power = self._calculate_effective_power(defender_troops, attacker_troops)
            
            if atk_power > dfd_power:
                match_log.append(f"结果: {self.factions[attacker_faction].name}获胜 (战力: {atk_power:.1f} vs {dfd_power:.1f})")
                return attacker_faction
            elif dfd_power > atk_power:
                match_log.append(f"结果: {self.factions[defender_faction].name}获胜 (战力: {dfd_power:.1f} vs {atk_power:.1f})")
                return defender_faction
            else:
                match_log.append("结果: 平局")
                return None
    
    def _calculate_effective_power(self, own: TroopForce, enemy: TroopForce) -> float:
        """
        计算有效战力，考虑兵种克制关系
        
        Args:
            own: 己方兵力
            enemy: 敌方兵力
            
        Returns:
            有效战力值
        """
        power = 0.0
        
        # 骑兵克制步兵，被装甲克制
        if enemy.infantry > 0:
            power += own.cavalry * 1.5  # 有克制目标，加成
        elif enemy.armor > 0:
            power += own.cavalry * 0.7  # 被克制，减成
        else:
            power += own.cavalry * 1.0
        
        # 步兵克制装甲，被骑兵克制
        if enemy.armor > 0:
            power += own.infantry * 1.5
        elif enemy.cavalry > 0:
            power += own.infantry * 0.7
        else:
            power += own.infantry * 1.0
        
        # 装甲克制骑兵，被步兵克制
        if enemy.cavalry > 0:
            power += own.armor * 1.5
        elif enemy.infantry > 0:
            power += own.armor * 0.7
        else:
            power += own.armor * 1.0
        
        return power
    
    def get_winner(self) -> Tuple[Optional[str], Dict[str, int]]:
        """获取最终胜者"""
        wins = {fid: f.wins for fid, f in self.factions.items()}
        
        max_wins = max(wins.values())
        winners = [fid for fid, w in wins.items() if w == max_wins]
        
        if len(winners) == 1:
            return winners[0], wins
        return None, wins  # 平局
    
    def reset(self):
        """重置战斗状态"""
        self.battle_results = []
        self.current_battle_index = 0
        for faction in self.factions.values():
            faction.wins = 0
        for road in self.roads:
            road.winner = None
            road.battle_log = []
            road.attacker = None
