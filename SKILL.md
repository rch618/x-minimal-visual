---
name: x-minimal-visual
description: >-
  Flagship v7.2 Two-Stage Hybrid Studio engine for X (Twitter) horizontal
  minimalist hook title images (双擎合一 v7.2·个人品牌风格持久化锁定 × 15大东西方极简艺术流派 ×
  18套高定色盘 × 3种杂志版式 × 4x真字库零变形排印) across X Articles (5:2) and X Posts (16:9).
  Supports persistent Brand Style Lock (--lock-style) so once a user picks a
  signature style, all future covers stay 100% visually unified while each
  wordless Stage 1 artwork dynamically echoes the new headline; Stage 2
  composites enlarged 4x-Retina foundry typography (0.000% deformation, CJK +
  English OpenType kerning, .md draft parsing, and Master Lookbook contact
  sheets) with 0.00% Desktop/Mobile safe-zone error.
license: CC-BY-NC-SA-4.0
metadata:
  author: rch618
  repository: https://github.com/rch618/x-minimal-visual
  version: "7.3.0"
---

# X Minimal Visual v7.3 · 极简钩子标题图双擎制版室

Replicates the real two-stage cover production pipeline of *The New Yorker*, *Monocle*, *Kinfolk*, and Song-Dynasty Oriental minimalism (`计白当黑`) so every X Article (`5:2`) or X Post (`16:9`) header combines **scroll-stopping hook clarity, poetic visual wit, tactile museum craft, and 100.000% zero-deformation foundry typography**.

---

## 1. Fifteen Minimalist Art Traditions (`--style auto | <preset> | --custom-style "..."`)

### A. Oriental Zen & Tactile Craft
1. **`oriental-zen-ink` (`xuan-rice-paper`)**: Handmade Xuan rice paper negative space, one dry-brush sumi ink `feibai` arc, and one tiny vermilion cinnabar drop.
2. **`kintsugi-ceramic` (`kintsugi-clay`)**: Unglazed matte dark stoneware vessel mended along one poetic crack with glowing 24K Kintsugi gold lacquer.
3. **`japanese-editorial` (`kyoto-linen`)**: Nippon Design Center / Kenya Hara blind-debossed paper relief, spun linen thread, and Kyoto-crimson origami seal.
4. **`refractive-caustics` (`song-celadon`)**: Song-Dynasty Ru-kiln celadon paper with an optical crystal pebble focusing morning light into one glowing fire-point.

### B. Poetic Surrealism, Botanical & Printmaker Wit
5. **`surreal-poetic` (`magritte-sky`)**: René Magritte / *New Yorker* deadpan poetic physics (e.g., one tiny crimson balloon suspending a heavy basalt boulder).
6. **`botanical-herbarium` (`kinfolk-oat`)**: *Kinfolk* pressed botanical stem pinned with a tiny brass pin under diagonal morning windowpane shadows.
7. **`risograph-silkscreen` (`botanical-sage`)**: Ikko Tanaka / *Monocle* dry-paper translucent silkscreen overprint walls and sunlit archway.
8. **`cyanotype-blueprint` (`cyanotype-prussian`)**: 19th-century Prussian-blue sun-printed astrolabe drafting hairlines with a satin brass-amber needle.
9. **`bauhaus-collage` (`klein-parchment`)**: Hand-cut deckle-edge thick cotton paper collage with tactile cast shadows.
10. **`sculptural-silk` (`hermes-ochre`)**: Issey Miyake taut flowing silk veil cradling a matte terracotta sphere.

### C. Architecture, Industrial Precision & Dark Optics
11. **`architectural-light` (`emerald-obsidian` / `nordic-petrol`)**: Tadao Ando monolithic shadow pierced by a warm sunlit Tyndall light beam.
12. **`swiss-grid` (`klein-parchment` / `lavender-slate`)**: Josef Müller-Brockmann translucent frosted-vellum slabs, Klein blue planes, and `0.5pt` calibration scales.
13. **`industrial-precision` (`braun-industrial`)**: Dieter Rams radially-brushed anodized aluminum rotary dial with Signal Orange detent.
14. **`parisian-luxury` (`bordeaux-gold`)**: Deep reserve Bordeaux matte board, rose-quartz translucent discs/scales, and Champagne-Gold sphere.
15. **`tech-futurist` (`linear-space` / `zurich-cobalt`)**: Smoked twilight-indigo optical glass prism refracting chaotic threads into one pure ice-cyan beam.

---

## 2. Three Editorial Layouts (`--layout`) & Mandatory Headline-Echo Rule

- **Three Safe-Zone-Verified Layouts (`5:2` `1500×600` & `16:9` `1600×900`)**:
  - `classic-left` *(default)*: Enlarged `4×` Retina typography at `x: 16.8%–52.2%`, bespoke artwork at `x: 54%–81%`;
  - `editorial-split`: Adds a `0.5pt` Kunsthalle vertical hairline divider (`x: 51.8%`) with cross-ticks and spark node;
  - `cinematic-right`: Reverse counter-balance — frames artwork compactly in `x: 29.5%–47.5%` (strictly clear of the bottom-left `x: 0%–28%, y: 68%–100%` `X 文章` badge!) and places commanding typography on `x: 53.0%–83.6%`.
- **Mandatory Semantic & Chromatic Echo**: Never place generic decorative geometry next to a headline! Always craft `--metaphor` (or let the built-in echo engine synthesize one) so object count, proportion, physical state, and the single Jewel Spark accent color directly embody the headline's core tension and `--highlight` token.
- **Persistent Brand Style Lock (`--lock-style` / `--lock-pool` / `--show-default` / `--unlock-style`)**:
  - Top X creators maintain **one signature style OR a cohesive 2–3 column visual trio** across their timeline rather than switching across 15 unrelated styles randomly.
  - Check `locked_profile` in `python scripts/generate.py --self-check` (or `--show-default`).
  - **When `locked_profile` is already set** (`mode: "pool"` or single `style`): Do NOT pass `--style` or `--palette` overrides unless the user explicitly asks for a specific style! In `pool` mode, `generate.py` automatically picks the highest-affinity style from the user's locked favorites (and `--variants 3` pitches all 3 locked favorites side-by-side!), while you craft a fresh headline-resonant `--metaphor` for each new post.
  - **When `locked_profile` is `null` (first-time setup)** and the user picks 1 favorite style or 2–3 favorite styles: immediately persist it via `--lock-style` (for 1 style) or `--lock-pool "style1:pal1,style2:pal2,style3:pal3"` (for 2–3 favorite styles)!
- **No Unrequested Fake Eyebrows or Bylines**: `--eyebrow` and `--byline` are **OFF (`None`) by default**. NEVER invent fake English magazine serial headers (such as `01 / CHRONICLE`, `POST 07 / TRUST & MEASURE`, or `INSIGHT / 01`) or watermarks unless the user explicitly asks to display a specific column name or handle signature. Keep the typography zone 100% pure: **Hook Headline + optional 1-line Sub-hook only**.

---

## 3. Execution Commands (Portable · Cross-Platform)

Run [scripts/generate.py](./scripts/generate.py) from the skill root directory:

```bash
# 1. Self-check local Codex CLI, OpenType/Variable fonts, Pillow, and NumPy
python scripts/generate.py --self-check

# 2. Generate a headline-resonant 5:2 X Article cover + Desktop/Mobile (358x143px) QA sheet
python scripts/generate.py \
  --style kintsugi-ceramic --palette kintsugi-clay --layout editorial-split \
  --hook-title "踩过的坑，\n后来都成了护城河" --highlight "护城河" \
  --sub-hook "杀不死你的裂缝，是光进来的地方" \
  --ratio 5:2 --safe-zone-check --out-dir ./output --name cover_kintsugi

# 3. Parse a Markdown long-form draft (.md) directly & pitch 2 parallel studio variants
python scripts/generate.py \
  --md-file ./article_draft.md --variants 2 --ratio 5:2 --safe-zone-check --out-dir ./output --name article_cover

# 4. Instant 1-second typography re-compositing on an existing wordless art master
python scripts/generate.py \
  --composite-only ./output/cover_kintsugi_art_master.png \
  --style kintsugi-ceramic --palette kintsugi-clay --hook-title "Less code,\n10x leverage." --highlight "10x" \
  --ratio both --safe-zone-check --out-dir ./output --name cover_bilingual

# 5. Lock 1 signature style OR a curated 3-column brand pool (stored in ~/.x-minimal-visual/profile.json)
python scripts/generate.py --lock-style --style architectural-light --palette nordic-petrol --layout classic-left
python scripts/generate.py --lock-pool "industrial-precision:braun-industrial,architectural-light:nordic-petrol,refractive-caustics:song-celadon"
python scripts/generate.py --show-default   # Inspect current lock (use --unlock-style to reset to auto)

# 6. Compile a 3-column Retina Exhibition Master Lookbook Poster
python scripts/generate.py --contact-sheet ./output --out-dir ./output --name master_lookbook
```

See [references/visual-dna.md](./references/visual-dna.md) for layout & safe-zone specifications and [references/hook-playbook.md](./references/hook-playbook.md) for the 15-style metaphor matrix.
