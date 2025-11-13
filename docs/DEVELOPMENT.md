# 开发文档 (Development Guide)

## 项目设计

### 项目需求

本项目实现一个带有JoJo主题的德州扑克游戏，包含以下核心功能：

1. **核心玩法**: 标准的德州扑克游戏逻辑（发牌、下注、比牌、胜负判定）
2. **角色系统**: 玩家选择JoJo角色，每个角色拥有独特技能
3. **命运牌系统**: 每个角色有固定的命运牌，翻出时触发效果
4. **替身任务系统**: 游戏开始时随机选择3个替身任务，完成后获得奖励能力
5. **机器人玩家**: AI玩家支持基础和高级策略
6. **数据管理**: 从TXT文件加载角色和替身数据
7. **用户界面**: 中文控制台界面

## 架构设计

### 模块化结构

项目采用面向对象设计，分为以下主要模块：

```
texas_poker/
├── pokergame/          # 核心德州扑克引擎
├── jojo_features/      # JoJo主题特色功能
├── robot/              # AI玩家
├── ui/                 # 用户界面
├── data/               # 数据管理
└── tests/              # 测试文件
```

### 核心模块详解

#### 1. pokergame/ - 核心扑克引擎

**card.py** - 扑克牌基础类
- `Suit` 枚举: 花色（黑桃、红桃、梅花、方片）
- `Rank` 枚举: 点数（A, 2-10, J, Q, K）
- `Card` 类: 扑克牌对象，支持比较和字符串表示

**deck.py** - 牌堆管理
- `Deck` 类: 52张标准扑克牌，支持洗牌和发牌

**hand.py** - 手牌管理
- `Hand` 类: 玩家手牌容器

**evaluator.py** - 牌力评估
- `HandRank` 枚举: 10种牌型（皇家同花顺→高牌）
- `HandResult` 类: 牌型评估结果
- `Evaluator` 类: 从7张牌中找出最佳5张组合

**player.py** - 玩家基类
- `Player` 类: 玩家属性（筹码、手牌、状态）和操作（下注、弃牌、跟注、加注、全押）

**table.py** - 牌桌管理
- `Table` 类: 玩家座位、公共牌、底池、盲注、庄家位置
- 边池计算和奖金分配逻辑

**game.py** - 游戏主逻辑
- `Game` 类: 游戏流程控制
- 游戏循环：发牌→下注→翻牌→下注→转牌→下注→河牌→下注→摊牌
- 集成JoJo特色功能（技能触发、命运牌检查、任务更新）

**human_player.py** - 人类玩家
- `HumanPlayer` 类: 继承自Player，集成UI获取用户输入

#### 2. jojo_features/ - JoJo主题功能

**character.py** - 角色系统
- `Character` 类: 角色名称、技能、命运牌
- `load_characters_from_file()`: 从文件加载角色数据

**skill.py** - 技能系统
- `Skill` 抽象基类: 所有技能的基础接口
- `TriggerPoint` 枚举: 技能触发时机（ROUND_START, BEFORE_FLOP, AFTER_FLOP等）
- 具体技能实现:
  - `OraOraSkill`: 空条承太郎 - 每翻开一张牌获得5筹码
  - `MudaSkill`: 迪奥 - 每次弃牌+5筹码，摊牌-10筹码
  - `RunAwaySkill`: 乔瑟夫 - 筹码最少时可半价弃牌
  - `GoldExperienceSkill`: 乔鲁诺 - 支付20筹码提升底牌点数
  - `KingCrimsonSkill`: 迪亚波罗 - 改变底牌花色

**destiny.py** - 命运牌系统
- `DestinyCardManager` 类: 检查命运牌触发，执行效果
- 支持的效果: immediate_fold, gain_chips, peek_card, end_round, permanent_big_blind

**stand.py** - 替身系统
- `Stand` 类: 替身名称、任务、奖励能力
- `load_stands_from_file()`: 从文件加载替身数据

**task.py** - 任务管理
- `Task` 抽象基类: 任务进度跟踪
- `TaskManager` 类: 管理3个活跃任务，追踪完成情况

**game_state.py** - 游戏状态
- `GameState` 类: 集中管理游戏状态，供技能和任务系统使用

#### 3. robot/ - AI玩家

**robot_player.py** - 机器人玩家
- `RobotPlayer` 类: 继承自Player
- 支持策略:
  - `basic`: 基于手牌强度和底池赔率
  - `advanced`: 考虑位置、游戏阶段、激进度
- 手牌评估: 考虑对子、高牌、同花、顺子可能性

#### 4. ui/ - 用户界面

**console_ui.py** - 控制台界面
- `display_game_state()`: 显示游戏状态
- `display_player_hand()`: 显示玩家手牌
- `display_tasks()`: 显示任务进度
- `get_player_action()`: 获取玩家操作
- `get_character_selection()`: 角色选择界面
- 中文显示，带颜色高亮

#### 5. data/ - 数据管理

**models.py** - 数据模型
- `CharacterData`: 角色数据结构
- `StandData`: 替身数据结构

**loader.py** - 数据加载器
- `load_characters()`: 加载角色数据
- `load_stands()`: 加载替身数据
- 支持UTF-8和GBK编码

## 游戏流程

### Game.play_round() 主循环

1. **回合开始**
   - 重置回合状态
   - 触发ROUND_START技能

2. **发底牌**
   - 收取盲注
   - 发2张底牌给每位玩家
   - 预翻牌下注轮

3. **翻牌阶段**
   - 发3张公共牌
   - 检查命运牌
   - 触发AFTER_FLOP技能
   - 翻牌下注轮

4. **转牌阶段**
   - 发第4张公共牌
   - 检查命运牌
   - 触发AFTER_TURN技能
   - 转牌下注轮

5. **河牌阶段**
   - 发第5张公共牌
   - 检查命运牌
   - 触发AFTER_RIVER技能
   - 河牌下注轮

6. **摊牌**
   - 使用Evaluator评估所有玩家牌力
   - 触发SHOWDOWN技能
   - 确定获胜者并分配奖金
   - 更新任务进度

### 技能触发机制

技能系统使用`TriggerPoint`枚举定义触发时机：

```python
class TriggerPoint(Enum):
    ROUND_START = "round_start"
    BEFORE_FLOP = "before_flop"
    AFTER_FLOP = "after_flop"
    AFTER_TURN = "after_turn"
    AFTER_RIVER = "after_river"
    BEFORE_BETTING = "before_betting"
    AFTER_BETTING = "after_betting"
    SHOWDOWN = "showdown"
```

Game类在相应时机调用`_trigger_skills()`方法。

### 任务系统集成

TaskManager通过以下事件更新任务进度：

- `player_fold`: 玩家弃牌
- `player_call`: 玩家跟注
- `player_raise`: 玩家加注
- `player_all_in`: 玩家全押
- `player_win`: 玩家获胜
- `showdown`: 摊牌
- `destiny_card_triggered`: 命运牌触发

Game类在这些事件发生时调用`task_manager.update_all_tasks()`。

## 特殊规则

### 筹码创造机制

**与标准德州扑克不同，本游戏允许技能创造/销毁筹码！**

这是JoJo主题游戏的特色规则：

```python
# Game类追踪筹码变化
self.total_chips_created = 0
self.total_chips_destroyed = 0

# 公式
final_total = initial_total + created - destroyed
```

技能可以：
- ⭐ 创造新筹码（如"欧拉！"、"木大！"弃牌时）
- ⚠️ 销毁筹码（如"木大！"摊牌时）
- 💰 将筹码支付到底池（如"黄金体验"）

## 开发指南

### 添加新技能

1. 在`jojo_features/skill.py`中定义技能类，继承`Skill`
2. 设置`trigger_point`属性
3. 实现`can_use()`和`use()`方法
4. 在`create_skill()`工厂函数中注册
5. 在`character.txt`中添加角色数据

示例：
```python
class NewSkill(Skill):
    def __init__(self):
        self.trigger_point = TriggerPoint.AFTER_FLOP

    def can_use(self, player, game_state):
        return player.is_active and game_state.current_stage == "flop"

    def use(self, player, game_state):
        # 实现技能效果
        pass
```

### 添加新命运牌效果

1. 在`jojo_features/destiny.py:DestinyCardManager.check_destiny_cards()`中添加效果处理
2. 匹配角色和卡牌组合
3. 实现效果逻辑
4. 返回触发信息字典

### 添加新任务类型

1. 在`jojo_features/task.py`中定义任务类，继承`Task`
2. 实现`update()`方法追踪事件
3. 实现`check_completion()`方法检查完成条件
4. 在`STAND.txt`中添加任务描述

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_evaluator.py
python -m pytest tests/test_complete_game.py

# 运行自动测试脚本
python run_game.py
```

## 数据文件格式

### character.txt

制表符分隔的文本文件：

```
角色名称	命运牌	技能名称	技能描述	命运牌效果
空条承太郎	黑桃A	欧拉！	每当场上有一张牌被翻开...	immediate_fold
```

### STAND.txt

制表符分隔的文本文件：

```
替身名称	任务描述	任务奖励
世界	任意玩家获得30次筹码	在任意一个下注轮次结束后...
```

## 常见开发模式

### 玩家行为Hook

`main.py:setup_get_action_hook()`替换`game._get_simulated_action()`，路由到：
- `HumanPlayer.get_action()`: 交互式输入
- `RobotPlayer.get_action()`: AI决策

### 角色和替身分配

```python
# 角色分配
game.assign_characters(assignments)  # dict: player_name -> character_name

# 替身任务初始化（自动）
game.assign_stands()  # 随机选择3个任务
```

## 性能优化

- `simple_evaluator.py`: 提供简化的牌力评估，速度更快但精度略低
- 机器人决策使用概率评估而非穷举所有可能性

## 调试技巧

1. **查看筹码流动**:
   ```python
   print(f"创造: {game.total_chips_created}, 销毁: {game.total_chips_destroyed}")
   ```

2. **追踪技能触发**:
   在`skill.py`的`use()`方法中添加日志

3. **检查任务进度**:
   ```python
   print(game.task_manager.get_active_stands_info())
   ```

## 已知限制

- 不支持多人联机（仅本地游戏）
- UI仅支持控制台（无图形界面）
- AI策略相对简单（不考虑对手建模）

## 未来扩展方向

1. **图形界面**: 使用Pygame或Web技术
2. **网络对战**: 实现多人联机
3. **高级AI**: 引入强化学习或蒙特卡洛树搜索
4. **更多角色**: 增加更多JoJo角色和技能
5. **回放系统**: 记录和回放游戏过程
6. **统计系统**: 玩家胜率、技能使用频率等

---

**最后更新**: 2025-11-13

## 联系方式

有问题或建议？欢迎在GitHub上提Issue！
