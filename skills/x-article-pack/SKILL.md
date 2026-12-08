---
name: x-article-pack
description: One-click Full-Article Unified Visual Director for Markdown long-form drafts (--article-pack): locks ONE coherent couture palette across the entire article, generates 5:2 cover(s) + smart hybrid section visuals (4x vector diagrams for frameworks/comparisons + full-bleed art for narrative sections) + storyboard + illustrated Markdown ready for X Articles.
---

# X Full-Article Visual Director (`x-article-pack` — Sub-Skill 3 of `x-minimal-visual` v11.0)

Use this skill whenever the user provides a **full Markdown article draft (`.md`)** and wants a **complete, visually unified cover + inline visual suite** ready to paste into X Articles (`x.com/compose/articles`, seamlessly compatible with `x-md-paste`).

Engine path: `scripts/generate.py` at the plugin root (`../../scripts/generate.py` relative to this file).

---

## 1. How `--article-pack` Works

1. **Unified Visual DNA Anchor**: Locks **ONE coherent `(style, palette)`** across the cover and every inline visual so the article reads like a single *Monocle* / *Anthropic* feature story rather than mismatched images.
2. **Flexible Cover Options (`--cover-type`)**:
   - `wordless`: `100%` full-bleed `5:2` wordless CinemaScope/craft cover (zero duplicate title above X's native bold H1!)
   - `titled`: `5:2` minimalist hook cover with `4×` Retina typography
   - `workflow`: Instant `5:2` Anthropic-style left hook + right vector schematic cover
   - `showcase`: Instant `5:2` Amir-style left hook + right tilted 3×3 gallery wall cover
   - `both` (default): Generates both `00_cover_wordless_5x2.png` and `00_cover_titled_5x2.png`
   - `all`: Generates all 4 cover variants so the author can pick their favorite
3. **Smart Hybrid Inline Routing (`--inline-mode hybrid`, default)**:
   - Automatically analyzes each `##` section:
     - Sections explaining **steps, workflows, comparisons, architectures, or checklists** -> rendered as crisp **`4×` Retina Vector Bookmark-Bait Diagrams** (`flow-loop`, `hub-spoke`, `split-compare`, `matrix-2x2`);
     - Sections telling **stories, turning points, or emotional metaphors** -> rendered as **100% full-bleed `16:9` editorial illustrations**.
   - (`--inline-mode diagram` forces all inline visuals to vector diagrams; `--inline-mode art` forces all inline visuals to artwork.)
4. **Complete Deliverables**:
   - `00_cover_*_5x2.png` + `01_inline_sec*_16x9.png`..`0N_inline_*`
   - `00_article_visual_storyboard.png` (one-glance Retina overview of cover + all section visuals)
   - `<stem>_illustrated.md` (clean copy of the article with inline image links inserted at the optimal section breaks, leaving the original `.md` untouched unless `--write-md` is set)
   - `visual_manifest.json`

---

## 2. Standard Commands

### Full Automatic Hybrid Suite (Recommended Default)
```powershell
python "<plugin_root>/scripts/generate.py" --article-pack --md-file "./article.md" --cover-type both --inline-mode hybrid --max-inline 4 --out-dir "./article_visual_pack"
```

### Pure Full-Bleed Wordless Cover + Hybrid Body Visuals (With Specific Style Number or Chinese Name)
```powershell
python "<plugin_root>/scripts/generate.py" --article-pack --md-file "./article.md" --cover-type wordless --style "35" --inline-mode hybrid --max-inline 4 --out-dir "./article_visual_pack"
```

### Ultra-Fast All-Vector Pack (Workflow Cover + 4 Vector Section Diagrams in ~3 Seconds Total!)
```powershell
python "<plugin_root>/scripts/generate.py" --article-pack --md-file "./article.md" --cover-type workflow --inline-mode diagram --max-inline 4 --out-dir "./article_visual_pack"
```

Always inspect `00_article_visual_storyboard.png` via `read_file` after generation to verify visual cohesion before presenting to the user!
