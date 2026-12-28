# 郭哥工作台竞品库

这是郭哥 AI 工作台的竞品库页面集成包。页面读取工作台 `/competitors/data` 接口提供的低粉爆款账号快照，并在浏览器本地保存账号维护状态。

## 已包含能力

- 全部、有更新、待处理三种账号状态
- 账号标签和专题标签筛选
- 低粉爆款发现
- 手动新增账号
- 账号标签和主页编辑
- 账号删除，原始快照不会被修改
- 勾选多个账号后批量标记已检查
- 标记已检查并以检查时快照计算后续更新
- 新增账号、标签编辑、删除和检查操作的更新记录
- GitHub Pages 静态部署
- GitHub Contents API 跨设备同步

## 接入方式

将 `index.html`、`app.js`、`ui.css` 放入工作台的 `竞品库/` 目录，将 `competitors.py` 放到工作台根目录，并在工作台服务器中注册 `/competitors` 页面和 `/competitors/data` 接口。`competitors.py` 依赖工作台现有的 `hits.py` 数据读取模块。

手动账号、标签覆盖、删除标记和检查记录默认使用浏览器 `localStorage` 保存。配置 GitHub Fine-grained Token 后，点击“推送到 GitHub”会合并写入 `data/competitor-state.json`，其他设备配置同一仓库后即可拉取。原始低粉爆款快照保持只读。公开仓库中的同步文件对仓库可见，涉及敏感账号资料时应使用私有仓库。
