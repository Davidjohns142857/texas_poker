# Prompt 4: 实现核心游戏逻辑

**目标:** 创建 `Game` 类，负责管理德州扑克游戏的主要流程，整合之前创建的 `Deck`, `Player`, `Table`, 和 `Evaluator`。

**任务:**

1.  在 `pokergame/` 目录下创建 `game.py` 文件。
2.  定义 `Game` 类。
    *   **初始化 (`__init__`)**: 接收玩家列表 (`list[Player]`)、初始筹码、大小盲注金额作为参数。创建 `Table` 和 `Deck` 实例。
    *   **主要方法 (`play_game`)**: 包含完整的多轮游戏循环，直到只剩一个玩家或满足其他结束条件。
    *   **单轮方法 (`play_round`)**: 实现一轮完整的德州扑克牌局，包括：
        *   重置牌桌和玩家状态 (`table.reset_for_new_round()`, `player.reset_hand()`)。
        *   确定庄家、小盲注、大盲注位置 (`table.rotate_dealer()`)。
        *   洗牌 (`deck.shuffle()`)。
        *   **下盲注**: 让对应位置的玩家下盲注 (`player.post_blind()`, 更新 `table.pot`)。
        *   **发底牌**: 给每个活跃玩家发两张手牌 (`deck.deal()`, `player.add_card_to_hand()`)。
        *   **下注轮 (`run_betting_round`)**: 实现一个通用的下注轮逻辑，可以用于 pre-flop, flop, turn, river。需要：
            *   确定下注顺序 (`table.determine_player_order()`)。
            *   循环让玩家行动 (`player.get_action()`)，直到下注结束（所有未弃牌玩家下注额相同，或只剩一人未弃牌）。
            *   处理玩家的各种行动：fold, check, call, bet, raise, all-in。
            *   更新 `table.current_bet_level` 和 `player.current_bet`。
            *   收集下注到 `table.pot` (`table.collect_bets()`)。
        *   **发公共牌**: 根据阶段发牌（Flop: 3张, Turn: 1张, River: 1张），调用 `table.deal_community_cards()`。
        *   **执行各阶段**: Pre-flop 下注 -> 发 Flop -> Flop 下注 -> 发 Turn -> Turn 下注 -> 发 River -> River 下注。
        *   **摊牌与比牌 (`showdown`)**: 如果经过最后一轮下注后仍有多于一个玩家未弃牌，则进行摊牌。
            *   使用 `pokergame.evaluator` 中的评估逻辑，确定每个玩家的最佳 5 张牌牌力。
            *   比较牌力，确定获胜者。
            *   处理平局情况（分池）。
        *   **分配底池 (`award_pot`)**: 将底池 (`table.pot`) 分配给获胜者 (`player.award_chips()`)。需要正确处理边池（Side Pot）的情况。
        *   **移除破产玩家**: 检查并移除筹码为 0 的玩家。

**依赖:**

*   需要导入 `pokergame.deck.Deck`, `pokergame.player.Player`, `pokergame.table.Table`。
*   需要导入并使用 `pokergame.evaluator` 中的牌力评估功能。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   实现清晰的游戏状态管理和流程控制。
*   暂时不需要考虑 JoJo 特色功能，先实现标准德州扑克逻辑。
*   `player.get_action()` 方法在此阶段可以只是一个占位符或抛出 `NotImplementedError`，具体的实现将在 UI 和 Robot 部分完成。 