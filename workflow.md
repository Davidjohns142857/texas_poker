# 项目工作流

1.  **环境准备:**
    *   设置 Python 开发环境。
    *   初始化 Git 仓库。
    *   创建项目基本目录结构 (`pokergame`, `robot`, `data`, `ui`, `jojo_features` 等)。
2.  **核心扑克逻辑 (`pokergame` 模块):**
    *   实现 `Card`, `Deck` 类。
    *   实现 `Hand` 类和牌力评估逻辑 (`Evaluator`)。
    *   实现 `Player` 基类。
    *   实现 `Table` 类。
    *   实现 `Game` 类，完成基础德州扑克流程。
    *   编写单元测试。
3.  **数据加载 (`data` 模块):**
    *   实现 `DataLoader` 读取 CSV。
    *   定义数据结构。
4.  **JoJo 特色功能 (`jojo_features` 模块):**
    *   实现 `Character` 类。
    *   实现 `Skill` 类及具体技能，并集成。
    *   实现 `DestinyCardManager` 并集成。
    *   实现 `Stand` 类和 `TaskManager` 并集成。
    *   编写功能测试。
5.  **机器人玩家 (`robot` 模块):**
    *   创建 `RobotPlayer` 类。
    *   实现基础决策逻辑。
    *   (可选) 实现高级 AI 策略。
6.  **用户界面 (`ui` 模块):**
    *   选择 UI 实现方式。
    *   设计并实现游戏界面（中文）。
    *   实现用户输入处理。
7.  **整合与主程序:**
    *   创建 `main.py`。
    *   整合各模块，初始化并启动游戏。
8.  **测试与迭代:**
    *   进行集成测试。
    *   调试、优化和迭代。
9.  **文档完善:**
    *   更新 `README.md`, `DESIGN.md`。
    *   添加代码注释。
    *   (可选) 编写用户手册/开发者文档。 