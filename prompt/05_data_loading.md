# Prompt 5: 实现数据加载模块

**目标:** 创建一个模块，用于从 CSV 文件 (`character.csv`, `STAND.csv`) 加载游戏配置数据（角色、技能、命运牌、替身、任务等），并定义相应的数据结构来存储这些信息。

**任务:**

1.  **创建目录结构:** 创建 `data/` 目录。
2.  **移动数据文件:** 将项目根目录下的 `character.csv` 和 `STAND.csv` 文件移动到 `data/` 目录下。
3.  **创建数据模型 (可选但推荐):** 在 `data/` 目录下创建 `models.py` 文件。
    *   使用 `dataclasses` 或 Pydantic 定义数据类来清晰地表示 CSV 文件中的每一行数据结构。
    *   例如：
        *   `CharacterData`: 包含角色名、技能名、技能描述、命运牌、命运牌效果等字段。
        *   `StandData`: 包含替身名、任务描述、奖励能力描述等字段。
4.  **创建加载器:** 在 `data/` 目录下创建 `loader.py` 文件。
    *   实现一个 `DataLoader` 类或独立的加载函数。
    *   **方法/功能:**
        *   `load_characters(filepath: str) -> list[CharacterData]`: 读取 `character.csv` 文件，解析每一行，并返回一个包含 `CharacterData` (或类似结构) 对象的列表。
        *   `load_stands(filepath: str) -> list[StandData]`: 读取 `STAND.csv` 文件，解析每一行，并返回一个包含 `StandData` (或类似结构) 对象的列表。
    *   使用 Python 内置的 `csv` 模块来读取和解析 CSV 文件。
    *   需要处理可能的编码问题（确保能正确读取中文）。CSV 文件可能没有表头，或者需要根据约定处理列。
    *   **数据文件内容参考:**
        *   `character.csv`: (假设列顺序) 角色名称, 技能名称, 技能描述, 命运牌表示 (例如 '♠A'), 命运牌效果描述
        *   `STAND.csv`: (假设列顺序) 替身名称, 任务描述, 奖励能力描述
5.  **创建 `__init__.py`:** 在 `data/` 目录下创建 `__init__.py` 文件，使其成为一个包。

**依赖:**

*   需要使用 Python 的 `csv` 模块。
*   如果使用 `dataclasses`，需要从 `dataclasses` 导入。
*   如果使用 Pydantic，需要安装并导入 `pydantic`。

**要求:**

*   使用 Python 3.x 语法。
*   添加类型提示。
*   编写清晰的文档字符串。
*   加载逻辑需要健壮，能处理文件不存在或格式错误等基本异常情况。
*   确保能正确处理 CSV 文件中的中文字符。 