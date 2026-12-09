# Pull Request 记录索引

| 编号 | 分支 | 标题 | 作者 | 审查者 | 合并方式 | 日期 |
| --- | --- | --- | --- | --- | --- | --- |
| [PR-01](PR-01-requirements-v1.md) | `docs/feature-proposal` → `main` | 需求文档 v1.0：背景、目标、功能需求与分工 | 雷佳望 | 孟帅 | `--no-ff` | 2026-11-30 |
| [PR-02](PR-02-requirements-v11.md) | `docs/feature-proposal` → `main` | 按选题审核意见扩写设计与测试章节（v1.1） | 雷佳望、孟帅 | 刘勇闯 | `--no-ff` | 2026-12-01 |
| [PR-03](PR-03-core-logic.md) | `feature/core-logic` → `main` | 位运算、机器数六步推导与行波进位加法器 | 刘勇闯 | 孟帅、雷佳望 | `--no-ff` | 2026-12-04 |
| [PR-04](PR-04-ieee754.md) | `feature/ieee754` → `main` | IEEE 754 单精度位域拆解与还原校验 | 刘勇闯 | 孟帅 | `--no-ff` | 2026-12-04 |
| [PR-05](PR-05-ui-layout.md) | `feature/ui-layout` → `main` | 深色主题、自绘组件与三个功能页面 | 王子轩、陈阳 | 孟帅、刘勇闯 | `--no-ff` | 2026-12-06 |
| [PR-06](PR-06-window-params.md) | `fix/window-params` → `main` | 修正默认窗口参数（**发生合并冲突**） | 孟帅 | 王子轩 | 冲突后手动合并 | 2026-12-06 |
| [PR-07](PR-07-overflow-rule.md) | `fix/overflow-rule` → `main` | 修正 OF 判据并补充边界回归测试 | 刘勇闯 | 孟帅、雷佳望 | `--no-ff` | 2026-12-07 |

## 审查约定

- 每个 PR 至少 1 名非作者 review；
- 审查重点：① 界面层是否混入位运算；② 是否补了对应测试；③ 是否引入第三方依赖；
- 合并前必须 `python -m unittest discover -s tests` 全绿；
- 合并统一使用 `git merge --no-ff`，保留分支拓扑，便于答辩时用 `git log --graph` 展示。
