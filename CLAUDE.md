# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a JoJo's Bizarre Adventure themed Texas Hold'em poker game written in Python. It extends standard Texas Hold'em with three unique features:
1. **Character Skills**: Players select JoJo characters with unique abilities that can be triggered during gameplay
2. **Destiny Cards**: Each character has a destiny card that triggers special effects when revealed
3. **Stand Task System**: Three hidden stands with tasks that unlock reward abilities when completed

The game supports both human players and AI robot players with different strategy levels.

## Development Commands

### Running the Game
```bash
python main.py
```
The main game entry point with interactive console UI. Prompts for player configuration (human/robot count, chips, blinds, rounds).

### Testing
```bash
# Run all tests
python -m pytest tests/

# Run specific test files
python -m pytest tests/test_pokergame_basics.py      # Basic poker mechanics
python -m pytest tests/test_evaluator.py             # Hand evaluation
python -m pytest tests/test_jojo_features.py         # JoJo features (characters, skills, stands)
python -m pytest tests/test_jojo_destiny_task.py     # Destiny cards and task system
python -m pytest tests/test_robot.py                 # AI player behavior
python -m pytest tests/test_complete_game.py         # Complete game flow
python -m pytest tests/test_game_flow.py             # Full integration test
```

### Automated Testing
```bash
python run_game.py
```
Automated test script that provides simulated inputs to test game functionality. Auto-fixes common issues like missing `__init__.py` files.

## Project Architecture

### Core Poker Engine (`pokergame/`)
The base Texas Hold'em implementation:
- **`card.py`, `deck.py`, `hand.py`**: Card primitives and hand representation
- **`evaluator.py`**: Hand strength evaluation (Royal Flush → High Card)
- **`simple_evaluator.py`**: Simplified evaluator for faster evaluation
- **`player.py`**: Base Player class with betting actions (fold, call, raise, all-in)
- **`human_player.py`**: Human player with interactive console input
- **`table.py`**: Game table managing community cards, pot, blinds, and player order
- **`game.py`**: Main game loop orchestrating rounds, betting phases, and showdown

### JoJo Features (`jojo_features/`)
Theme-specific mechanics layered on top of base poker:
- **`character.py`**: JoJo character definitions with skills and destiny cards
- **`skill.py`**: Skill system with trigger points (ROUND_START, BEFORE_FLOP, AFTER_BETTING, etc.)
- **`destiny.py`**: Destiny card manager that checks revealed cards and triggers character effects
- **`stand.py`**: Stand definitions with tasks and rewards
- **`task.py`**: Task manager tracking player actions (folds, raises, wins) for stand completion
- **`game_state.py`**: Centralized game state for skill/task evaluation

**Key Integration Point**: `pokergame/game.py` imports and uses JoJo features throughout game flow, calling `_trigger_skills()` and `_check_destiny_card()` at appropriate points.

### Robot AI (`robot/`)
- **`robot_player.py`**: AI player with comprehensive poker strategy implementation:
  - `basic`: Basic hand strength + pot odds based decisions
  - `chen_formula`: Chen's formula for preflop hand evaluation + postflop pot odds strategy
  - `monte_carlo`: Monte Carlo simulation for accurate win rate calculation
  - `advanced`: Comprehensive strategy combining position, stage, and opponent modeling

**Features**:
- **Chen's Formula**: Preflop hand strength evaluation (0-20 score)
- **Monte Carlo Simulation**: Accurate win rate estimation through random sampling
- **Pot Odds & Implied Odds**: Mathematical decision making
- **Draw Potential**: Evaluation of flush/straight draws using "outs" counting
- **Bluffing**: Semi-bluff and pure bluff based on aggression parameter
- **Position Strategy**: Adjusts play based on table position (early/middle/late/button)
- **Aggression Control**: 0.0-1.0 parameter controls bluff frequency and betting size

**See `docs/MODULE_API_REFERENCE.md` for detailed API documentation.**

### Data Management (`data/`)
- **`models.py`**: Data classes (CharacterData, StandData) - Legacy support
- **`loader.py`**: Parses `character.txt` and `STAND.txt` (tab-delimited text files) - Legacy support
- **`json_loader.py`**: **NEW** JSON data loader (recommended)

Data files (use JSON format for new development):
- `data/characters.json`: **RECOMMENDED** Character definitions with skills and fate cards
- `data/stands.json`: **RECOMMENDED** Stand tasks and rewards
- `data/character.txt`: Legacy format (kept for backward compatibility)
- `data/STAND.txt`: Legacy format (kept for backward compatibility)

**See `docs/DATA_MAINTENANCE_GUIDE.md` for detailed data maintenance instructions.**

### User Interface (`ui/`)
- **`console_ui.py`**: Console-based UI with Chinese language display for game state, player hands, task progress, and character selection

## Important Implementation Details

### Game Flow in `game.py`
The main game loop (`play_round()`) follows this sequence:
1. Reset round, trigger ROUND_START skills
2. Post blinds and deal hole cards
3. Pre-flop betting round
4. Deal flop (3 community cards), check destiny cards, trigger AFTER_FLOP skills
5. Flop betting round
6. Deal turn (4th card), check destiny card, trigger AFTER_TURN skills
7. Turn betting round
8. Deal river (5th card), check destiny card, trigger AFTER_RIVER skills
9. River betting round
10. Showdown with hand evaluation and winner determination

**Skill Trigger Points** are scattered throughout this flow. When adding new skills, use existing trigger points or add new ones to `skill.py:TriggerPoint` enum.

### Task System Integration
Task progress is updated via `task_manager.update_all_tasks()` calls for events like:
- `player_fold`, `player_call`, `player_raise`, `player_all_in`
- `player_win`, `showdown`
- `destiny_card_triggered`

Tasks check completion after each action via `task_manager.check_task_completion()`.

### Player Action Hooks
`main.py:setup_get_action_hook()` replaces `game._get_simulated_action()` to route to:
- `HumanPlayer.get_action()`: Interactive console input
- `RobotPlayer.get_action()`: AI decision making based on hand strength, pot odds, position

This hook pattern allows the base `game.py` to remain agnostic to player types.

### Character and Stand Assignment
- Characters are assigned via `game.assign_characters(assignments)` where assignments is a dict mapping player names to character names
- Stands are assigned via `game.assign_stands()` but the task system uses a different approach: tasks are initialized with 3 random stands that become available to whoever completes them first

## Data File Format

### character.csv Structure
Tab-delimited file with columns:
1. 角色 (Character name)
2. 命运牌 (Destiny card, e.g., "红心A")
3. 角色技能名称 (Skill name)
4. 角色技能效果 (Skill description)
5. 命运牌效果 (Destiny effect description)

### STAND.csv Structure
Tab-delimited file with columns:
1. 替身 (Stand name)
2. 任务 (Task description)
3. 任务奖励 (Reward ability)

Both files use Chinese language and are loaded with UTF-8 encoding (falls back to GBK if needed).

## Language Requirements

**All user-facing text must be in Chinese.** This includes:
- UI prompts and displays
- Game state descriptions
- Character/skill/stand descriptions
- Error messages

The codebase rule in `.cursor/rules/poker.mdc` specifies: "游戏的前端显示语言需要是中文" (Game frontend display language must be Chinese).

## Cursor Rules Integration

The project uses Cursor IDE rules defined in `.cursor/rules/poker.mdc`:
- All game UI text must be in Chinese
- Before every chat, read `deck.md` (work log) and `README.md`
- After every chat, record changes to `deck.md` and update `README.md` for new files
- DeepSeek API (apikey.txt) may only be used for generating Chinese dialogue/flavor text

Note: The `game.mdc` file contains Pixi.js/TypeScript game development rules that are not relevant to this Python poker project.

## Common Development Patterns

### Adding a New Skill
1. Define skill class in `jojo_features/skill.py` inheriting from `Skill`
2. Set `trigger_point` attribute to appropriate `TriggerPoint` enum value
3. Implement `can_use()` and `use()` methods
4. Register in `create_skill()` factory function
5. Add skill to character in `character.csv`

### Adding a New Destiny Card Effect
1. Add effect handler in `jojo_features/destiny.py:DestinyCardManager.check_destiny_cards()`
2. Match on character and card combination
3. Modify game state or player attributes as needed
4. Return trigger info dict with result message

### Adding a New Task Type
1. Define task class in `jojo_features/task.py` inheriting from `Task`
2. Implement `update()` method to track relevant events
3. Implement `check_completion()` method with completion criteria
4. Add to STAND.csv with task description and reward

## Documentation Structure

The project maintains several documentation files:
- **`README.md`**: Project overview, quick start guide, and file structure
- **`HOW_TO_PLAY.md`**: Complete game rules and playing instructions
- **`CHANGELOG.md`**: Development history and update log
- **`CLAUDE.md`**: This file - development guide for Claude Code
- **`docs/DEVELOPMENT.md`**: Detailed architecture and development documentation

## Testing Structure

All test files are organized in the `tests/` directory:
- `tests/test_pokergame_basics.py`: Basic poker components
- `tests/test_evaluator.py`: Hand evaluation logic
- `tests/test_jojo_features.py`: JoJo character and stand features
- `tests/test_jojo_destiny_task.py`: Destiny card and task system
- `tests/test_robot.py`: Robot player AI
- `tests/test_complete_game.py`: Complete game flow
- `tests/test_game_flow.py`: Full integration testing
