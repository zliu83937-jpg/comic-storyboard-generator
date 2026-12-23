"""原创漫剧分镜生成器：故事梗概 -> 分镜表（JSON/Markdown）。

无第三方依赖。生成逻辑为模板化节拍拆分，产出可直接喂给
图片/视频生成工具的首帧提示词，并内置结构校验。
"""
from __future__ import annotations

GENRES = {
    "都市逆袭": {"tone": "爽感、节奏快", "en_tone": "urban comeback, fast-paced"},
    "古风言情": {"tone": "唯美、情感细腻", "en_tone": "historical romance, elegant"},
    "悬疑惊悚": {"tone": "压抑、悬念强", "en_tone": "suspense thriller, tense"},
    "校园青春": {"tone": "明亮、治愈", "en_tone": "youth campus, bright and healing"},
    "玄幻修仙": {"tone": "热血、世界观宏大", "en_tone": "xianxia fantasy, epic"},
}

# (节拍名, 景别, 时长占比, 动作模板, 对白模板)
BEATS = [
    ("冲突钩子", "特写", 0.12, "主角在关键物件前停住，表情骤变", "（内心）这一天，终于还是来了。"),
    ("处境交代", "全景", 0.16, "镜头拉开交代场景与人物关系", "旁白：故事要从这里说起。"),
    ("矛盾升级", "中景", 0.20, "对手步步紧逼，主角退无可退", "对手：你没有别的选择了。"),
    ("转机出现", "近景", 0.18, "主角发现被忽略的细节，眼神亮起", "主角：等等……原来是这样。"),
    ("反击高潮", "中近景", 0.20, "主角当众亮出底牌，全场安静", "主角：现在，轮到我了。"),
    ("悬念结尾", "特写", 0.14, "画面定格在意味深长的细节上", "（画外）而真正的麻烦，才刚开始。"),
]

REQUIRED_FIELDS = ["shot_id", "duration_sec", "shot_size", "characters",
                   "scene", "action", "dialogue", "first_frame_prompt_zh",
                   "first_frame_prompt_en", "continuity"]


def generate_storyboard(synopsis, genre="都市逆袭", duration_sec=30,
                        characters=None, scene="室内场景"):
    """根据梗概生成一集分镜表。返回 dict。"""
    if not synopsis or not synopsis.strip():
        raise ValueError("故事梗概不能为空")
    if duration_sec < 10:
        raise ValueError("单集时长至少 10 秒")
    characters = characters or ["主角", "对手"]
    meta = GENRES.get(genre, {"tone": genre, "en_tone": genre})
    shots, elapsed = [], 0.0
    for i, (beat, size, ratio, action, dialogue) in enumerate(BEATS, 1):
        dur = round(duration_sec * ratio, 1)
        if i == len(BEATS):
            dur = round(duration_sec - elapsed, 1)
        elapsed += dur
        chars = characters[:2] if i in (3, 5) else characters[:1]
        shots.append({
            "shot_id": i,
            "beat": beat,
            "duration_sec": dur,
            "shot_size": size,
            "characters": chars,
            "scene": scene,
            "action": action,
            "dialogue": dialogue,
            "first_frame_prompt_zh": (
                f"竖屏9:16，{genre}漫剧，{meta['tone']}，{size}，{scene}，"
                f"{'、'.join(chars)}，{action}，电影感光影，细节丰富，无文字无水印。"
                f"剧情背景：{synopsis.strip()}"),
            "first_frame_prompt_en": (
                f"vertical 9:16, {meta['en_tone']} motion comic, {size} shot, "
                f"{scene}, characters: {', '.join(chars)}, cinematic lighting, "
                f"highly detailed, no text, no watermark"),
            "continuity": {
                "character_lock": "角色发型/服装/配饰全集保持一致",
                "scene_lock": f"场景固定为：{scene}",
                "palette_lock": "全集统一色调与光线方向",
            },
        })
    board = {"title_synopsis": synopsis.strip(), "genre": genre,
             "duration_sec": duration_sec, "shots": shots}
    board["validation"] = validate_storyboard(board)
    return board


def validate_storyboard(board):
    """校验：字段完整、总时长吻合、冲突前置（首镜必须是冲突钩子）。"""
    errors = []
    shots = board.get("shots", [])
    if not shots:
        errors.append("分镜为空")
    for s in shots:
        for f in REQUIRED_FIELDS:
            if f not in s or s[f] in (None, "", []):
                errors.append(f"第{s.get('shot_id','?')}镜缺少字段 {f}")
    total = round(sum(s.get("duration_sec", 0) for s in shots), 1)
    if abs(total - board.get("duration_sec", 0)) > 0.2:
        errors.append(f"总时长不符：分镜合计 {total}s，目标 {board.get('duration_sec')}s")
    if shots and shots[0].get("beat") != "冲突钩子":
        errors.append("首镜不是冲突钩子，冲突未前置")
    return {"ok": not errors, "errors": errors, "total_duration_sec": total,
            "shot_count": len(shots)}


def to_markdown(board):
    lines = [f"# 分镜表：{board['title_synopsis']}", "",
             f"- 题材：{board['genre']}　总时长：{board['duration_sec']}s　"
             f"镜头数：{len(board['shots'])}", "",
             "| 镜号 | 节拍 | 时长 | 景别 | 角色 | 场景 | 动作 | 对白 |",
             "|---|---|---|---|---|---|---|---|"]
    for s in board["shots"]:
        lines.append(f"| {s['shot_id']} | {s['beat']} | {s['duration_sec']}s | "
                     f"{s['shot_size']} | {'、'.join(s['characters'])} | {s['scene']} | "
                     f"{s['action']} | {s['dialogue']} |")
    lines += ["", "## 首帧提示词", ""]
    for s in board["shots"]:
        lines += [f"### 第{s['shot_id']}镜（{s['beat']}）",
                  f"- 中文：{s['first_frame_prompt_zh']}",
                  f"- English: {s['first_frame_prompt_en']}",
                  f"- 连续性锁定：{s['continuity']['character_lock']}；"
                  f"{s['continuity']['scene_lock']}；{s['continuity']['palette_lock']}", ""]
    v = board.get("validation", {})
    lines += ["## 校验", f"- 结果：{'通过' if v.get('ok') else '未通过'}",
              f"- 合计时长：{v.get('total_duration_sec')}s"]
    lines += [f"- 错误：{e}" for e in v.get("errors", [])]
    return "\n".join(lines) + "\n"
