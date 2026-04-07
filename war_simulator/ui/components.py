import tkinter as tk
from tkinter import ttk
import subprocess
import platform


# 兵种图标
TROOP_ICONS = {
    'cavalry': '',
    'infantry': '',
    'armor': '',
}


def is_dark_mode():
    """检测 macOS 是否处于暗色模式"""
    if platform.system() != 'Darwin':
        return False
    try:
        result = subprocess.run(
            ['defaults', 'read', '-g', 'AppleInterfaceStyle'],
            capture_output=True, text=True
        )
        return result.stdout.strip().lower() == 'dark'
    except Exception:
        return False


# 检测当前主题
_IS_DARK_MODE = is_dark_mode()


class Colors:
    # 根据系统主题动态设置颜色
    if _IS_DARK_MODE:
        BG_MAIN = '#1E1E1E'
        BG_CARD = '#2D2D2D'
        BG_DARK = '#1A1A2E'
        TEXT_PRIMARY = '#FFFFFF'
        TEXT_SECONDARY = '#B0B0B0'
        BORDER = '#404040'
        INPUT_BG = '#3D3D3D'
        FACTION_A_LIGHT = '#4A2020'
        FACTION_B_LIGHT = '#1A3A4A'
    else:
        BG_MAIN = '#F5F7FA'
        BG_CARD = '#FFFFFF'
        BG_DARK = '#2C3E50'
        TEXT_PRIMARY = '#333333'
        TEXT_SECONDARY = '#8C8C8C'
        BORDER = '#E8E8E8'
        INPUT_BG = '#FAFAFA'
        FACTION_A_LIGHT = '#FADBD8'
        FACTION_B_LIGHT = '#D4E6F1'
    
    # 这些颜色在两种模式下保持一致
    PRIMARY = '#FF7A45'
    PRIMARY_HOVER = '#FF9966'
    PRIMARY_ACTIVE = '#E65C2B'
    SUCCESS = '#52C41A'
    ERROR = '#F5222D'
    WARNING = '#FAAD14'
    TEXT_LIGHT = '#FFFFFF'
    FACTION_A = '#E74C3C'
    FACTION_B = '#3498DB'
    ROAD_NORMAL = '#BDC3C7'
    ROAD_BATTLE = '#F1C40F'
    ROAD_A_WIN = '#E74C3C'
    ROAD_B_WIN = '#3498DB'


class StyledButton(tk.Frame):
    """自定义按钮组件 - 使用 Frame + Label 模拟，确保 macOS 上颜色正确显示"""
    
    def __init__(self, master, text, command=None, style='primary', **kwargs):
        self.style_name = style
        self.command = command
        self.colors = self._get_colors()
        self._state = 'normal'
        
        # 提取 padding 参数
        padx = kwargs.pop('padx', 16)
        pady = kwargs.pop('pady', 8)
        
        super().__init__(master, bg=self.colors['normal'], cursor='hand2')
        
        self.label = tk.Label(
            self,
            text=text,
            font=kwargs.pop('font', ('Microsoft YaHei', 10)),
            bg=self.colors['normal'],
            fg='#FFFFFF',
            padx=padx,
            pady=pady
        )
        self.label.pack()
        
        # 绑定点击和悬浮事件
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)
        self.bind('<Button-1>', self._on_click)
        self.label.bind('<Enter>', self._on_enter)
        self.label.bind('<Leave>', self._on_leave)
        self.label.bind('<Button-1>', self._on_click)
    
    def _get_colors(self):
        if self.style_name == 'primary':
            return {'normal': Colors.PRIMARY, 'hover': Colors.PRIMARY_HOVER, 
                    'active': Colors.PRIMARY_ACTIVE, 'disabled': '#CCCCCC'}
        elif self.style_name == 'success':
            return {'normal': Colors.SUCCESS, 'hover': '#73D13D', 
                    'active': '#389E0D', 'disabled': '#CCCCCC'}
        elif self.style_name == 'danger':
            return {'normal': Colors.ERROR, 'hover': '#FF4D4F', 
                    'active': '#CF1322', 'disabled': '#CCCCCC'}
        # secondary 样式
        return {'normal': '#5C6370', 'hover': '#6C7380', 
                'active': '#4C5360', 'disabled': '#AAAAAA'}
    
    def _on_enter(self, event):
        if self._state == 'normal':
            self.config(bg=self.colors['hover'])
            self.label.config(bg=self.colors['hover'])
    
    def _on_leave(self, event):
        if self._state == 'normal':
            self.config(bg=self.colors['normal'])
            self.label.config(bg=self.colors['normal'])
    
    def _on_click(self, event):
        if self._state == 'normal' and self.command:
            self.config(bg=self.colors['active'])
            self.label.config(bg=self.colors['active'])
            self.after(100, lambda: self._on_leave(None))
            self.command()
    
    def config(self, **kwargs):
        if 'state' in kwargs:
            self._state = kwargs.pop('state')
            if self._state == 'disabled':
                super().config(bg=self.colors['disabled'])
                self.label.config(bg=self.colors['disabled'], fg='#888888')
                self.config(cursor='')
            else:
                super().config(bg=self.colors['normal'])
                self.label.config(bg=self.colors['normal'], fg='#FFFFFF')
                self.config(cursor='hand2')
        if 'text' in kwargs:
            self.label.config(text=kwargs.pop('text'))
        if 'font' in kwargs:
            self.label.config(font=kwargs.pop('font'))
        if 'padx' in kwargs:
            self.label.config(padx=kwargs.pop('padx'))
        if 'pady' in kwargs:
            self.label.config(pady=kwargs.pop('pady'))
        if 'cursor' in kwargs:
            cursor = kwargs.pop('cursor')
            super().config(cursor=cursor)
            self.label.config(cursor=cursor)
        if 'bg' in kwargs:
            bg = kwargs.pop('bg')
            super().config(bg=bg)
            self.label.config(bg=bg)
        if kwargs:
            super().config(**kwargs)
    
    # 兼容 tk.Button 的 configure 方法
    configure = config
    
    def cget(self, key):
        if key == 'state':
            return self._state
        return super().cget(key)


class LogPanel(tk.Frame):
    def __init__(self, master, height=200, **kwargs):
        super().__init__(master, bg=Colors.BG_CARD, height=height, **kwargs)
        self.pack_propagate(False)  # 保持固定高度
        
        title_bar = tk.Frame(self, bg=Colors.BG_DARK, height=36)
        title_bar.pack(fill='x')
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text='战斗日志', font=('Microsoft YaHei', 11, 'bold'),
                bg=Colors.BG_DARK, fg=Colors.TEXT_LIGHT).pack(side='left', padx=12, pady=6)
        
        # 日志区域
        log_bg = '#FFFFFF'
        log_fg = '#222222'
        
        self.log_text = tk.Text(self, wrap='word', font=('Consolas', 10),
                               bg=log_bg, fg=log_fg, relief='solid', bd=1,
                               state='disabled', padx=8, pady=6)
        scrollbar = ttk.Scrollbar(self, command=self.log_text.yview)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y', padx=(0, 4), pady=4)
        self.log_text.pack(side='left', fill='both', expand=True, padx=(4, 0), pady=4)
        
        self.log_text.tag_configure('win_a', foreground=Colors.FACTION_A, font=('Consolas', 10, 'bold'))
        self.log_text.tag_configure('win_b', foreground=Colors.FACTION_B, font=('Consolas', 10, 'bold'))
        self.log_text.tag_configure('draw', foreground='#B8860B', font=('Consolas', 10, 'bold'))
        self.log_text.tag_configure('info', foreground='#444444')
        self.log_text.tag_configure('battle', foreground=Colors.PRIMARY, font=('Consolas', 10, 'bold'))
    
    def add_log(self, message, tag=None):
        self.log_text.config(state='normal')
        self.log_text.insert('end', message + '\n', tag if tag else ())
        self.log_text.see('end')
        self.log_text.config(state='disabled')
    
    def clear(self):
        self.log_text.config(state='normal')
        self.log_text.delete('1.0', 'end')
        self.log_text.config(state='disabled')


class StatsPanel(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=Colors.BG_CARD, **kwargs)
        title_bar = tk.Frame(self, bg=Colors.BG_DARK, height=40)
        title_bar.pack(fill='x')
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text='战斗统计', font=('Microsoft YaHei', 11, 'bold'),
                bg=Colors.BG_DARK, fg=Colors.TEXT_LIGHT).pack(side='left', padx=16, pady=8)
        self.stats_frame = tk.Frame(self, bg=Colors.BG_CARD)
        self.stats_frame.pack(fill='both', expand=True, padx=16, pady=16)
        
        self.card_a = tk.Frame(self.stats_frame, bg=Colors.FACTION_A_LIGHT)
        self.card_a.pack(fill='x', pady=(0, 12))
        card_a_inner = tk.Frame(self.card_a, bg=Colors.FACTION_A_LIGHT)
        card_a_inner.pack(fill='x', padx=16, pady=12)
        tk.Frame(card_a_inner, bg=Colors.FACTION_A, width=4).pack(side='left', fill='y', padx=(0, 12))
        info_a = tk.Frame(card_a_inner, bg=Colors.FACTION_A_LIGHT)
        info_a.pack(side='left', fill='x', expand=True)
        self.faction_a_label = tk.Label(info_a, text='A', font=('Microsoft YaHei', 12, 'bold'),
                                       bg=Colors.FACTION_A_LIGHT, fg=Colors.FACTION_A)
        self.faction_a_label.pack(anchor='w')
        self.faction_a_wins = tk.Label(info_a, text='0 胜', font=('Microsoft YaHei', 20, 'bold'),
                                      bg=Colors.FACTION_A_LIGHT, fg=Colors.FACTION_A)
        self.faction_a_wins.pack(anchor='w')
        
        self.card_b = tk.Frame(self.stats_frame, bg=Colors.FACTION_B_LIGHT)
        self.card_b.pack(fill='x', pady=(0, 12))
        card_b_inner = tk.Frame(self.card_b, bg=Colors.FACTION_B_LIGHT)
        card_b_inner.pack(fill='x', padx=16, pady=12)
        tk.Frame(card_b_inner, bg=Colors.FACTION_B, width=4).pack(side='left', fill='y', padx=(0, 12))
        info_b = tk.Frame(card_b_inner, bg=Colors.FACTION_B_LIGHT)
        info_b.pack(side='left', fill='x', expand=True)
        self.faction_b_label = tk.Label(info_b, text='B', font=('Microsoft YaHei', 12, 'bold'),
                                       bg=Colors.FACTION_B_LIGHT, fg=Colors.FACTION_B)
        self.faction_b_label.pack(anchor='w')
        self.faction_b_wins = tk.Label(info_b, text='0 胜', font=('Microsoft YaHei', 20, 'bold'),
                                      bg=Colors.FACTION_B_LIGHT, fg=Colors.FACTION_B)
        self.faction_b_wins.pack(anchor='w')
        
        tk.Frame(self.stats_frame, bg=Colors.BORDER, height=1).pack(fill='x', pady=8)
        self.progress_frame = tk.Frame(self.stats_frame, bg=Colors.BG_CARD)
        self.progress_frame.pack(fill='x', pady=8)
        tk.Label(self.progress_frame, text='战斗进度', font=('Microsoft YaHei', 10),
                bg=Colors.BG_CARD, fg=Colors.TEXT_SECONDARY).pack(anchor='w')
        self.progress_bar_frame = tk.Frame(self.progress_frame, bg='#E8E8E8', height=8)
        self.progress_bar_frame.pack(fill='x', pady=(8, 4))
        self.progress_bar = tk.Frame(self.progress_bar_frame, bg=Colors.PRIMARY, height=8, width=0)
        self.progress_bar.place(x=0, y=0, relheight=1)
        self.progress_value = tk.Label(self.progress_frame, text='0 / 0',
                                      font=('Microsoft YaHei', 10, 'bold'),
                                      bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        self.progress_value.pack(anchor='e')
    
    def update_stats(self, faction_a_name, faction_a_wins, faction_b_name, faction_b_wins, current, total):
        self.faction_a_label.config(text=faction_a_name)
        self.faction_a_wins.config(text=str(faction_a_wins) + ' 胜')
        self.faction_b_label.config(text=faction_b_name)
        self.faction_b_wins.config(text=str(faction_b_wins) + ' 胜')
        self.progress_value.config(text=str(current) + ' / ' + str(total))
        if total > 0:
            self.progress_bar_frame.update_idletasks()
            bar_width = self.progress_bar_frame.winfo_width()
            self.progress_bar.place(x=0, y=0, width=int(bar_width * current / total), relheight=1)
    
    def reset(self):
        self.faction_a_wins.config(text='0 胜')
        self.faction_b_wins.config(text='0 胜')
        self.progress_value.config(text='0 / 0')
        self.progress_bar.place(x=0, y=0, width=0, relheight=1)


class Toast:
    @staticmethod
    def show(master, message, type_='info', duration=2500):
        colors = {'success': (Colors.SUCCESS, '#F6FFED'), 'error': (Colors.ERROR, '#FFF2F0'),
                 'info': (Colors.PRIMARY, '#FFF7E6'), 'warning': (Colors.WARNING, '#FFFBE6')}
        fg_color, bg_color = colors.get(type_, colors['info'])
        toast = tk.Toplevel(master)
        toast.overrideredirect(True)
        toast.attributes('-topmost', True)
        master.update_idletasks()
        x = master.winfo_rootx() + master.winfo_width() // 2 - 150
        y = master.winfo_rooty() + 60
        toast.geometry('300x40+' + str(x) + '+' + str(y))
        frame = tk.Frame(toast, bg=bg_color, relief='solid', bd=1)
        frame.pack(fill='both', expand=True)
        tk.Label(frame, text=message, font=('Microsoft YaHei', 11), bg=bg_color, fg=fg_color).pack(expand=True)
        toast.after(duration, toast.destroy)


class BattleInfoCard(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=Colors.BG_CARD, relief='flat', **kwargs)
        self.config(highlightbackground=Colors.BORDER, highlightthickness=1)
        self.title_frame = tk.Frame(self, bg=Colors.ROAD_BATTLE)
        self.title_frame.pack(fill='x')
        self.title_label = tk.Label(self.title_frame, text='等待中...',
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   bg=Colors.ROAD_BATTLE, fg=Colors.TEXT_PRIMARY, pady=6)
        self.title_label.pack()
        
        self.content = tk.Frame(self, bg=Colors.BG_CARD)
        self.content.pack(fill='both', expand=True, padx=12, pady=12)
        
        # 战斗模式的组件
        self.battle_frame = tk.Frame(self.content, bg=Colors.BG_CARD)
        self.battle_frame.pack(fill='both', expand=True)
        
        self.faction_a_frame = tk.Frame(self.battle_frame, bg=Colors.FACTION_A_LIGHT)
        self.faction_a_frame.pack(fill='x', pady=(0, 8))
        self.faction_a_name = tk.Label(self.faction_a_frame, text='A',
                                      font=('Microsoft YaHei', 10, 'bold'),
                                      bg=Colors.FACTION_A_LIGHT, fg=Colors.FACTION_A, padx=8, pady=4)
        self.faction_a_name.pack(anchor='w')
        self.faction_a_troops = tk.Label(self.faction_a_frame, 
                                        text=TROOP_ICONS['cavalry'] + '0 ' + TROOP_ICONS['infantry'] + '0 ' + TROOP_ICONS['armor'] + '0',
                                        font=('Microsoft YaHei', 10),
                                        bg=Colors.FACTION_A_LIGHT, fg=Colors.TEXT_PRIMARY, padx=8, pady=4)
        self.faction_a_troops.pack(anchor='w')
        
        tk.Label(self.battle_frame, text='VS', font=('Microsoft YaHei', 12, 'bold'),
                bg=Colors.BG_CARD, fg=Colors.TEXT_SECONDARY).pack(pady=4)
        
        self.faction_b_frame = tk.Frame(self.battle_frame, bg=Colors.FACTION_B_LIGHT)
        self.faction_b_frame.pack(fill='x')
        self.faction_b_name = tk.Label(self.faction_b_frame, text='B',
                                      font=('Microsoft YaHei', 10, 'bold'),
                                      bg=Colors.FACTION_B_LIGHT, fg=Colors.FACTION_B, padx=8, pady=4)
        self.faction_b_name.pack(anchor='w')
        self.faction_b_troops = tk.Label(self.faction_b_frame, 
                                        text=TROOP_ICONS['cavalry'] + '0 ' + TROOP_ICONS['infantry'] + '0 ' + TROOP_ICONS['armor'] + '0',
                                        font=('Microsoft YaHei', 10),
                                        bg=Colors.FACTION_B_LIGHT, fg=Colors.TEXT_PRIMARY, padx=8, pady=4)
        self.faction_b_troops.pack(anchor='w')
        
        # 最终结果模式的组件（初始隐藏）
        self.final_frame = tk.Frame(self.content, bg=Colors.BG_CARD)
        self.final_result_label = tk.Label(self.final_frame, text='',
                                          font=('Microsoft YaHei', 14, 'bold'),
                                          bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        self.final_result_label.pack(pady=(10, 5))
        self.final_stats_label = tk.Label(self.final_frame, text='',
                                         font=('Microsoft YaHei', 11),
                                         bg=Colors.BG_CARD, fg=Colors.TEXT_SECONDARY)
        self.final_stats_label.pack(pady=5)
        self.final_icon_label = tk.Label(self.final_frame, text='',
                                        font=('Microsoft YaHei', 36),
                                        bg=Colors.BG_CARD)
        self.final_icon_label.pack(pady=10)
    
    def _format_troops(self, troops, prefix=''):
        return prefix + TROOP_ICONS['cavalry'] + str(troops[0]) + ' ' + TROOP_ICONS['infantry'] + str(troops[1]) + ' ' + TROOP_ICONS['armor'] + str(troops[2])
    
    def update_battle(self, road_id, faction_a_name, faction_a_troops, faction_b_name, faction_b_troops, attacker=None):
        # 显示战斗模式
        self.final_frame.pack_forget()
        self.battle_frame.pack(fill='both', expand=True)
        
        mark_a = ' (进攻)' if attacker == 'A' else ''
        mark_b = ' (进攻)' if attacker == 'B' else ''
        self.faction_a_name.config(text=faction_a_name + mark_a)
        self.faction_a_troops.config(text=self._format_troops(faction_a_troops))
        self.faction_b_name.config(text=faction_b_name + mark_b)
        self.faction_b_troops.config(text=self._format_troops(faction_b_troops))
        self.title_label.config(text='道路' + str(road_id) + ' 战斗中')
        self.title_frame.config(bg=Colors.ROAD_BATTLE)
        self.title_label.config(bg=Colors.ROAD_BATTLE, fg=Colors.TEXT_PRIMARY)
    
    def show_result(self, winner_name, winner_faction, remaining_a=None, remaining_b=None):
        if winner_faction == 'A':
            self.title_frame.config(bg=Colors.FACTION_A)
            self.title_label.config(bg=Colors.FACTION_A, fg='white', text=winner_name + ' 获胜!')
        elif winner_faction == 'B':
            self.title_frame.config(bg=Colors.FACTION_B)
            self.title_label.config(bg=Colors.FACTION_B, fg='white', text=winner_name + ' 获胜!')
        else:
            self.title_frame.config(bg=Colors.WARNING)
            self.title_label.config(bg=Colors.WARNING, fg=Colors.TEXT_PRIMARY, text='平局')
        
        if remaining_a is not None:
            self.faction_a_troops.config(text=self._format_troops(remaining_a, '剩余 '))
        if remaining_b is not None:
            self.faction_b_troops.config(text=self._format_troops(remaining_b, '剩余 '))
    
    def show_final_result(self, winner_name, winner_faction, faction_a_name, faction_a_wins, faction_b_name, faction_b_wins):
        # 切换到最终结果模式
        self.battle_frame.pack_forget()
        self.final_frame.pack(fill='both', expand=True)
        
        # 设置标题
        if winner_faction == 'A':
            self.title_frame.config(bg=Colors.FACTION_A)
            self.title_label.config(bg=Colors.FACTION_A, fg='white', text=' 战争结束')
            self.final_result_label.config(text=winner_name + ' 获得胜利!', fg=Colors.FACTION_A)
            self.final_icon_label.config(fg=Colors.FACTION_A)
        elif winner_faction == 'B':
            self.title_frame.config(bg=Colors.FACTION_B)
            self.title_label.config(bg=Colors.FACTION_B, fg='white', text=' 战争结束')
            self.final_result_label.config(text=winner_name + ' 获得胜利!', fg=Colors.FACTION_B)
            self.final_icon_label.config(fg=Colors.FACTION_B)
        else:
            self.title_frame.config(bg=Colors.WARNING)
            self.title_label.config(bg=Colors.WARNING, fg=Colors.TEXT_PRIMARY, text=' 战争结束')
            self.final_result_label.config(text='双方平局', fg=Colors.WARNING)
            self.final_icon_label.config(text='', fg=Colors.WARNING)
        
        # 设置统计信息
        stats_text = faction_a_name + ': ' + str(faction_a_wins) + '胜  |  ' + faction_b_name + ': ' + str(faction_b_wins) + '胜'
        self.final_stats_label.config(text=stats_text)
        
        if winner_faction:
            self.final_icon_label.config(text='')
    
    def reset(self):
        # 恢复战斗模式
        self.final_frame.pack_forget()
        self.battle_frame.pack(fill='both', expand=True)
        
        self.title_frame.config(bg=Colors.ROAD_BATTLE)
        self.title_label.config(bg=Colors.ROAD_BATTLE, fg=Colors.TEXT_PRIMARY, text='等待中...')
        self.faction_a_name.config(text='A')
        self.faction_a_troops.config(text=TROOP_ICONS['cavalry'] + '0 ' + TROOP_ICONS['infantry'] + '0 ' + TROOP_ICONS['armor'] + '0')
        self.faction_b_name.config(text='B')
        self.faction_b_troops.config(text=TROOP_ICONS['cavalry'] + '0 ' + TROOP_ICONS['infantry'] + '0 ' + TROOP_ICONS['armor'] + '0')
