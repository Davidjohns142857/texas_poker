# 数据维护指南 (Data Maintenance Guide)

## 概述

本文档定义了 JoJo 德州扑克游戏的数据维护规范，包括角色、替身任务和奖励系统的管理。

---

## 📂 数据文件结构

### 主要数据文件

```
data/
├── characters.json  # 角色数据（推荐使用）
├── stands.json      # 替身任务和奖励数据（推荐使用）
├── character.txt    # 旧格式（保留用于向后兼容）
└── STAND.txt        # 旧格式（保留用于向后兼容）
```

**推荐使用 JSON 格式**，因为：
- ✅ 结构清晰，易于维护
- ✅ 支持嵌套数据和复杂逻辑
- ✅ 包含技术描述和显示描述分离
- ✅ 便于版本控制和更新

---

## 🎭 角色数据维护 (characters.json)

### 文件结构

```json
{
  "version": "1.0",
  "description": "JoJo characters data for Texas Hold'em poker game",
  "characters": [
    {
      "id": "角色英文ID",
      "name": "角色中文名称",
      "skill": {
        "name": "技能中文名称",
        "description": "技术描述（英文，用于开发agent理解）",
        "display_description": "显示描述（中文，游戏中显示）",
        "trigger_points": ["触发点列表"],
        "effect_type": "效果类型",
        "effect_params": {}
      },
      "fate_card": {
        "suit": "花色（SPADES/HEARTS/DIAMONDS/CLUBS）",
        "rank": "点数（ACE/TWO/.../KING）",
        "display": "中文显示"
      },
      "fate_effect": {
        "type": "效果类型",
        "description": "技术描述（英文）",
        "display_description": "显示描述（中文）",
        "effect_params": {}
      }
    }
  ]
}
```

### 字段说明

#### 基础字段
- **id**: 角色唯一标识符（英文小写，用下划线分隔）
- **name**: 角色中文名称（用于游戏显示）

#### skill（技能）字段
- **name**: 技能中文名称
- **description**: 技术描述，用于 Agent 理解如何实现该技能
  - 格式：英文，包含实现逻辑说明
  - 示例：`"Triggers when any card is revealed. Gains 5 chips per card."`
- **display_description**: 中文显示描述，给玩家看的
- **trigger_points**: 技能触发点列表
  - 可用值：`ROUND_START`, `BEFORE_FLOP`, `AFTER_FLOP`, `AFTER_TURN`, `AFTER_RIVER`, `BEFORE_BETTING`, `AFTER_BETTING`, `SHOWDOWN`, `PLAYER_FOLD`, `PLAYER_ALL_IN` 等
- **effect_type**: 效果类型（如 `chip_gain`, `conditional_chip_change`, `special_fold` 等）
- **effect_params**: 效果参数（如筹码数量、条件等）

#### fate_card（命运牌）字段
- **suit**: 花色，必须是以下之一：
  - `SPADES` (黑桃)
  - `HEARTS` (红桃)
  - `DIAMONDS` (方片)
  - `CLUBS` (梅花)
  - 多个花色用 `|` 分隔，如 `"SPADES|HEARTS"`
- **rank**: 点数，必须是以下之一：
  - `ACE`, `TWO`, `THREE`, ..., `TEN`, `JACK`, `QUEEN`, `KING`
- **display**: 中文显示（如 "黑桃A"）

#### fate_effect（命运牌效果）字段
- **type**: 效果类型，可用值：
  - `immediate_fold` - 立即弃牌
  - `gain_chips` - 获得筹码
  - `peek_card` - 偷看牌
  - `end_round` - 结束回合
  - `permanent_big_blind` - 永久大盲注
- **description**: 技术描述（英文），用于实现
- **display_description**: 中文显示描述
- **effect_params**: 效果参数（如 `{"chips": 100}`）

---

## 🎯 替身任务数据维护 (stands.json)

### 文件结构

```json
{
  "version": "1.0",
  "description": "JoJo Stand tasks and rewards",
  "stands": [
    {
      "id": "替身英文ID",
      "name": "替身中文名称",
      "task": {
        "type": "任务类型",
        "description": "技术描述（英文）",
        "display_description": "显示描述（中文）",
        "target": 目标数值,
        "tracked_events": ["追踪事件列表"],
        "scope": "any_player",
        "conditions": []
      },
      "reward": {
        "type": "奖励类型",
        "description": "技术描述（英文，用于实现）",
        "display_description": "显示描述（中文）",
        "max_uses_per_round": 1,
        "activation_point": "激活时机",
        "implementation_location": "实现位置说明",
        "effect_params": {}
      }
    }
  ]
}
```

### 字段说明

#### task（任务）字段
- **type**: 任务类型
  - `chip_gain_count` - 筹码获得次数统计
  - `fold_count` - 弃牌次数统计
  - `chip_gain_count_conditional` - 带条件的筹码获得次数
  - 其他自定义类型
- **description**: 技术描述，说明如何追踪任务进度
- **display_description**: 中文显示（如 "任意玩家获得30次筹码"）
- **target**: 目标数值（完成任务需要达到的值）
- **tracked_events**: 追踪的事件列表
  - `player_win` - 玩家获胜
  - `skill_chip_gain` - 技能获得筹码
  - `fate_card_chip_gain` - 命运牌获得筹码
  - `player_fold` - 玩家弃牌
- **scope**: 任务范围（`any_player` 表示任意玩家的行为都计入）
- **conditions**: 额外条件列表
  - 示例：`[{"type": "task_not_completed", "task_id": "the_world"}]`

#### reward（奖励）字段
- **type**: 奖励类型
  - `extra_betting_round` - 额外下注轮次
  - `disable_raise` - 禁止加注
  - `replace_hole_cards` - 替换底牌
- **description**: 技术实现描述（英文，详细说明如何在代码中实现）
- **display_description**: 中文显示
- **max_uses_per_round**: 每轮最大使用次数（通常为 1）
- **activation_point**: 激活时机
  - `after_betting_round` - 下注轮次后
  - `before_betting_round` - 下注轮次前
  - `before_showdown` - 摊牌前
- **implementation_location**: 实现位置（指明在哪个文件的哪个方法中实现）
- **effect_params**: 效果参数

---

## 🔧 任务追踪系统说明

### 设计原则

1. **任务进度存储在 Player 对象中**
   - 每个玩家独立追踪任务进度
   - 变量与筹码数量同步，在每个小操作后更新

2. **TaskManager 只负责检查和协调**
   - 不存储进度，只检查所有玩家的进度
   - 发现完成时锁定其他玩家的该任务

3. **GameState 只在关键时刻更新**
   - 游戏初始化（抽取任务）
   - 任务完成（锁定任务）

### Player 类中的任务追踪变量

```python
class Player:
    def __init__(self, ...):
        # 任务追踪变量
        self.task_chip_gain_count = 0  # 筹码获得次数
        self.task_fold_count = 0       # 弃牌次数
        self.task_locks = {}           # 任务锁定状态
        self.reward_uses_this_round = {}  # 奖励使用记录
```

### 更新时机

#### task_chip_gain_count 更新
在以下情况调用 `player._increment_task_chip_gain_count()`:
1. `player.receive_award(amount)` - 获得底池奖金
2. 技能获得筹码时（在技能代码中）
3. 命运牌获得筹码时（在命运牌代码中）

#### task_fold_count 更新
在 `player.fold()` 方法中自动更新

#### 任务锁定
当有玩家完成任务时：
```python
task_manager.complete_task(task_id, winner_player, all_players)
```
会自动锁定其他玩家的该任务进度

---

## 📝 添加新角色的步骤

### 1. 编辑 characters.json

在 `characters` 数组中添加新角色：

```json
{
  "id": "new_character",
  "name": "新角色名称",
  "skill": {
    "name": "技能名称",
    "description": "When X happens, do Y. Implementation: ...",
    "display_description": "当X发生时，执行Y",
    "trigger_points": ["AFTER_FLOP"],
    "effect_type": "chip_gain",
    "effect_params": {"chips": 10}
  },
  "fate_card": {
    "suit": "SPADES",
    "rank": "KING",
    "display": "黑桃K"
  },
  "fate_effect": {
    "type": "gain_chips",
    "description": "Player gains 50 chips",
    "display_description": "获得50枚筹码",
    "effect_params": {"chips": 50}
  }
}
```

### 2. 实现技能逻辑（如果需要新的效果类型）

在 `jojo_features/skill.py` 中添加新的技能类：

```python
class NewSkill(Skill):
    def __init__(self):
        self.trigger_point = TriggerPoint.AFTER_FLOP
        # 从 JSON 读取的参数
        self.chips = 10

    def can_activate(self, game_state, player):
        return player.is_active

    def activate(self, game_state, player):
        player.chips += self.chips
        player._increment_task_chip_gain_count()  # 更新任务进度
        return {
            "success": True,
            "message": f"{player.name} 通过技能获得 {self.chips} 筹码"
        }
```

### 3. 注册技能

在 `skill.py` 的 `create_skill()` 函数中注册：

```python
def create_skill(skill_name: str, skill_data: dict = None):
    if skill_name == "NewSkill":
        return NewSkill()
    # ...
```

---

## 📝 添加新替身的步骤

### 1. 编辑 stands.json

```json
{
  "id": "new_stand",
  "name": "新替身",
  "task": {
    "type": "chip_gain_count",
    "description": "Track player chip gains...",
    "display_description": "获得X次筹码",
    "target": 50,
    "tracked_events": ["player_win", "skill_chip_gain"],
    "scope": "any_player"
  },
  "reward": {
    "type": "new_reward_type",
    "description": "Implementation: Add logic in game.py:method_name()...",
    "display_description": "可以做某事",
    "max_uses_per_round": 1,
    "activation_point": "after_betting_round",
    "implementation_location": "game.py:_run_betting_round()",
    "effect_params": {}
  }
}
```

### 2. 实现奖励逻辑

根据 `implementation_location` 在相应位置添加代码。

示例（额外下注轮次）：

```python
# 在 game.py:_run_betting_round() 末尾
def _run_betting_round(self):
    # ... 现有代码 ...

    # 检查是否有玩家拥有"额外下注轮次"奖励
    for player in active_players:
        if player.stand and player.stand.reward.reward_type == 'extra_betting_round':
            if player.can_use_reward('extra_betting_round'):
                # 询问玩家是否使用
                use_reward = self._ask_player_use_reward(player, "额外下注轮次")
                if use_reward:
                    player.use_reward('extra_betting_round')
                    print(f"{player.name} 使用替身【{player.stand.name}】奖励：进行额外下注轮次")
                    # 递归调用，进行额外下注
                    return self._run_betting_round()

    return active_players
```

---

## 🎮 替身奖励实现位置

### 1. 世界 (The World) - 额外下注轮次

**文件**: `pokergame/game.py`
**方法**: `_run_betting_round()`
**位置**: 方法末尾，返回前
**实现**:
```python
# 在 _run_betting_round() 返回前
for player in active_players:
    if (player.stand and
        player.stand.reward.reward_type == 'extra_betting_round' and
        player.can_use_reward('extra_betting_round')):
        # 询问玩家是否使用奖励
        # ...
```

### 2. 白金之星 (Star Platinum) - 禁止加注

**文件**: `pokergame/game.py`
**方法**: `_run_betting_round()`
**位置**: 方法开始，收集玩家行动前
**实现**:
```python
def _run_betting_round(self):
    # 检查是否有玩家要使用"禁止加注"奖励
    disable_raise = False
    for player in self.table.players:
        if (player.stand and
            player.stand.reward.reward_type == 'disable_raise' and
            player.can_use_reward('disable_raise')):
            # 询问是否使用
            # if yes: disable_raise = True
            # ...

    # 在获取玩家行动时
    valid_actions = ['fold', 'call']
    if not disable_raise:
        valid_actions.append('raise')
```

### 3. 天堂制造 (Made in Heaven) - 替换底牌

**文件**: `pokergame/game.py`
**方法**: `_showdown()`
**位置**: 方法开始，评估手牌前
**实现**:
```python
def _showdown(self):
    # 允许拥有"替换底牌"奖励的玩家替换手牌
    for player in active_players:
        if (player.stand and
            player.stand.reward.reward_type == 'replace_hole_cards' and
            player.can_use_reward('replace_hole_cards')):
            # 询问是否使用，选择替换哪些牌
            # 从牌堆顶抽新牌替换
            # ...
```

---

## ⚠️ 重要维护原则

### DO's ✅
1. 所有中文内容使用 `display_description` 字段
2. 所有技术说明使用 `description` 字段（英文）
3. 新增角色/替身时保持JSON格式一致性
4. 任务进度更新在 Player 类方法中同步进行
5. 替身奖励使用 `player.can_use_reward()` 和 `player.use_reward()` 管理

### DON'Ts ❌
1. 不要在 GameState 中存储任务进度
2. 不要在 TaskManager 中实现具体的进度追踪逻辑
3. 不要忘记在技能/命运牌获得筹码时调用 `_increment_task_chip_gain_count()`
4. 不要直接修改 `player.reward_uses_this_round`，使用提供的方法

---

## 🧪 测试新角色/替身

### 1. 数据加载测试

```bash
cd data
python json_loader.py
```

应该看到新角色/替身被成功加载。

### 2. 游戏中测试

```bash
python main.py
```

选择新角色，触发其技能和命运牌，验证效果。

### 3. 任务完成测试

确保任务进度正确累积，完成时能获得替身。

---

## 📞 技术支持

如有问题，请查看：
- `docs/DEVELOPMENT.md` - 开发文档
- `CLAUDE.md` - Claude 开发指南
- `tests/` - 测试代码示例

---

**最后更新**: 2025-11-13
