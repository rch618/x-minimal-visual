---
name: x-inline-visuals
description: Render 100% full-bleed, zero-safe-zone, zero-font-deformation inline visuals for article bodies and X posts: 1-second 4x Retina Vector Bookmark-Bait Diagrams (flow-loop, hub-spoke, split-compare, matrix-2x2) and full-frame editorial narrative illustrations (--mode inline) across 27 couture palettes.
---

# X Inline Diagrams & Narrative Illustrations (`x-inline-visuals` — Sub-Skill 2 of `x-minimal-visual` v11.0)

Use this skill whenever the user wants **standalone body visuals / post charts / section illustrations** (`16:9` `1600×900` default or `3:2` `1500×1000`). All inline visuals render **100% full-frame with ZERO cover safe-zone restrictions**.

Engine path: `scripts/generate.py` at the plugin root (`../../scripts/generate.py` relative to this file).

---

## 1. Mode A · 1-Second `4×` Retina Vector Bookmark-Bait Diagrams (`--mode diagram`)

Renders crisp editorial diagrams on tactile cotton-paper or obsidian ground (`--palette <27 palettes>`, e.g., `kinfolk-oat`, `klein-parchment`, `nordic-petrol`, `braun-industrial`, `xuan-rice-paper`) with **100% zero CJK/Latin character deformation**:

### Four Supported `diagram_type` Archetypes (Canonical JSON Schema)
All 4 types share top header keys: `"pill_tag"` (short category pill), `"takeaway_title"` (1-line main takeaway headline), and `"highlight"` (exact substring inside `takeaway_title` printed in Jewel Spark color).

1. **`flow-loop`** — 3–5 horizontal step cards + optional bottom feedback loop (`"highlight_index"`, `"loop_label"`, optional `"loop_target_index"`):
   ```json
   {
     "diagram_type": "flow-loop",
     "pill_tag": "上手路径",
     "takeaway_title": "零代码小白四步跑通整篇配图",
     "highlight": "四步跑通",
     "highlight_index": 2,
     "loop_label": "只改字不重画：退回出图环节 1 秒重排",
     "loop_target_index": 2,
     "nodes": [
       {"title": "发链接安装", "desc": "把仓库链接扔给 AI 自动装齐"},
       {"title": "环境自检", "desc": "核对 36 画风与本地中文字体"},
       {"title": "发草稿出图", "desc": "自动产出封面与同色系信息框图"},
       {"title": "直接发稿", "desc": "灌入 X 长文草稿箱一键发布"}
     ]
   }
   ```
2. **`hub-spoke`** — 3–4 left `"inputs"` cards (keep `desc` <= 14 CJK chars) converging into dark center `"core": {"title", "desc"}` -> right `"output": {"title", "items": [...]}`:
   ```json
   {
     "diagram_type": "hub-spoke",
     "pill_tag": "核心架构",
     "takeaway_title": "一套插件覆盖四种日常发帖需求",
     "highlight": "四种日常",
     "inputs": [
       {"title": "扔稿全自动", "desc": "带字24款 / 无字12款智能分流"},
       {"title": "编号中文点选", "desc": "直接报 35 号或马格利特"}
     ],
     "core": {"title": "X Minimal Visual", "desc": "36 种画风 × 27 色板\n统一视觉底座"},
     "output": {"title": "成品交付", "items": ["中文字 4x 矢量零变形", "封面正文同色系不乱"]}
   }
   ```
3. **`split-compare`** — Old vs. New 2-column contrast card (`"left": {"title", "items"}`, `"right": {"title", "items"}`):
   ```json
   {
     "diagram_type": "split-compare",
     "pill_tag": "前后对比",
     "takeaway_title": "以前硬凑配图 vs 用上插件一句话出片",
     "highlight": "一句话出片",
     "left": {"title": "以前自己硬凑", "items": ["AI 直接写字十张八张糊", "正文网图画风乱撞"]},
     "right": {"title": "用上插件之后", "items": ["AI 底图 + 本地真字库零变形", "全篇锁死同一套色板"]}
   }
   ```
4. **`matrix-2x2`** — 2×2 strategic quadrant chart (`"quadrants": [{"badge", "title", "desc"}, ...]` + `"highlight_index"` 0..3).

### Command (Save JSON to a UTF-8 `.json` file first on Windows PowerShell!)
```powershell
python "<plugin_root>/scripts/generate.py" --mode diagram --palette kinfolk-oat --diagram-json "./spec.json" --ratio 16:9 --out-dir "./x_minimal_output" --name "sec01_diagram"
```

---

## 2. Mode B · Full-Frame Narrative / Sculptural Section Illustration (`--mode inline`)

When a paragraph tells a story, mood transition, or metaphor best expressed through pure artwork (across any of the **36 styles**, e.g. `25` `editorial-sketch`, `28` `hopper-cinema`, `32` `isometric-cutaway`, `34` `pastel-chalk-grain`, `35` `firewatch-twilight`, `36` `magritte-horizon`):

```powershell
python "<plugin_root>/scripts/generate.py" --mode inline --style "32" --tweet "<section_text>" --ratio 16:9 --out-dir "./x_minimal_output" --name "sec02_illustration"
```
*(Optional: add `--inline-caption "一句话图注"` to print a subtle `4×` Retina magazine caption at the bottom).*
