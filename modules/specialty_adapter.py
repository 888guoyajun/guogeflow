#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
specialty_adapter.py · 专科可插拔接口（差异化核心模块）

OpenMedFlow 是通用空壳。GuogeFlow 提供「专科适配器」抽象：
使用者自带专科知识库（如皮肤科/眼科/中医），本包不内置任何
私有病种情况，也不泄露任何机构内部资料。

只需实现 SpecialtyAdapter 接口并注册即可。GenericAdapter 为占位实现。
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class SpecialtyAdapter(ABC):
    """专科知识库适配器接口。"""

    @abstractmethod
    def name(self) -> str:
        """返回适配器名称。"""

    @abstractmethod
    def load_knowledge(self, source: str) -> dict:
        """从 source 加载专科知识（由使用者提供，本包不提供私有库）。"""

    @abstractmethod
    def screen_patient_concern(self, text: str) -> dict:
        """识别患者顾虑，返回结构化结果（脱敏，不存储个体信息）。"""


class GenericAdapter(SpecialtyAdapter):
    """通用占位适配器：不内置任何专科私有知识。"""

    def name(self) -> str:
        return "GenericAdapter(占位)"

    def load_knowledge(self, source: str) -> dict:
        return {
            "loaded_from": source,
            "note": "请替换为你的专科实现，本适配器不含任何私有知识库。",
            "entries": [],
        }

    def screen_patient_concern(self, text: str) -> dict:
        return {
            "concern_detected": bool(text.strip()),
            "raw": text,
            "note": "通用占位：真实实现应基于你的专科知识库做语义识别。",
        }


# 注册表：使用者把自己的适配器加入这里
REGISTRY: dict[str, type[SpecialtyAdapter]] = {
    "generic": GenericAdapter,
}


def get_adapter(key: str = "generic") -> SpecialtyAdapter:
    cls = REGISTRY.get(key, GenericAdapter)
    return cls()


if __name__ == "__main__":
    a = get_adapter()
    print(a.name())
    print(a.screen_patient_concern("我这块皮肤颜色变浅了"))
