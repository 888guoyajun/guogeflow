# 医疗内容自动化开源助手 GuogeFlow

> 从找选题、写图文、做视频，到 **合规硬查门禁** 与 **到诊转化闭环**，一个助手全部跑通。

面向医疗机构新媒体负责人 / 医生 IP 团队的开源 AI 内容生产系统。它不是一个自然语言入口背后堆 18 个按钮，而是把「公开情报 → 选题判断 → 图文短视频生产 → 合规门禁 → 转化复盘」连成闭环。

本项目是对同类工具（如 OpenMedFlow）的**差异化开源实现**：在合规与转化两段做出实质增强，同时坚持「离线优先、专科可插拔、不内置任何私有资产」。

## 为什么另起一个开源项目

| 维度 | 通用医疗内容 Skill | **GuogeFlow** |
|------|------------------|---------------|
| 合规 | prompt 层声明边界 | **可执行的硬查门禁**：命中即禁止发布 |
| 闭环 | 止于内容 / 咨询 | **延伸到 线索→咨询→到诊→复诊** 复盘 |
| 专科 | 通用空壳 | **专科可插拔**：你自带知识库，本包不留私有库 |
| 数据 | 需注册多家 API | **离线优先**：无 Key 也能跑合成数据 demo |

## 三分钟开始

```bash
python3 scripts/guogeflow.py doctor
python3 scripts/guogeflow.py setup --institution demo-hospital --specialty generic
python3 scripts/guogeflow.py demo --institution demo-hospital --output ./guogeflow-demo
```

离线演示不需要任何 Key，不调用付费接口，使用的全部是合成数据。

也可以直接作为 WorkBuddy Skill 安装：

```bash
git clone https://github.com/888guoyajun/guogeflow.git ~/.workbuddy/skills/guogeflow
```

## 五种模式

- **情报雷达**：公开内容采集、账号追踪、舆情和评论顾虑扫描（数据源由你接入）。
- **选题策划**：把信号变成有证据、有边界、可承接的选题。
- **内容创作**：图文、口播稿、分镜、封面与视频生成计划。
- **合规门禁（核心）**：发布前硬性检查，命中敏感词 / 疗效承诺则只留内部草稿。
- **转化复盘**：区分内容指标、业务指标，识别 线索→咨询→到诊→复诊 的瓶颈。

## 郭哥 AI 工作台竞品库

竞品库页面集成包位于 [`integrations/guoge-workbench/competitor-library/`](integrations/guoge-workbench/competitor-library/)。它连接低粉爆款账号快照，支持手动新增、标签编辑、账号删除、批量检查、更新记录和爆款发现。专题分类包含医生 IP、患者号、患者案例、郭哥 AI 数字人、医疗短剧、医疗科普、治疗记录、医美咨询、门店活动、AI 获客和 AI 工具与工作流。账号详情中的每条作品可直接生成医生 IP 选题、患者故事改写或医疗短剧脚本草稿，并复制或下载为 TXT。草稿可保存为结构化选题卡，支持修改、复制，并通过本机 URL 或 JSON 导入郭哥 AI 工作台的 IP 创作任务列表。静态线上版本由 `.github/workflows/pages.yml` 部署，入口是 `https://888guoyajun.github.io/guogeflow/competitors/`。跨设备同步通过 GitHub Contents API 写入 `data/competitor-state.json`，需要在页面中配置 Fine-grained Token。

## 私有数据

机构配置、运行状态和回流结果默认保存在 `~/.guogeflow/<机构代号>/`（可用 `GUOGEFLOW_HOME` 改变位置）。公开 Skill 包**不包含机构资料、患者数据或 Key**。

## 安全边界

默认不自动发布、不投放、不调预算、不触达患者、不写 CRM。付费生成、外部写入和发布必须明确授权。事实、隐私、版权或媒体门禁未通过时，产物只能停留在内部草稿。

## 测试与打包

```bash
python3 -m unittest discover -s tests -v
python3 scripts/guogeflow.py package --output dist/guogeflow.skill
```

## License

MIT License，版权归 **郭亚军（郭哥AI）** 所有。使用者接入的第三方 API、模型、公开平台内容分别受其自身条款约束。

## 关于作者

- **作者**：郭亚军（品牌「郭哥AI·」），民营医疗新媒体运营负责人、AI 工程化实践者。
- **项目主页 / 作者主页**：https://guogeai.com
- **开源协议**：MIT —— 可自由使用、修改、分发，须保留版权声明与许可声明。
- **品牌**：GuogeFlow 是「郭哥AI·」开源工具矩阵的一员，对标 OpenMedFlow 的差异化实现（合规硬查 + 到诊转化飞轮 + 专科可插拔）。

## 参与共建

欢迎提交 Issue 和 Pull Request。优先欢迎四类贡献：

- 新的合规词库 / 脱敏规则（请使用公开合规知识，勿提交机构私密词表）
- 专科适配器实现（继承 `SpecialtyAdapter`，自带知识库）
- 转化复盘指标扩展
- 完全匿名化的失败案例与测试

**请勿提交**：患者信息、机构密钥、无权公开的内容素材、任何私有病种情况。
