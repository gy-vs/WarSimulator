"""配置界面"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Dict, Any
from war_simulator.ui.components import Colors, StyledButton, Toast, _IS_DARK_MODE


class ConfigWindow:
    """初始配置窗口"""
    
    def __init__(self, on_start: Callable[[Dict[str, Any]], None]):
        self.on_start = on_start
        self.root = tk.Tk()
        self.root.title("战争模拟器")
        self.root.configure(bg=Colors.BG_MAIN)
        self.root.resizable(True, True)
        
        # 窗口居中 - 使用更大的高度
        window_width = 580
        window_height = 720
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.minsize(500, 600)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面组件"""
        # 创建滚动容器
        canvas = tk.Canvas(self.root, bg=Colors.BG_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        
        # 内部容器 - 用于填充整个 canvas 宽度
        inner_container = tk.Frame(canvas, bg=Colors.BG_MAIN)
        
        self.canvas_window = canvas.create_window((0, 0), window=inner_container, anchor="nw")
        
        def on_canvas_configure(event):
            # 让内部容器宽度等于 canvas 宽度
            canvas.itemconfig(self.canvas_window, width=event.width)
        
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        canvas.bind("<Configure>", on_canvas_configure)
        inner_container.bind("<Configure>", on_frame_configure)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 绑定鼠标滚轮
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # 主内容区 - 在 inner_container 中居中
        main_frame = tk.Frame(inner_container, bg=Colors.BG_MAIN)
        main_frame.pack(expand=True, pady=24)
        
        # 标题区域
        title_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        title_frame.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(
            title_frame,
            text="⚔️ 战争模拟器",
            font=("Microsoft YaHei", 22, "bold"),
            bg=Colors.BG_MAIN,
            fg=Colors.TEXT_PRIMARY
        )
        title.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="配置两支军队参数，模拟完全图战场上的多线战斗",
            font=("Microsoft YaHei", 10),
            bg=Colors.BG_MAIN,
            fg=Colors.TEXT_SECONDARY
        )
        subtitle.pack(pady=(8, 0))
        
        # 配置卡片
        card = tk.Frame(main_frame, bg=Colors.BG_CARD, relief="flat", bd=0)
        card.pack(fill="both", expand=True)
        
        # 添加卡片内边距
        card_inner = tk.Frame(card, bg=Colors.BG_CARD)
        card_inner.pack(fill="both", expand=True, padx=24, pady=20)
        
        # ===== 势力名称配置 =====
        section1 = tk.Frame(card_inner, bg=Colors.BG_CARD)
        section1.pack(fill="x", pady=(0, 16))
        
        tk.Label(
            section1,
            text="势力名称",
            font=("Microsoft YaHei", 11, "bold"),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 10))
        
        name_row = tk.Frame(section1, bg=Colors.BG_CARD)
        name_row.pack(fill="x")
        
        # 势力A
        name_a_frame = tk.Frame(name_row, bg=Colors.BG_CARD)
        name_a_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        tk.Label(
            name_a_frame,
            text="势力A",
            font=("Microsoft YaHei", 9),
            bg=Colors.BG_CARD,
            fg=Colors.FACTION_A
        ).pack(anchor="w", pady=(0, 4))
        
        self.faction_a_name = tk.Entry(
            name_a_frame,
            font=("Microsoft YaHei", 11),
            relief="solid",
            bd=1,
            bg=Colors.INPUT_BG,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY
        )
        self.faction_a_name.insert(0, "红军")
        self.faction_a_name.pack(fill="x", ipady=6)
        
        # 势力B
        name_b_frame = tk.Frame(name_row, bg=Colors.BG_CARD)
        name_b_frame.pack(side="left", fill="x", expand=True, padx=(12, 0))
        
        tk.Label(
            name_b_frame,
            text="势力B",
            font=("Microsoft YaHei", 9),
            bg=Colors.BG_CARD,
            fg=Colors.FACTION_B
        ).pack(anchor="w", pady=(0, 4))
        
        self.faction_b_name = tk.Entry(
            name_b_frame,
            font=("Microsoft YaHei", 11),
            relief="solid",
            bd=1,
            bg=Colors.INPUT_BG,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY
        )
        self.faction_b_name.insert(0, "蓝军")
        self.faction_b_name.pack(fill="x", ipady=6)
        
        # 分隔线
        self._add_separator(card_inner)
        
        # ===== 城镇数量配置 =====
        section2 = tk.Frame(card_inner, bg=Colors.BG_CARD)
        section2.pack(fill="x", pady=(0, 16))
        
        tk.Label(
            section2,
            text="城镇数量",
            font=("Microsoft YaHei", 11, "bold"),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 10))
        
        town_row = tk.Frame(section2, bg=Colors.BG_CARD)
        town_row.pack(fill="x")
        
        # 势力A城镇
        town_a_frame = tk.Frame(town_row, bg=Colors.BG_CARD)
        town_a_frame.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        tk.Label(
            town_a_frame,
            text="势力A城镇数 (1-5)",
            font=("Microsoft YaHei", 9),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 4))
        
        self.faction_a_towns = tk.Spinbox(
            town_a_frame,
            from_=1, to=5,
            font=("Microsoft YaHei", 11),
            relief="solid",
            bd=1,
            bg=Colors.INPUT_BG,
            fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_CARD,
            justify="center"
        )
        self.faction_a_towns.delete(0, "end")
        self.faction_a_towns.insert(0, "2")
        self.faction_a_towns.pack(fill="x", ipady=6)
        
        # 势力B城镇
        town_b_frame = tk.Frame(town_row, bg=Colors.BG_CARD)
        town_b_frame.pack(side="left", fill="x", expand=True, padx=(12, 0))
        
        tk.Label(
            town_b_frame,
            text="势力B城镇数 (1-5)",
            font=("Microsoft YaHei", 9),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 4))
        
        self.faction_b_towns = tk.Spinbox(
            town_b_frame,
            from_=1, to=5,
            font=("Microsoft YaHei", 11),
            relief="solid",
            bd=1,
            bg=Colors.INPUT_BG,
            fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_CARD,
            justify="center"
        )
        self.faction_b_towns.delete(0, "end")
        self.faction_b_towns.insert(0, "2")
        self.faction_b_towns.pack(fill="x", ipady=6)
        
        # 分隔线
        self._add_separator(card_inner)
        
        # ===== 兵力配置 =====
        section3 = tk.Frame(card_inner, bg=Colors.BG_CARD)
        section3.pack(fill="x", pady=(0, 8))
        
        tk.Label(
            section3,
            text="兵力配置",
            font=("Microsoft YaHei", 11, "bold"),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 4))
        
        tk.Label(
            section3,
            text="克制关系: 骑兵 → 步兵 → 装甲兵 → 骑兵",
            font=("Microsoft YaHei", 9),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 12))
        
        # 兵力表格
        troop_frame = tk.Frame(section3, bg=Colors.BG_CARD)
        troop_frame.pack(fill="x")
        
        # 表头
        header_bg = '#3D3D3D' if _IS_DARK_MODE else '#F8F9FA'
        header_frame = tk.Frame(troop_frame, bg=header_bg)
        header_frame.pack(fill="x", pady=(0, 8))
        
        headers = ["", "🐴 骑兵", "🚶 步兵", "🛡️ 装甲兵"]
        for i, header in enumerate(headers):
            lbl = tk.Label(
                header_frame,
                text=header,
                font=("Microsoft YaHei", 10, "bold"),
                bg=header_bg,
                fg=Colors.TEXT_PRIMARY,
                width=12 if i > 0 else 8
            )
            lbl.pack(side="left", padx=4, pady=8)
        
        # 势力A兵力行
        row_a = tk.Frame(troop_frame, bg=Colors.BG_CARD)
        row_a.pack(fill="x", pady=4)
        
        tk.Label(
            row_a,
            text="势力A",
            font=("Microsoft YaHei", 10),
            bg=Colors.BG_CARD,
            fg=Colors.FACTION_A,
            width=8
        ).pack(side="left", padx=4)
        
        self.faction_a_cavalry = self._create_troop_spinbox(row_a, "15")
        self.faction_a_infantry = self._create_troop_spinbox(row_a, "15")
        self.faction_a_armor = self._create_troop_spinbox(row_a, "15")
        
        # 势力B兵力行
        row_b = tk.Frame(troop_frame, bg=Colors.BG_CARD)
        row_b.pack(fill="x", pady=4)
        
        tk.Label(
            row_b,
            text="势力B",
            font=("Microsoft YaHei", 10),
            bg=Colors.BG_CARD,
            fg=Colors.FACTION_B,
            width=8
        ).pack(side="left", padx=4)
        
        self.faction_b_cavalry = self._create_troop_spinbox(row_b, "15")
        self.faction_b_infantry = self._create_troop_spinbox(row_b, "15")
        self.faction_b_armor = self._create_troop_spinbox(row_b, "15")
        
        # ===== 开始按钮 =====
        btn_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        btn_frame.pack(fill="x", pady=(24, 8))
        
        start_btn = StyledButton(
            btn_frame,
            text="🚀 开始模拟",
            command=self._on_start_click,
            style="primary"
        )
        start_btn.config(font=("Microsoft YaHei", 12, "bold"), padx=40, pady=12)
        start_btn.pack(expand=True)
        
        # 底部留白
        tk.Frame(main_frame, bg=Colors.BG_MAIN, height=20).pack()
    
    def _add_separator(self, parent):
        """添加分隔线"""
        sep = tk.Frame(parent, bg=Colors.BORDER, height=1)
        sep.pack(fill="x", pady=16)
    
    def _create_troop_spinbox(self, parent, default_value):
        """创建兵力输入框"""
        spinbox = tk.Spinbox(
            parent,
            from_=0, to=100,
            font=("Microsoft YaHei", 11),
            width=10,
            relief="solid",
            bd=1,
            bg=Colors.INPUT_BG,
            fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_CARD,
            justify="center"
        )
        spinbox.delete(0, "end")
        spinbox.insert(0, default_value)
        spinbox.pack(side="left", padx=4, ipady=4)
        return spinbox
    
    def _validate_input(self) -> bool:
        """验证输入"""
        try:
            # 验证城镇数
            a_towns = int(self.faction_a_towns.get())
            b_towns = int(self.faction_b_towns.get())
            
            if a_towns < 1 or b_towns < 1:
                raise ValueError("城镇数必须大于0")
            if a_towns > 5 or b_towns > 5:
                raise ValueError("城镇数不能超过5（避免图形过于复杂）")
            
            # 验证兵力
            for entry in [self.faction_a_cavalry, self.faction_a_infantry, 
                         self.faction_a_armor, self.faction_b_cavalry,
                         self.faction_b_infantry, self.faction_b_armor]:
                val = int(entry.get())
                if val < 0:
                    raise ValueError("兵力不能为负数")
            
            # 验证总兵力
            a_total = (int(self.faction_a_cavalry.get()) + 
                      int(self.faction_a_infantry.get()) + 
                      int(self.faction_a_armor.get()))
            b_total = (int(self.faction_b_cavalry.get()) + 
                      int(self.faction_b_infantry.get()) + 
                      int(self.faction_b_armor.get()))
            
            if a_total == 0 or b_total == 0:
                raise ValueError("每个势力至少需要1个单位的兵力")
            
            return True
            
        except ValueError as e:
            messagebox.showerror("输入错误", str(e))
            return False
    
    def _on_start_click(self):
        """开始按钮点击"""
        if not self._validate_input():
            return
        
        config = {
            "faction_a_name": self.faction_a_name.get() or "红军",
            "faction_b_name": self.faction_b_name.get() or "蓝军",
            "faction_a_towns": int(self.faction_a_towns.get()),
            "faction_b_towns": int(self.faction_b_towns.get()),
            "faction_a_cavalry": int(self.faction_a_cavalry.get()),
            "faction_a_infantry": int(self.faction_a_infantry.get()),
            "faction_a_armor": int(self.faction_a_armor.get()),
            "faction_b_cavalry": int(self.faction_b_cavalry.get()),
            "faction_b_infantry": int(self.faction_b_infantry.get()),
            "faction_b_armor": int(self.faction_b_armor.get()),
        }
        
        self.root.destroy()
        self.on_start(config)
    
    def run(self):
        """运行配置窗口"""
        self.root.mainloop()
