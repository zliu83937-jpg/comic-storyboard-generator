"""示例：生成一集30秒都市逆袭漫剧分镜。"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from comic_storyboard import generate_storyboard
from comic_storyboard.generator import to_markdown

board = generate_storyboard(
    "离婚当天，前夫听见了我的心声",
    genre="都市逆袭", duration_sec=30,
    characters=["林晚", "顾沉"], scene="民政局大厅")
print(to_markdown(board))
print(json.dumps(board["validation"], ensure_ascii=False))
