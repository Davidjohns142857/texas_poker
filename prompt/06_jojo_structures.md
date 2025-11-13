# Prompt 6: 定义 JoJo 特色功能的基础结构

**目标:** 创建用于表示 JoJo 特色功能（角色、技能、替身）的基础类结构。

**任务:**

1.  **创建目录结构:** 创建 `jojo_features/` 目录。
2.  **创建 Character 类:** 在 `jojo_features/` 目录下创建 `character.py` 文件。
    *   定义 `Character` 类。
    *   **属性:**
        *   `name`: 角色名称 (str)。
        *   `skill_name`: 技能名称 (str)。
        *   `skill_description`: 技能描述 (str)。
        *   `destiny_card_repr`: 命运牌的字符串表示 (str, 例如 "♠A")。
        *   `destiny_card_effect`: 命运牌效果描述 (str)。
        *   (考虑添加) `destiny_card`: 对应的 `Card` 对象 (需要从 `pokergame.card` 导入并进行转换)。
    *   **方法:**
        *   `from_data(data: CharacterData)`: 类方法或构造函数辅助方法，用于从 `data.models.CharacterData` 对象创建 `Character` 实例。
3.  **创建 Skill 基类/接口:** 在 `jojo_features/` 目录下创建 `skill.py` 文件。
    *   定义一个抽象基类 (ABC) 或协议 (Protocol) `Skill`。
    *   **属性:**
        *   `name`: 技能名称。
        *   `description`: 技能描述。
    *   **方法:**
        *   `can_activate(game_state, player)`: (抽象方法) 判断在当前游戏状态下，该玩家是否可以发动此技能。返回 bool。
        *   `activate(game_state, player)`: (抽象方法) 执行技能效果，修改游戏状态或玩家属性。
        *   (可以考虑添加) `trigger_point`: 技能触发的时机（例如：回合开始时、下注前、发牌后等）。
4.  **创建 Stand 类:** 在 `jojo_features/` 目录下创建 `stand.py` 文件。
    *   定义 `Stand` 类。
    *   **属性:**
        *   `name`: 替身名称 (str)。
        *   `task_description`: 任务描述 (str)。
        *   `reward_description`: 奖励能力描述 (str)。
        *   `task_progress`: 当前任务进度 (可能需要更复杂的结构，例如计数器、标志位等，初始为 0 或未完成状态)。
        *   `is_completed`: 任务是否已完成 (bool)。
        *   `owner`: 当前持有该替身的 `Player` 对象 (初始为 None)。
    *   **方法:**
        *   `from_data(data: StandData)`: 类方法或构造函数辅助方法，用于从 `data.models.StandData` 对象创建 `Stand` 实例。
        *   `update_progress(game_event)`: 根据游戏事件更新任务进度。
        *   `check_completion()`: 检查任务是否完成。
        *   `apply_reward(player)`: (可能在 TaskManager 中实现) 将奖励能力赋予玩家。
5.  **创建 `__init__.py`:** 在 `jojo_features/` 目录下创建 `__init__.py` 文件，使其成为一个包。

**依赖:**

*   `Character` 类可能需要导入 `pokergame.card.Card` 和 `data.models.CharacterData`。
*   `Skill` 类可能需要导入 `abc` 或 `typing.Protocol`，以及 `pokergame.game.Game` (或其状态表示) 和 `pokergame.player.Player`。
*   `Stand` 类可能需要导入 `data.models.StandData` 和 `pokergame.player.Player`。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   定义清晰的类接口和属性，为后续的具体实现和集成做准备。
*   暂时不需要实现具体的技能逻辑或任务进度更新逻辑，只需定义好结构。 