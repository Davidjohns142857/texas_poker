# Prompt 3: 定义玩家和牌桌类

**目标:** 创建用于表示游戏参与者（Player）和牌局环境（Table）的类。

**任务:**

1.  在 `pokergame/` 目录下创建 `player.py` 文件。
    *   定义 `Player` 类。
    *   **属性:**
        *   `name`: 玩家名称 (str)。
        *   `chips`: 玩家持有的筹码数量 (int)。
        *   `hand`: 玩家的手牌 (`Hand` 对象，从 `pokergame.hand` 导入)。初始为空。
        *   `is_active`: 玩家是否仍在当前牌局中 (bool，例如未弃牌)。
        *   `current_bet`: 玩家在当前下注轮已下的注 (int)。
        *   `is_all_in`: 玩家是否全下 (bool)。
        *   `position`: 玩家在牌桌上的位置（例如 0, 1, 2... 或者 'Dealer', 'SB', 'BB' 等）。
        *   (未来扩展属性，暂不实现): `character` (玩家选择的角色), `stand` (玩家获得的替身)。
    *   **方法:**
        *   `reset_hand()`: 重置玩家手牌和状态，为新牌局做准备。
        *   `add_card_to_hand(card)`: 将牌添加到手牌。
        *   `post_blind(amount)`: 下盲注。
        *   `make_bet(amount)`: 下注指定金额，更新 `chips` 和 `current_bet`。处理全下的情况。
        *   `fold()`: 弃牌，更新 `is_active` 状态。
        *   `call(amount_to_call)`: 跟注。
        *   `raise_bet(amount)`: 加注。
        *   `check()`: 过牌。
        *   `award_chips(amount)`: 获得筹码（赢得底池）。
        *   `get_action(required_bet)`: (抽象方法或基础实现) 获取玩家的行动（弃牌、跟注、加注、过牌）。这是后续人类玩家输入和机器人决策的基础。
2.  在 `pokergame/` 目录下创建 `table.py` 文件。
    *   定义 `Table` 类。
    *   **属性:**
        *   `players`: 参与牌局的 `Player` 对象列表。
        *   `community_cards`: 公共牌列表 (`Card` 对象列表)。
        *   `pot`: 当前底池总金额 (int)。
        *   `side_pots`: (可选，用于处理全下情况) 边池列表。
        *   `current_bet_level`: 当前下注轮需要跟注的最高金额。
        *   `dealer_position`: 庄家位置的索引。
        *   `small_blind_amount`: 小盲注金额。
        *   `big_blind_amount`: 大盲注金额。
    *   **方法:**
        *   `add_player(player)`: 添加玩家到牌桌。
        *   `deal_community_cards(num_cards, deck)`: 从牌堆 (`Deck` 对象) 发指定数量的公共牌。
        *   `reset_for_new_round()`: 重置牌桌状态（清空公共牌、底池、当前下注额等）。
        *   `collect_bets()`: 收集当前下注轮所有玩家的下注到主底池。
        *   `calculate_pot()`: 计算并更新底池金额。
        *   `rotate_dealer()`: 轮换庄家位置。
        *   `determine_player_order()`: 确定下注顺序（通常从庄家左手边开始）。

**依赖:**

*   `Player` 类需要导入 `pokergame.hand.Hand` 和 `pokergame.card.Card`。
*   `Table` 类需要导入 `pokergame.player.Player`, `pokergame.card.Card`, `pokergame.deck.Deck`。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   设计合理的类结构和方法，为后续游戏逻辑实现打好基础。 