# Visual DNA Specification v10.0.0 — Full-Article Viral Editorial Visual Suite (27 Traditions × 27 Palettes × 5 Cover Layouts × 4 Vector Inline Diagrams)

`x-minimal-visual` v10.0.0 unites **27 Minimalist & Viral Narrative Art Traditions** (governed by the **Pure 2-Element Sculptural Abstraction Rule**) with **Enlarged 4× Retina Optical-Auto-Fit Foundry Typography** and a **100% Zero-Deformation Vector Bookmark-Bait Diagram Engine (`scripts/diagram_engine.py`)**:

1. **Four Editorial Visual Modes (`--mode` / `--wordless` / `--article-pack`) & Five Cover Layouts (`--layout`)**:
   - **Mode A · Titled Hook Cover (`--mode cover`, default, 5 Layouts)**:
     - `classic-left` (Default): Typography at `x: 16.8%–52.2%, y: 16.5%–64.8%` (optical midline `0.468`); Artwork at `x: 54%–81%, y: 20%–79%`.
     - `editorial-split`: Adds a `0.5pt` Kunsthalle vertical divider rule (`x: 51.8%, y: 21.5%–77.5%`) with cross-ticks and a jewel-spark center node.
     - `cinematic-right`: Artwork compactly framed in `x: 29.5%–47.5%` (strictly right of `x = 28%` so the bottom-left `X 文章` pill badge stays `100.00%` clear!), vertical divider at `x: 50.4%`, and commanding typography on the right (`x: 53.0%–83.6%`).
     - `workflow-split` (`v10.0` · Anthropic schematic): Pure-vector instant cover — Left `4×` Retina hook + Right subtle drafting grid (`x > 45%`), caliper dimension ticks, dashed Bézier nodes (`x: 54.5%–86.4%`), floating skeleton card, and jewel-spark verification diamond (`0.00%` bleed).
     - `showcase-wall` (`v10.0` · Amir gallery wall): Pure-vector instant cover — Left `4×` Retina hook + Right `-9.5°` tilted 3×3 masonry wall of pure wordless artwork miniatures (`x: 53.2%–85.4%, y: 15%–84%`) with soft border vignette (`0.00%` bleed).
   - **Mode B · Wordless Golden-Centered Pure Cover (`--wordless` / `--mode wordless-cover`)**:
     - Designed for X Article cards that render the bold H1 title directly below the `5:2` (`1500×600`) cover image.
     - Golden-centered sculptural safe box: `x: 31.5%–71.5%, y: 17.5%–80.5%` (strictly `0.00%` overlap with bottom-left `X 文章` badge zone `x: 0%–28%, y: 68%–100%` and outer crop bleed).
   - **Mode C · 4× Retina Vector Bookmark-Bait Inline Diagrams (`--mode diagram` / `--inline-mode hybrid|diagram`)**:
     - Renders content-fitted, zero-deformation CJK/Latin vector diagrams (`16:9` `1600×900` default) on the locked palette's tactile cotton-paper/obsidian ground + subtle drafting grid across 4 archetypes: `flow-loop` (with smart target-node feedback return loop), `hub-spoke` (Bézier inputs -> dark hero hub -> verified output), `split-compare` (`×` vs `✓` before/after cards), and `matrix-2x2` (4-quadrant strategic matrix).
   - **Mode D · Smart Hybrid Full-Article Visual Suite (`--article-pack`)**:
     - Parses `.md` article sections (`parse_markdown_sections`), locks **ONE unified `(style, palette)` visual DNA anchor**, routes practical/mechanism/comparison sections to `diagram` and narrative/emotional sections to Pure 2-Element `art` (`--inline-mode hybrid`), skips trivial closing disclaimers, and compiles `00_article_visual_storyboard.png` + `<stem>_illustrated.md` + `visual_manifest.json`.

2. **27 Master Couture Palettes (`70 : 20 : 6 : 4` Chromatic Discipline)**:
   - **Light Archival Grounds (16)**: `kyoto-linen`, `klein-parchment`, `braun-industrial`, `botanical-sage`, `hermes-ochre`, `lavender-slate`, `xuan-rice-paper`, `song-celadon`, `magritte-sky`, `kinfolk-oat`, `dunhuang-ochre`, `milan-travertine`, `alpine-glacier`, `alabaster-coral`, `pearl-persimmon`, `oxford-cream`.
   - **Dark Velvet / Mineral Grounds (11)**: `emerald-obsidian`, `zurich-cobalt`, `bordeaux-gold`, `linear-space`, `nordic-petrol`, `gallery-mono`, `kintsugi-clay`, `cyanotype-prussian`, `hasui-twilight`, `eclipse-obsidian`, `graphite-amber`.

3. **Pure 2-Element Sculptural Discipline (`v8.0.1+`) & Exhibition Lookbooks**:
   - Every prompt enforces **AT MOST 2 pure sculptural elements** (1 structural form + 1 jewel-spark accent) with zero literal gadgets/props and `100%` seamless outer margins.
   - `--contact-sheet` compiles a `3232px`-wide 3-column Retina museum contact sheet on `#0C0D10` obsidian matte.
