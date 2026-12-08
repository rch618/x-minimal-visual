# X Minimal Visual · 极简钩子标题图与长文全篇制版室

> **Modular AI Plugin & Universal Skill for Viral X-Article Visuals (`v11.0`)** — Grounded in a teardown of **30 real 10K–178K-bookmark X Articles** and blind cross-topic curation: generate **Titled Hook Covers**, **100% Full-Bleed Unconstrained `5:2` Wordless CinemaScope/Craft Covers (`--wordless`)**, **Anthropic-Style Workflow Schematic Covers (`--layout workflow-split`)**, **Amir-Style Tilted Gallery Wall Covers (`--layout showcase-wall`)**, and **Smart Hybrid `4×` Retina Vector Bookmark-Bait Inline Diagrams (`--article-pack` / `--mode diagram`)** across **36 Curated Art Traditions (24 Minimalist + 12 Full-Bleed Wordless Cinema/Craft) × 27 Couture Palettes (`972` combinations)** — with **3-Tier Adaptive Style Selection** and **100.000% zero-deformation OpenType foundry typography**.

<p align="left">
  <strong>English</strong> · <a href="./README_CN.md">简体中文</a>
</p>

[![Version: 11.0.0](https://img.shields.io/badge/Version-v11.0.0-111215.svg)](https://github.com/rch618/x-minimal-visual/releases/latest)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-1E40AF.svg)](./LICENSE)
[![Styles & Palettes: 36 × 27](https://img.shields.io/badge/Matrix-36%20Styles%20%C3%97%2027%20Palettes-1D4ED8.svg)](#key-features-v110)
[![Agents: Codex · Antigravity · Claude Code · Cursor](https://img.shields.io/badge/Agents-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code%20%7C%20Cursor-16201D.svg)](#quick-install)

Pure AI image models warp thin CJK/Latin strokes and bloat minimalist fonts; pure code-drawn shapes look sterile and bare; and illustrating a full X Long-Form Article usually leaves you with blurry diagram text or mismatched styles. **X Minimal Visual (`v10.0`)** solves the entire visual pipeline of an X Article by uniting *The New Yorker* / *Kinfolk* / Song-Dynasty minimalism (`计白当黑`) with the exact visual playbooks of 100K-bookmark X Article creators:

1. **Stage 1 · The Editorial Illustrator**: Generates a seamless archival paper/mineral canvas + **100% wordless minimalist artwork** whose physical proportion, state change, and single jewel-spark accent color directly embody your headline's thesis;
2. **Stage 2 · The `4×` Retina Foundry Typographer**: Composites real vector OpenType/Variable fonts (`Noto Serif SC` + `Bodoni` or `Source Han Sans` + `Inter`) at `6000×2400` supersampling with `getbbox` optical baseline alignment, GPOS pair-kerning, and 4% paper-fiber ink integration — **0.000% stroke deformation, 0.00% Desktop & Mobile (`358×143px`) safe-zone error**.

```bash
# One-line install (Antigravity / OpenAI Codex / Claude Code / Cursor)
npx skills add rch618/x-minimal-visual
```

![Part I · 24 Minimalist Sculptural Traditions (01–24)](./assets/v11_24_minimalist_lookbook.jpg)

![Part II · 12 Full-Bleed 5:2 Wordless CinemaScope & Craft Traditions (25–36)](./assets/v11_12_fullbleed_wordless_lookbook.jpg)

![27 Couture Color Palettes Swatch Matrix](./assets/palettes_27_swatch_board.jpg)

---

## Full-Article Viral Visual Suite (`v10.0` · `--article-pack`, 5 Cover Layouts & `4×` Vector Inline Diagrams)

Dissecting **30 real viral X Articles (`10K–178K` bookmarks)** revealed two consistent laws: `96.4%` use exact **`5:2` (`1500×600`) covers** across 4 proven paradigms (wordless iconic art, titled sculptural cover, left-title + right-workflow schematic, and left-title + right-tilted showcase wall), while **inline visuals inside practical articles are clean, unified-palette bookmark-bait diagrams** rather than random decorative pictures. Pass `--article-pack --md-file article.md --cover-type all` to generate all 4 cover paradigms + section-parsed `4×` Retina vector diagrams + storyboard + illustrated Markdown in one run:

![v10.0 Full-Article Viral Visual Storyboard](./assets/v10_viral_suite_storyboard.jpg)

---

## Signature Gallery · Headline-Resonant Minimalism

| 01 · Song-Dynasty Zen Ink (`oriental-zen-ink`) | 02 · Wabi-Sabi 24K Kintsugi (`kintsugi-ceramic`) |
| --- | --- |
| ![Oriental Zen Ink](./assets/showcase_examples/01_oriental_zen_ink.jpg) | ![Kintsugi Ceramic](./assets/showcase_examples/02_kintsugi_ceramic.jpg) |

| 03 · Magritte Poetic Surrealism (`surreal-poetic`) | 04 · Kinfolk Botanical Herbarium (`botanical-herbarium`) |
| --- | --- |
| ![Magritte Surreal](./assets/showcase_examples/03_surreal_poetic.jpg) | ![Botanical Herbarium](./assets/showcase_examples/04_botanical_herbarium.jpg) |

| 05 · Cyanotype Reverse Layout (`cinematic-right`) | 06 · Ru-Kiln Optical Caustics (`refractive-caustics`) |
| --- | --- |
| ![Cyanotype Compass](./assets/showcase_examples/05_cyanotype_cinematic_right.jpg) | ![Refractive Caustics](./assets/showcase_examples/06_refractive_caustics.jpg) |

| 07 · Swiss 80/20 Reduction (`swiss-grid`) | 08 · Parisian Balance Scale (`parisian-luxury`) |
| --- | --- |
| ![Swiss Reduction](./assets/showcase_examples/07_swiss_grid_reduction.jpg) | ![Parisian Scale](./assets/showcase_examples/08_parisian_luxury_scale.jpg) |

| 09 · Unclosed `0` Loop (`architectural-light`) | 10 · Pure-English `10x` Fulcrum (`tech-futurist`) |
| --- | --- |
| ![Architectural Zero](./assets/showcase_examples/09_architectural_light_zero.jpg) | ![English Leverage](./assets/showcase_examples/10_english_futurist_leverage.jpg) |

| 11 · Blind-Debossed `9 of 10` Grid (`lavender-slate`) | 12 · Dieter Rams Rotary Detent (`industrial-precision`) |
| --- | --- |
| ![Lavender Grid](./assets/showcase_examples/11_lavender_elimination_grid.jpg) | ![Braun Dial](./assets/showcase_examples/12_braun_industrial_dial.jpg) |

---

## Dual-Viewport Safe-Zone Engineering (`760px` Desktop + `358×143px` 1:1 Mobile)

Every banner is verified against X's outer crop bleed AND the bottom-left **`X 文章` / `X Article` pill-badge exclusion zone (`x: 0%–28%, y: 68%–100%`)** across all 3 layout modes:

| `classic-left` Safe-Zone QA (`0.00%` Bleed) | `cinematic-right` Reverse Layout QA (`0.00%` Bleed) |
| --- | --- |
| ![Classic Left QA](./assets/showcase_examples/qa_classic_left_safezone.jpg) | ![Cinematic Right QA](./assets/showcase_examples/qa_cinematic_right_safezone.jpg) |

---

## Key Features (`v11.0`)

- **Dual-Format Modular AI Plugin + Universal Skill (`v11.0`)**:
  - Ships as a native **AI Plugin** (`plugin.json`, `.claude-plugin/plugin.json`, `assets/logo.svg`, always-on routing `rules/AGENTS.md`, and 3 progressive-disclosure sub-skills: `x-cover-studio`, `x-inline-visuals`, `x-article-pack`) for **Antigravity & Claude Code**, while keeping root `SKILL.md` for seamless 1-command compatibility with **Codex, Cursor, OpenClaw, and `npx skills add`**.
- **3-Tier Adaptive Style Selection**:
  - **Default Smart Auto-Match (`--style auto`)**: Titled covers automatically match across the `24` Minimalist Sculptural traditions (`01`–`24`); `--wordless` covers automatically match across the `12` Full-Bleed `5:2` Wordless traditions (`25`–`36` / `无字01`–`无字12`).
  - **Instant Manual Pick & 3-Style Advisor**: Select directly by catalog number (`--style 35`, `--style 无字12`), Chinese name (`--style 马格利特`), or English ID, or run `--recommend` to get the top 3 matched styles in `<0.1s`.
  - **Creator Brand Pool Lock (`--lock-pool`)**: Lock 2–4 signature styles (mixing titled + wordless) into `~/.x-minimal-visual/profile.json` for a cohesive X profile aesthetic.

- **Smart Hybrid `4×` Retina Vector Bookmark-Bait Inline Diagrams (`v10.0` · `scripts/diagram_engine.py`, `--inline-mode hybrid|diagram|art`)**:
  - Automatically routes mechanism, workflow, architecture, and comparison sections to **100% zero-deformation CJK/Latin vector diagrams** (`flow-loop` with smart target-node feedback return loop, `hub-spoke`, `split-compare`, and `matrix-2x2`) rendered in ~1 second on your exact locked couture palette (tactile paper/obsidian ground + subtle architectural drafting grid + single jewel-spark accent).
  - Routes personal story/emotional sections to unified Pure 2-Element illustrations (`art`) and skips trivial closing disclaimers.
- **Two High-Converting Instant Functional Cover Layouts (`v10.0` · `5` Layouts Total)**:
  - **`--layout workflow-split`** *(Anthropic 25.7K-bookmark style)*: Left `4×` Retina hook + Right architectural drafting grid, caliper dimension ticks, dashed Bézier schematic nodes (`--workflow-labels`), floating skeleton card, and jewel-spark verification diamond (`0.00%` bleed, 2s render).
  - **`--layout showcase-wall`** *(Amir 18.2K-bookmark style)*: Left `4×` Retina hook + Right `-9.5°` tilted 3×3 masonry showcase wall of real pure wordless artwork miniatures (`--gallery-dir`, `0.00%` bleed, 2s render).
  - Plus **`classic-left`**, **`editorial-split`**, **`cinematic-right`**, and **`--wordless`** pure covers (**100% full-bleed edge-to-edge with zero safe-zone restriction** automatically for all 10 narrative/scene styles or `--full-bleed`, and golden-centered for pure object icons; all `--mode inline` body illustrations also render full-bleed with zero safe-zone shrinking!).
- **Twelve Cross-Topic-Vetted Full-Bleed `5:2` Wordless CinemaScope & Craft Traditions (`36 Styles × 27 Palettes = 972 Combinations`)**:
  - **`editorial-sketch`**, **`noir-woodcut`**, **`monolith-scale`**, **`hopper-cinema`** (Edward Hopper night city window), **`song-landscape-scroll`** (`《千里江山图》` Song-Dynasty horizontal handscroll), **`gouache-pastoral`** (Kazuo Oga hand-painted gouache sky & horizon), **`papercut-lightbox`** (backlit 8-layer paper-cut shadowbox), **`isometric-cutaway`** (*New Yorker* 4-room cross-section workflow), **`clay-diorama`** (minimalist handmade polymer-clay & felt miniature), **`pastel-chalk-grain`** (Shaun Tan Conté pastel chalk & charcoal cinema), **`firewatch-twilight`** (Olly Moss *Firewatch* 6-layer twilight ridge screenprint), and **`magritte-horizon`** (René Magritte 75%-open ocean/sky surreal horizon) join the 24 museum minimalist traditions — automatically rendering **100% edge-to-edge full-bleed without safe-zone margins** in `--wordless` and `--mode inline`!
- **Pure 2-Element Sculptural Abstraction (`v8.0.1` · "神似而非形似")**: Hard-enforces museum-grade restraint in both Stage 1 art direction and AI editorial distillation — **at most 2 pure sculptural forms** (1 serene structural form + 1 luminous accent spark) suspended in generous archival space, strictly banning literal prop-stuffing (gadgets, consoles, bowls, stacked UI bars, miniature furniture) so real article covers match the breathtaking cleanliness of the 24 style showcase templates.
- **AI Chief Editorial Director & Atomic Line-Breaker (`v8.0`)**: Reads raw `.md` drafts or tweets semantically to distill symmetric, zero-sleaze 2-line hooks + bespoke physical-tension visual metaphors; built-in atomic CJK numeral-unit tokenizer prevents ever splitting numbers from units (`3 分钟`, `2000 人`, `10 万`).
- **Persistent Brand Style & Curated Pool Lock (`--lock-style` / `--lock-pool` / `--show-default` / `--unlock-style`)**: Lock either **1 signature style** OR a **curated 2–3 style column trio** (`~/.x-minimal-visual/profile.json`). Every future post automatically routes within your locked visual identity (and `--variants 3` pitches your 3 locked favorites side-by-side) while crafting a fresh visual metaphor for each new headline.
- **24 East-meets-West Minimalist Art Traditions × 27 Couture Palettes (`648` Preset Combinations)**: Spans *Song-Dynasty Zen dry-brush ink*, *24K Kintsugi stoneware*, *Kawase Hasui Shin-Hanga woodblock*, *Dunhuang mineral fresco*, *Carlo Scarpa Roman travertine & brass*, *Swisstopo elevation contours*, *single-sheet scored origami crease*, *James Turrell solar eclipse*, *Bauhaus X-ray axonometric wireframe*, *Sabine Marcelis frosted resin*, *Oxford copperplate intaglio engraving*, *René Magritte poetic surrealism*, *Kinfolk herbarium*, *Prussian cyanotype*, *Ru-kiln optical caustics*, *Issey Miyake sculptural silk*, *Bauhaus paper collage*, *Kenya Hara paper relief*, *New Yorker silkscreen*, *Tadao Ando Tyndall light*, *Swiss frosted vellum*, *Dieter Rams industrial dials*, *Parisian velvet scales*, and *Linear dark optics*.
- **27 Couture Color Palettes + Custom Hex**: Curated `70 : 20 : 6 : 4` museum palettes (`xuan-rice-paper`, `kintsugi-clay`, `song-celadon`, `hasui-twilight`, `dunhuang-ochre`, `milan-travertine`, `alpine-glacier`, `alabaster-coral`, `eclipse-obsidian`, `graphite-amber`, `pearl-persimmon`, `oxford-cream`, `magritte-sky`, `kinfolk-oat`, `cyanotype-prussian`, `kyoto-linen`, `klein-parchment`, `emerald-obsidian`, `zurich-cobalt`, `bordeaux-gold`, `braun-industrial`, etc.) plus `--custom-palette "#bg,#ink,#co_star,#spark"`.
- **Headline-to-Artwork Semantic & Chromatic Echo**: Automatically translates exact numbers (`80%`, `100 → 0`, `9 of 10`, `10x`), contrasts, and your `--highlight` color into the physical structure of the right-side artwork.
- **Zero-Deformation `4×` Retina Foundry Typography**:
  - Commanding optical auto-fit sizing (`71–79px` headlines + `26px` sub-hooks on `5:2`);
  - Pixel-exact `getbbox()` ink-bounds alignment, native OpenType GPOS pair-kerning for English/bilingual text, and uniform `0.19em` CJK-Latin spacing;
  - Built-in anti-sleaze clickbait gate (`哥删了吧` / `！！！` auto-blocked).
- **3 Layout Modes + `.md` Long-Form Workflow + Parallel Pitching**:
  - `--layout classic-left | editorial-split | cinematic-right`;
  - `--md-file article.md` strips UTF-8 BOM, YAML frontmatter, and Markdown syntax to distill hooks automatically;
  - `--variants 2` or `3` pitches multiple art directions in parallel via `ThreadPoolExecutor`;
  - `--contact-sheet ./out` compiles a 3-column Retina Exhibition Lookbook poster in 2 seconds.

---

## Quick Install

### Option 1 · One-Line Install via `skills` CLI (Recommended)

```bash
npx skills add rch618/x-minimal-visual
```

### Option 2 · Install as a Native AI Plugin (Recommended for Antigravity / Claude Code) or Universal Skill

```bash
# Native Antigravity AI Plugin (with logo card, routing rules & 3 modular sub-skills):
git clone https://github.com/rch618/x-minimal-visual.git ~/.gemini/config/plugins/x-minimal-visual

# Or Universal Standalone Skill (Codex / Claude Code / Cursor / Universal):
git clone https://github.com/rch618/x-minimal-visual.git ~/.agents/skills/x-minimal-visual
pip install pillow numpy
```

---

## Usage

### 1. In Chat (Antigravity / Codex / Claude Code / Cursor)

> "Use `x-minimal-visual` to generate a `5:2` X Article cover for this draft — try `kintsugi-ceramic` or `oriental-zen-ink`."  
> "Generate 3 style variants (`--variants 3`) for my tweet: 'Less code, 10x leverage. Put context in the system, not the prompt.'"

### 2. Via CLI (`scripts/generate.py`)

```bash
# 1. Verify Codex CLI, local system/open-source fonts, Pillow, and NumPy
python scripts/generate.py --self-check

# 2. Generate from raw tweet or explicit hook + Desktop/Mobile safe-zone QA sheet (no clutter eyebrows by default)
python scripts/generate.py \
  --style surreal-poetic --palette magritte-sky \
  --hook-title "看起来最轻的捷径，\n代价往往最重" --highlight "最重" \
  --sub-hook "所有命运馈赠的安逸，都在暗中标好了重量" \
  --ratio 5:2 --safe-zone-check --out-dir ./output --name cover_paradox

# 3. Full-Article Viral Visual Suite (v10.0): all 4 cover paradigms + smart hybrid 4x vector inline diagrams + storyboard + illustrated .md
python scripts/generate.py \
  --article-pack --md-file ./my_article.md --cover-type all --inline-mode hybrid --max-inline 4 \
  --safe-zone-check --out-dir ./article_visual_pack

# 4. Instant Functional Covers (--layout workflow-split / showcase-wall), Wordless Cover (--wordless), or Standalone Vector Diagram (--mode diagram)
python scripts/generate.py --layout workflow-split --workflow-labels "draft.md,AI 底图,真字库,零变形" --hook-title "27 种极简画风，\n中文字零变形" --highlight "零变形" --out-dir ./output --name cover_workflow
python scripts/generate.py --layout showcase-wall --gallery-dir ./assets/showcase_examples --hook-title "27 种极简画风，\n中文字零变形" --highlight "零变形" --out-dir ./output --name cover_showcase
python scripts/generate.py --wordless --md-file ./my_article.md --ratio 5:2 --safe-zone-check --out-dir ./output --name cover_wordless
python scripts/generate.py --mode diagram --tweet "Your section mechanism paragraph..." --ratio 16:9 --out-dir ./output --name sec01_diagram

# 4. Lock ONE signature style OR a curated 3-column brand pool for your X account
python scripts/generate.py --lock-style --style architectural-light --palette nordic-petrol --layout classic-left
python scripts/generate.py --lock-pool "industrial-precision:braun-industrial,architectural-light:nordic-petrol,refractive-caustics:song-celadon"
python scripts/generate.py --md-file ./next_post.md --out-dir ./output --name next_cover  # Auto-routes inside your locked brand pool!
python scripts/generate.py --unlock-style                                                 # Reset back to 24-style auto mode

# 5. Build a 3-column Retina Exhibition Master Lookbook from generated banners
python scripts/generate.py --contact-sheet ./output --out-dir ./output --name master_lookbook
```

---

## License & Commercial Dual-Licensing

This project is dual-licensed under the **[GNU Affero General Public License v3.0 (AGPL-3.0)](./LICENSE)** and a separate **Commercial License** — see **[NOTICE](./NOTICE)** for the bilingual summary:

1. **Open-Source & Creator Use (`AGPL-3.0`)**: Free for personal creators, researchers, and open-source projects adhering to AGPL-3.0. Any modification, redistribution, or derivative work **must** retain attribution to **[rch618](https://github.com/rch618)** (`https://github.com/rch618/x-minimal-visual`) and be licensed under **AGPL-3.0**.
2. **SaaS & Network Interaction (`AGPL-3.0 Section 13`)**: Hosting or integrating this project behind a web app, cloud API, browser extension service, or SaaS platform requires disclosing the complete corresponding source code to users under **AGPL-3.0**.
3. **Commercial Closed-Source Licensing**: To embed or bundle this Skill in proprietary/closed-source commercial products, paid SaaS platforms, or commercial packages without AGPL-3.0 source-disclosure obligations, please open an issue on GitHub to obtain a separate written commercial license from `rch618`.
4. **Font Compliance**: Zero font binaries are bundled in this repository; typography renders locally using OS-installed or open-source SIL OFL fonts on your machine.
