# Prompt 8: 实现命运牌和替身任务系统

**目标:** 实现命运牌触发机制和替身任务系统，并将其集成到游戏流程中。

**任务:**

1.  **实现 Destiny Card Manager:** 在 `jojo_features/` 目录下创建 `destiny.py` 文件。
    *   定义 `DestinyCardManager` 类或相关函数。
    *   **功能:**
        *   `check_destiny_cards(revealed_card: Card, active_players: list[Player])`: 当一张新的公共牌或某个玩家的底牌被揭示时（取决于规则设计），调用此方法。
        *   遍历所有仍在局中 (`is_active`) 的玩家 (`active_players`)。
        *   检查揭示的牌 (`revealed_card`) 是否匹配某个玩家的 `character.destiny_card`。
        *   如果匹配，则触发相应的命运牌效果。效果的实现可以委托给 `Character` 类或一个单独的效果处理模块。效果描述存储在 `character.destiny_card_effect` 中，需要将其转化为具体的游戏逻辑（例如：给玩家加筹码、改变下一轮规则等）。
2.  **实现 Task Manager:** 在 `jojo_features/` 目录下创建 `task.py` 文件。
    *   定义 `TaskManager` 类。
    *   **属性:**
        *   `available_stands`: 存储从 `data/STAND.csv` 加载的所有 `Stand` 对象的列表。
        *   `active_stands`: 游戏开始时随机选出的 3 个 `Stand` 对象列表。
    *   **方法:**
        *   `initialize_tasks(all_stands: list[Stand], num_active=3)`: 从所有替身中随机选择指定数量的替身作为本局游戏的活跃任务。
        *   `update_all_tasks(game_event, players: list[Player])`: 在游戏流程中发生特定事件（例如：玩家下注、玩家弃牌、赢得底池、打出特定牌型等）时调用此方法。
            *   将 `game_event` 信息传递给每个 `active_stands` 的 `update_progress` 方法。
            *   `Stand.update_progress` 方法内部实现具体任务的计数或状态更新逻辑（需要参考 `stand.task_description` 来定义何种事件会推进任务）。
        *   `check_task_completion(event_player: Player)`: 在任务进度更新后，检查是否有任务完成 (`stand.check_completion()`)。
            *   如果任务完成，将对应的 `Stand` 分配给触发完成事件的玩家 (`stand.owner = event_player`)。
            *   将奖励能力 (`stand.reward_description`) 应用于该玩家。这可能需要在 `Player` 类中添加一个 `active_rewards` 列表或类似机制来存储和应用奖励效果。
3.  **修改 Player 类:** 在 `pokergame/player.py` 中。
    *   添加 `stand: Stand | None` 属性，初始为 `None`。
    *   添加 `active_rewards: list[str]` 或类似属性来存储通过替身任务获得的奖励效果描述或标识符。
    *   可能需要修改玩家行为或状态计算逻辑，以体现 `active_rewards` 的效果。
4.  **修改 Game 类:** 在 `pokergame/game.py` 中。
    *   **初始化**: 创建 `DestinyCardManager` 和 `TaskManager` 实例。加载 `Stand` 数据并初始化 `TaskManager.active_stands`。
    *   **集成命运牌检查**: 在发公共牌 (`deal_community_cards`) 或其他相关时机（如摊牌展示底牌）后，调用 `destiny_manager.check_destiny_cards()`。
    *   **集成任务更新**: 在游戏流程中可能触发任务进度的点（例如，`run_betting_round` 中玩家完成行动后，`showdown` 后，`award_pot` 后），创建 `game_event` 对象并调用 `task_manager.update_all_tasks()`。
    *   在任务更新后，调用 `task_manager.check_task_completion()`。

**依赖:**

*   `DestinyCardManager` 需要导入 `pokergame.card.Card`, `pokergame.player.Player`, `jojo_features.character.Character`。
*   `TaskManager` 需要导入 `jojo_features.stand.Stand`, `pokergame.player.Player`。
*   `Player` 需要导入 `jojo_features.character.Character`, `jojo_features.skill.Skill`, `jojo_features.stand.Stand`。
*   `Game` 需要导入 `DestinyCardManager`, `TaskManager`。
*   需要参考 `data/character.csv` (命运牌) 和 `data/STAND.csv` (任务) 的内容。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   命运牌和任务效果的实现需要灵活，能够根据 CSV 中的描述进行扩展。
*   任务进度更新逻辑需要仔细设计，明确哪些游戏事件会影响哪些任务。
*   奖励能力的应用机制需要考虑清楚，如何修改玩家行为或游戏状态。
*   集成点需要准确，确保检查和更新在正确的游戏阶段发生。 