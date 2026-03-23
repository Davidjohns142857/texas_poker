"""
JoJo 特性基础测试（JSON 路线）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from jojo_features.skill import create_skill, TriggerPoint


def test_characters_loaded_from_json():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    characters = data["characters"]
    assert len(characters) >= 5
    assert any(c.name == "空条承太郎" for c in characters)
    assert all(c.destiny_card_repr for c in characters)


def test_stands_loaded_from_json():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    stands = data["stands"]
    assert len(stands) >= 3
    ids = {s.stand_id for s in stands}
    assert "the_world" in ids
    assert "star_platinum" in ids
    assert "made_in_heaven" in ids


def test_skill_factory_returns_expected_trigger():
    skill = create_skill("欧拉！")
    assert skill is not None
    assert skill.trigger_point == TriggerPoint.AFTER_CARD_REVEALED
