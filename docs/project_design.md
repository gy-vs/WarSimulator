# 战争模拟器 - 项目设计文档

## 设计说明

本项目采用分层架构设计，将 UI 文件组织在 `ui/` 子目录下，而非直接放在根目录。这是为了：
1. 更好的代码组织和可维护性
2. 符合 Python 项目最佳实践
3. 便于扩展和测试

额外添加的文件：
- `ui/components.py` - 可复用 UI 组件（按钮、面板等）
- `ui/map_canvas.py` - 地图画布组件，实现战场可视化

## 1. 系统架构

```mermaid
flowchart TD
    subgraph UI层
        A[配置界面 ConfigUI] --> B[主模拟界面 SimulationUI]
        B --> C[地图画布 MapCanvas]
        B --> D[战斗日志面板 BattleLog]
        B --> E[统计面板 StatsPanel]
        B --> F[控制按钮 Controls]
    end
    
    subgraph 逻辑层
        G[战斗管理器 BattleManager] --> H[兵力分配器 Allocator]
        G --> I[兵种匹配器 Matcher]
        G --> J[战斗计算器 Calculator]
    end
    
    subgraph 数据层
        K[势力 Faction]
        L[城镇 Town]
        M[道路 Road]
        N[兵力 TroopForce]
    end
    
    subgraph 工具层
        O[日志系统 Logger]
        P[报告生成器 Reporter]
    end
    
    A -->|配置数据| G
    G -->|战斗结果| B
    G --> K
    K --> L
    L --> M
    M --> N
    G --> O
    G --> P
```

## 2. 数据模型关系图

```mermaid
erDiagram
    FACTION ||--o{ TOWN : owns
    FACTION {
        string name
        string color
        TroopForce total_troops
    }
    
    TOWN ||--o{ ROAD_ALLOCATION : allocates
    TOWN {
        int id
        string faction_id
        TroopForce troops
        tuple position
    }
    
    ROAD ||--|| ROAD_ALLOCATION : receives
    ROAD {
        int id
        Town town1
        Town town2
        bool is_cross_faction
        string winner
        string battle_log
    }
    
    ROAD_ALLOCATION {
        int road_id
        int town_id
        TroopForce troops
    }
    
    TROOP_FORCE {
        int cavalry
        int infantry
        int armor
    }
    
    BATTLE_RESULT {
        int road_id
        string attacker
        string defender
        string winner
        TroopForce remaining
        list match_log
    }
```

## 3. 核心模块说明

### 3.1 数据模型 (models/)

| 模块 | 类 | 职责 |
|------|-----|------|
| troops.py | TroopType, TroopForce | 兵种枚举和兵力数据结构 |
| town.py | Town | 城镇实体，包含位置、势力、兵力分配 |
| road.py | Road | 道路实体，连接城镇，记录战斗结果 |
| faction.py | Faction | 势力实体，管理城镇和总兵力 |

### 3.2 业务逻辑 (logic/)

| 模块 | 类/函数 | 职责 |
|------|---------|------|
| allocator.py | TroopAllocator | 兵力随机分配到城镇和道路 |
| matcher.py | BattleMatcher | 兵种优先匹配算法 |
| battle.py | BattleManager | 战斗流程控制和结果计算 |

### 3.3 界面层 (ui/)

| 模块 | 类 | 职责 |
|------|-----|------|
| config_ui.py | ConfigWindow | 初始配置界面 |
| simulation_ui.py | SimulationWindow | 主模拟界面 |
| map_canvas.py | MapCanvas | 地图绑定和战斗动画 |
| components.py | LogPanel, StatsPanel | UI组件 |

### 3.4 工具层 (utils/)

| 模块 | 类/函数 | 职责 |
|------|---------|------|
| logger.py | BattleLogger | 战斗日志记录 |
| reporter.py | ReportGenerator | 生成最终报告并导出 |

## 4. 核心算法

### 4.1 兵种克制关系
```
骑兵(CAVALRY) → 克制 → 步兵(INFANTRY)
步兵(INFANTRY) → 克制 → 装甲兵(ARMOR)
装甲兵(ARMOR) → 克制 → 骑兵(CAVALRY)
```

### 4.2 战斗匹配优先级
1. 进攻方骑兵 vs 防守方步兵（克制匹配）
2. 进攻方步兵 vs 防守方装甲兵（克制匹配）
3. 进攻方装甲兵 vs 防守方骑兵（克制匹配）
4. 相同兵种互相匹配
5. 剩余兵力按顺序匹配

### 4.3 战斗损失计算
- 克制方：损失1单位，被克方损失2单位
- 相同兵种：双方各损失1单位
- 被克制：克制方损失2单位，被克方损失1单位

## 5. UI/UX 规范

### 5.1 配色方案
| 用途 | 色值 | 说明 |
|------|------|------|
| 主背景色 | #F5F7FA | 冷调浅灰 |
| 卡片背景 | #FFFFFF | 纯白基底 |
| 主功能色 | #FF7A45 | 低饱和橙 |
| 势力A颜色 | #E74C3C | 红色系 |
| 势力B颜色 | #3498DB | 蓝色系 |
| 成功色 | #52C41A | 清新绿 |
| 错误色 | #F5222D | 警示红 |
| 文本主色 | #333333 | 深灰 |
| 文本次色 | #8C8C8C | 中灰 |
| 边框色 | #EEEEEE | 浅灰 |

### 5.2 布局规范
- 配置界面：居中卡片式布局，宽度600px
- 主界面：左侧地图区(60%)，右侧日志+统计区(40%)
- 间距：统一使用8px/16px/24px
- 圆角：按钮4px，卡片8px
- 字体：系统默认字体，标题14px，正文12px

### 5.3 交互规范
- 按钮悬浮：明度+10%
- 按钮点击：明度-15%
- 战斗高亮：道路线条加粗+颜色变化
- 消息提示：顶部居中，2秒自动消失

## 6. 接口清单

### 6.1 数据模型接口 (models/)

| 类 | 方法 | 参数 | 返回值 | 说明 |
|----|------|------|--------|------|
| TroopForce | total() | - | int | 获取总兵力 |
| TroopForce | is_empty() | - | bool | 判断兵力是否为空 |
| TroopForce | copy() | - | TroopForce | 复制兵力对象 |
| Town | total_troops | - | int | 获取城镇总兵力（属性） |
| Faction | add_town(town) | Town | - | 添加城镇 |
| Faction | add_win() | - | - | 增加胜场 |
| Road | is_cross_faction | - | bool | 是否跨势力道路（属性） |
| Road | get_faction_troops(faction_id) | str | TroopForce | 获取指定势力兵力 |

### 6.2 业务逻辑接口 (logic/)

| 类 | 方法 | 参数 | 返回值 | 说明 |
|----|------|------|--------|------|
| TroopAllocator | allocate_all(factions, roads) | Dict, List | - | 分配所有兵力 |
| TroopAllocator | random_split(total, parts) | int, int | List[int] | 随机分割数值 |
| BattleMatcher | match_troops(attacker, defender) | TroopForce, TroopForce | Tuple | 执行兵种匹配 |
| BattleMatcher | calculate_damage(atk_type, dfd_type) | TroopType, TroopType | Tuple[int,int] | 计算战斗伤害 |
| BattleManager | get_total_battles() | - | int | 获取总战斗数 |
| BattleManager | has_next_battle() | - | bool | 是否有下一场战斗 |
| BattleManager | execute_next_battle() | - | BattleResult | 执行下一场战斗 |
| BattleManager | get_winner() | - | Tuple[str, Dict] | 获取最终胜者 |

### 6.3 界面接口 (ui/)

| 类 | 方法 | 参数 | 返回值 | 说明 |
|----|------|------|--------|------|
| ConfigWindow | run() | - | - | 启动配置窗口 |
| SimulationWindow | run() | - | - | 启动模拟窗口 |
| MapCanvas | set_data(factions, roads) | Dict, List | - | 设置地图数据 |
| MapCanvas | highlight_road(road_id) | int | - | 高亮道路 |
| MapCanvas | update_road_result(road_id, winner) | int, str | - | 更新战斗结果 |
| LogPanel | add_log(message, tag) | str, str | - | 添加日志 |
| StatsPanel | update_stats(...) | - | - | 更新统计信息 |

### 6.4 工具接口 (utils/)

| 类 | 方法 | 参数 | 返回值 | 说明 |
|----|------|------|--------|------|
| BattleLogger | log_battle_result(result) | BattleResult | - | 记录战斗结果 |
| ReportGenerator | generate_report(...) | - | str | 生成报告文本 |
| ReportGenerator | export_to_file(report, filename) | str, str | str | 导出报告文件 |

## 7. 文件结构

```
war_simulator/
├── main.py                 # 程序入口
├── models/
│   ├── __init__.py
│   ├── troops.py          # 兵种和兵力类
│   ├── town.py            # 城镇类
│   ├── road.py            # 道路类
│   └── faction.py         # 势力类
├── logic/
│   ├── __init__.py
│   ├── allocator.py       # 兵力分配器
│   ├── matcher.py         # 兵种匹配器
│   └── battle.py          # 战斗管理器
├── ui/
│   ├── __init__.py
│   ├── config_ui.py       # 配置界面
│   ├── simulation_ui.py   # 主模拟界面
│   ├── map_canvas.py      # 地图画布
│   └── components.py      # UI组件
├── utils/
│   ├── __init__.py
│   ├── logger.py          # 日志系统
│   └── reporter.py        # 报告生成器
└── assets/                # 资源文件（可选）
```
