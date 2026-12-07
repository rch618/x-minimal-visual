# Visual DNA Specification v9.0.0 — Full-Article Editorial Visual Suite (24 Traditions × 27 Palettes × 3 Visual Modes)

`x-minimal-visual` v9.0.0 unites **24 East-meets-West Minimalist Art Traditions** (governed by the **Pure 2-Element Sculptural Abstraction Rule**) with **Enlarged 4× Retina Optical-Auto-Fit Foundry Typography** across **3 Editorial Visual Modes**:

1. **Three Cohesive Editorial Visual Modes (`--mode` / `--wordless` / `--article-pack`)**:
   - **Mode A · Titled Hook Cover (`--mode cover`, default)**:
     - `classic-left` (Default): Typography at `x: 16.8%–52.2%, y: 16.5%–64.8%` (optical midline `0.468`); Artwork at `x: 54%–81%, y: 20%–79%`.
     - `editorial-split`: Adds a `0.5pt` Kunsthalle vertical divider rule (`x: 51.8%, y: 21.5%–77.5%`) with cross-ticks and a jewel-spark center node.
     - `cinematic-right`: Artwork compactly framed in `x: 29.5%–47.5%` (strictly right of `x = 28%` so the bottom-left `X 文章` pill badge stays `100.00%` clear!), vertical divider at `x: 50.4%`, and commanding typography on the right (`x: 53.0%–83.6%`).
   - **Mode B · Wordless Golden-Centered Pure Cover (`--wordless` / `--mode wordless-cover`)**:
     - Designed for X Article cards that render the bold H1 title directly below the `5:2` (`1500×600`) cover image.
     - Golden-centered sculptural safe box: `x: 31.5%–71.5%, y: 17.5%–80.5%` (strictly `0.00%` overlap with bottom-left `X 文章` badge zone `x: 0%–28%, y: 68%–100%` and outer crop bleed).
   - **Mode C · Section-Parsed Unified Inline Suite (`--article-pack` / `--mode inline`)**:
     - Parses `.md` article sections (`parse_markdown_sections`), locks **ONE unified `(style, palette)` visual DNA anchor** across all covers and inline images, analyzes each section's exact content insight (`distill_article_visual_plan`), and renders posture-varied centered inline illustrations (`16:9` `1600×900` default, or `3:2` `1500×1000` / `5:2` `1500×600`; sculptural box `x: 23%–77%, y: 18.5%–81.5%`).
     - Compiles `00_article_visual_storyboard.png` + `<stem>_illustrated.md` + `visual_manifest.json`.

2. **27 Master Couture Palettes (`70 : 20 : 6 : 4` Chromatic Discipline)**:
   - **Light Archival Grounds (16)**: `kyoto-linen`, `klein-parchment`, `braun-industrial`, `botanical-sage`, `hermes-ochre`, `lavender-slate`, `xuan-rice-paper`, `song-celadon`, `magritte-sky`, `kinfolk-oat`, `dunhuang-ochre`, `milan-travertine`, `alpine-glacier`, `alabaster-coral`, `pearl-persimmon`, `oxford-cream`.
   - **Dark Velvet / Mineral Grounds (11)**: `emerald-obsidian`, `zurich-cobalt`, `bordeaux-gold`, `linear-space`, `nordic-petrol`, `gallery-mono`, `kintsugi-clay`, `cyanotype-prussian`, `hasui-twilight`, `eclipse-obsidian`, `graphite-amber`.

3. **Pure 2-Element Sculptural Discipline (`v8.0.1+`) & Exhibition Lookbooks**:
   - Every prompt enforces **AT MOST 2 pure sculptural elements** (1 structural form + 1 jewel-spark accent) with zero literal gadgets/props and `100%` seamless outer margins.
   - `--contact-sheet` compiles a `3232px`-wide 3-column Retina museum contact sheet on `#0C0D10` obsidian matte.
