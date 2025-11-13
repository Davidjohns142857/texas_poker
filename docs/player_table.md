# 玩家和牌桌实现

## Player类

`Player`类表示德州扑克游戏中的一个玩家，包含以下关键属性和方法：

### 属性

- `name`: 玩家姓名
- `chips`: 玩家当前持有的筹码数量
- `hand`: 玩家的手牌(使用Hand类表示)
- `is_active`: 玩家是否在当前牌局中活跃
- `current_bet`: 当前轮次中已下注的筹码数
- `is_all_in`: 玩家是否全押
- `position`: 玩家在牌桌上的位置

### 方法

- `reset_hand()`: 重置玩家的手牌，为新一轮做准备
- `add_cards(cards)`: 向玩家手牌添加卡牌
- `post_small_blind(amount)`: 下小盲注
- `post_big_blind(amount)`: 下大盲注
- `fold()`: 弃牌
- `call(table_bet)`: 跟注
- `raise_bet(table_bet, raise_by)`: 加注
- `check()`: 过牌
- `receive_award(amount)`: 接收彩池奖励
- `take_action(action, amount, table_bet)`: 根据指定的动作执行操作

## Table类

`Table`类表示德州扑克游戏中的牌桌，管理所有玩家和游戏流程，包含以下关键属性和方法：

### 属性

- `players`: 玩家列表
- `community_cards`: 公共牌（翻牌、转牌、河牌）
- `pot`: 主彩池
- `side_pots`: 边池列表，当有玩家全押时使用
- `current_bet`: 当前轮次的最高下注额
- `dealer_position`: 庄家位置
- `small_blind`: 小盲注金额
- `big_blind`: 大盲注金额
- `deck`: 牌组

### 方法

- `add_player(name, chips)`: 向牌桌添加玩家
- `remove_player(player)`: 从牌桌移除玩家
- `deal_hole_cards()`: 向所有玩家发放底牌
- `deal_community_cards(count)`: 发放指定数量的公共牌
- `deal_flop()`: 发放翻牌（3张公共牌）
- `deal_turn()`: 发放转牌（1张公共牌）
- `deal_river()`: 发放河牌（1张公共牌）
- `rotate_dealer()`: 轮换庄家位置
- `get_player_order()`: 获取当前轮次的玩家行动顺序
- `get_blinds_positions()`: 获取小盲注和大盲注的位置
- `post_blinds()`: 收取小盲注和大盲注
- `collect_bets()`: 收集所有玩家的下注到彩池
- `_calculate_side_pots()`: 计算边池（当有玩家全押时）
- `award_pot(winners)`: 向获胜者分发彩池
- `reset_round()`: 重置牌桌，准备开始新的一轮

## 类之间的交互

- `Player`类负责单个玩家的状态和行为管理
- `Table`类负责:
  - 协调多个玩家的行动
  - 管理公共牌和牌组
  - 处理下注和彩池计算
  - 确定行动顺序和盲注位置
  - 发放奖励给胜利玩家

通过这两个类，德州扑克游戏的核心逻辑得以实现。`Player`类处理个体玩家的行为，而`Table`类则管理整体游戏流程和规则实施。 