"""命令行入口：python -m comic_storyboard --help"""
import argparse, json, sys
from .generator import generate_storyboard, to_markdown, GENRES


def main(argv=None):
    p = argparse.ArgumentParser(prog="comic-storyboard", description="漫剧分镜生成器")
    p.add_argument("synopsis", help="故事梗概，一句话即可")
    p.add_argument("--genre", default="都市逆袭", choices=list(GENRES), help="题材")
    p.add_argument("--duration", type=int, default=30, help="单集时长（秒），默认30")
    p.add_argument("--characters", default="主角,对手", help="角色，逗号分隔")
    p.add_argument("--scene", default="室内场景", help="主场景")
    p.add_argument("--format", choices=["json", "md", "both"], default="both")
    p.add_argument("--out", default="storyboard", help="输出文件名前缀")
    a = p.parse_args(argv)
    board = generate_storyboard(a.synopsis, a.genre, a.duration,
                                [c.strip() for c in a.characters.split(",") if c.strip()],
                                a.scene)
    if a.format in ("json", "both"):
        with open(f"{a.out}.json", "w", encoding="utf-8") as f:
            json.dump(board, f, ensure_ascii=False, indent=2)
        print(f"已写入 {a.out}.json")
    if a.format in ("md", "both"):
        with open(f"{a.out}.md", "w", encoding="utf-8") as f:
            f.write(to_markdown(board))
        print(f"已写入 {a.out}.md")
    v = board["validation"]
    print(f"校验：{'通过' if v['ok'] else '未通过 ' + '; '.join(v['errors'])}"
          f"（{v['shot_count']}镜，合计{v['total_duration_sec']}s）")
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
