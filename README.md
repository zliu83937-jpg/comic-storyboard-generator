# 漫剧分镜生成器 comic-storyboard-generator

输入一句话故事梗概，输出一集漫剧的完整分镜表（JSON + Markdown）：
每镜时长、景别、角色、场景、动作、对白、中英双语首帧提示词、
连续性锁定字段，并内置结构校验（总时长、字段完整、冲突前置）。

纯 Python 标准库，零依赖，Python 3.9+。

## 安装

```bash
git clone https://github.com/l88997766zh-alt/comic-storyboard-generator.git
cd comic-storyboard-generator
```

无需 pip 安装，直接运行即可。

## 用法

```bash
python -m comic_storyboard "离婚当天，前夫听见了我的心声" \
  --genre 都市逆袭 --duration 30 \
  --characters 林晚,顾沉 --scene 民政局大厅
```

生成 `storyboard.json` 和 `storyboard.md`。参数：

| 参数 | 说明 | 默认 |
|---|---|---|
| `synopsis` | 故事梗概（必填） | - |
| `--genre` | 都市逆袭/古风言情/悬疑惊悚/校园青春/玄幻修仙 | 都市逆袭 |
| `--duration` | 单集时长（秒） | 30 |
| `--characters` | 角色，逗号分隔 | 主角,对手 |
| `--scene` | 主场景 | 室内场景 |
| `--format` | json / md / both | both |
| `--out` | 输出文件名前缀 | storyboard |

## 分镜结构

固定六节拍：冲突钩子 → 处境交代 → 矛盾升级 → 转机出现 →
反击高潮 → 悬念结尾。首镜即冲突，前3秒抓住观众；
末镜留悬念，引导追更。每镜带连续性锁定字段
（角色/场景/色调），保证生成画面不跳戏。

## 作为库使用

```python
from comic_storyboard import generate_storyboard
board = generate_storyboard("废柴少年觉醒血脉", genre="玄幻修仙", duration_sec=60)
print(board["validation"])
```

## 示例与测试

```bash
python examples/example.py
python -m pytest tests/ -q   # 或 python -m unittest discover tests
```

## 许可证

MIT，见 [LICENSE](LICENSE)。
