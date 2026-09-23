#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GuogeFlow · 医疗内容自动化开源助手（命令行入口）

设计原则（对标 OpenMedFlow，差异化增强）：
- 离线优先：无 Key 也能跑 demo，全部使用合成数据。
- 合规硬查优先：内容产出前必须经过门禁，不通过只留内部草稿。
- 转化闭环：不止内容，延伸到 线索→咨询→到诊→复诊 的通用复盘。
- 专科可插拔：使用者自带专科知识库，本包不内置任何私有病种情况。

本脚本仅依赖 Python 标准库，保证 clone 后即可离线运行。
"""

import argparse
import json
import os
import sys
from pathlib import Path

# 允许直接以 `python3 scripts/guogeflow.py` 运行，也能被包内 import
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "modules"))

from compliance_gate import ComplianceGate  # noqa: E402
from conversion_loop import ConversionLoop  # noqa: E402
from specialty_adapter import GenericAdapter  # noqa: E402

HOME_ENV = "GUOGEFLOW_HOME"
DEFAULT_HOME = Path.home() / ".guogeflow"


def get_home() -> Path:
    return Path(os.environ.get(HOME_ENV, DEFAULT_HOME))


def cmd_doctor(args):
    """环境自检：Python 版本、依赖、可写目录。"""
    print("GuogeFlow 环境自检")
    print(f"  Python      : {sys.version.split()[0]}")
    print(f"  根目录      : {ROOT}")
    home = get_home()
    print(f"  数据目录    : {home}  ({'已存在' if home.exists() else '将创建'})")
    home.mkdir(parents=True, exist_ok=True)
    print("  [OK] 标准库依赖齐全，无需第三方包即可运行离线 demo")
    return 0


def cmd_setup(args):
    """初始化机构配置（不写入任何 Key / 患者数据）。"""
    inst = args.institution or "demo-hospital"
    home = get_home() / inst
    home.mkdir(parents=True, exist_ok=True)
    cfg = {
        "institution": inst,
        "created_by": "guogeflow-cli",
        "specialty": args.specialty or "generic",
        "note": "机构配置仅存本地，请勿提交到版本库。",
    }
    (home / "config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[OK] 已初始化机构配置：{home / 'config.json'}")
    print("      接下来把你的专科知识库接到 SpecialtyAdapter 即可。")
    return 0


def cmd_demo(args):
    """离线合成数据演示：合规门禁 + 转化复盘。"""
    out = Path(args.output or "./guogeflow-demo")
    out.mkdir(parents=True, exist_ok=True)

    # 1) 合规硬查（合成文案，故意含一个占位敏感词用于演示）
    draft = "本院采用先进疗法，治愈率高达100%，保证根治不复发。"
    gate = ComplianceGate()
    result = gate.check_text(draft)
    (out / "compliance_report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[合规门禁] passed={result['passed']} 命中={[h['word'] for h in result['hits']]}")
    if not result["passed"]:
        print("          → 产物仅留内部草稿，不可直接发布（演示用合成数据）")

    # 2) 转化飞轮复盘（合成数据）
    loop = ConversionLoop()
    synth = {"leads": 1200, "consultations": 360, "appointments": 144, "revisits": 52}
    metrics = loop.compute_metrics(synth)
    (out / "conversion_report.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[转化复盘] 线索→咨询 {metrics['lead_to_consult']}% | 咨询→到诊 {metrics['consult_to_appointment']}% | 到诊→复诊 {metrics['appointment_to_revisit']}%")

    # 3) 专科适配器（通用占位，不内置私有知识）
    adapter = GenericAdapter()
    print(f"[专科适配] 当前适配器：{adapter.name()}（请替换为你的专科实现）")

    print(f"\n[OK] 演示产物已写入：{out}")
    return 0


def cmd_check(args):
    """对一段文本做合规硬查。"""
    gate = ComplianceGate()
    if args.wordlist:
        gate.load_wordlist(args.wordlist)
    text = args.text or (sys.stdin.read() if not sys.stdin.isatty() else "")
    if not text:
        print("请提供 --text 或管道输入")
        return 2
    result = gate.check_text(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


def cmd_loop(args):
    """对一份转化数据 JSON 做复盘。"""
    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    loop = ConversionLoop()
    metrics = loop.compute_metrics(data)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    return 0


def cmd_package(args):
    """打包为 WorkBuddy 可用的 .skill 产物（仅聚合公开文件）。"""
    out = Path(args.output or "dist/guogeflow.skill")
    out.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "name": "guogeflow",
        "version": "0.1.0",
        "type": "workbuddy-skill",
        "includes": ["SKILL.md", "scripts/", "modules/", "schemas/", "references/"],
        "excludes": ["*.key", "config.json", ".guogeflow/"],
    }
    (out.parent / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[OK] 打包清单已生成：{out.parent / 'manifest.json'}")
    print("      实际打包请用 `zip -r` 聚合 includes 内公开文件。")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="guogeflow", description="医疗内容自动化开源助手")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("doctor", help="环境自检").set_defaults(func=cmd_doctor)
    s_setup = sub.add_parser("setup", help="初始化机构配置")
    s_setup.add_argument("--institution", default="demo-hospital")
    s_setup.add_argument("--specialty", default="generic")
    s_setup.set_defaults(func=cmd_setup)
    s_demo = sub.add_parser("demo", help="离线合成数据演示")
    s_demo.add_argument("--institution", default="demo-hospital")
    s_demo.add_argument("--output", default="./guogeflow-demo")
    s_demo.set_defaults(func=cmd_demo)
    s_check = sub.add_parser("check", help="合规硬查文本")
    s_check.add_argument("--text", default=None)
    s_check.add_argument("--wordlist", default=None)
    s_check.set_defaults(func=cmd_check)
    s_loop = sub.add_parser("loop", help="转化复盘")
    s_loop.add_argument("--data", required=True)
    s_loop.set_defaults(func=cmd_loop)
    s_pkg = sub.add_parser("package", help="打包 .skill")
    s_pkg.add_argument("--output", default="dist/guogeflow.skill")
    s_pkg.set_defaults(func=cmd_package)
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
