# Prompt 7: 实现具体角色技能并集成到游戏流程

**目标:** 根据 `character.csv` 中的描述，实现具体的角色技能，并将其集成到游戏的核心逻辑中。

**任务:**

1.  **实现具体 Skill 类:** 在 `jojo_features/skill.py` 文件中，为 `character.csv` 中定义的每个（或部分代表性的）技能创建一个具体的类，继承自 `Skill` 基类/接口。
    *   **示例:** 如果有一个技能叫 "透视 (See Through)"，可以创建一个 `SeeThroughSkill(Skill)` 类。
    *   在每个具体技能类中，实现 `can_activate` 和 `activate` 方法。
        *   `can_activate`: 定义技能的发动条件（例如，可能需要特定游戏阶段、玩家状态、筹码数量等）。需要访问 `game_state` (可能是 `Game` 对象或其简化表示) 和 `player` 对象来获取所需信息。
        *   `activate`: 实现技能的具体效果。这可能涉及修改玩家手牌、查看其他玩家手牌（需要小心处理信息暴露）、修改底池、改变下注规则等。需要能够修改 `game_state` 和 `player` 的状态。
    *   **获取技能实例:** 需要一种机制将加载的 `CharacterData` 与对应的具体 `Skill` 类实例关联起来（例如，在加载数据后或选择角色时创建技能实例）。
2.  **修改 Player 类:** 在 `pokergame/player.py` 中。
    *   添加 `character: Character` 和 `skill: Skill` 属性（从 `jojo_features` 导入相应类）。这些属性在玩家选择角色时被赋值。
    *   可能需要添加 `activate_skill()` 方法，该方法会调用 `self.skill.activate()` 并处理相关逻辑。
3.  **修改 Game 类:** 在 `pokergame/game.py` 中。
    *   在游戏流程的关键节点（例如，玩家行动前、下注轮开始/结束时、发牌后等），增加检查点，允许玩家发动技能。
    *   **修改 `run_betting_round` 或 `get_action` 相关逻辑:** 在轮到玩家行动时，除了标准的扑克动作（fold, check, call, raise）外，还需要检查玩家是否可以并选择发动技能 (`player.skill.can_activate(...)`)。
    *   如果玩家发动技能，需要调用 `player.skill.activate(...)` 并相应地更新游戏状态。
    *   确保技能的发动和效果被正确处理，并与其他游戏逻辑（如下注、结算）协调。

**依赖:**

*   具体 Skill 类需要导入 `Skill` 基类、`pokergame.game.Game` (或状态表示)、`pokergame.player.Player`。
*   `Player` 类需要导入 `jojo_features.character.Character`, `jojo_features.skill.Skill`。
*   `Game` 类需要与 `Player` 对象及其 `skill` 属性交互。
*   需要参考 `data/character.csv` 的内容来确定要实现的技能及其效果。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   技能实现应尽可能模块化，易于添加新技能。
*   技能效果需要仔细设计，确保不会破坏游戏平衡或引入逻辑漏洞。
*   考虑技能发动的时机和频率限制（例如，每轮一次、整局一次等）。
*   集成点需要明确，确保技能在正确的时机被检查和触发。 