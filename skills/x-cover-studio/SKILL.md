---
name: x-cover-studio
description: Design and render 5:2 X (Twitter) Article covers and 16:9 post banners with 100% zero CJK/Latin font deformation. Supports 36 curated art traditions (01-24 Minimalist Sculptural titled covers across 5 layouts + 25-36 / 无字01-12 unconstrained Full-Bleed 5:2 Wordless CinemaScope/Craft covers) x 27 couture palettes, with 3-tier style selection (default auto-match, manual 01-36 / Chinese name pick or --recommend, and persistent brand pool lock).
---

# X Cover Studio (`x-cover-studio` — Sub-Skill 1 of `x-minimal-visual` v11.0)

Use this skill whenever the user wants a **single cover banner** (`5:2` X Article cover or `16:9` X post card) — either a **titled minimalist hook cover** (`01`–`24`), an **instant vector schematic/gallery cover** (`workflow-split` / `showcase-wall`), or an **unconstrained 100% full-bleed wordless CinemaScope/handscroll cover** (`25`–`36` / `无字01`–`无字12`).

Engine path: `scripts/generate.py` at the plugin root (`../../scripts/generate.py` relative to this file).

---

## 1. 3-Tier Adaptive Style Selection (Follow Strictly)

1. **Tier 1 · Default Smart Auto-Match (Zero Interruption)**:
   - If the user does NOT name a style, run `--style auto` directly without asking them to pick from 36 names:
     - **Titled Cover (`--mode cover`, default)** automatically routes within **01–24 Minimalist Sculptural Traditions** (or the titled subset of `~/.x-minimal-visual/profile.json`).
     - **Wordless Cover (`--wordless`)** automatically routes within **25–36 (`无字01`–`无字12`) Full-Bleed `5:2` Wordless Traditions** (or the wordless subset of `profile.json`), rendering **100% edge-to-edge with zero safe-zone borders**.
2. **Tier 2 · Manual Pick (by Number `01`–`36`, `无字01`–`无字12`, Chinese Name, or ID) & 3-Style Advisor**:
   - Pass `--style "35"`, `--style "无字12"`, `--style "马格利特"`, `--style "暮色层峦"`, `--style "宋画"`, `--style "金缮"`, etc. directly — `generate.py` resolves numbers and Chinese names natively!
   - Only when the user asks *"推荐几个风格"* / *"which style fits?"*, run `--recommend` first (<0.1s, no image generation):
     ```powershell
     python "<plugin_root>/scripts/generate.py" --wordless --recommend --tweet "<text>"
     ```
3. **Tier 3 · Creator Brand Style Pool Lock (`~/.x-minimal-visual/profile.json`)**:
   - Lock 2–4 signature styles (can mix titled + wordless!):
     ```powershell
     python "<plugin_root>/scripts/generate.py" --lock-pool "11,13,28,36"
     ```
   - Inspect / clear lock: `--show-default` / `--unlock-style` (or `--ignore-lock` for a one-off run).

---

## 2. Core Commands

### A. Full-Bleed `5:2` Wordless CinemaScope / Craft Cover (Recommended when X Article already displays native bold title below)
```powershell
python "<plugin_root>/scripts/generate.py" --wordless --tweet "<post_or_summary>" --out-dir "./x_minimal_output" --name "cover_wordless"
# Or from a .md draft / with a chosen style number or Chinese name:
python "<plugin_root>/scripts/generate.py" --wordless --style "35" --md-file "./article.md" --out-dir "./x_minimal_output" --name "cover_fw"
```

### B. Titled Minimalist Hook Cover (`4x` Retina Zero-Deformation Foundry Typography, 5 Layouts)
Layouts (`--layout`): `classic-left` (default), `editorial-split`, `cinematic-right`, `workflow-split` (instant vector schematic), `showcase-wall` (instant tilted 3×3 gallery wall).
```powershell
python "<plugin_root>/scripts/generate.py" --md-file "./article.md" --out-dir "./x_minimal_output" --name "cover_titled"
# Instant 1-second Anthropic schematic or Amir showcase-wall cover:
python "<plugin_root>/scripts/generate.py" --layout workflow-split --md-file "./article.md" --workflow-labels "draft.md,distill,render,verify" --out-dir "./x_minimal_output" --name "cover_workflow"
```

---

## 2.5. Thumb-Stopper Hook & Visual Magnet Checklist (`v11.1`)

When drafting `--hook-title`, `--sub-hook`, or `--metaphor` (for either titled or wordless covers), NEVER settle for flat spec-sheet labels or passive decorative props:
- **Copy Hook (for titled covers)**: Draft 3 candidate angles (*Pain-to-Relief Contrast*, *Counter-Intuitive Truth*, *Concrete Number / Paradox*) and keep only the sharpest human line; ban `XX功能全解析` / `XX使用指南` / `不是…而是…` / AI buzzwords. Use `--sub-hook` as a concrete proof/payoff punch, never dry software metadata.
- **Visual Hook for Wordless `5:2` Covers**: Anchor every full-bleed wordless cover on **ONE unmistakable visual paradox / state-transformation / radiant focal magnet** surrounded by **55%–70% quiet atmospheric breathing space** so it pops instantly even at `358×143px` mobile thumbnail size — NEVER uniform busy wallpaper or equal-weight crowded rooms!
- **Visual Wit for Minimalist Titled Covers**: The right-side artwork MUST show an active physical state-contrast echoing the headline (*chaos→order*, *blurred→sharp*, *cracked→gold-mended*, *heavy→light fulcrum*), NEVER an unrelated generic dial/stone.

---

## 3. Master 36-Style Quick Reference

- **`01`–`24` Minimalist Sculptural Styles**:
  `01` `oriental-zen-ink` (宋意禅墨飞白) · `02` `kintsugi-ceramic` (侘寂黑陶金缮) · `03` `refractive-caustics` (天青琉璃焦散) · `04` `japanese-editorial` (原研哉留白编辑) · `05` `surreal-poetic` (极简诗意超现实) · `06` `botanical-herbarium` (自然压花植物志) · `07` `risograph-silkscreen` (孔版错位丝网印刷) · `08` `cyanotype-blueprint` (古典普鲁士蓝晒图) · `09` `sculptural-silk` (三宅一生丝绸张力) · `10` `bauhaus-collage` (包豪斯手工撕纸拼贴) · `11` `architectural-light` (安藤忠雄建筑丁达尔光) · `12` `swiss-grid` (瑞士国际主义网格) · `13` `industrial-precision` (博朗精密工业设计) · `14` `parisian-luxury` (巴黎高定星轨金箔) · `15` `tech-futurist` (暗夜流光前沿科技) · `16` `woodblock-ukiyo` (川濑巴水新版画木刻) · `17` `dunhuang-mineral` (敦煌现代极简岩彩) · `18` `terrazzo-stone` (斯卡帕洞石黄铜嵌件) · `19` `topographical-contour` (瑞士测绘等高线浮雕) · `20` `origami-crease` (单张棉纸折痕光影) · `21` `eclipse-celestial` (日全食钻石环天体) · `22` `wireframe-axonometric` (透明轴测线框内核) · `23` `frosted-dichroic` (磨砂玻璃虚实折射) · `24` `letterpress-intaglio` (牛津铜版线刻火漆)
- **`25`–`36` (`无字01`–`无字12`) Full-Bleed `5:2` Wordless CinemaScope & Craft Styles**:
  `25/无字01` `editorial-sketch` (钢笔淡彩概念手绘) · `26/无字02` `noir-woodcut` (高反差黑白木刻叙事) · `27/无字03` `monolith-scale` (暗夜巨碑尺度反差) · `28/无字04` `hopper-cinema` (霍普式城市夜窗电影画幅) · `29/无字05` `song-landscape-scroll` (宋画千里江山青绿手卷) · `30/无字06` `gouache-pastoral` (重彩水粉天光远景) · `31/无字07` `papercut-lightbox` (多层手工剪纸透光剧场) · `32/无字08` `isometric-cutaway` (纽约客建筑横截面流水线) · `33/无字09` `clay-diorama` (极简手作陶土定格微缩) · `34/无字10` `pastel-chalk-grain` (陈志勇式炭笔粉彩绘本画幅) · `35/无字11` `firewatch-twilight` (奥利·莫斯暮色层峦旷野丝网) · `36/无字12` `magritte-horizon` (马格利特超现实诗意天际油画)

Full palette & typography details: `../../references/visual-dna.md` and `../../references/hook-playbook.md`.
