"""地图画布"""
import math
import tkinter as tk
from typing import List, Dict, Tuple, Optional
from war_simulator.models import Town, Road, Faction
from war_simulator.ui.components import Colors, _IS_DARK_MODE


class MapCanvas(tk.Canvas):
    """地图画布 - 显示城镇和道路"""
    
    def __init__(self, master, **kwargs):
        canvas_bg = '#2A2A2A' if _IS_DARK_MODE else '#FAFBFC'
        super().__init__(master, bg=canvas_bg, highlightthickness=0, **kwargs)
        
        self.towns: Dict[int, Town] = {}
        self.roads: List[Road] = []
        self.factions: Dict[str, Faction] = {}
        
        self.town_items: Dict[int, int] = {}
        self.road_items: Dict[int, int] = {}
        self.town_labels: Dict[int, int] = {}
        self.troop_labels: Dict[int, List[int]] = {}
        self.town_troop_labels: Dict[int, List[int]] = {}  # 城镇兵力标签
        
        self.padding = 100
        self.town_radius = 35
        self.highlighted_road: Optional[int] = None
        
        self.bind("<Configure>", self._on_resize)
        self._initialized = False
    
    def _on_resize(self, event):
        if self._initialized and self.towns:
            self._calculate_positions()
            self.draw()
    
    def set_data(self, factions: Dict[str, Faction], roads: List[Road]) -> None:
        """
        设置地图数据
        
        Args:
            factions: 势力字典
            roads: 道路列表
            
        Raises:
            ValueError: 当输入数据无效时
        """
        if not factions:
            raise ValueError("势力数据不能为空")
        
        try:
            self.factions = factions
            self.roads = roads
            self.towns = {}
            for faction in factions.values():
                for town in faction.towns:
                    self.towns[town.id] = town
            
            if not self.towns:
                raise ValueError("没有城镇数据")
            
            # 直接初始化，使用after确保窗口已渲染
            self.after(50, self._safe_init)
        except ValueError:
            raise
        except Exception as e:
            error_msg = f"设置地图数据失败: {e}"
            print(error_msg)
            raise RuntimeError(error_msg) from e
    
    def _safe_init(self) -> None:
        """安全初始化，带异常处理"""
        try:
            self.update_idletasks()
            self._calculate_positions()
            self.draw()
            self._initialized = True
        except Exception as e:
            print(f"地图初始化失败: {e}，将重试...")
            self.after(100, self._retry_init)
    
    def _retry_init(self) -> None:
        """重试初始化"""
        try:
            self.update_idletasks()
            self._calculate_positions()
            self.draw()
            self._initialized = True
        except Exception as e:
            print(f"地图重试初始化失败: {e}")
    
    def _calculate_positions(self):
        self.update_idletasks()
        width = max(self.winfo_width(), 500)
        height = max(self.winfo_height(), 400)
        
        center_x = width / 2
        center_y = height / 2
        
        town_list = list(self.towns.values())
        n = len(town_list)
        if n == 0:
            return
        
        # 根据城镇数量动态调整大小
        if n <= 4:
            self.town_radius = 35
            self.padding = 100
        elif n <= 6:
            self.town_radius = 30
            self.padding = 90
        elif n <= 8:
            self.town_radius = 25
            self.padding = 80
        else:
            self.town_radius = 22
            self.padding = 70
        
        radius = min(width, height) / 2 - self.padding - self.town_radius
        
        # 按势力分组排列，A和B交替放置使布局更均匀
        faction_a_towns = [t for t in town_list if t.faction_id == "A"]
        faction_b_towns = [t for t in town_list if t.faction_id == "B"]
        
        # 交替排列使同势力城镇分散
        sorted_towns = []
        max_len = max(len(faction_a_towns), len(faction_b_towns))
        for i in range(max_len):
            if i < len(faction_a_towns):
                sorted_towns.append(faction_a_towns[i])
            if i < len(faction_b_towns):
                sorted_towns.append(faction_b_towns[i])
        
        for i, town in enumerate(sorted_towns):
            angle = 2 * math.pi * i / n - math.pi / 2
            town.position = (center_x + radius * math.cos(angle), center_y + radius * math.sin(angle))
    
    def draw(self):
        self.delete("all")
        self.town_items.clear()
        self.road_items.clear()
        self.town_labels.clear()
        self.troop_labels.clear()
        self.town_troop_labels.clear()
        
        self._draw_grid()
        self._draw_roads()
        self._draw_towns()
    
    def _draw_grid(self):
        """绘制背景网格"""
        width = self.winfo_width()
        height = self.winfo_height()
        grid_size = 50
        grid_color = '#404040' if _IS_DARK_MODE else '#E8E8E8'
        
        for x in range(0, width + grid_size, grid_size):
            self.create_line(x, 0, x, height, fill=grid_color, width=1, dash=(2, 4))
        for y in range(0, height + grid_size, grid_size):
            self.create_line(0, y, width, y, fill=grid_color, width=1, dash=(2, 4))
    
    def _draw_roads(self):
        # 先绘制同势力道路（浅色虚线）
        for road in self.roads:
            if road.is_cross_faction:
                continue
            town1 = self.towns.get(road.town1_id)
            town2 = self.towns.get(road.town2_id)
            if not town1 or not town2:
                continue
            x1, y1 = town1.position
            x2, y2 = town2.position
            color = Colors.FACTION_A_LIGHT if road.town1_faction == "A" else Colors.FACTION_B_LIGHT
            item = self.create_line(x1, y1, x2, y2, fill=color, width=2, dash=(6, 4))
            self.road_items[road.id] = item
        
        # 再绘制跨势力道路（实线）
        for road in self.roads:
            if not road.is_cross_faction:
                continue
            town1 = self.towns.get(road.town1_id)
            town2 = self.towns.get(road.town2_id)
            if not town1 or not town2:
                continue
            x1, y1 = town1.position
            x2, y2 = town2.position
            
            if road.winner == "A":
                color, width = Colors.FACTION_A, 5
            elif road.winner == "B":
                color, width = Colors.FACTION_B, 5
            else:
                color, width = "#95A5A6", 3
            
            # 阴影（使用灰色代替透明黑色）
            shadow_color = '#1A1A1A' if _IS_DARK_MODE else '#CCCCCC'
            self.create_line(x1+2, y1+2, x2+2, y2+2, fill=shadow_color, width=width+2)
            item = self.create_line(x1, y1, x2, y2, fill=color, width=width, capstyle="round")
            self.road_items[road.id] = item
    
    def _draw_towns(self):
        """绘制城镇和兵力信息"""
        n = len(self.towns)
        
        # 根据城镇数量调整字体大小
        if n <= 4:
            name_font_size = 11
            id_font_size = 9
        elif n <= 6:
            name_font_size = 10
            id_font_size = 8
        else:
            name_font_size = 9
            id_font_size = 7
        
        for town_id, town in self.towns.items():
            x, y = town.position
            r = self.town_radius
            
            # 颜色
            if town.faction_id == "A":
                color = Colors.FACTION_A
                light_color = Colors.FACTION_A_LIGHT
                faction_name = self.factions.get("A")
            else:
                color = Colors.FACTION_B
                light_color = Colors.FACTION_B_LIGHT
                faction_name = self.factions.get("B")
            
            # 阴影（使用灰色代替透明黑色）
            shadow_color = '#1A1A1A' if _IS_DARK_MODE else '#CCCCCC'
            self.create_oval(x-r+3, y-r+3, x+r+3, y+r+3, fill=shadow_color, outline="")
            
            # 外圈光晕（根据大小调整）
            glow_size = 4 if n > 6 else 6
            self.create_oval(x-r-glow_size, y-r-glow_size, x+r+glow_size, y+r+glow_size, fill=light_color, outline="")
            
            # 主圆
            border_width = 3 if n > 6 else 4
            item = self.create_oval(x-r, y-r, x+r, y+r, fill=color, outline="white", width=border_width)
            self.town_items[town_id] = item
            
            # 城镇名称
            name = faction_name.name if faction_name else town.faction_id
            label = self.create_text(x, y-6, text=f"{name}", fill="white", 
                                    font=("Microsoft YaHei", name_font_size, "bold"))
            self.town_labels[town_id] = label
            
            # 城镇编号
            self.create_text(x, y+8, text=f"#{town_id}", fill="white",
                            font=("Microsoft YaHei", id_font_size))
            
            # 显示城镇兵力
            self._draw_town_troops(town, x, y, r, color)
    
    def _draw_town_troops(self, town: Town, x: float, y: float, r: float, color: str):
        """绘制城镇兵力信息（带图标）"""
        troops = town.troops
        if troops.total() == 0:
            return
        
        labels = []
        n = len(self.towns)
        
        # 根据城镇数量调整标签大小和位置
        if n <= 4:
            info_y = y + r + 18
            box_width = 55
            font_size = 9
        elif n <= 6:
            info_y = y + r + 15
            box_width = 48
            font_size = 8
        else:
            info_y = y + r + 12
            box_width = 42
            font_size = 7
        
        # 背景框
        box_bg = '#2D2D2D' if _IS_DARK_MODE else 'white'
        bg = self.create_rectangle(x-box_width, info_y-10, x+box_width, info_y+10,
                                  fill=box_bg, outline=color, width=1)
        labels.append(bg)
        
        # 兵力文字（带图标）
        text = f"🐴{troops.cavalry} 🚶{troops.infantry} 🛡️{troops.armor}"
        lbl = self.create_text(x, info_y, text=text, fill=color,
                              font=("Microsoft YaHei", font_size, "bold"))
        labels.append(lbl)
        
        self.town_troop_labels[town.id] = labels
    
    def highlight_road(self, road_id: int, show_troops: bool = True):
        if self.highlighted_road is not None:
            self._unhighlight_road(self.highlighted_road)
        
        self.highlighted_road = road_id
        road = next((r for r in self.roads if r.id == road_id), None)
        if not road:
            return
        
        if road_id in self.road_items:
            self.itemconfig(self.road_items[road_id], fill=Colors.ROAD_BATTLE, width=8)
            self._animate_battle(road_id, 0)
        
        if show_troops:
            self._show_road_troops(road)
    
    def _animate_battle(self, road_id: int, count: int):
        """战斗闪烁动画"""
        if self.highlighted_road != road_id or count >= 6:
            return
        
        if road_id in self.road_items:
            color = Colors.ROAD_BATTLE if count % 2 == 0 else "#FFE066"
            self.itemconfig(self.road_items[road_id], fill=color)
        
        self.after(150, lambda: self._animate_battle(road_id, count + 1))
    
    def _unhighlight_road(self, road_id: int):
        road = next((r for r in self.roads if r.id == road_id), None)
        if not road:
            return
        
        if road.winner == "A":
            color, width = Colors.FACTION_A, 5
        elif road.winner == "B":
            color, width = Colors.FACTION_B, 5
        else:
            color, width = "#95A5A6", 3
        
        if road_id in self.road_items:
            self.itemconfig(self.road_items[road_id], fill=color, width=width)
        
        self._clear_road_troops(road_id)
    
    def _show_road_troops(self, road: Road):
        """显示道路上的战斗兵力（带图标）"""
        town1 = self.towns.get(road.town1_id)
        town2 = self.towns.get(road.town2_id)
        if not town1 or not town2:
            return
        
        mid_x = (town1.position[0] + town2.position[0]) / 2
        mid_y = (town1.position[1] + town2.position[1]) / 2
        
        labels = []
        n = len(self.towns)
        
        # 根据城镇数量调整大小
        if n <= 4:
            box_width = 60
            font_size = 9
        elif n <= 6:
            box_width = 52
            font_size = 8
        else:
            box_width = 45
            font_size = 7
        
        # 战斗标题
        title_bg = self.create_rectangle(mid_x-35, mid_y-40, mid_x+35, mid_y-22,
                                        fill=Colors.ROAD_BATTLE, outline="")
        labels.append(title_bg)
        title = self.create_text(mid_x, mid_y-31, text="⚔️ 战斗中",
                                fill=Colors.TEXT_PRIMARY, font=("Microsoft YaHei", font_size, "bold"))
        labels.append(title)
        
        for faction_id, offset in [("A", -10), ("B", 15)]:
            troops = road.get_faction_troops(faction_id)
            color = Colors.FACTION_A if faction_id == "A" else Colors.FACTION_B
            bg_color = Colors.FACTION_A_LIGHT if faction_id == "A" else Colors.FACTION_B_LIGHT
            
            # 背景框
            bbox_id = self.create_rectangle(mid_x-box_width, mid_y+offset-9, mid_x+box_width, mid_y+offset+9,
                                           fill=bg_color, outline=color, width=1)
            labels.append(bbox_id)
            
            # 兵力文字（带图标）
            text = f"🐴{troops.cavalry} 🚶{troops.infantry} 🛡️{troops.armor}"
            label = self.create_text(mid_x, mid_y+offset, text=text, fill=color,
                                    font=("Microsoft YaHei", font_size, "bold"))
            labels.append(label)
        
        self.troop_labels[road.id] = labels
    
    def _clear_road_troops(self, road_id: int):
        if road_id in self.troop_labels:
            for label in self.troop_labels[road_id]:
                self.delete(label)
            del self.troop_labels[road_id]
    
    def update_road_result(self, road_id: int, winner: Optional[str]):
        road = next((r for r in self.roads if r.id == road_id), None)
        if not road:
            return
        
        road.winner = winner
        
        if winner == "A":
            color = Colors.FACTION_A
        elif winner == "B":
            color = Colors.FACTION_B
        else:
            color = "#95A5A6"
        
        if road_id in self.road_items:
            self.itemconfig(self.road_items[road_id], fill=color, width=5)
        
        if self.highlighted_road == road_id:
            self._clear_road_troops(road_id)
            self.highlighted_road = None
    
    def reset(self):
        for road in self.roads:
            road.winner = None
        self.highlighted_road = None
        self._initialized = False
