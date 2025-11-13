"""
用户界面模块，包含基于控制台的UI组件。
"""

from ui.console_ui import (
    display_game_state,
    display_player_hand,
    display_tasks,
    get_player_action,
    get_character_selection,
    display_round_result,
    display_message
)

__all__ = [
    "display_game_state",
    "display_player_hand",
    "display_tasks",
    "get_player_action",
    "get_character_selection", 
    "display_round_result",
    "display_message"
] 