"""cli.py 的最小测试。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from study_coach.cli import parse_chunks, parse_golden  # noqa: E402

SAMPLE = """# 口语高分包 · 2027-01-02 · 话题 02：Study or Work

## 二、地道词组语料（20 个 · 以词组为主）

| 维度 | 词组 | 中文 |
|---|---|---|
| 学习 | (hit the books) | 埋头苦读 |
| 工作 | (wear many hats) | 身兼多职 |

## 六、金句清单（红标句 · 背到脱口而出）

1. It's a **means to an end** — the job **pays the bills**.
2. I'd rather **wear many hats** than be **pigeonholed into one tiny role**.
"""


def test_parse_chunks():
    chunks = parse_chunks(SAMPLE)
    assert chunks == [
        ("学习", "(hit the books)", "埋头苦读"),
        ("工作", "(wear many hats)", "身兼多职"),
    ]


def test_parse_golden():
    golden = parse_golden(SAMPLE)
    assert len(golden) == 2
    assert golden[0].startswith("It's a means to an end")
    assert "**" not in golden[0]
