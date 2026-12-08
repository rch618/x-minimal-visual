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

### Four Supported `diagram_type` Archetypes
1. **`flow-loop`** — 3–5 horizontal step cards + optional smart bottom return feedback loop (`"loop_label"` automatically connects back to any named target step, e.g. `"不合格退回初筛"` -> targets `"初筛"`!):
   ```json
   {
     "diagram_type": "flow-loop",
     "title": "AI 辅助开发的四步收敛闭环",
     "subtitle": "把不确定性挡在契约和验收测试两端",
     "loop_label": "测试未过自动退回实现重试",
     "nodes": [
       {"tag": "01", "title": "定契约", "desc": "锁死输入输出类型"},
       {"tag": "02", "title": "写验收", "desc": "先落边界测试用例"},
       {"tag": "03", "title": "并行实现", "desc": "多 Agent 独立跑代码", "accent": true},
       {"tag": "04", "title": "架构合流", "desc": "人工只审核心耦合点"}
     ]
   }
   ```
2. **`hub-spoke`** — 1 central thesis hub (`"center": {"title": "...", "desc": "..."}`) radiating to 3–6 surrounding capability/pillar cards (`"nodes": [...]`).
3. **`split-compare`** — Old vs. New / Before vs. After 2-column contrast table:
   ```json
   {
     "diagram_type": "split-compare",
     "title": "散装提示词 vs 模块化 AI 插件",
     "subtitle": "从临时拼命令升级到职责清晰的可复用系统",
     "left_header": "传统散装做法",
     "right_header": "模块化插件工作流",
     "left_items": ["所有规则塞进单文件易串味", "每次手动翻列表挑画风", "AI 直接生图导致中文字扭曲"],
     "right_items": ["封面/信息图/整篇套图按需加载", "默认全自动匹配 + 支持招牌池锁定", "本地 4x 矢量精排 100% 零变形"]
   }
   ```
4. **`matrix-2x2`** — 2×2 strategic quadrant chart (`"x_axis": "左端 -> 右端"`, `"y_axis": "下端 -> 上端"`, plus 4 `"nodes"`).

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
