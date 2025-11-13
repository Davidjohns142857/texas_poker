# 机器人玩家模块

该模块提供具有自动决策能力的AI玩家，可以在德州扑克游戏中与真实玩家对战。

## 主要功能

- 自动评估手牌强度
- 基于游戏状态做出合理决策
- 支持不同策略风格
- 自动调整下注大小

## 使用方法

### 基本用法

```python
from robot import RobotPlayer

# 创建一个基础策略的机器人玩家
basic_robot = RobotPlayer("基础机器人", chips=1000, strategy='basic')

# 创建一个更激进的高级策略机器人
advanced_robot = RobotPlayer("高级机器人", chips=1000, strategy='advanced', aggression=0.8)

# 在游戏中使用机器人玩家
game_state = {
    'community_cards': community_cards,  # 公共牌
    'current_bet': current_bet,          # 当前最高下注
    'my_bet': bot_current_bet,           # 机器人当前下注
    'pot': pot_size,                     # 底池大小
    'min_raise': min_raise,              # 最小加注
    'stage': game_stage,                 # 游戏阶段: 'preflop', 'flop', 'turn', 'river'
    'position': position_type            # 位置: 'early', 'middle', 'late', 'button'
}

# 获取机器人决策
action = basic_robot.get_action(game_state)
# 可能的返回值: 
# {'action': 'fold'} 
# {'action': 'call'}
# {'action': 'raise', 'amount': 100}
# {'action': 'all_in'}
# {'action': 'check'}
```

### 策略选择

- **基础策略 (basic)**: 简单直接的策略，主要基于手牌强度和底池赔率做出决策
- **高级策略 (advanced)**: 更复杂的策略，考虑位置、游戏阶段和对手行为等因素

### 激进度调整

激进度参数(`aggression`)范围从0.0到1.0:
- 低激进度 (0.0-0.3): 保守型玩家，很少诈唬，主要打强牌
- 中等激进度 (0.4-0.6): 平衡型玩家，适度诈唬和进攻
- 高激进度 (0.7-1.0): 激进型玩家，经常诈唬和下大注

## 工作原理

1. **手牌评估**: 机器人会分析手牌和公共牌，计算牌力强度
2. **策略应用**: 根据所选策略和游戏状态做出决策
3. **位置考虑**: 高级策略会根据位置调整决策（后位更激进）
4. **阶段适应**: 在不同游戏阶段采用不同的策略
5. **随机因素**: 添加少量随机性，避免行为过于可预测

## 示例

查看 `test_robot.py` 了解完整的使用示例。 