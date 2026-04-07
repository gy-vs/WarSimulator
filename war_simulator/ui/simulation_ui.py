"""主模拟界面"""
import tkinter as tk
from tkinter import messagebox, filedialog
from typing import Dict, Any, Optional
import queue

from war_simulator.models import Faction, Town, Road, TroopForce
from war_simulator.logic import TroopAllocator, BattleManager, BattleResult
from war_simulator.utils import BattleLogger, ReportGenerator
from war_simulator.ui.components import Colors, StyledButton, LogPanel, StatsPanel, Toast, BattleInfoCard
from war_simulator.ui.map_canvas import MapCanvas


class SimulationWindow:
    """主模拟窗口"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.root = tk.Tk()
        self.root.title("⚔️ 战争模拟器 - 战斗模拟")
        self.root.configure(bg=Colors.BG_MAIN)
        
        window_width = 1400
        window_height = 900
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.minsize(1100, 700)
        
        self.factions: Dict[str, Faction] = {}
        self.roads: list = []
        self.battle_manager: Optional[BattleManager] = None
        self.logger = BattleLogger()
        self.reporter = ReportGenerator()
        
        self.is_running = False
        self.is_paused = False
        self.battle_speed = 1200
        
        self._create_widgets()
        self._init_simulation()
    
    def _create_widgets(self):
        """创建界面组件"""
        # 顶部标题栏
        header = tk.Frame(self.root, bg=Colors.BG_DARK, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_inner = tk.Frame(header, bg=Colors.BG_DARK)
        header_inner.pack(fill="both", expand=True, padx=24)
        
        title = tk.Label(header_inner, text="⚔️ 战争模拟器",
                        font=("Microsoft YaHei", 16, "bold"),
                        bg=Colors.BG_DARK, fg=Colors.TEXT_LIGHT)
        title.pack(side="left", pady=12)
        
        info_text = f"{self.config['faction_a_name']} vs {self.config['faction_b_name']}"
        tk.Label(header_inner, text=info_text, font=("Microsoft YaHei", 12),
                bg=Colors.BG_DARK, fg="#95A5A6").pack(side="left", padx=24, pady=12)
        
        # 速度控制
        speed_frame = tk.Frame(header_inner, bg=Colors.BG_DARK)
        speed_frame.pack(side="right", pady=12)
        
        tk.Label(speed_frame, text="⏱️ 速度:", font=("Microsoft YaHei", 10),
                bg=Colors.BG_DARK, fg="#95A5A6").pack(side="left")
        
        self.speed_var = tk.StringVar(value="正常")
        for speed_name in ["慢速", "正常", "快速"]:
            rb = tk.Radiobutton(speed_frame, text=speed_name, variable=self.speed_var,
                               value=speed_name, command=self._on_speed_change,
                               bg=Colors.BG_DARK, fg=Colors.TEXT_LIGHT,
                               selectcolor=Colors.PRIMARY, activebackground=Colors.BG_DARK,
                               activeforeground=Colors.TEXT_LIGHT,
                               highlightthickness=0,
                               font=("Microsoft YaHei", 9))
            rb.pack(side="left", padx=4)
        
        # 主内容区
        main_frame = tk.Frame(self.root, bg=Colors.BG_MAIN)
        main_frame.pack(fill="both", expand=True, padx=16, pady=16)
        
        # 左侧地图区域
        left_panel = tk.Frame(main_frame, bg=Colors.BG_CARD)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        
        # 地图标题栏
        map_header = tk.Frame(left_panel, bg=Colors.BG_DARK, height=40)
        map_header.pack(fill="x")
        map_header.pack_propagate(False)
        
        tk.Label(map_header, text="🗺️ 战场地图", font=("Microsoft YaHei", 11, "bold"),
                bg=Colors.BG_DARK, fg=Colors.TEXT_LIGHT).pack(side="left", padx=16, pady=8)
        
        # 地图画布
        self.map_canvas = MapCanvas(left_panel)
        self.map_canvas.pack(fill="both", expand=True, padx=2, pady=2)
        
        # 图例
        legend_frame = tk.Frame(left_panel, bg=Colors.BG_CARD)
        legend_frame.pack(fill="x", padx=16, pady=12)
        
        legends = [
            (Colors.FACTION_A, self.config['faction_a_name']),
            (Colors.FACTION_B, self.config['faction_b_name']),
            (Colors.ROAD_BATTLE, "战斗中"),
            (Colors.ROAD_NORMAL, "待战斗")
        ]
        for color, text in legends:
            item = tk.Frame(legend_frame, bg=Colors.BG_CARD)
            item.pack(side="left", padx=(0, 20))
            tk.Canvas(item, width=14, height=14, bg=color, highlightthickness=0).pack(side="left")
            tk.Label(item, text=text, font=("Microsoft YaHei", 9),
                    bg=Colors.BG_CARD, fg=Colors.TEXT_SECONDARY).pack(side="left", padx=(6, 0))
        
        # 右侧面板
        right_panel = tk.Frame(main_frame, bg=Colors.BG_MAIN, width=380)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)
        
        # 当前战斗信息卡片
        self.battle_info = BattleInfoCard(right_panel)
        self.battle_info.pack(fill="x", pady=(0, 8))
        
        # 统计面板
        self.stats_panel = StatsPanel(right_panel)
        self.stats_panel.pack(fill="x", pady=(0, 8))
        
        # 日志面板（更大的高度）
        self.log_panel = LogPanel(right_panel, height=320)
        self.log_panel.pack(fill="x")
        
        # 底部控制栏
        control_frame = tk.Frame(self.root, bg=Colors.BG_MAIN, height=60)
        control_frame.pack(fill="x", padx=16, pady=(0, 16))
        
        btn_container = tk.Frame(control_frame, bg=Colors.BG_MAIN)
        btn_container.pack(expand=True)
        
        self.start_btn = StyledButton(btn_container, text="▶️ 开始战斗",
                                      command=self._on_start, style="success")
        self.start_btn.pack(side="left", padx=6)
        
        self.pause_btn = StyledButton(btn_container, text="⏸️ 暂停",
                                      command=self._on_pause, style="secondary")
        self.pause_btn.pack(side="left", padx=6)
        self.pause_btn.config(state="disabled")
        
        self.reset_btn = StyledButton(btn_container, text="🔄 重置",
                                      command=self._on_reset, style="secondary")
        self.reset_btn.pack(side="left", padx=6)
        
        self.export_btn = StyledButton(btn_container, text="📄 导出报告",
                                       command=self._on_export, style="secondary")
        self.export_btn.pack(side="left", padx=6)
    
    def _init_simulation(self):
        """初始化模拟数据"""
        try:
            # 验证配置
            if self.config.get("faction_a_towns", 0) < 1 or self.config.get("faction_b_towns", 0) < 1:
                raise ValueError("每个势力至少需要1个城镇")
            
            faction_a = Faction(id="A", name=self.config["faction_a_name"], color=Colors.FACTION_A,
                               total_troops=TroopForce(cavalry=self.config["faction_a_cavalry"],
                                                       infantry=self.config["faction_a_infantry"],
                                                       armor=self.config["faction_a_armor"]))
            
            faction_b = Faction(id="B", name=self.config["faction_b_name"], color=Colors.FACTION_B,
                               total_troops=TroopForce(cavalry=self.config["faction_b_cavalry"],
                                                       infantry=self.config["faction_b_infantry"],
                                                       armor=self.config["faction_b_armor"]))
            
            town_id = 1
            for i in range(self.config["faction_a_towns"]):
                faction_a.add_town(Town(id=town_id, faction_id="A"))
                town_id += 1
            for i in range(self.config["faction_b_towns"]):
                faction_b.add_town(Town(id=town_id, faction_id="B"))
                town_id += 1
            
            self.factions = {"A": faction_a, "B": faction_b}
            
            self.roads = []
            all_towns = faction_a.towns + faction_b.towns
            road_id = 1
            for i in range(len(all_towns)):
                for j in range(i + 1, len(all_towns)):
                    t1, t2 = all_towns[i], all_towns[j]
                    self.roads.append(Road(id=road_id, town1_id=t1.id, town2_id=t2.id,
                                          town1_faction=t1.faction_id, town2_faction=t2.faction_id))
                    road_id += 1
            
            # 验证道路数量
            if len(self.roads) == 0:
                raise ValueError("没有生成任何道路")
            
            TroopAllocator.allocate_all(self.factions, self.roads)
            self.battle_manager = BattleManager(self.factions, self.roads)
            
            # 验证战斗数量
            if self.battle_manager.get_total_battles() == 0:
                self.log_panel.add_log("⚠️ 警告: 没有跨势力道路，无法进行战斗", "info")
            
            self.map_canvas.set_data(self.factions, self.roads)
            self._update_stats()
            
            self.logger.log_simulation_start(self.config)
            self.log_panel.add_log("✅ 模拟初始化完成", "info")
            self.log_panel.add_log(f"📊 总战斗数: {self.battle_manager.get_total_battles()}", "info")
            self.log_panel.add_log("─" * 30, "info")
            
        except Exception as e:
            self.log_panel.add_log(f"❌ 初始化错误: {str(e)}", "info")
            messagebox.showerror("初始化错误", str(e))
    
    def _update_stats(self):
        current = self.battle_manager.current_battle_index if self.battle_manager else 0
        total = self.battle_manager.get_total_battles() if self.battle_manager else 0
        self.stats_panel.update_stats(self.factions["A"].name, self.factions["A"].wins,
                                     self.factions["B"].name, self.factions["B"].wins,
                                     current, total)
    
    def _on_speed_change(self):
        speed_map = {"慢速": 2000, "正常": 1200, "快速": 500}
        self.battle_speed = speed_map.get(self.speed_var.get(), 1200)
    
    def _on_start(self):
        if self.is_running:
            return
        
        self.is_running = True
        self.is_paused = False
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal", text="⏸️ 暂停")
        self.reset_btn.config(state="disabled")
        
        self.log_panel.add_log("🚀 战斗开始!", "battle")
        Toast.show(self.root, "战斗开始!", "info")
        self._run_next_battle()
    
    def _on_pause(self):
        if not self.is_running:
            return
        
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.config(text="▶️ 继续")
            self.log_panel.add_log("⏸️ 战斗暂停", "info")
        else:
            self.pause_btn.config(text="⏸️ 暂停")
            self.log_panel.add_log("▶️ 战斗继续", "info")
            self._run_next_battle()
    
    def _on_reset(self):
        """重置模拟"""
        # 如果战斗正在进行，先停止
        if self.is_running:
            self.is_running = False
            self.is_paused = False
        
        for faction in self.factions.values():
            faction.wins = 0
            for town in faction.towns:
                town.troops = TroopForce()
                town.road_allocations.clear()
        
        for road in self.roads:
            road.winner = None
            road.battle_log = []
            road.attacker = None
            road.faction_troops.clear()
        
        self.factions["A"].total_troops = TroopForce(cavalry=self.config["faction_a_cavalry"],
                                                     infantry=self.config["faction_a_infantry"],
                                                     armor=self.config["faction_a_armor"])
        self.factions["B"].total_troops = TroopForce(cavalry=self.config["faction_b_cavalry"],
                                                     infantry=self.config["faction_b_infantry"],
                                                     armor=self.config["faction_b_armor"])
        
        TroopAllocator.allocate_all(self.factions, self.roads)
        self.battle_manager = BattleManager(self.factions, self.roads)
        
        self.is_running = False
        self.is_paused = False
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="disabled", text="⏸️ 暂停")
        self.reset_btn.config(state="normal")
        
        self.map_canvas.reset()
        self.map_canvas.set_data(self.factions, self.roads)
        self.log_panel.clear()
        self.logger.clear()
        self.battle_info.reset()
        self._update_stats()
        
        self.log_panel.add_log("🔄 模拟已重置", "info")
        Toast.show(self.root, "模拟已重置", "success")
    
    def _on_export(self):
        """导出战斗报告"""
        # 检查战斗管理器是否存在
        if not self.battle_manager:
            Toast.show(self.root, "模拟未初始化", "error")
            return
        
        # 检查是否有战斗结果
        if len(self.battle_manager.battle_results) == 0:
            Toast.show(self.root, "请先开始战斗", "warning")
            return
        
        # 检查战斗是否完成
        if self.battle_manager.has_next_battle():
            Toast.show(self.root, "请先完成所有战斗", "warning")
            return
        
        winner, wins = self.battle_manager.get_winner()
        report = self.reporter.generate_report(self.factions, self.roads,
                                              self.battle_manager.battle_results, winner, wins)
        
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
                                               filetypes=[("文本文件", "*.txt")],
                                               title="导出战斗报告")
        if filename:
            saved_file = self.reporter.export_to_file(report, filename)
            Toast.show(self.root, f"报告已导出", "success")
            self.log_panel.add_log(f"📄 报告已导出: {saved_file}", "info")
    
    def _run_next_battle(self):
        if not self.is_running or self.is_paused:
            return
        
        if not self.battle_manager.has_next_battle():
            self._on_simulation_complete()
            return
        
        road = self.battle_manager.cross_faction_roads[self.battle_manager.current_battle_index]
        self.map_canvas.highlight_road(road.id)
        
        # 更新战斗信息卡片
        troops_a = road.get_faction_troops("A")
        troops_b = road.get_faction_troops("B")
        self.battle_info.update_battle(
            road.id,
            self.factions["A"].name, (troops_a.cavalry, troops_a.infantry, troops_a.armor),
            self.factions["B"].name, (troops_b.cavalry, troops_b.infantry, troops_b.armor)
        )
        
        self.log_panel.add_log(f"⚔️ 道路{road.id}战斗中...", "battle")
        self.root.after(self.battle_speed // 2, self._execute_battle)
    
    def _execute_battle(self):
        if not self.is_running or self.is_paused:
            return
        
        result = self.battle_manager.execute_next_battle()
        
        if result:
            self.map_canvas.update_road_result(result.road_id, result.winner)
            
            if result.winner == "A":
                tag, winner_name = "win_a", self.factions["A"].name
            elif result.winner == "B":
                tag, winner_name = "win_b", self.factions["B"].name
            else:
                tag, winner_name = "draw", "平局"
            
            self.log_panel.add_log(f"🏆 道路{result.road_id}: {winner_name}{'获胜' if result.winner else ''}", tag)
            
            # 获取剩余兵力 - 根据attacker_faction确定哪个是A方哪个是B方
            if result.attacker_faction == "A":
                remaining_a = (result.attacker_remaining.cavalry, result.attacker_remaining.infantry, result.attacker_remaining.armor)
                remaining_b = (result.defender_remaining.cavalry, result.defender_remaining.infantry, result.defender_remaining.armor)
            else:
                remaining_a = (result.defender_remaining.cavalry, result.defender_remaining.infantry, result.defender_remaining.armor)
                remaining_b = (result.attacker_remaining.cavalry, result.attacker_remaining.infantry, result.attacker_remaining.armor)
            
            self.battle_info.show_result(winner_name, result.winner, remaining_a, remaining_b)
            self.logger.log_battle_result(result)
            self._update_stats()
        
        self.root.after(self.battle_speed // 2, self._run_next_battle)
    
    def _on_simulation_complete(self):
        self.is_running = False
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="disabled")
        self.reset_btn.config(state="normal")
        
        winner, wins = self.battle_manager.get_winner()
        
        self.log_panel.add_log("═" * 30, "info")
        
        if winner:
            winner_name = self.factions[winner].name
            tag = "win_a" if winner == "A" else "win_b"
            self.log_panel.add_log(f"🎉 最终胜者: {winner_name}", tag)
            self.log_panel.add_log(f"📊 {self.factions['A'].name}: {wins['A']}胜 | {self.factions['B'].name}: {wins['B']}胜", "info")
            Toast.show(self.root, f"🎉 {winner_name}获得最终胜利!", "success", 4000)
        else:
            winner_name = "平局"
            self.log_panel.add_log("⚖️ 最终结果: 平局", "draw")
            Toast.show(self.root, "战争以平局告终", "info", 4000)
        
        # 显示最终结果汇总
        self.battle_info.show_final_result(
            winner_name, 
            winner,
            self.factions["A"].name, wins["A"],
            self.factions["B"].name, wins["B"]
        )
        
        self.logger.log_simulation_end(winner, wins)
    
    def run(self):
        self.root.mainloop()
