# [PR #6] 修正默认窗口参数（**合并冲突，手工解决**）

- **分支**：`fix/window-params` → `main`
- **作者**：孟帅
- **审查者**：王子轩
- **日期**：2026-12-06
- **关联需求**：NFR「分辨率自适应」「可演示」

## 背景

课堂试投屏时发现两个问题：

1. 默认窗口 1280×800 在 1080p 投影上偏小，最后一排同学看不清位值；
2. 自动播放默认 900 ms 一步，讲课时“走得太快”，来不及解释进位。

于是开分支 `fix/window-params`，把窗口调成 **1360×850**、节奏改成 **1200/700/320 ms**。

## 冲突是怎么发生的

同一时间，王子轩在 `feature/ui-layout` 分支上按投影效果把窗口调成了 **1320×820**、节奏 1500/800/400 ms。
两条分支都在改 `bitlab/config.py` 的同一段，且都从 merge base（1280×800）出发：

```text
                  ┌── c1320x820 (feature/ui-layout) ──┐
main ── 1280x800 ─┤                                    ├── main
                  └── c1360x850 (fix/window-params) ──┘
```

`feature/ui-layout` 先合并（PR-05），main 变成 1320×820；再合 `fix/window-params` 时，Git 无法自动决定：

```text
$ git merge --no-ff fix/window-params
Auto-merging bitlab/config.py
CONFLICT (content): Merge conflict in bitlab/config.py
Automatic merge failed; fix conflicts and then commit the result.
```

冲突内容：

```diff
<<<<<<< HEAD
WINDOW_WIDTH = 1320
WINDOW_HEIGHT = 820

SPEED_PRESETS: dict[str, int] = {
    "slow": 1500,
    "normal": 800,
    "fast": 400,
}
=======
WINDOW_WIDTH = 1360
WINDOW_HEIGHT = 850

SPEED_PRESETS: dict[str, int] = {
    "slow": 1200,
    "normal": 700,
    "fast": 320,
}
>>>>>>> fix/window-params
```

## 解决过程

1. **先看双方意图**，而不是直接选一边：
   - 王子轩的目标是“投影时不裁切”，1320×820 是他那块 16:9 屏的安全值；
   - 孟帅的目标是“后排看得清”，1360×850 更接近 1080p 的 85% 高度；
2. **用数据说话**：在 150% 缩放 + 1080p 投影下实测，1360×850 的窗口高度 850 仍在可用区（1080 − 任务栏 48），且宽高都比 1320×820 大一圈；
3. **取两者较大的 1360×850**，节奏取 `fix/window-params` 的 1200/700/320（课堂实测更从容）；
4. 删除冲突标记，保留说明性注释，避免下次再踩；
5. **跑完全部测试与冒烟测试**，确认布局在 1360×850 下无重叠；
6. 提交合并。

```bash
# 1. 解决冲突后逐项检查
git status                 # 确认只有 config.py 处于 both modified
python -m unittest discover -s tests -v
python tools/smoke_test.py

# 2. 标记已解决并提交合并
git add bitlab/config.py
git commit -m "Merge pull request #6 from fix/window-params"
```

## 事后补充

合并后追加一个提交，把“为什么是 1360×850”写进 `config.py` 注释，避免后来者再次反复：

```python
# 注：窗口尺寸曾经在 feature/ui-layout（1320×820）与 fix/window-params（1360×850）
# 两条分支上被同时修改，合并时在下面两行发生冲突。最终采用 1360×850：
# 在 150% 缩放的笔记本上刚好不超出可用高度，投影时也不会被任务栏裁切。
```

## 经验

- 冲突本身不可怕，**可怕的是“谁后合并就赢”**——这次如果直接选 HEAD，就会丢掉“后排看得清”的原始诉求；
- 参数类冲突最好把决策依据写进代码注释，否则三个月后没人记得为什么是 1360；
- 合并后**必须跑测试**：配置改动最容易引发“窗口能开但布局错位”的隐性回归。
