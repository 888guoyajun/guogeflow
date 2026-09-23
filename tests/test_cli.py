#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GuogeFlow 核心模块单元测试（离线，无外部依赖）。"""

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "modules"))

from compliance_gate import ComplianceGate  # noqa: E402
from conversion_loop import ConversionLoop  # noqa: E402
from specialty_adapter import get_adapter, GenericAdapter  # noqa: E402


class TestComplianceGate(unittest.TestCase):
    def test_clean_text_passes(self):
        g = ComplianceGate()
        r = g.check_text("本周门诊时间调整，欢迎预约咨询。")
        self.assertTrue(r["passed"])
        self.assertEqual(r["hits"], [])

    def test_sensitive_text_blocked(self):
        g = ComplianceGate()
        r = g.check_text("本院疗法最好，保证根治不复发。")
        self.assertFalse(r["passed"])
        words = {h["word"] for h in r["hits"]}
        self.assertIn("根治", words)
        self.assertIn("最好", words)

    def test_custom_wordlist(self):
        g = ComplianceGate()
        g.words = ["绝对有效"]
        r = g.check_text("这个方案绝对有效")
        self.assertFalse(r["passed"])


class TestConversionLoop(unittest.TestCase):
    def test_metrics(self):
        loop = ConversionLoop()
        m = loop.compute_metrics(
            {"leads": 1000, "consultations": 400, "appointments": 120, "revisits": 30}
        )
        self.assertEqual(m["lead_to_consult"], 40.0)
        self.assertEqual(m["consult_to_appointment"], 30.0)
        self.assertIn("bottleneck", m)

    def test_missing_field_raises(self):
        loop = ConversionLoop()
        with self.assertRaises(ValueError):
            loop.compute_metrics({"leads": 1})


class TestSpecialtyAdapter(unittest.TestCase):
    def test_generic_adapter(self):
        a = get_adapter("generic")
        self.assertIsInstance(a, GenericAdapter)
        self.assertIn("不含任何私有知识库", a.load_knowledge("x")["note"])

    def test_unknown_falls_back(self):
        a = get_adapter("does-not-exist")
        self.assertIsInstance(a, GenericAdapter)


if __name__ == "__main__":
    unittest.main()
