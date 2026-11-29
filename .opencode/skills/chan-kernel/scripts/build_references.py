"""Generate skill reference files from 00_缠论内核唯一规范.md.

Run from anywhere:
    python .opencode/skills/chan-kernel/scripts/build_references.py

The generated files are verbatim excerpts. Do not edit them by hand.
"""

from __future__ import annotations

import sys
from pathlib import Path

DOCS = Path(r"D:\工作\codex-chan\缠论内核资料汇编")
DOC00 = DOCS / "00_缠论内核唯一规范.md"
SKILL = Path(__file__).resolve().parent.parent
REF = SKILL / "references"


def section(text: str, start: str, end: str | None = None) -> str:
    i = text.index(start)
    if end is None:
        return text[i:].rstrip() + "\n"
    j = text.index(end, i + len(start))
    return text[i:j].rstrip() + "\n"


def main() -> int:
    if not DOC00.exists():
        print(f"missing: {DOC00}")
        return 1
    t = DOC00.read_text(encoding="utf-8")
    REF.mkdir(parents=True, exist_ok=True)

    decisions = section(t, "## 30. 裁决登记", "## 附录 A：诊断码全集")
    (REF / "decisions.md").write_text(
        "# 已裁决默认（自 00 §30 生成）\n\n"
        "> 本文件由 `scripts/build_references.py` 从 `00_缠论内核唯一规范.md` 逐字提取；"
        "不要手改。规范变更后重新生成并更新哈希。\n\n" + decisions,
        encoding="utf-8",
    )

    parts = [
        section(t, "## 3. 数据契约", "## 4. 时间、状态、版本与血缘"),
        section(t, "### 4.3 对象元数据", "---\n\n## 5. 级别与基例"),
        section(t, "### 5.1 基例", "### 5.2 递归"),
        section(t, "### 17.6 证书两层", "### 17.7 输出"),
        section(t, "## 24. 配置", "## 25. 执行、风险、组合与适用域"),
        section(t, "### 25.1 可执行性", "### 25.2 风险预算"),
        section(t, "## 附录 A：诊断码全集", "## 附录 B：课次证据索引"),
    ]
    (REF / "contracts.md").write_text(
        "# 对象、配置与诊断契约（自 00 生成）\n\n"
        "> 由 `scripts/build_references.py` 逐字提取；不要手改。\n\n" + "\n\n".join(parts),
        encoding="utf-8",
    )

    accept = "\n\n".join([
        section(t, "### 27.3 必须测试", "### 27.4 黄金用例"),
        section(t, "### 27.4 黄金用例", "### 27.5 数值向量"),
        section(t, "## 28. 验收与发布", "## 29. 禁止事项"),
    ])
    (REF / "acceptance.md").write_text(
        "# 验收清单（自 00 生成）\n\n"
        "> 由 `scripts/build_references.py` 逐字提取；不要手改。\n\n" + accept,
        encoding="utf-8",
    )

    for name in ("decisions.md", "contracts.md", "acceptance.md"):
        p = REF / name
        print(f"wrote {p} ({len(p.read_text(encoding='utf-8').splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
