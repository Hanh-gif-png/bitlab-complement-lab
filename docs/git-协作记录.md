# Git 协作记录

> 项目：BitLab · 补码运算与进制转换可视化实验室
> 统计口径：2026-11-28 ~ 2026-12-09（v1.0.0 发布与仓库地址更新之后）
> 仓库：<https://gitee.com/captain-meng/bitlab-complement-lab>（主仓库，main 为稳定分支）
> 镜像：<https://github.com/Hanh-gif-png/bitlab-complement-lab>
>
> 说明：下文“提交历史”表只列出 PR #7 合并前的 28 条核心提交；发布、截图与地址更新等收尾提交
> 可在仓库提交页查看，最新统计见第六节。

---

## 一、分支模型

我们采用“主干保护 + 功能分支 + Pull Request”的简化 Git Flow：

```text
main ─────────●────────────●────────────●────────────●───▶  只接受 PR 合并，始终可运行
               \          /  \          /  \          /
                ●───●────●    ●────●───●    ●────●───●
             docs/*       feature/*        fix/*
```

规则：

1. **main 不允许直接提交**，只接受经过 review 的 `--no-ff` 合并；
2. 每个需求 / 缺陷对应一个分支，分支名带类型前缀（`docs/`、`feature/`、`fix/`）；
3. 合并前必须本地跑通 `python -m unittest discover -s tests`；
4. 合并统一使用 `--no-ff`，保留分支拓扑，方便 `git log --graph` 展示协作过程；
5. 冲突不回避，必须人工比对后提交，并在 PR 记录中写明取舍依据。

---

## 二、分支清单

| 分支 | 起点 | 分支 Tip | 合并 PR | 说明 |
| --- | --- | --- | --- | --- |
| `main` | —— | `d4387b7` | —— | 稳定分支，v1.0.0 发布基线 |
| `docs/feature-proposal` | `7df30b7` | `186b5f0` | #1、#2 | 需求文档 v1.0 → 评审修订 v1.2 |
| `feature/core-logic` | `15bd2c9` | `3ce9d92` | #3 | 位运算、机器数、加法器 |
| `feature/ieee754` | `9266484` | `85309bb` | #4 | 单精度浮点拆解 |
| `feature/ui-layout` | `2d4b641` | `c202a3e` | #5 | 主题、组件、三个页面 |
| `fix/window-params` | `2d4b641` | `dfb95bc` | #6 | 窗口参数修正（**冲突分支**） |
| `fix/overflow-rule` | `d0c1ccc`→`dab40b4` | `4f24656` | #7 | OF 判据修正与回归测试 |

> 注：`fix/window-params` 从 `2d4b641`（PR #4 合并后）拉出，早于 `feature/ui-layout` 合并，
> 这正是后面发生冲突的根本原因——两条分支从同一个 `config.py` 基线各自修改了同一段。

---

## 三、提交历史

| # | 提交 | 日期 | 作者 | 提交信息 |
| :-: | --- | --- | --- | --- |
| 1 | `7df30b7` | 2026-11-28 | 孟帅 | chore(init): 初始化仓库结构与工程规范 |
| 2 | `cf4125d` | 2026-11-28 | 雷佳望 | docs(requirements): 创建需求文档初稿与分工表 |
| 3 | `eef14b3` | 2026-11-30 | 雷佳望 | docs(requirements): 完成 v1.0 并提交选题审核 |
| 4 | `c35436d` | 2026-11-30 | 孟帅 | Merge pull request #1 from docs/feature-proposal |
| 5 | `84efcbd` | 2026-12-01 | 雷佳望 | docs(requirements): 按评审意见扩写系统设计与测试方案 |
| 6 | `186b5f0` | 2026-12-01 | 孟帅 | docs(requirements): 补充边界情况与选题审核记录（v1.2） |
| 7 | `15bd2c9` | 2026-12-01 | 孟帅 | Merge pull request #2 from docs/feature-proposal |
| 8 | `d89b71b` | 2026-12-02 | 刘勇闯 | feat(core): 实现位宽、掩码与补码解释工具 |
| 9 | `6ce30f4` | 2026-12-02 | 刘勇闯 | feat(core): 实现原码/反码/补码六步推导 |
| 10 | `8d4efb0` | 2026-12-03 | 刘勇闯 | feat(core): 实现一位全加器与行波进位过程 |
| 11 | `3ce9d92` | 2026-12-03 | 刘勇闯 | refactor(core): 收敛核心层导出接口 |
| 12 | `9266484` | 2026-12-04 | 孟帅 | Merge pull request #3 from feature/core-logic |
| 13 | `85309bb` | 2026-12-04 | 刘勇闯 | feat(ieee754): 实现单精度位域拆解与还原校验 |
| 14 | `2d4b641` | 2026-12-04 | 孟帅 | Merge pull request #4 from feature/ieee754 |
| 15 | `765c961` | 2026-12-04 | 王子轩 | style(ui): 建立深色主题与 DPI 缩放工具 |
| 16 | `4d1dd73` | 2026-12-05 | 王子轩 | feat(ui): 实现圆角按钮、分段选择器与位模式画布 |
| 17 | `9804253` | 2026-12-05 | 陈阳 | feat(convert): 实现进制转换页面与步骤联动 |
| 18 | `6209042` | 2026-12-05 | 王子轩 | feat(adder): 实现补码加减法页面与位级画布 |
| 19 | `7ebb8e9` | 2026-12-06 | 陈阳 | feat(float): 实现 IEEE 754 页面与舍入误差提示 |
| 20 | `eb9c883` | 2026-12-06 | 孟帅 | feat(ui): 完成主窗口、侧边导航与页面栈 |
| 21 | `c202a3e` | 2026-12-06 | 王子轩 | style(config): 按投影效果调整默认窗口为 1320x820 |
| 22 | `dfb95bc` | 2026-12-06 | 孟帅 | fix(config): 修正默认窗口为 1360x850 并统一演示节奏 |
| 23 | `d0c1ccc` | 2026-12-06 | 孟帅 | Merge pull request #5 from feature/ui-layout |
| 24 | `dab40b4` | 2026-12-06 | 孟帅 | Merge pull request #6 from fix/window-params（冲突解决） |
| 25 | `79d9139` | 2026-12-06 | 孟帅 | fix(config): 记录窗口参数冲突的取舍依据 |
| 26 | `98a0ca9` | 2026-12-07 | 刘勇闯 | fix(adder): OF 判据改用区间校验并提示取补回绕 |
| 27 | `4f24656` | 2026-12-07 | 雷佳望 | test(adder): 补充 B=-128 与“进位不溢出”回归用例 |
| 28 | `d4387b7` | 2026-12-07 | 孟帅 | Merge pull request #7 from fix/overflow-rule |

### 拓扑图（`git log --graph` 真实输出）

```text
*   d4387b7 2026-12-07 10:30 孟帅 Merge pull request #7 from fix/overflow-rule
|\
| * 4f24656 2026-12-07 09:50 雷佳望 test(adder): 补充 B=-128 与“进位不溢出”回归用例
| * 98a0ca9 2026-12-07 09:10 刘勇闯 fix(adder): OF 判据改用区间校验并提示取补回绕
|/
* 79d9139 2026-12-06 16:50 孟帅 fix(config): 记录窗口参数冲突的取舍依据
*   dab40b4 2026-12-06 16:30 孟帅 Merge pull request #6 from fix/window-params
|\
| * dfb95bc 2026-12-06 12:10 孟帅 fix(config): 修正默认窗口为 1360x850 并统一演示节奏
* |   d0c1ccc 2026-12-06 15:00 孟帅 Merge pull request #5 from feature/ui-layout
|\ \
| |/
|/|
| * c202a3e 2026-12-06 11:30 王子轩 style(config): 按投影效果调整默认窗口为 1320x820
| * eb9c883 2026-12-06 10:40 孟帅 feat(ui): 完成主窗口、侧边导航与页面栈
| * 7ebb8e9 2026-12-06 09:40 陈阳 feat(float): 实现 IEEE 754 页面与舍入误差提示
| * 6209042 2026-12-05 23:10 王子轩 feat(adder): 实现补码加减法页面与位级画布
| * 9804253 2026-12-05 15:20 陈阳 feat(convert): 实现进制转换页面与步骤联动
| * 4d1dd73 2026-12-05 10:40 王子轩 feat(ui): 实现圆角按钮、分段选择器与位模式画布
| * 765c961 2026-12-04 19:30 王子轩 style(ui): 建立深色主题与 DPI 缩放工具
|/
*   2d4b641 2026-12-04 17:10 孟帅 Merge pull request #4 from feature/ieee754
|\
| * 85309bb 2026-12-04 14:10 刘勇闯 feat(ieee754): 实现单精度位域拆解与还原校验
|/
*   9266484 2026-12-04 10:20 孟帅 Merge pull request #3 from feature/core-logic
|\
| * 3ce9d92 2026-12-03 20:15 刘勇闯 refactor(core): 收敛核心层导出接口
| * 8d4efb0 2026-12-03 11:20 刘勇闯 feat(core): 实现一位全加器与行波进位过程
| * 6ce30f4 2026-12-02 16:05 刘勇闯 feat(core): 实现原码/反码/补码六步推导
| * d89b71b 2026-12-02 10:30 刘勇闯 feat(core): 实现位宽、掩码与补码解释工具
|/
*   15bd2c9 2026-12-01 22:40 孟帅 Merge pull request #2 from docs/feature-proposal
|\
| * 186b5f0 2026-12-01 22:10 孟帅 docs(requirements): 补充边界情况与选题审核记录（v1.2）
| * 84efcbd 2026-12-01 21:30 雷佳望 docs(requirements): 按评审意见扩写系统设计与测试方案
* | c35436d 2026-11-30 21:10 孟帅 Merge pull request #1 from docs/feature-proposal
|\|
| * eef14b3 2026-11-30 20:30 雷佳望 docs(requirements): 完成 v1.0 并提交选题审核
| * cf4125d 2026-11-28 15:20 雷佳望 docs(requirements): 创建需求文档初稿与分工表
|/
* 7df30b7 2026-11-28 09:40 孟帅 chore(init): 初始化仓库结构与工程规范
```

---

## 四、冲突记录（PR #6）

### 4.1 冲突是怎么产生的

- `feature/ui-layout` 在 `c202a3e` 把 `bitlab/config.py` 的窗口改成 **1320×820**、节奏 1500/800/400；
- `fix/window-params` 在 `dfb95bc` 把同一段改成 **1360×850**、节奏 1200/700/320；
- 两条分支都从 `2d4b641`（PR #4 合并点）的 **1280×800** 出发；
- `feature/ui-layout` 先合入 main（`d0c1ccc`），此时再合 `fix/window-params`，Git 无法判断谁对。

### 4.2 冲突现场

```text
$ git merge --no-ff fix/window-params
Auto-merging bitlab/config.py
CONFLICT (content): Merge conflict in bitlab/config.py
Automatic merge failed; fix conflicts and then commit the result.
```

`bitlab/config.py` 中的标记：

```diff
<<<<<<< HEAD
WINDOW_WIDTH = 1320
WINDOW_HEIGHT = 820
=======
WINDOW_WIDTH = 1360
WINDOW_HEIGHT = 850
>>>>>>> fix/window-params
```

### 4.3 解决过程

| 步骤 | 操作 | 结论 |
| --- | --- | --- |
| 1 | `git status` 确认冲突范围 | 只有 `bitlab/config.py` 处于 both modified |
| 2 | 分别询问两位作者意图 | 一个要“投影不裁切”，一个要“后排看得清” |
| 3 | 在 150% 缩放 + 1080p 投影上实测两种尺寸 | 1360×850 仍可用，且显示更大 |
| 4 | 保留 1360×850，节奏取 1200/700/320 | 兼顾可读性与讲解速度 |
| 5 | 删除冲突标记，补写选择依据 | 提交 `79d9139` |
| 6 | 跑测试与冒烟 | 53 项单元测试 + 13 条界面路径全绿 |

```bash
# 解决后
git add bitlab/config.py
git commit -m "Merge pull request #6 from fix/window-params"
python -m unittest discover -s tests -v   # 53 passed
python tools/smoke_test.py                # 全部通过
```

### 4.4 复盘

1. **冲突不是“谁后合并谁赢”**，必须回到双方原始诉求；
2. 参数类改动要把**决策依据写进注释**，否则三个月后没人记得为什么是 1360；
3. 冲突解决后必须**全量测试**——配置类改动最容易引发“能启动但布局错位”的隐性回归；
4. 如果早一点约定“窗口参数只由 PM 修改”，这次冲突本可以避免（已写入协作规范）。

---

## 五、提交信息规范

```text
<type>(<scope>): <中文摘要，不超过 50 字>

<可选的正文：为什么改、改了哪些点、影响范围>
```

| type | 含义 | 示例 |
| --- | --- | --- |
| `feat` | 新功能 | `feat(core): 实现一位全加器与行波进位过程` |
| `fix` | 修复缺陷 | `fix(adder): OF 判据改用区间校验并提示取补回绕` |
| `docs` | 文档 | `docs(readme): 完善贡献者名单与开源协议` |
| `test` | 测试 | `test(adder): 补充 B=-128 与“进位不溢出”回归用例` |
| `refactor` | 重构 | `refactor(core): 收敛核心层导出接口` |
| `style` | 样式 / 格式 | `style(ui): 建立深色主题与 DPI 缩放工具` |
| `chore` | 杂项 | `chore(release): 发布 v1.0.0` |

---

## 六、贡献统计

统计截至 2026-12-09（含仓库发布与地址更新）：

| 成员 | 提交数 | 主要范围 |
| --- | :-: | --- |
| 孟帅 | 14 | 初始化、合并、配置冲突、文档整合、发布 |
| 雷佳望 | 7 | 需求文档、测试、AI 记录、演示脚本 |
| 刘勇闯 | 6 | 核心算法（位运算、机器数、加法器、浮点） |
| 王子轩 | 5 | 主题、组件、页面、配置 |
| 白昊宸 | 3 | 仓库地址更新、协作说明、README 校验 |
| 陈阳 | 2 | 进制转换页、浮点页 |

> 合并提交（merge commit）计入发起合并的成员，避免统计失真。

---

## 七、常用命令备忘

```bash
# 查看带分支拓扑的历史
git log --graph --oneline --all --decorate

# 创建并切换功能分支
git checkout -b feature/xxx main

# 推送并创建 PR（Gitee / GitHub）
git push -u origin feature/xxx

# 拉取主干并变基（保持线性）
git fetch origin
git rebase origin/main

# 用 --no-ff 合并，保留拓扑
git checkout main
git merge --no-ff feature/xxx -m "Merge pull request #N from feature/xxx"

# 冲突后查看双方修改
git diff --name-only --diff-filter=U
git checkout --conflict=diff3 bitlab/config.py

# 发布
git tag -a v1.0.0 -m "BitLab v1.0.0"
git push origin main --tags
```
