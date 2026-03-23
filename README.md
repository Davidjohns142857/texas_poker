# 德州扑克游戏 - JoJo主题

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

本项目是一个融合《JoJo的奇妙冒险》主题的德州扑克游戏。在保留基本德州扑克玩法的基础上，加入了以下JoJo特色功能：

## ✨ 特色功能

1. **角色技能** - 玩家可以选择JoJo角色，每个角色拥有独特的技能，在游戏过程中自动触发
2. **命运牌** - 每个角色有对应的命运牌，当命运牌被翻出时会触发特殊效果
3. **替身任务** - 游戏开始时随机生成3个隐藏任务，完成任务可解锁替身能力

## 🚀 快速开始

### 运行游戏

```bash
python main.py
```

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_pokergame_basics.py
python -m pytest tests/test_evaluator.py
python -m pytest tests/test_complete_game.py
```

## 📁 项目结构

```
texas_poker/
├── pokergame/          # 核心扑克引擎
│   ├── game.py         # 游戏主逻辑
│   ├── player.py       # 玩家类
│   ├── table.py        # 牌桌管理
│   ├── evaluator.py    # 牌力评估
│   └── ...
├── jojo_features/      # JoJo特色功能
│   ├── character.py    # 角色系统
│   ├── skill.py        # 技能系统
│   ├── destiny.py      # 命运牌系统
│   ├── stand.py        # 替身系统
│   └── task.py         # 任务系统
├── robot/              # AI玩家
│   └── robot_player.py # 机器人玩家实现
├── ui/                 # 用户界面
│   └── console_ui.py   # 控制台界面
├── data/               # 数据管理
│   ├── characters.json # 角色数据（JSON）
│   ├── stands.json     # 替身数据（JSON）
│   └── loader.py       # 数据加载器
├── tests/              # 测试文件
│   ├── test_pokergame_basics.py
│   ├── test_evaluator.py
│   ├── test_jojo_features.py
│   ├── test_complete_game.py
│   └── ...
├── main.py             # 游戏入口
└── run_game.py         # 自动测试脚本
```

## 🎮 游戏指南

详细的游戏玩法和规则说明，请查看 [HOW_TO_PLAY.md](HOW_TO_PLAY.md)

## 👨‍💻 开发者文档

- **[CLAUDE.md](CLAUDE.md)** - Claude Code开发指南
- **[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)** - 项目设计和架构文档
- **[CHANGELOG.md](CHANGELOG.md)** - 开发历程和更新日志

## 📋 系统要求

- Python 3.8 或更高版本
- 支持中文显示的终端

## 🤝 贡献

欢迎提交问题报告和改进建议！

## 📝 许可证

本项目仅用于学习和娱乐目的。

---

**Enjoy the game!** 🃏✨
