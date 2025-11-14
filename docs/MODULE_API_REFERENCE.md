# 模块API参考文档

本文档详细描述项目中各模块的输入输出、调用方式和数据结构，便于开发时避免调用问题。

## 目录
- [数据加载模块](#数据加载模块)
- [核心游戏引擎](#核心游戏引擎)
- [JoJo特性模块](#jojo特性模块)
- [AI玩家模块](#ai玩家模块)
- [UI模块](#ui模块)
- [数据结构定义](#数据结构定义)

---

## 数据加载模块

### data/json_loader.py (推荐使用)

**用途**: 加载JSON格式的游戏数据（角色、替身）

#### 函数: `load_all_game_data()`
```python
def load_all_game_data(
    characters_path: str = "data/characters.json",
    stands_path: str = "data/stands.json"
) -> Dict[str, Any]
```

**输入**:
- `characters_path`: 角色JSON文件路径（默认: "data/characters.json"）
- `stands_path`: 替身JSON文件路径（默认: "data/stands.json"）

**输出**:
```python
{
    "characters": List[Character],  # Character对象列表
    "stands": List[Stand]            # Stand对象列表
}
```

**调用示例**:
```python
from data.json_loader import load_all_game_data

data = load_all_game_data()
characters = data['characters']  # List[Character]
stands = data['stands']          # List[Stand]
```

#### 函数: `create_character_from_json()`
```python
def create_character_from_json(char_data: Dict[str, Any]) -> Character
```

**输入**:
```python
{
    "id": str,
    "name": str,
    "skill": {
        "name": str,
        "description": str,
        "display_description": str,
        "trigger_points": List[str],
        "effect_type": str,
        "effect_params": Dict[str, Any]
    },
    "fate_card": {
        "suit": str,  # "SPADES", "HEARTS", "DIAMONDS", "CLUBS"
        "rank": str,  # "ACE", "TWO", ..., "KING"
        "display": str
    },
    "fate_effect": {
        "type": str,
        "description": str,
        "display_description": str,
        "effect_params": Dict[str, Any]
    }
}
```

**输出**: Character对象

#### 函数: `create_stands_from_json()`
```python
def create_stands_from_json(stands_data: List[Dict[str, Any]]) -> List[Stand]
```

**输入**: Stands JSON数据列表
**输出**: List[Stand]

---

### data/loader.py (传统方式，保留兼容性)

**用途**: 加载文本格式的游戏数据

#### 函数: `load_characters_from_file()`
```python
def load_characters_from_file(filepath: str = "data/character.txt") -> List[Character]
```

**输入**: 文本文件路径
**输出**: List[Character]
**注意**: 此方法仅用于向后兼容，新开发应使用JSON loader

---

## 核心游戏引擎

### pokergame/player.py

#### 类: `Player`

**构造函数**:
```python
def __init__(self, name: str, chips: int, position: int)
```

**任务追踪相关属性** (新增):
```python
self.task_chip_gain_count: int       # 筹码获得次数
self.task_fold_count: int            # 弃牌次数
self.task_locks: Dict[str, bool]     # 任务锁定状态 {task_id: is_locked}
self.reward_uses_this_round: Dict[str, int]  # 奖励使用次数 {reward_type: count}
```

**核心方法**:

```python
def fold(self) -> None
    """玩家弃牌，自动更新task_fold_count"""

def receive_award(self, amount: int) -> None
    """玩家获得奖金，自动更新task_chip_gain_count"""

def lock_task(self, task_id: str) -> None
    """锁定任务，防止继续累积进度"""

def get_task_progress(self, task_id: str) -> int
    """获取指定任务的当前进度"""
    # 返回: 任务进度数值

def can_use_reward(self, reward_type: str, max_uses: int = 1) -> bool
    """检查是否可以使用指定的替身奖励"""
    # 返回: True如果可用，False如果已达上限

def use_reward(self, reward_type: str) -> None
    """标记替身奖励已使用一次"""

def reset_hand(self) -> None
    """重置手牌，同时重置reward_uses_this_round"""
```

**调用示例**:
```python
from pokergame.player import Player

player = Player("Alice", chips=1000, position=0)
player.receive_award(100)  # 自动增加task_chip_gain_count
progress = player.get_task_progress("the_world")
if player.can_use_reward("extra_betting_round"):
    player.use_reward("extra_betting_round")
```

---

### pokergame/game.py

#### 类: `Game`

**构造函数**:
```python
def __init__(
    self,
    player_names: List[str],
    initial_chips: int = 1000,
    small_blind: int = 10,
    big_blind: int = 20,
    max_rounds: int = 10,
    characters: List[Character] = None,
    stands: List[Stand] = None
)
```

**核心方法**:

```python
def assign_characters(self, assignments: Dict[str, str]) -> None
    """
    分配角色给玩家

    参数:
        assignments: {player_name: character_name}
    """

def play_game(self) -> Optional[Player]
    """
    运行完整游戏

    返回:
        获胜玩家或None
    """

def play_round(self) -> bool
    """
    进行一轮游戏

    返回:
        True如果游戏继续，False如果结束
    """
```

**替身奖励检查点**:
- `_run_betting_round()` 开始: Star Platinum (禁止加注)
- `_run_betting_round()` 结束: The World (额外下注轮次)
- `_showdown()` 开始: Made in Heaven (更换底牌)

---

### pokergame/card.py

#### 枚举: `Suit` (花色)
```python
class Suit(Enum):
    SPADES = "♠"    # 黑桃
    HEARTS = "♥"    # 红桃
    DIAMONDS = "♦"  # 方片
    CLUBS = "♣"     # 梅花
```

#### 枚举: `Rank` (点数)
```python
class Rank(Enum):
    TWO = 2
    THREE = 3
    ...
    KING = 13
    ACE = 14
```

#### 类: `Card`
```python
def __init__(self, suit: Suit, rank: Rank)
```

**字符串表示**: `Card(Suit.SPADES, Rank.ACE)` → "♠A"

---

### pokergame/evaluator.py

#### 类: `Evaluator`

```python
def evaluate(self, cards: List[Card]) -> Tuple[int, str, List[Card]]
    """
    评估一组牌的最佳牌型

    参数:
        cards: 至少5张牌的列表

    返回:
        (hand_value, hand_name, best_cards)
        - hand_value: 牌力值（越小越强，1=皇家同花顺）
        - hand_name: 牌型名称（中文）
        - best_cards: 构成最佳牌型的5张牌
    """
```

**牌型强度对照表**:
| hand_value | 牌型名称 |
|------------|----------|
| 1 | 皇家同花顺 |
| 2 | 同花顺 |
| 3 | 四条 |
| 4 | 葫芦 |
| 5 | 同花 |
| 6 | 顺子 |
| 7 | 三条 |
| 8 | 两对 |
| 9 | 一对 |
| 10 | 高牌 |

---

## JoJo特性模块

### jojo_features/character.py

#### 类: `Character`

**构造函数**:
```python
def __init__(
    self,
    name: str,
    skill_name: str,
    skill_description: str,
    destiny_card_repr: str,
    destiny_card_effect: str
)
```

**属性**:
```python
self.name: str                      # 角色名称（显示用）
self.skill_name: str                # 技能名称
self.skill_description: str         # 技能描述（显示用）
self.destiny_card_repr: str         # 命运牌字符串表示
self.destiny_card_effect: str       # 命运牌效果描述
self.destiny_card: Optional[Card]   # 命运牌Card对象

# 从JSON加载时额外添加的属性:
self.id: str                        # 角色ID
self.skill_tech_description: str    # 技能技术描述（开发用）
self.skill_trigger_points: List[str]
self.skill_effect_type: str
self.skill_effect_params: Dict[str, Any]
self.fate_effect_tech_description: str
self.fate_effect_params: Dict[str, Any]
```

---

### jojo_features/stand.py

#### 数据类: `StandReward`
```python
@dataclass
class StandReward:
    reward_type: str              # 奖励类型ID
    description: str              # 技术描述
    display_description: str      # 显示描述
    max_uses_per_round: int       # 每局最大使用次数
    activation_point: str         # 激活时机
    implementation_location: str  # 实现位置说明
    effect_params: Dict[str, Any] # 效果参数
```

#### 数据类: `Stand`
```python
@dataclass
class Stand:
    stand_id: str                 # 替身ID
    name: str                     # 替身名称
    task: TaskDefinition          # 任务定义
    reward: StandReward           # 奖励定义
    owner: Optional[Player]       # 当前拥有者
```

**核心方法**:
```python
def assign_to_player(self, player: Player) -> None
    """将替身分配给玩家"""

def can_use_reward(self, player: Player) -> bool
    """检查玩家是否可以使用奖励"""
    # 返回: True/False

def use_reward(self, player: Player) -> None
    """由Player.use_reward()调用，这里不再重复标记"""
```

---

### jojo_features/task.py

#### 数据类: `TaskDefinition`
```python
@dataclass
class TaskDefinition:
    task_id: str                  # 任务ID
    name: str                     # 任务名称
    task_type: str                # 任务类型
    target: int                   # 目标值
    description: str              # 技术描述
    display_description: str      # 显示描述
    conditions: List[Dict[str, Any]]  # 条件列表
```

**任务类型**:
- `chip_gain_count`: 筹码获得次数
- `chip_gain_count_conditional`: 有条件的筹码获得次数
- `fold_count`: 弃牌次数

#### 类: `TaskManager`

**构造函数**:
```python
def __init__(self, active_tasks: List[TaskDefinition])
```

**核心方法**:
```python
def check_task_completion(self, players: List[Player]) -> Optional[Dict[str, Any]]
    """
    检查所有玩家的任务进度

    参数:
        players: 所有玩家列表

    返回:
        如果有任务完成，返回:
        {
            'task': TaskDefinition,
            'player': Player,
            'progress': int
        }
        否则返回None
    """

def complete_task(self, task_id: str, player: Player, all_players: List[Player]) -> None
    """
    标记任务完成，锁定其他玩家

    参数:
        task_id: 任务ID
        player: 完成任务的玩家
        all_players: 所有玩家列表（用于锁定其他人）
    """
```

---

### jojo_features/skill.py

#### 枚举: `TriggerPoint`
```python
class TriggerPoint(Enum):
    ROUND_START = "round_start"
    BEFORE_FLOP = "before_flop"
    AFTER_FLOP = "after_flop"
    AFTER_TURN = "after_turn"
    AFTER_RIVER = "after_river"
    BEFORE_BETTING = "before_betting"
    AFTER_BETTING = "after_betting"
    PLAYER_FOLD = "player_fold"
    PLAYER_ALL_IN = "player_all_in"
    BEFORE_SHOWDOWN = "before_showdown"
    SHOWDOWN = "showdown"
```

#### 类: `Skill`
```python
def __init__(self, name: str, description: str, trigger_point: TriggerPoint)
```

**核心方法**:
```python
def can_use(self, player: Player, game_state: GameState) -> bool
    """检查技能是否可以使用"""

def use(self, player: Player, game_state: GameState) -> Dict[str, Any]
    """使用技能，返回效果结果"""
```

---

## AI玩家模块

### robot/robot_player.py

#### 类: `RobotPlayer(Player)`

**构造函数**:
```python
def __init__(
    self,
    name: str,
    chips: int,
    strategy: str = 'basic',
    aggression: float = 0.5,
    position: int = 0
)
```

**参数**:
- `strategy`: 策略类型
  - `'basic'`: 基础策略（仅牌力+底池赔率）
  - `'advanced'`: 高级策略（考虑位置、阶段、对手）
  - `'chen_formula'`: 陈氏公式策略 (新)
  - `'monte_carlo'`: 蒙特卡洛模拟策略 (新)
- `aggression`: 激进度 (0.0-1.0)
  - 0.0-0.3: 保守
  - 0.4-0.6: 平衡
  - 0.7-1.0: 激进

**核心方法**:
```python
def get_action(
    self,
    game_state: GameState,
    valid_actions: List[str],
    required_bet: int
) -> Tuple[str, int]
    """
    决定机器人行动

    参数:
        game_state: 游戏状态对象
        valid_actions: 可用行动列表 ["fold", "check", "call", "raise", "all-in"]
        required_bet: 需要跟注的金额

    返回:
        (action, amount)
        - action: "fold", "check", "call", "raise", "all-in"
        - amount: 下注金额（raise时使用）
    """
```

---

## UI模块

### ui/console_ui.py

**用途**: 控制台界面交互

#### 函数列表

```python
def display_game_state(table: Table, current_player: Player) -> None
    """显示牌桌状态（公共牌、底池、玩家信息）"""

def display_player_hand(player: Player) -> None
    """显示玩家手牌"""

def display_tasks(task_manager: TaskManager) -> None
    """显示任务进度"""

def get_player_action(
    player: Player,
    available_actions: List[str],
    required_bet: int
) -> Tuple[str, int]
    """
    获取玩家行动（交互式）

    返回:
        (action, amount)
    """

def get_character_selection(available_characters: List[Character]) -> Character
    """
    让玩家选择角色

    返回:
        选中的Character对象
    """

def display_round_result(
    winners: List[Player],
    pot: int,
    winning_hand_info: Optional[Dict[str, Any]] = None
) -> None
    """显示回合结果"""

def display_message(message: str) -> None
    """显示游戏消息"""
```

---

## 数据结构定义

### 游戏状态 (GameState)

```python
class GameState:
    # 基本状态
    current_round: int
    current_stage: str  # "preflop", "flop", "turn", "river", "showdown"

    # 牌桌信息
    community_cards: List[Card]
    pot: int
    current_bet: int

    # 玩家信息
    active_players: List[Player]
    players_count: int

    # 任务相关
    active_stands: List[Stand]
    completed_tasks: Dict[str, str]  # {task_id: player_name}
```

### 替身奖励检查点

**game.py中的实现位置**:

1. **Star Platinum (白金之星) - 禁止加注**
   - 位置: `_run_betting_round()` 开始
   - 检查: `player.stand.stand_id == 'star_platinum'`
   - 效果: 设置`disable_raise = True`

2. **The World (世界) - 额外下注轮次**
   - 位置: `_run_betting_round()` 结束
   - 检查: `player.stand.stand_id == 'the_world'`
   - 效果: 递归调用`_run_betting_round()`

3. **Made in Heaven (天堂制造) - 更换底牌**
   - 位置: `_showdown()` 开始
   - 检查: `player.stand.stand_id == 'made_in_heaven'`
   - 效果: 从牌堆顶抽取新牌替换1-2张底牌

---

## 模块导入最佳实践

### 推荐的导入方式

```python
# main.py 或其他入口文件

# 1. 数据加载 (使用JSON loader)
from data.json_loader import load_all_game_data

# 2. 核心游戏组件
from pokergame.game import Game
from pokergame.player import Player
from pokergame.human_player import HumanPlayer
from pokergame.card import Card, Suit, Rank
from pokergame.evaluator import Evaluator

# 3. JoJo特性 (从包级别导入)
from jojo_features import (
    Character,
    Stand, StandReward,
    TaskDefinition, TaskManager,
    Skill, TriggerPoint,
    GameState
)

# 4. AI玩家
from robot.robot_player import RobotPlayer

# 5. UI组件
from ui.console_ui import (
    display_game_state,
    display_player_hand,
    get_player_action,
    get_character_selection
)
```

### 避免的导入方式

❌ **不推荐**:
```python
# 使用旧的文本加载器
from jojo_features import load_stands_from_file  # 已弃用

# 从内部模块直接导入
from jojo_features.stand import Stand  # 应该从包级别导入
```

✅ **推荐**:
```python
# 使用新的JSON加载器
from data.json_loader import load_all_game_data

# 从包级别导入
from jojo_features import Stand
```

---

## 常见调用模式

### 1. 初始化游戏

```python
from data.json_loader import load_all_game_data
from pokergame.game import Game

# 加载数据
data = load_all_game_data()
characters = data['characters']
stands = data['stands']

# 创建游戏
game = Game(
    player_names=['Alice', 'Bob', 'Charlie'],
    initial_chips=1000,
    small_blind=10,
    big_blind=20,
    max_rounds=20,
    characters=characters,
    stands=stands
)
```

### 2. 创建玩家

```python
from pokergame.human_player import HumanPlayer
from robot.robot_player import RobotPlayer

# 人类玩家
human = HumanPlayer("Alice", chips=1000, position=0)

# AI玩家
robot_basic = RobotPlayer("Bob", chips=1000, strategy='basic', aggression=0.5, position=1)
robot_advanced = RobotPlayer("Charlie", chips=1000, strategy='advanced', aggression=0.7, position=2)
```

### 3. 分配角色和替身

```python
# 分配角色
character_assignments = {
    'Alice': '空条承太郎',
    'Bob': '迪奥',
    'Charlie': '乔瑟夫乔斯达'
}
game.assign_characters(character_assignments)

# 初始化替身任务
game.task_manager.initialize_tasks(stands, num_tasks=3)
```

### 4. 检查任务完成

```python
# 在游戏循环中
completion_info = game.task_manager.check_task_completion(game.table.players)
if completion_info:
    task = completion_info['task']
    player = completion_info['player']

    # 分配替身
    stand = next(s for s in game.stands if s.task.task_id == task.task_id)
    stand.assign_to_player(player)

    # 锁定其他玩家
    game.task_manager.complete_task(task.task_id, player, game.table.players)
```

### 5. 使用替身奖励

```python
# 在适当的游戏阶段
for player in active_players:
    if player.stand and player.stand.stand_id == 'the_world':
        if player.stand.can_use_reward(player):
            # 询问玩家
            choice = input("是否使用替身奖励？(y/n): ")
            if choice == 'y':
                player.stand.use_reward(player)
                # 执行奖励效果
                # ...
```

---

## 版本历史

- **v2.0** (2025-11-14)
  - 新增JSON数据加载系统
  - 重构任务追踪到Player类
  - 实现替身奖励系统
  - 新增完整的API文档

- **v1.0** (2025-11-13)
  - 初始项目结构
  - 基础扑克引擎
  - JoJo特性系统

---

## 联系与贡献

如发现API文档中的错误或需要补充，请在项目中提出issue或直接修改此文档。
