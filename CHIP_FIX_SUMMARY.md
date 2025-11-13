# 筹码守恒问题修复总结

## 问题概述

游戏存在严重的筹码守恒违规问题，测试显示筹码从4000增加到4110，凭空产生了110枚筹码。

## 根本原因

共发现4个违反筹码守恒原则的bug：

### Bug 1: 盲注双重计数
**位置**: `pokergame/table.py:195`

**问题**:
```python
# 盲注在玩家的current_bet中，又被加到了底池
self.pot += total_blinds  # ❌ 错误：双重计数
```

**影响**: 每轮开始时凭空产生30筹码（小盲10 + 大盲20）

**修复**:
```python
# 不要在这里添加到底池 - 盲注已经在玩家的current_bet中
# collect_bets()会在第一轮下注前收集这些筹码到底池
return total_blinds
```

### Bug 2: OraOra技能凭空创造筹码
**位置**: `jojo_features/skill.py:128`

**问题**:
```python
player.chips += self.chip_gain  # ❌ 直接给玩家加筹码
```

**影响**: 每次翻牌+5筹码（翻牌3张、转牌1张、河牌1张 = 每轮最多15筹码）

**修复**:
```python
# 从底池获得筹码
pot = getattr(game_state, 'pot', 0)
actual_gain = min(self.chip_gain, pot)
if actual_gain > 0:
    player.chips += actual_gain
    result["pot_deduction"] = actual_gain  # 标记需要从底池扣除
```

### Bug 3: Muda技能凭空创造筹码
**位置**: `jojo_features/skill.py:179`

**问题**:
```python
player.chips += self.fold_chip_gain  # ❌ 每次弃牌直接给筹码
```

**影响**: 每次其他玩家弃牌+5筹码

**修复**:
```python
# 玩家弃牌时，从底池获得筹码
pot = getattr(game_state, 'pot', 0)
actual_gain = min(self.fold_chip_gain, pot)
if actual_gain > 0:
    player.chips += actual_gain
    result["pot_deduction"] = actual_gain

# 开牌时，将筹码放回底池
elif game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
    loss = min(player.chips, self.showdown_chip_loss)
    player.chips -= loss
    result["pot_addition"] = loss
```

### Bug 4: YangoStar技能筹码消失
**位置**: `jojo_features/skill.py:296`

**问题**:
```python
player.chips -= self.cost  # ❌ 从玩家扣除，但没加到底池
```

**影响**: 每次使用技能-20筹码（筹码消失）

**修复**:
```python
# 支付成本到底池
player.chips -= self.cost
result["pot_addition"] = self.cost  # 标记需要加到底池
```

### Bug 5: 命运牌凭空创造筹码
**位置**: `jojo_features/destiny.py:178` (gain_chips effect)

**问题**:
```python
player.chips += amount  # ❌ 直接给100筹码
```

**影响**: 触发时+100筹码

**修复**:
```python
# 从底池获得筹码
pot = game.table.pot
actual_gain = min(amount, pot)
if actual_gain > 0:
    player.chips += actual_gain
    game.table.pot -= actual_gain
```

## 架构改进

### 统一的筹码流动模式

所有技能和效果现在遵循统一的模式：

1. **技能从底池获取筹码**：
   - 技能返回 `pot_deduction` 标记
   - `game._trigger_skills()` 从底池扣除

2. **技能支付筹码到底池**：
   - 技能返回 `pot_addition` 标记
   - `game._trigger_skills()` 添加到底池

3. **底池处理代码** (`pokergame/game.py:310-319`):
```python
if "pot_deduction" in result:
    deduction = result["pot_deduction"]
    self.table.pot = max(0, self.table.pot - deduction)

if "pot_addition" in result:
    addition = result["pot_addition"]
    self.table.pot += addition
```

## 守恒公式

在任何时刻都必须满足：
```
Σ(玩家筹码) + 底池 + Σ(当前下注) = 初始总筹码 (常数)
```

## 测试结果

**修复前**:
- 初始总筹码: 4000
- 最终总筹码: 4110
- ✗ 筹码不守恒! 差额: -110

**修复后**:
- 初始总筹码: 4000
- 最终总筹码: 4000
- ✓ **筹码守恒正确**

## 修改的文件

1. `pokergame/table.py` - 修复盲注双重计数
2. `jojo_features/skill.py` - 修复所有技能的筹码守恒
3. `pokergame/game.py` - 添加底池调整处理
4. `jojo_features/destiny.py` - 修复命运牌筹码守恒

## 经验教训

1. **筹码守恒是德州扑克的基本规则** - 任何筹码变动都必须有来源和去向
2. **统一的模式很重要** - 使用标记（pot_deduction/pot_addition）让筹码流动清晰可追踪
3. **详细的测试至关重要** - `test_chip_flow.py` 帮助我们精确定位问题
4. **每个阶段都要验证守恒** - 在游戏的每个关键点检查守恒公式

## 后续建议

1. 在正式游戏中保留筹码守恒检查（开发模式）
2. 为新功能编写单元测试，确保筹码守恒
3. 文档中明确标注所有涉及筹码变动的功能
4. 考虑添加实时筹码追踪日志（调试模式）
