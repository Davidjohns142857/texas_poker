# 德州扑克JoJo主题游戏 - 项目结构文档

## 📁 核心代码文件

### 主游戏逻辑 (`pokergame/`)

#### 核心文件：
- **`pokergame/game.py`** - 主游戏控制器
  - 管理游戏流程（发牌、下注轮次、摊牌）
  - 触发技能系统（`_trigger_skills()`）
  - 追踪筹码创造/销毁（`total_chips_created`, `total_chips_destroyed`）
  - 处理盲注、命运牌、替身任务

- **`pokergame/table.py`** - 牌桌管理
  - 管理玩家座位和轮次
  - 处理盲注收取（`post_blinds()`）
  - 收集下注到底池（`collect_bets()`）
  - 管理底池和当前下注

- **`pokergame/player.py`** - 玩家类
  - 玩家属性（筹码、手牌、状态）
  - 下注操作（`call()`, `raise_bet()`, `fold()`, `all_in()`）
  - 技能使用（`use_skill()`, `can_use_skill()`）

- **`pokergame/card.py`** - 扑克牌定义
  - `Card` 类：花色（Suit）和点数（Rank）
  - 枚举类型定义

- **`pokergame/deck.py`** - 牌组管理
  - 洗牌、发牌功能

- **`pokergame/hand.py`** - 手牌管理
  - 玩家手牌容器

- **`pokergame/evaluator.py`** - 牌型评估器
  - 评估德州扑克牌型强度
  - 比较多个玩家的牌型

- **`pokergame/simple_evaluator.py`** - 简化评估器
  - 简化版牌型评估

- **`pokergame/human_player.py`** - 人类玩家类
  - 继承自 Player，添加交互功能

### JoJo主题功能 (`jojo_features/`)

#### 核心文件：
- **`jojo_features/skill.py`** ⭐ 技能系统核心
  - `Skill` 抽象基类
  - `TriggerPoint` 枚举：定义技能触发时机
  - 具体技能类：
    - `OraOraSkill` - 空条承太郎：每张牌翻开获得5筹码
    - `MudaSkill` - 迪奥：玩家弃牌获得5筹码，摊牌失去10筹码
    - `RunAwaySkill` - 乔瑟夫：弃牌时收回已押注筹码的一半
    - `GoldExperienceSkill` - 乔鲁诺：支付20筹码提升底牌点数
    - `KingCrimsonSkill` - 迪亚波罗：改变底牌花色
  - `create_skill(skill_name)` 工厂函数

- **`jojo_features/character.py`** - 角色系统
  - `Character` 类：角色名、命运牌、技能
  - `load_characters_from_file()` 加载角色数据

- **`jojo_features/stand.py`** - 替身系统
  - `Stand` 类：替身名、任务、奖励
  - `load_stands_from_file()` 加载替身数据

- **`jojo_features/destiny.py`** - 命运牌系统
  - `trigger_destiny_card()` 触发命运牌效果
  - 效果类型：立即弃牌、获得筹码、查看底牌、结束回合、永久大盲注

- **`jojo_features/task.py`** - 替身任务系统
  - `Task` 类：任务追踪和完成判定

- **`jojo_features/game_state.py`** - 游戏状态
  - `GameState` 类：封装游戏状态供技能使用

### 机器人玩家 (`robot/`)

- **`robot/robot_player.py`** - AI机器人玩家
  - 基于OpenAI API的智能决策
  - 继承自 Player 类

### 用户界面 (`ui/`)

- **`ui/console_ui.py`** - 控制台UI
  - 游戏显示和交互界面

### 数据加载 (`data/`)

- **`data/loader.py`** - 数据加载器
  - `load_characters()` - 加载角色数据
  - `load_stands()` - 加载替身数据
  - 支持 UTF-8 和 GBK 编码

- **`data/models.py`** - 数据模型
  - `CharacterData` - 角色数据结构
  - `StandData` - 替身数据结构

---

## 🎮 入口文件

### 游戏启动：
- **`run_game.py`** ⭐ 主游戏入口
  - 启动完整的JoJo主题德州扑克游戏
  - 使用方法：`python run_game.py`

- **`main.py`** - 备用游戏入口

### 测试文件：
- **`test_chip_flow.py`** ⭐ 筹码流动测试
  - 详细追踪筹码创造/销毁
  - 验证JoJo特色规则
  - 输出日志：`chip_flow_test.log`
  - 使用方法：`python test_chip_flow.py`

---

## 📊 数据文件

### 当前格式（CSV - 有编码问题）：
- **`character.csv`** - 角色数据（中文乱码）
- **`STAND.csv`** - 替身数据（中文乱码）

### 建议迁移到JSON格式（见下文优化方案）

---

## 📖 文档文件

### 核心文档（保留）：
- **`JOJO_RULES.md`** ⭐ JoJo特色规则说明
  - 筹码创造机制
  - 角色技能详解
  - 命运牌系统
  - 策略建议

- **`HOW_TO_PLAY.md`** ⭐ 游戏使用指南
  - 交互模式说明
  - 测试模式说明

- **`README.md`** - 项目简介

- **`PROJECT_STRUCTURE.md`** ⭐ 本文件
  - 项目结构说明
  - 开发工作流程

### 技术文档（保留）：
- **`DESIGN.md`** - 设计文档
- **`workflow.md`** - 工作流程
- **`changelogs.md`** - 更新日志

### 开发提示文档（`prompt/`）（保留）：
- 用于指导AI开发的提示文档
- 包含各模块的实现指南

### 可删除的文档：
- **`CHIP_ANALYSIS.md`** - 临时分析文档（已合并到JOJO_RULES.md）
- **`CHIP_FIX_SUMMARY.md`** - 临时修复记录（已合并到changelogs.md）
- **`CLAUDE.md`** - 旧版AI指南（已被PROJECT_STRUCTURE.md替代）
- **`deck.md`** - 重复的牌组说明（已在DESIGN.md中）

---

## 🧪 测试日志文件（可定期清理）

当前存在的日志：
- `chip_flow_test.log` - 最新测试日志
- `chip_flow_test_final.log` - 旧日志
- `chip_flow_test_fixed.log` - 旧日志
- `chip_flow_test_success.log` - 旧日志

**建议**：只保留最新的 `chip_flow_test.log`，其他可删除

---

## 🗑️ 可删除的文件/目录

### Python缓存（自动生成）：
```
pokergame/__pycache__/
jojo_features/__pycache__/
data/__pycache__/
ui/__pycache__/
robot/__pycache__/
```

### IDE配置（用户特定）：
```
.DS_Store
.cursor/
.claude/
```

### 旧测试文件（功能已整合）：
- `test_data_loader.py` - 已由主测试覆盖
- `test_game.py` - 基础测试，已被完整测试覆盖
- `test_jojo_fix.py` - 临时修复测试
- `test_pokergame_basics.py` - 基础测试

### 敏感文件（不应提交到版本控制）：
- `apikey.txt` - OpenAI API密钥

---

## 🚀 开发工作流程指南

### 1. 添加新角色

#### 步骤：
1. **在数据文件中添加角色**
   - 编辑 `characters.json`（迁移后）或 `character.csv`（当前）
   - 格式：`角色名 | 命运牌 | 技能名 | 技能描述 | 命运效果`

2. **创建技能类**（如果是新技能）
   - 在 `jojo_features/skill.py` 中创建新的技能类
   - 继承自 `Skill` 抽象基类
   - 实现 `can_activate()` 和 `activate()` 方法
   - 在 `activate()` 中：
     - 如果创造筹码：`result["chips_created"] = amount`
     - 如果销毁筹码：`result["chips_destroyed"] = amount`

3. **注册技能**
   - 在 `create_skill()` 函数的 `skill_map` 中添加映射

4. **测试**
   - 运行 `python test_chip_flow.py` 验证筹码流动
   - 运行 `python run_game.py` 进行完整游戏测试

#### 示例：
```python
# 在 jojo_features/skill.py 中添加新技能

class NewSkill(Skill):
    """新技能描述"""

    def __init__(self):
        super().__init__(
            name="技能名",
            description="技能描述",
            trigger_point=TriggerPoint.AFTER_FLOP,  # 选择合适的触发时机
            max_uses_per_round=1
        )

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        # 判断是否可以激活
        return super().can_activate(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        result = super().activate(game_state, player)

        # 实现技能效果
        if creates_chips:
            amount = 10
            player.chips += amount
            result["chips_created"] = amount  # 标记创造了筹码

        result["message"] = f"{player.name}使用了技能「{self.name}」！"
        return result

# 在 create_skill() 函数中注册
skill_map = {
    # ... 现有技能 ...
    "技能名": NewSkill,
}
```

### 2. 添加新替身

#### 步骤：
1. **在数据文件中添加替身**
   - 编辑 `stands.json`（迁移后）或 `STAND.csv`（当前）
   - 格式：`替身名 | 任务描述 | 奖励描述`

2. **实现任务逻辑**（如需要）
   - 在 `jojo_features/task.py` 中扩展 `Task` 类
   - 添加新的任务追踪和完成判定

3. **实现奖励效果**（如需要）
   - 在 `pokergame/game.py` 中的任务完成处理中添加奖励逻辑

### 3. 修改游戏规则

#### 盲注规则：
- 修改 `pokergame/table.py` 中的 `post_blinds()` 方法

#### 下注规则：
- 修改 `pokergame/player.py` 中的下注方法

#### 牌型评估：
- 修改 `pokergame/evaluator.py`

#### 技能触发时机：
- 在 `jojo_features/skill.py` 中的 `TriggerPoint` 枚举添加新时机
- 在 `pokergame/game.py` 的 `play_round()` 方法中添加触发调用

### 4. 添加新的命运牌效果

#### 步骤：
1. 在角色数据中定义命运牌效果格式
2. 在 `jojo_features/destiny.py` 中的 `trigger_destiny_card()` 函数添加新效果类型
3. 实现效果逻辑

#### 现有效果类型：
- `immediate_fold` - 立即弃牌
- `gain_chips` - 获得筹码（参数：数量）
- `peek_card` - 查看底牌
- `end_round` - 结束回合
- `permanent_big_blind` - 永久大盲注

### 5. 调试和测试

#### 筹码流动测试：
```bash
python test_chip_flow.py
```
查看 `chip_flow_test.log` 了解详细的筹码变化

#### 完整游戏测试：
```bash
python run_game.py
```

#### 单元测试：
```bash
python test_jojo_features.py  # JoJo功能测试
python test_complete_game.py   # 完整游戏测试
```

---

## 🔧 文件架构优化方案

### 问题：CSV文件中文乱码

**原因**：CSV文件使用了非UTF-8编码，导致中文显示为乱码

**解决方案**：迁移到JSON格式

### 建议的新数据格式：

#### `characters.json`：
```json
{
  "characters": [
    {
      "name": "空条承太郎",
      "fate_card": "梅花A",
      "skill": {
        "name": "欧拉！",
        "description": "每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。",
        "trigger_point": "AFTER_CARD_REVEALED"
      },
      "fate_effect": {
        "type": "gain_chips",
        "amount": 100
      }
    }
  ]
}
```

#### `stands.json`：
```json
{
  "stands": [
    {
      "name": "白金之星",
      "task": "连续赢得30次回合",
      "reward": "连续赢得一局胜注筹码后，可以选择再赢一局（胜注筹码，每局增加一次）"
    }
  ]
}
```

### 迁移步骤：
1. 创建 `convert_data_to_json.py` 脚本转换现有CSV数据
2. 修改 `data/loader.py` 添加JSON加载支持
3. 更新 `jojo_features/character.py` 和 `jojo_features/stand.py` 使用JSON加载
4. 测试验证
5. 删除旧的CSV文件

---

## 📝 给未来AI开发者的指示

### 快速上手清单：

1. **阅读核心文档**：
   - `JOJO_RULES.md` - 了解游戏特色规则
   - `PROJECT_STRUCTURE.md`（本文件）- 了解项目结构
   - `HOW_TO_PLAY.md` - 了解如何运行游戏

2. **理解核心概念**：
   - **JoJo特色规则**：技能可以创造/销毁筹码（筹码不守恒）
   - **技能系统**：基于 `TriggerPoint` 的自动触发机制
   - **筹码追踪**：`chips_created` 和 `chips_destroyed` 标记

3. **关键代码位置**：
   - 游戏主循环：`pokergame/game.py` 的 `play_round()`
   - 技能触发：`pokergame/game.py` 的 `_trigger_skills()`
   - 技能实现：`jojo_features/skill.py`
   - 筹码管理：`pokergame/table.py` 的 `collect_bets()`

4. **测试验证**：
   - 任何修改后都运行 `python test_chip_flow.py`
   - 检查日志确保筹码计算正确

5. **常见任务参考**：
   - 添加新角色：见上文"开发工作流程指南"第1节
   - 添加新技能：见上文示例代码
   - 修改游戏规则：见上文"开发工作流程指南"第3节

### 注意事项：

⚠️ **筹码创造是特色，不是Bug！**
- 不要"修复"技能创造筹码的行为
- 总筹码数随着游戏进行增加是正常的
- 测试时检查 `chips_created` 和 `chips_destroyed` 的和

⚠️ **不要修改CSV文件编码**
- 优先迁移到JSON格式
- 如果必须使用CSV，在 `data/loader.py` 中处理编码

⚠️ **保持技能系统的一致性**
- 所有创造筹码的技能必须标记 `chips_created`
- 所有销毁筹码的技能必须标记 `chips_destroyed`
- 技能效果返回的 `result` 字典必须包含 `success` 和 `message`

---

## 📦 依赖项

见 `README.md` 或运行：
```bash
pip install openai  # 用于机器人玩家
```

---

## 🎯 待办事项（Future Work）

1. ✅ 修复乔瑟夫的逃跑技能
2. ⏳ 将CSV数据迁移到JSON
3. ⏳ 清理重复的测试和文档文件
4. ⏳ 添加更多角色和技能
5. ⏳ 实现完整的替身任务系统
6. ⏳ 添加图形界面（GUI）
7. ⏳ 优化机器人玩家AI决策

---

## 📞 支持

如有问题或建议，请参考：
- 游戏规则：`JOJO_RULES.md`
- 使用指南：`HOW_TO_PLAY.md`
- 设计文档：`DESIGN.md`

---

**最后更新**：2025-10-17
**维护者**：JoJo德州扑克开发团队
