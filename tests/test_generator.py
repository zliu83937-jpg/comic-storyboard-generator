import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from comic_storyboard import generate_storyboard, validate_storyboard
from comic_storyboard.generator import to_markdown


def test_basic_generation():
    b = generate_storyboard("离婚当天，前夫听见了我的心声", duration_sec=30)
    assert len(b["shots"]) == 6
    assert b["validation"]["ok"]


def test_total_duration_matches():
    b = generate_storyboard("废柴少年觉醒血脉", genre="玄幻修仙", duration_sec=60)
    assert abs(sum(s["duration_sec"] for s in b["shots"]) - 60) < 0.2


def test_conflict_first_and_fields():
    b = generate_storyboard("她在雨夜收到十年前的信", genre="悬疑惊悚")
    assert b["shots"][0]["beat"] == "冲突钩子"
    for s in b["shots"]:
        assert s["first_frame_prompt_zh"] and s["first_frame_prompt_en"]
        assert s["continuity"]["character_lock"]


def test_validation_catches_errors():
    b = generate_storyboard("测试故事")
    b["shots"][0]["dialogue"] = ""
    b["shots"][0]["beat"] = "处境交代"
    v = validate_storyboard(b)
    assert not v["ok"] and len(v["errors"]) >= 2


def test_markdown_output():
    md = to_markdown(generate_storyboard("小镇青年回乡创业"))
    assert "分镜表" in md and "首帧提示词" in md and "校验" in md
