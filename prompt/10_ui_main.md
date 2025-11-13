# Prompt 10: 创建基础控制台 UI 和主程序

**目标:** 创建一个简单的基于文本的控制台用户界面 (UI)，用于与玩家交互并显示游戏状态，同时编写主程序 (`main.py`) 来启动和运行游戏。

**任务:**

1.  **创建 UI 模块:**
    *   创建 `ui/` 目录。
    *   在 `ui/` 目录下创建 `console_ui.py` 文件。
    *   定义函数或类来处理 UI 逻辑：
        *   `display_game_state(table: Table, current_player: Player)`: 显示当前牌桌状态，包括公共牌 (`table.community_cards`)、底池 (`table.pot`)、每个玩家的筹码和状态（是否 active/all-in）。**不要**直接显示其他玩家的底牌。
        *   `display_player_hand(player: Player)`: 向当前玩家显示其手牌 (`player.hand`)。
        *   `display_tasks(task_manager: TaskManager)`: 显示当前活跃的替身任务及其进度。
        *   `get_player_action(player: Player, available_actions: list[str], required_bet: int)`: 向人类玩家展示可选的操作（Fold, Check, Call, Bet, Raise, Activate Skill 等，由 `Game` 类确定 `available_actions`），获取用户输入，并验证输入是否合法。需要处理下注/加注金额的输入。
        *   `get_character_selection(available_characters: list[Character]) -> Character`: （游戏开始前）向玩家展示可选角色，获取玩家选择。
        *   `display_round_result(winners: list[Player], pot: int, winning_hand_info)`: 显示一轮结束时的结果，包括获胜者、赢得的底池、获胜牌型等。
        *   `display_message(message: str)`: 显示游戏过程中的各种信息（例如，玩家弃牌、下注、命运牌触发、任务完成等）。
    *   **重要:** 所有面向玩家的输出信息都需要是 **中文**。
    *   在 `ui/` 目录下创建 `__init__.py` 文件。
2.  **创建 HumanPlayer 类:** 在 `pokergame/player.py` 中（或单独文件 `pokergame/human_player.py`）。
    *   定义 `HumanPlayer` 类，继承自 `pokergame.player.Player`。
    *   **重写 `get_action` 方法:** 该方法调用 `ui.console_ui.get_player_action` 来获取人类玩家的输入，并将其转换为游戏逻辑可以理解的行动格式。
3.  **创建主程序:**
    *   在项目根目录下创建 `main.py` 文件。
    *   **功能:**
        *   导入必要的模块 (`pokergame.game`, `data.loader`, `jojo_features.*`, `ui.console_ui`, `pokergame.human_player`, `robot.bot` 等)。
        *   设置游戏参数（例如，玩家数量，初始筹码，大小盲注）。
        *   加载数据 (`DataLoader`)。
        *   创建玩家实例：根据设定的玩家数量，创建 `HumanPlayer` 和 `RobotPlayer` 对象。
        *   **角色选择**: 调用 UI 让每个玩家选择角色 (`ui.console_ui.get_character_selection`)，并将选择的 `Character` 和对应的 `Skill` 实例分配给 `Player` 对象。
        *   创建 `Game` 实例。
        *   **启动游戏循环:** 调用 `game.play_game()` 或 `game.play_round()`。
        *   在游戏循环中，适当地调用 `ui.console_ui` 中的函数来显示信息和获取输入。

**依赖:**

*   `console_ui.py` 需要导入 `pokergame.table.Table`, `pokergame.player.Player`, `jojo_features.task.TaskManager`, `jojo_features.character.Character` 等。
*   `HumanPlayer` 需要导入 `pokergame.player.Player` 和 `ui.console_ui`。
*   `main.py` 需要导入项目中的大部分模块。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   UI 输出清晰易懂，关键信息突出显示。
*   UI 交互流程合理，输入验证健壮。
*   确保所有 UI 显示为中文。
*   `main.py` 能够正确地初始化游戏、整合所有组件并运行一个完整的游戏流程。 