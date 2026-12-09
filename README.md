# BitLab · 补码运算与进制转换可视化实验室

> 用一台“看得见进位”的虚拟寄存器，把补码、进制转换和 IEEE 754 从课本插图变成可以单步回放的动画。
>
> **主仓库（Gitee）**：<https://gitee.com/captain-meng/bitlab-complement-lab>
> **镜像（GitHub）**：<https://github.com/Hanh-gif-png/bitlab-complement-lab>

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-4CC9F0)
![Tests](https://img.shields.io/badge/tests-53%20passed-3DDC97)
![License](https://img.shields.io/badge/license-MIT-A78BFA)
![Dependencies](https://img.shields.io/badge/dependencies-0-FFC857)

---

## 目录

- [项目简介](#项目简介)
- [三个亮点](#三个亮点)
- [功能特性](#功能特性)
- [运行截图](#运行截图)
- [快速开始](#快速开始)
- [使用指南](#使用指南)
- [项目结构](#项目结构)
- [测试](#测试)
- [Git 协作记录](#git-协作记录)
- [团队分工](#团队分工)
- [贡献者名单](#贡献者名单)
- [开源协议](#开源协议)
- [常见问题](#常见问题)

---

## 项目简介

**BitLab** 是《计算机与专业基础研讨》综合实验的小组作品：一个用 Python + Tkinter 编写的桌面演示程序，
把“机器数”这一章里最容易讲不清的三件事做成了可交互的实验室。

1. **补码是怎么算出来的** —— 输入任意整数，六步推导原码、反码、补码，每一步都有中文解释；
2. **两个正数相加为什么会变负数** —— 逐位行波进位动画，实时显示 CF / OF / SF / ZF，并解释“进位 ≠ 溢出”；
3. **0.1 为什么存不准** —— IEEE 754 单精度位域拆解，看到符号、阶码、尾数的每一颗比特。

程序**零第三方依赖**，`python main.py` 即可运行，适合课堂投屏，也适合课后自己验证作业题。

---

## 三个亮点

| 亮点 | 说明 |
| --- | --- |
| 🎬 **逐位动画，不是静态位图** | 每一次进位都被画出来：进位链、当前列高亮、当前全加器的 a/b/c/Σ/c′ 五个量同步刷新 |
| 🎯 **专治“进位 = 溢出”的误解** | 内置 `-6 + (-3)`（有进位、不溢出）与 `100 + 28`（无进位、溢出）两个反例，一键切换、红绿对照 |
| 🧪 **算法与界面彻底分离** | 核心层不 import tkinter，53 项单元测试覆盖 4 位全部加减法组合、8 位抽样、浮点边界 |

---

## 功能特性

| 模块 | 功能 | 说明 |
| --- | --- | --- |
| 进制转换 | 数值输入 | 支持十进制、`0x`、`0b`、`0o`，带正负号 |
| | 位宽切换 | 4 / 8 / 16 / 32 位，切换后自动收敛越界值 |
| | 六步推导 | 取绝对值 → 定符号位 → 原码 → 反码 → 补码 → 按权展开校验 |
| | 进制对照 | 二进制 / 八进制 / 十进制（有符号、无符号）/ 十六进制 |
| | 除基取余 | 二进制与十六进制的短除法竖式，从下往上读余数 |
| 补码加减法 | 逐位执行 | 单步 / 自动播放（三档速度）/ 重置 |
| | 进位链 | 每一位的进位 `cᵢ` 实时显示，最高位进位单独标注 |
| | 当前全加器 | 显示 `a ⊕ b ⊕ c = Σ`、`c′` 与“1 的个数” |
| | 四个标志位 | CF / OF / SF / ZF，附一句话解释与高亮 |
| | 结果对照 | 有符号、无符号、十六进制、数学结果，溢出时标红并说明回绕 |
| IEEE 754 | 位域拆解 | 符号 1 位 / 阶码 8 位 / 尾数 23 位，三段着色 |
| | 七步推导 | 取符号 → 二进制 → 规格化 → 求阶码 → 取尾数 → 拼接 → 还原校验 |
| | 特殊值 | ±0、非规格化数、±∞、NaN 分类显示 |
| | 舍入误差 | 显示单精度还原值与输入值的差，解释浮点比较陷阱 |
| 交互 | 快捷键 | `→` 单步、`空格` 播放/暂停、`R` 重置（输入框聚焦时自动让路） |

---

## 运行截图

**进制转换**：-13 的补码推导，第 5 步“求补码”高亮，右侧同步给出五栏进制对照。

![进制转换页面](screenshots/01_convert_8bit.png)

**补码加减法**：`100 + 28` 溢出为 `-128`。注意 CF = 0 而 OF = 1 —— 这正是“进位不等于溢出”。

![补码加减法页面](screenshots/04_adder_overflow.png)

**减法转加法**：`100 − 9` 被改写成 `100 + (-9)`，B′ 行显示的是 `-9` 的补码 `1111 0111`。

![减法演示](screenshots/05_adder_subtraction.png)

**IEEE 754**：`-6.75` 的三个字段与还原公式。

![IEEE 754 页面](screenshots/06_float32.png)

**32 位宽位模式**：分组虚线让长位串依然可读。

![32 位演示](screenshots/02_convert_32bit.png)

> 全部截图由 `tools/capture_screenshots.py` 自动生成，改完界面重跑一次即可更新，避免图文不符。

---

## 快速开始

### 环境要求

- **Python 3.9 及以上**（推荐 3.10+）
- 自带 `tkinter`（Windows / macOS 官方安装包默认包含）
- 无需安装任何第三方包

### 安装与运行

```bash
# 1. 克隆仓库（Gitee 主仓库；GitHub 镜像同样可用）
git clone https://gitee.com/captain-meng/bitlab-complement-lab.git

# 2. 进入项目目录
cd bitlab-complement-lab

# 3. 直接运行（无需安装依赖）
python main.py
```

> **Linux 用户**：如果提示 `No module named tkinter`，请先安装系统包，
> 例如 Ubuntu：`sudo apt install python3-tk`。

### 快捷键

| 按键 | 功能 |
| --- | --- |
| `→` | 单步执行 / 下一步 |
| `空格` | 自动播放 / 暂停 |
| `R` | 重置当前页面 |

> 当光标在输入框内时，快捷键自动让路，不会干扰你打字。

---

## 使用指南

### ① 进制转换页

1. 在“十进制数值”里输入数字（支持 `-13`、`0xFF`、`0b1010`）；
2. 选择位宽（4 / 8 / 16 / 32）；
3. 点击 **转换**，左侧出现原码 / 反码 / 补码三行位模式；
4. 点击下方任意一步，画布上对应的那一行会高亮，并在底部显示该步的解释；
5. 点击 **逐步演示** 可以自动一步步放给你看，再点一次停止。

### ② 补码加减法页

1. 输入 `A`、选择运算符（`A + B` 或 `A − B`）、输入 `B`；
2. 点击 **单步执行 →**，从最低位开始一位一位推进；
3. 观察三处联动：
   - 画布：进位链上出现 `cᵢ` 的取值，当前列被琥珀色框住；
   - 右侧面板：当前全加器的 `a`、`b`、`c`、`Σ`、`c′`；
   - 下方日志：每一步的完整算式。
4. 执行完毕后，标志位卡片会高亮置 1 的位，并给出“为什么溢出”的一句话解释；
5. 想复现经典反例，直接输入 `100` 和 `28`（溢出）或 `-6` 和 `-3`（进位但不溢出）。

### ③ IEEE 754 页

1. 输入任意十进制小数（如 `-6.75`、`0.1`、`1e-40`）；
2. 点击 **拆解**；
3. 上方位域图用三种颜色区分符号、阶码与尾数；
4. 右侧显示十六进制、分类、阶码实际指数、还原值与舍入误差；
5. 点击拆解步骤可以逐步查看每一段是怎么拼出来的。

---

## 项目结构

```text
bitlab-complement-lab/
├── main.py                      # 启动入口
├── bitlab/
│   ├── config.py                # 窗口参数、演示节奏、小组信息
│   ├── core/                    # 核心算法层（纯 Python，无界面依赖）
│   │   ├── bitops.py            #   位宽、掩码、补码解释、进制格式化
│   │   ├── converter.py         #   原码/反码/补码六步推导
│   │   ├── adder.py             #   一位全加器、行波进位、标志位
│   │   └── ieee754.py           #   单精度位域拆解与还原
│   └── ui/                      # 界面层（Tkinter）
│       ├── app.py               #   主窗口、侧边导航、页面切换、快捷键
│       ├── theme.py             #   配色、字体、DPI 缩放、圆角绘制
│       ├── widgets.py           #   卡片 / 按钮 / 位格画布 / 日志 / 步骤列表
│       ├── page_convert.py      #   进制转换页
│       ├── page_adder.py        #   补码加减法页
│       └── page_float.py        #   IEEE 754 页
├── tests/                       # 53 项单元测试
├── tools/                       # 冒烟测试、自动截图、文档配图
├── docs/                        # 设计文档、PR 记录、协作记录、配图
├── screenshots/                 # 运行截图
├── Project_Requirements_and_Design.md
├── AI_Prompts_Log.md
├── LICENSE
└── requirements.txt
```

**分层原则**：`bitlab/core` 不允许 `import tkinter`，界面层不允许自己做位运算。
这条约定写在 Code Review 检查项里，也是“算法能被测试单独验证”的前提。

---

## 测试

### 运行全部单元测试

```bash
python -m unittest discover -s tests -v
```

```text
.....................................................................
----------------------------------------------------------------------
Ran 53 tests in 0.038s

OK
```

覆盖范围：

| 测试文件 | 覆盖内容 | 用例数 |
| --- | --- | :-: |
| `tests/test_bitops.py` | 掩码、补码解释、位串格式化、数字解析、短除法 | 17 |
| `tests/test_converter.py` | 机器数六步、边界值（-128、0）、全部 4/8 位取值往返 | 11 |
| `tests/test_adder.py` | 全加器真值表、进位与溢出反例、4 位全部加减法穷举 | 14 |
| `tests/test_ieee754.py` | 规格化 / 非规格化 / ±0 / ∞、舍入误差 | 11 |

### 界面冒烟测试

```bash
python tools/smoke_test.py
```

会真实创建窗口并依次切换三个页面、触发 13 个交互路径，确认没有异常与布局崩溃。

### 重新生成截图与配图

```bash
pip install Pillow          # 仅截图脚本需要
python tools/capture_screenshots.py
python tools/make_diagrams.py
```

---

## Git 协作记录

![Git 协作流程](docs/images/git-flow.png)

| 分支 | 用途 | 合并方式 |
| --- | --- | --- |
| `main` | 稳定版本，课堂演示用 | —— |
| `docs/feature-proposal` | 需求文档初稿与评审修订 | PR #1、#2 → `--no-ff` |
| `feature/core-logic` | 位运算、补码、全加器 | PR #3 |
| `feature/ieee754` | 浮点拆解逻辑 | PR #4 |
| `feature/ui-layout` | 主题、组件、三个页面 | PR #5 |
| `fix/window-params` | 修正窗口参数（**冲突来源**） | PR #6，冲突手工解决 |
| `fix/overflow-rule` | 修复 OF 判据（AI 幻觉代码） | PR #7 |

- 提交信息遵循 `feat / fix / docs / test / refactor / style / chore` 前缀；
- 所有 PR 都至少 1 人 review，审查意见见 `docs/pull-requests/`；
- **一次真实的合并冲突**：`feature/ui-layout` 把窗口改成 1320×820，`fix/window-params` 同时改成 1360×850，
  两次修改都基于同一段 `bitlab/config.py`，第二次合并触发冲突。我们比对双方意图（“投影不裁切” vs “后排看得清”），
  实测后保留 1360×850，并跑完 53 项测试与界面冒烟测试才提交合并。
- 完整拓扑与冲突处理过程见 [`docs/git-协作记录.md`](docs/git-协作记录.md)。

查看本仓库的历史：

```bash
git log --graph --pretty=format:'%h %an %ad %s' --date=short
```

### 组员如何参与（首次配置）

> 管理员在 Gitee 仓库「管理 → 仓库成员管理」里把你的账号加为**开发者**后，
> 你就可以直接推送分支（公开仓库不加成员也能读，但只有成员能写）。

```bash
# 1) 克隆（SSH 需先在 Gitee 绑定自己的公钥；也可用 HTTPS）
git clone git@gitee.com:captain-meng/bitlab-complement-lab.git
cd bitlab-complement-lab

# 2) 配置自己的提交身份（不要沿用别人的名字）
git config user.name "你的名字"
git config user.email "你的邮箱"

# 3) 从 main 拉出功能分支
git checkout -b feature/your-module main

# 4) 提交：信息遵循 feat / fix / docs / test / refactor / style 前缀
git add -A
git commit -m "feat(ui): 补充 xx 页面的动画"

# 5) 推送分支，然后在 Gitee 上发起 Pull Request，等 review 合并
git push -u origin feature/your-module
```

> 已经克隆过 GitHub 版本的，改一下远程地址即可：
>
> ```bash
> git remote set-url origin git@gitee.com:captain-meng/bitlab-complement-lab.git
> git remote add mirror https://github.com/Hanh-gif-png/bitlab-complement-lab.git  # 可选
> ```


---

## 团队分工

| 姓名 | 角色 | 负责内容 |
| --- | --- | --- |
| **孟帅** | 项目经理 / 集成 | 进度统筹、分支与合并策略、Code Review、README 与答辩 |
| **林知远** | 核心算法工程师 | 补码运算、行波进位、溢出判据、IEEE 754 拆解 |
| **陈屿** | UI / 交互设计 | 配色与字体规范、位格画布、页面布局、DPI 适配 |
| **苏晚** | 文档与测试 | 需求文档、测试用例、AI 提示词记录、演示脚本 |
| **何一鸣** | 功能开发 / 演示 | 进制转换页、浮点页、截图与演示视频 |

---

## 贡献者名单

感谢以下同学共同完成本项目（按贡献顺序）：

- **孟帅** —— 项目初始化、主窗口与页面栈、合并冲突处理、文档整合
- **林知远** —— `core/adder.py`、`core/ieee754.py` 与对应单元测试
- **陈屿** —— 深色主题、圆角组件、三种位模式画布、高 DPI 适配
- **苏晚** —— 需求与设计文档、测试用例表、AI 提示词记录
- **何一鸣** —— 进制转换页、IEEE 754 页、运行截图与演示脚本

同时感谢课程老师在选题审核阶段给出的四条修改意见，让项目从“一个加法演示器”变成了覆盖“机器数”知识闭环的实验室。

---

## 开源协议

本项目采用 **MIT License** 开源，欢迎用于教学、演示与二次开发。
完整协议见 [LICENSE](LICENSE)。

```text
MIT License

Copyright (c) 2026 BitLab 小组

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, ...
```

---

## 常见问题

**Q1：为什么不用 PyQt / customtkinter，界面会不会太丑？**
A：课程要求“降低 GUI 门槛”，PyQt 需要额外安装且体积大。我们用 Tkinter + Canvas 自绘，
配色、圆角、hover 全部手写，既不依赖第三方，也能做出统一观感。

**Q2：为什么 32 位下位格那么小，能看清吗？**
A：32 位时每格约 14 像素，主要靠“每 4 位一条分组虚线”和右侧十六进制辅助阅读；
需要逐位细看时，建议切到 8 位或 16 位。

**Q3：为什么 `0 − (−128)` 会提示“判据失效”？**
A：`−(−128) = 128` 超出了 8 位补码范围，`~B + 1` 会回绕成 `0x80` 本身，
此时“最高两位进位异或”的教材判据不再成立。程序以“数学结果是否越界”为准，
并在界面上专门说明——这本身就是一个很好的教学案例。

**Q4：可以在 macOS / Linux 上运行吗？**
A：可以，只要 Python 带 tkinter。字体与 DPI 会自动降级，布局不变。

**Q5：为什么界面里没有“保存 / 导出”功能？**
A：课堂演示的核心诉求是“看得清、讲得顺”，导出功能会引入文件对话框与格式依赖，
超出本次实验范围；如需截图，可用系统截图或 `tools/capture_screenshots.py`。

---

<p align="center">
  <sub>BitLab 小组 · 计算机与专业基础研讨 · 2026</sub>
</p>
