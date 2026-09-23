#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
compliance_gate.py · 合规硬查门禁（差异化核心模块）

与 OpenMedFlow「仅在 prompt 层声明边界」不同，GuogeFlow 把合规做成
可执行的硬查关卡：文本不通过则产物只能停留在内部草稿，不允许发布。

本文件内置的是「通用公开合规常识词库」（如《广告法》绝对化用语、
医疗广告常见禁用表达），属于行业公开知识，不含任何私有资产。
使用者应通过 --wordlist 接入自己机构/平台的专属词库。
"""

from __future__ import annotations

# 通用公开合规词库（占位级，非完整清单，仅用于演示与框架）
# 真实生产请替换为机构/平台官方词库文件。
DEFAULT_WORDS = [
    "国家级", "最高级", "最佳", "最好", "第一", "唯一", "顶级",
    "根治", "治愈率", "包治", "偏方", "秘方", "100%有效", "保证",
    "永久", "特效", "最先进", "无副作用", "永不复发", "药到病除",
]


class ComplianceGate:
    """医疗内容合规硬查门禁。"""

    def __init__(self, words: list[str] | None = None):
        self.words = list(words or DEFAULT_WORDS)

    def load_wordlist(self, path: str) -> int:
        """从外部文件加载词库（每行一词），返回加载条数。"""
        p = __import__("pathlib").Path(path)
        if not p.exists():
            raise FileNotFoundError(f"词库文件不存在：{path}")
        self.words = [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
        return len(self.words)

    def check_text(self, text: str) -> dict:
        """检查文本，返回结构化结果。

        Returns:
            {
              "passed": bool,
              "text": str,
              "hits": [{"word": str, "index": int}, ...],
              "suggestions": [str, ...],
              "policy": "硬查门禁：命中即不允许直接发布"
            }
        """
        hits = []
        for w in self.words:
            idx = text.find(w)
            while idx != -1:
                hits.append({"word": w, "index": idx})
                idx = text.find(w, idx + len(w))

        passed = len(hits) == 0
        suggestions = []
        if not passed:
            seen = {h["word"] for h in hits}
            suggestions.append("以下表述触发合规门禁，请改写为可验证、有出处、有边界的说法：")
            for w in sorted(seen):
                suggestions.append(f"  - 替换「{w}」：避免绝对化/疗效承诺类表述")
        return {
            "passed": passed,
            "text": text,
            "hits": hits,
            "suggestions": suggestions,
            "policy": "硬查门禁：命中即不允许直接发布",
        }


if __name__ == "__main__":
    import sys
    g = ComplianceGate()
    sample = sys.argv[1] if len(sys.argv) > 1 else "本院疗法最好，保证根治。"
    print(g.check_text(sample))
