#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conversion_loop.py · 转化飞轮框架（差异化核心模块）

OpenMedFlow 的闭环止于「内容/咨询」。GuogeFlow 把闭环延伸到经营侧：
线索 → 咨询 → 到诊 → 复诊，并提供通用复盘指标与模板。

所有输入输出均为脱敏后的聚合计数（不含任何患者个体信息）。
使用者用自己机构的真实聚合数据填充即可。
"""

from __future__ import annotations


class ConversionLoop:
    """线索到复诊的通用转化复盘。"""

    REQUIRED = ("leads", "consultations", "appointments", "revisits")

    def compute_metrics(self, data: dict) -> dict:
        """计算各阶段转化率。

        Args:
            data: {"leads": int, "consultations": int,
                   "appointments": int, "revisits": int}
        Returns:
            含各阶段转化率与瓶颈提示的 dict。
        """
        for k in self.REQUIRED:
            if k not in data:
                raise ValueError(f"缺少字段：{k}")
        leads, cons, apps, rev = (
            data["leads"], data["consultations"],
            data["appointments"], data["revisits"],
        )
        safe = lambda a, b: round(100.0 * a / b, 2) if b else 0.0
        metrics = {
            "leads": leads,
            "consultations": cons,
            "appointments": apps,
            "revisits": rev,
            "lead_to_consult": safe(cons, leads),
            "consult_to_appointment": safe(apps, cons),
            "appointment_to_revisit": safe(rev, apps),
            "lead_to_appointment": safe(apps, leads),
        }
        # 瓶颈识别：找出转化率最低的一段
        stages = [
            ("线索→咨询", metrics["lead_to_consult"]),
            ("咨询→到诊", metrics["consult_to_appointment"]),
            ("到诊→复诊", metrics["appointment_to_revisit"]),
        ]
        bottleneck = min(stages, key=lambda x: x[1])
        metrics["bottleneck"] = bottleneck[0]
        metrics["bottleneck_hint"] = self._hint(bottleneck[0])
        return metrics

    @staticmethod
    def _hint(stage: str) -> str:
        return {
            "线索→咨询": "线索质量或首响速度待优化（建议接秒级分发）",
            "咨询→到诊": "咨询话术/邀约钩子待优化（建议强化信任与紧迫感）",
            "到诊→复诊": "诊后管理与复诊提醒待优化（建议建复诊回访机制）",
        }.get(stage, "请结合业务进一步分析")


if __name__ == "__main__":
    import json
    demo = {"leads": 1200, "consultations": 360, "appointments": 144, "revisits": 52}
    print(json.dumps(ConversionLoop().compute_metrics(demo), ensure_ascii=False, indent=2))
