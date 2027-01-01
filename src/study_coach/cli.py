"""CLI: 解析口语高分包 md，做词块自测。"""
from __future__ import annotations

import argparse
import random
import re
import sys
from pathlib import Path


def parse_chunks(text: str) -> list[tuple[str, str, str]]:
    """从口语高分包 md 提取 (维度, 英文词组, 中文) 三元组。"""
    rows: list[tuple[str, str, str]] = []
    in_section = False
    for line in text.splitlines():
        if line.startswith("## 二、地道词组语料"):
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if not in_section or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        dim, en, zh = cells[0], cells[1], cells[2]
        if en.startswith("-") or "词组" in en:
            continue  # 表头/分隔行
        rows.append((dim, en, zh))
    return rows


def parse_golden(text: str) -> list[str]:
    """提取金句清单里的句子（去掉序号与加粗标记）。"""
    sentences: list[str] = []
    in_section = False
    for line in text.splitlines():
        if line.startswith("## 六、金句清单"):
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if not in_section:
            continue
        m = re.match(r"^\s*\d+\.\s+(.+)$", line)
        if m:
            sentences.append(re.sub(r"\*\*", "", m.group(1)).strip())
    return sentences


def run_quiz(path: Path, shuffle: bool) -> None:
    text = path.read_text(encoding="utf-8")
    chunks = parse_chunks(text)
    if not chunks:
        print(f"没有在 {path} 里找到词组语料表格")
        sys.exit(1)
    if shuffle:
        random.shuffle(chunks)
    print(f"词块自测 · 共 {len(chunks)} 条 · 看中文说英文，按 Enter 看答案\n")
    score = 0
    for i, (dim, en, zh) in enumerate(chunks, 1):
        print(f"[{i}/{len(chunks)}] {zh}（{dim}）")
        input("      → 说出英文后按 Enter…")
        print(f"      答案: {en}")
        ans = input("      答对了吗? (回车=对 / n=错): ").strip().lower()
        if ans != "n":
            score += 1
        print()
    print(f"完成！正确 {score}/{len(chunks)} ({score * 100 // max(len(chunks), 1)}%)。")
    print("错掉的词块明天再测一遍 —— 第 1/3/7 天各一次（间隔重复 v0.2 自动做）。")


def run_list(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    chunks = parse_chunks(text)
    golden = parse_golden(text)
    print(f"今日词块 {len(chunks)} 条：")
    for dim, en, zh in chunks:
        print(f"  [{dim}] {zh} → {en}")
    if golden:
        print(f"\n金句 {len(golden)} 条：")
        for s in golden:
            print(f"  • {s}")


def main(argv: list[str] | None = None) -> None:
    # Windows 控制台默认 GBK，统一用 UTF-8 输出，避免符号/生僻字崩溃
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="study-coach", description="口语词块自测")
    sub = parser.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("quiz", help="自测模式")
    q.add_argument("file", type=Path, help="口语高分包 md 路径")
    q.add_argument("--shuffle", action="store_true", help="打乱顺序")
    l = sub.add_parser("list", help="列出今日词块与金句")
    l.add_argument("file", type=Path, help="口语高分包 md 路径")
    args = parser.parse_args(argv)
    if args.cmd == "quiz":
        run_quiz(args.file, args.shuffle)
    else:
        run_list(args.file)


if __name__ == "__main__":
    main()
