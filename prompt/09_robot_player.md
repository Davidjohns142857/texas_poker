# Prompt 9: 实现基础机器人玩家

**目标:** 创建一个简单的机器人玩家类，使其能够参与游戏并做出基本的决策。

**任务:**

1.  **创建目录结构:** 创建 `robot/` 目录（如果尚不存在）。
2.  **创建 RobotPlayer 类:** 在 `robot/` 目录下创建 `bot.py` 文件。
    *   定义 `RobotPlayer` 类，继承自 `pokergame.player.Player`。
    *   **重写 `get_action` 方法:** 这是机器人决策的核心。该方法接收当前需要跟注的金额 (`required_bet`) 以及游戏状态信息 (可能需要传递 `Game` 对象或相关的 `Table` 状态) 作为参数。
    *   **实现基础决策逻辑:**
        *   **简单随机策略:** 例如，随机选择 Fold, Check/Call, Bet/Raise 中的一个有效动作。
        *   **基于规则的简单策略:**
            *   评估自己的手牌（可能需要简化版的评估，例如只看起手牌或结合公共牌后的简单牌力）。
            *   根据牌力、位置、当前下注情况等因素，制定一些简单的规则来决定行动。
            *   例如：起手牌好（AA, KK, QQ, AKs 等）倾向于 Raise；牌差则 Fold；Flop 击中强牌则 Bet/Raise；没击中则 Check/Fold。
            *   需要考虑当前下注额 (`required_bet`) 和自己的筹码量。
    *   **返回行动:** `get_action` 方法应返回一个表示所选行动的元组或对象，例如 `('call', amount)`、`('raise', amount)`、`('fold', 0)`、`('check', 0)`。返回的行动需要是当前游戏状态下合法的。
    *   **（可选）考虑 JoJo 特色:** 让机器人能够简单地理解并（可能随机地或基于简单规则地）使用其 `Skill`（如果角色有技能）。
3.  **创建 `__init__.py`:** 在 `robot/` 目录下创建 `__init__.py` 文件。

**依赖:**

*   `RobotPlayer` 类需要导入并继承 `pokergame.player.Player`。
*   可能需要导入 `pokergame.game.Game` 或 `pokergame.table.Table` 以获取游戏状态信息。
*   可能需要导入 `pokergame.evaluator` 来进行简单的牌力评估。
*   需要导入 `random` 模块（如果使用随机策略）。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串，解释决策逻辑。
*   机器人决策逻辑可以先从非常简单的开始，后续可以迭代改进。
*   确保 `RobotPlayer` 能正确集成到 `Game` 类的玩家列表中。
*   机器人的行动必须是当前合法的扑克行动。 