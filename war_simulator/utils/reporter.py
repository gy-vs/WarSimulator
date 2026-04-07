"""报告生成器"""
from datetime import datetime
from typing import List, Dict, Optional, TYPE_CHECKING
from war_simulator.models import Faction, Road

if TYPE_CHECKING:
    from war_simulator.logic.battle import BattleResult


class ReportGenerator:
    """战斗报告生成器"""
    
    def __init__(self):
        self.report_lines: List[str] = []
    
    def generate_report(
        self,
        factions: Dict[str, Faction],
        roads: List[Road],
        battle_results: List['BattleResult'],
        winner: Optional[str],
        wins: Dict[str, int]
    ) -> str:
        """生成完整战斗报告"""
        self.report_lines = []
        
        self._add_header()
        self._add_config_section(factions)
        self._add_battle_section(battle_results, factions)
        self._add_statistics_section(wins, factions)
        self._add_result_section(winner, factions)
        
        return "\n".join(self.report_lines)
    
    def _add_header(self):
        """添加报告头"""
        self.report_lines.append("=" * 60)
        self.report_lines.append("              战争模拟器 - 战斗报告")
        self.report_lines.append("=" * 60)
        self.report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.report_lines.append("")
    
    def _add_config_section(self, factions: Dict[str, Faction]):
        """添加配置信息"""
        self.report_lines.append("-" * 60)
        self.report_lines.append("【初始配置】")
        self.report_lines.append("-" * 60)
        
        for fid, faction in factions.items():
            self.report_lines.append(f"\n{faction.name}:")
            self.report_lines.append(f"  城镇数量: {len(faction.towns)}")
            self.report_lines.append(f"  总兵力: {faction.total_troops}")
            self.report_lines.append(f"  城镇分布:")
            for town in faction.towns:
                self.report_lines.append(f"    - 城镇{town.id}: {town.troops}")
        
        self.report_lines.append("")
    
    def _add_battle_section(self, results: List['BattleResult'], factions: Dict[str, Faction]):
        """添加战斗详情"""
        self.report_lines.append("-" * 60)
        self.report_lines.append("【战斗详情】")
        self.report_lines.append("-" * 60)
        
        for i, result in enumerate(results, 1):
            self.report_lines.append(f"\n第{i}场战斗 - 道路{result.road_id}")
            self.report_lines.append(f"  进攻方: {factions[result.attacker_faction].name}")
            self.report_lines.append(f"    初始兵力: {result.attacker_initial}")
            self.report_lines.append(f"    剩余兵力: {result.attacker_remaining}")
            self.report_lines.append(f"  防守方: {factions[result.defender_faction].name}")
            self.report_lines.append(f"    初始兵力: {result.defender_initial}")
            self.report_lines.append(f"    剩余兵力: {result.defender_remaining}")
            
            winner_name = factions[result.winner].name if result.winner else "平局"
            self.report_lines.append(f"  结果: {winner_name}")
        
        self.report_lines.append("")
    
    def _add_statistics_section(self, wins: Dict[str, int], factions: Dict[str, Faction]):
        """添加统计信息"""
        self.report_lines.append("-" * 60)
        self.report_lines.append("【胜场统计】")
        self.report_lines.append("-" * 60)
        
        total = sum(wins.values())
        for fid, win_count in wins.items():
            faction_name = factions[fid].name
            percentage = (win_count / total * 100) if total > 0 else 0
            self.report_lines.append(f"  {faction_name}: {win_count}胜 ({percentage:.1f}%)")
        
        self.report_lines.append("")
    
    def _add_result_section(self, winner: Optional[str], factions: Dict[str, Faction]):
        """添加最终结果"""
        self.report_lines.append("-" * 60)
        self.report_lines.append("【最终判定】")
        self.report_lines.append("-" * 60)
        
        if winner:
            self.report_lines.append(f"  获胜方: {factions[winner].name}")
        else:
            self.report_lines.append("  结果: 平局")
        
        self.report_lines.append("")
        self.report_lines.append("=" * 60)
        self.report_lines.append("                    报告结束")
        self.report_lines.append("=" * 60)
    
    def export_to_file(self, report: str, filename: str = None) -> str:
        """导出报告到文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"battle_report_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return filename
