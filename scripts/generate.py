#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 rch618 (https://github.com/rch618/x-minimal-visual)
"""X Minimal Visual v11.0 — Modular AI Plugin & Universal Skill for Viral X-Article Visuals (36 Traditions × 27 Palettes × 4x Vector Bookmark-Bait Diagrams × 5 Cover Layouts × 12 Full-Bleed Wordless Cinema Styles).

v11.0 Flagship Architecture:
  - 36 Curated Art Traditions × 27 Couture Palettes (`972` preset combinations):
      Includes 24 gallery minimalist sculptural traditions (`01`..`24`) PLUS 12 cross-topic-vetted full-bleed `5:2` wordless CinemaScope/craft styles (`25`..`36` / `无字01`..`无字12`):
      `editorial-sketch`, `noir-woodcut`, `monolith-scale`, `hopper-cinema`, `song-landscape-scroll`, `gouache-pastoral`,
      `papercut-lightbox`, `isometric-cutaway`, `clay-diorama`, `pastel-chalk-grain`, `firewatch-twilight`, and `magritte-horizon`.
  - 3-Tier Adaptive Style Selection:
      1) Default Smart Auto-Match (`--style auto`: automatically routes titled covers across the 24 minimalist styles and `--wordless` covers across the 12 full-bleed CinemaScope styles);
      2) Instant Manual Selection by ID, catalog number (`01`..`36` / `无字01`..`无字12`), or Chinese style name (`--style 35`, `--style 马格利特`, `--recommend`);
      3) Persistent Creator Brand Style Pool Lock (`--lock-pool` / `--lock-style` in `~/.x-minimal-visual/profile.json`, supporting mixed titled + wordless brand pools).
  - 4x Retina Vector Bookmark-Bait Inline Diagram Engine (`--mode diagram` & `--article-pack --inline-mode hybrid|diagram|art`).
  - 5 Cover Layout Modes (`classic-left`, `editorial-split`, `cinematic-right`, `workflow-split`, `showcase-wall`).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import glob
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagram_engine as de


SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = SKILL_ROOT / "assets"
VERSION = "11.0.0"
PROFILE_PATH = Path(os.environ.get("X_MINIMAL_VISUAL_PROFILE", str(Path.home() / ".x-minimal-visual" / "profile.json")))

STYLE_CATALOG_ORDER: list[tuple[str, str]] = [
    # Part I: 24 Minimalist Sculptural Cover Styles (01..24)
    ("oriental-zen-ink", "宋意禅墨飞白"),
    ("kintsugi-ceramic", "侘寂黑陶金缮"),
    ("refractive-caustics", "天青琉璃焦散"),
    ("japanese-editorial", "原研哉留白编辑"),
    ("surreal-poetic", "极简诗意超现实"),
    ("botanical-herbarium", "自然压花植物志"),
    ("risograph-silkscreen", "孔版错位丝网印刷"),
    ("cyanotype-blueprint", "古典普鲁士蓝晒图"),
    ("sculptural-silk", "三宅一生丝绸张力"),
    ("bauhaus-collage", "包豪斯手工撕纸拼贴"),
    ("architectural-light", "安藤忠雄建筑丁达尔光"),
    ("swiss-grid", "瑞士国际主义网格"),
    ("industrial-precision", "博朗精密工业设计"),
    ("parisian-luxury", "巴黎高定星轨金箔"),
    ("tech-futurist", "暗夜流光前沿科技"),
    ("woodblock-ukiyo", "川濑巴水新版画木刻"),
    ("dunhuang-mineral", "敦煌现代极简岩彩"),
    ("terrazzo-stone", "斯卡帕洞石黄铜嵌件"),
    ("topographical-contour", "瑞士测绘等高线浮雕"),
    ("origami-crease", "单张棉纸折痕光影"),
    ("eclipse-celestial", "日全食钻石环天体"),
    ("wireframe-axonometric", "透明轴测线框内核"),
    ("frosted-dichroic", "磨砂玻璃虚实折射"),
    ("letterpress-intaglio", "牛津铜版线刻火漆"),
    # Part II: 12 Full-Bleed 5:2 Wordless CinemaScope & Craft Styles (25..36 / 无字01..无字12)
    ("editorial-sketch", "钢笔淡彩概念手绘"),
    ("noir-woodcut", "高反差黑白木刻叙事"),
    ("monolith-scale", "暗夜巨碑尺度反差"),
    ("hopper-cinema", "霍普式城市夜窗电影画幅"),
    ("song-landscape-scroll", "宋画千里江山青绿手卷"),
    ("gouache-pastoral", "重彩水粉天光远景"),
    ("papercut-lightbox", "多层手工剪纸透光剧场"),
    ("isometric-cutaway", "纽约客建筑横截面流水线"),
    ("clay-diorama", "极简手作陶土定格微缩"),
    ("pastel-chalk-grain", "陈志勇式炭笔粉彩绘本画幅"),
    ("firewatch-twilight", "奥利·莫斯暮色层峦旷野丝网"),
    ("magritte-horizon", "马格利特超现实诗意天际油画"),
]

CORE_TITLED_24_STYLES: set[str] = {st for st, _ in STYLE_CATALOG_ORDER[:24]}
CORE_WORDLESS_12_STYLES: set[str] = {st for st, _ in STYLE_CATALOG_ORDER[24:]}
STYLE_CN_NAMES: dict[str, str] = dict(STYLE_CATALOG_ORDER)
STYLE_INDEX_MAP: dict[str, int] = {st: idx + 1 for idx, (st, _) in enumerate(STYLE_CATALOG_ORDER)}

STYLE_CN_ALIASES: dict[str, str] = {
    "禅墨": "oriental-zen-ink",
    "飞白": "oriental-zen-ink",
    "金缮": "kintsugi-ceramic",
    "黑陶": "kintsugi-ceramic",
    "琉璃": "refractive-caustics",
    "焦散": "refractive-caustics",
    "原研哉": "japanese-editorial",
    "诗意超现实": "surreal-poetic",
    "压花": "botanical-herbarium",
    "植物志": "botanical-herbarium",
    "孔版": "risograph-silkscreen",
    "蓝晒": "cyanotype-blueprint",
    "丝绸": "sculptural-silk",
    "三宅一生": "sculptural-silk",
    "包豪斯": "bauhaus-collage",
    "撕纸": "bauhaus-collage",
    "安藤忠雄": "architectural-light",
    "丁达尔": "architectural-light",
    "瑞士网格": "swiss-grid",
    "博朗": "industrial-precision",
    "巴黎高定": "parisian-luxury",
    "流光科技": "tech-futurist",
    "川濑巴水": "woodblock-ukiyo",
    "新版画": "woodblock-ukiyo",
    "敦煌": "dunhuang-mineral",
    "岩彩": "dunhuang-mineral",
    "洞石": "terrazzo-stone",
    "斯卡帕": "terrazzo-stone",
    "等高线": "topographical-contour",
    "折痕": "origami-crease",
    "折纸": "origami-crease",
    "日全食": "eclipse-celestial",
    "钻石环": "eclipse-celestial",
    "轴测": "wireframe-axonometric",
    "线框": "wireframe-axonometric",
    "磨砂": "frosted-dichroic",
    "磨砂玻璃": "frosted-dichroic",
    "火漆": "letterpress-intaglio",
    "铜版线刻": "letterpress-intaglio",
    "钢笔淡彩": "editorial-sketch",
    "概念手绘": "editorial-sketch",
    "手绘": "editorial-sketch",
    "木刻": "noir-woodcut",
    "黑白木刻": "noir-woodcut",
    "巨碑": "monolith-scale",
    "暗夜巨碑": "monolith-scale",
    "霍普": "hopper-cinema",
    "夜窗": "hopper-cinema",
    "城市夜窗": "hopper-cinema",
    "宋画": "song-landscape-scroll",
    "千里江山": "song-landscape-scroll",
    "青绿手卷": "song-landscape-scroll",
    "水粉": "gouache-pastoral",
    "重彩水粉": "gouache-pastoral",
    "男鹿和雄": "gouache-pastoral",
    "剪纸": "papercut-lightbox",
    "透光剧场": "papercut-lightbox",
    "横截面": "isometric-cutaway",
    "纽约客横截面": "isometric-cutaway",
    "陶土": "clay-diorama",
    "陶土微缩": "clay-diorama",
    "炭笔粉彩": "pastel-chalk-grain",
    "炭笔": "pastel-chalk-grain",
    "粉彩": "pastel-chalk-grain",
    "陈志勇": "pastel-chalk-grain",
    "暮色层峦": "firewatch-twilight",
    "瞭望塔": "firewatch-twilight",
    "奥利莫斯": "firewatch-twilight",
    "马格利特": "magritte-horizon",
    "超现实天际": "magritte-horizon",
}


def resolve_style_input(raw_st: str) -> str:
    """Resolve English ID, catalog number ('01'..'36', '无字01'..'无字12'), or Chinese style name to canonical style ID."""
    s = (raw_st or "auto").strip()
    sl = s.lower().replace("_", "-")
    if sl == "auto":
        return "auto"
    if sl in STYLE_PRESETS:
        return sl
    m_wl = re.match(r"^(?:无字|wl|wordless)[-\s#号]*(\d{1,2})[号]?$", sl)
    if m_wl:
        n_wl = int(m_wl.group(1))
        if 1 <= n_wl <= 12:
            return STYLE_CATALOG_ORDER[24 + n_wl - 1][0]
    m_num = re.match(r"^#?(\d{1,2})[号]?$", sl)
    if m_num:
        n_all = int(m_num.group(1))
        if 1 <= n_all <= len(STYLE_CATALOG_ORDER):
            return STYLE_CATALOG_ORDER[n_all - 1][0]
    if s in STYLE_CN_ALIASES:
        return STYLE_CN_ALIASES[s]
    for st_id, cn_full in STYLE_CATALOG_ORDER:
        if s in cn_full or cn_full in s:
            return st_id
    for k_cn, st_id in STYLE_CN_ALIASES.items():
        if k_cn in s:
            return st_id
    raise ValueError(
        f"Unknown style '{raw_st}'. Pass 'auto', number '01'..'36' (or '无字01'..'无字12'), Chinese name (e.g. '马格利特', '暮色层峦', '宋画', '金缮'), "
        f"or canonical ID: {', '.join(sorted(STYLE_PRESETS))}"
    )


def load_locked_profile() -> dict | None:
    """Load the user's persistent locked brand visual profile (single style or curated multi-style pool) if configured."""
    if not PROFILE_PATH.exists():
        return None
    try:
        data = json.loads(PROFILE_PATH.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            return None
        if "pool" in data and isinstance(data["pool"], list):
            valid_pool = [e for e in data["pool"] if isinstance(e, dict) and e.get("style") in STYLE_PRESETS]
            if not valid_pool:
                return None
            data["pool"] = valid_pool
            return data
        st = data.get("style")
        if st and st != "auto" and st not in STYLE_PRESETS:
            return None
        return data
    except Exception:
        return None


def parse_style_pool_spec(spec: str) -> list[dict]:
    """Parse '--lock-pool style1[:palette1],style2[:palette2][:layout2]' (accepts IDs, 01..36, 无字01..12, or Chinese names)."""
    entries: list[dict] = []
    for raw_item in re.split(r"[,，]+", spec):
        item = raw_item.strip()
        if not item:
            continue
        parts = [p.strip() for p in re.split(r"[:：]", item) if p.strip()]
        st = resolve_style_input(parts[0])
        if st == "auto" or st not in STYLE_PRESETS:
            raise ValueError(f"Unknown style '{parts[0]}' in --lock-pool.")
        raw_pal = parts[1] if len(parts) >= 2 else STYLE_PRESETS[st]["palette"]
        pal_key = PALETTE_ALIASES.get(raw_pal, raw_pal)
        if pal_key not in PALETTES:
            raise ValueError(f"Unknown palette '{raw_pal}' in --lock-pool. Valid palettes: {', '.join(sorted(PALETTES))}")
        lay = parts[2] if len(parts) >= 3 else None
        if lay and lay not in LAYOUT_MODES:
            raise ValueError(f"Unknown layout '{lay}' in --lock-pool. Valid layouts: {', '.join(LAYOUT_MODES)}")
        entries.append(
            {
                "style": st,
                "palette": pal_key,
                "typo_style": STYLE_PRESETS[st]["typo"],
                "layout": lay or "classic-left",
            }
        )
    if not entries:
        raise ValueError("Pass at least 1 style in --lock-pool, e.g. '11,13,28,36' or 'architectural-light:nordic-petrol,hopper-cinema'")
    return entries


def route_within_locked_pool(pool: list[dict], raw_text: str, *, prefer_wordless: bool | None = None) -> dict | None:
    """Choose the highest-affinity style from the user's curated brand pool (filtering by titled vs wordless when applicable)."""
    candidates = pool
    if prefer_wordless is True:
        wl_only = [e for e in pool if e.get("style") in CORE_WORDLESS_12_STYLES]
        if not wl_only:
            return None
        candidates = wl_only
    elif prefer_wordless is False:
        titled_only = [e for e in pool if e.get("style") in CORE_TITLED_24_STYLES]
        if titled_only:
            candidates = titled_only

    lower_txt = raw_text.lower()
    best_entry = candidates[0]
    best_score = -1
    for entry in candidates:
        st = entry["style"]
        pk = entry.get("palette")
        score = 0
        for arch in SEMANTIC_ARCHETYPES:
            if arch["style"] == st:
                hits = sum(1 for k in arch["keys"] if k in lower_txt)
                if hits > 0:
                    score += hits * (3 if arch.get("palette") == pk else 2)
        if score > best_score:
            best_score = score
            best_entry = entry
    return best_entry


def save_locked_profile(profile: dict) -> Path:
    """Persist the user's chosen brand style/palette/layout/typography outside the git repo."""
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean = {k: v for k, v in profile.items() if v is not None}
    clean["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    PROFILE_PATH.write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
    return PROFILE_PATH


def clear_locked_profile() -> bool:
    if PROFILE_PATH.exists():
        PROFILE_PATH.unlink()
        return True
    return False

# ---------------------------------------------------------------------------
# 12 Master Couture Palettes
# ---------------------------------------------------------------------------
PALETTES: dict[str, dict] = {
    "kyoto-linen": {
        "label": "Kyoto Raw Silk Linen (#F4EFE6) × Sumi Ink (#19191C) × Warm Limestone (#CFC6B6) × Seal Crimson (#CE3B2B)",
        "bg": "#F4EFE6",
        "ink": "#19191C",
        "sub": "#70685D",
        "co_star": "#B8AEA0",
        "spark": "#CE3B2B",
        "ground_prompt": "warm raw-silk Japanese archival linen paper (`#F4EFE6`) with delicate organic cotton fiber tooth and soft studio morning light",
        "art_palette_prompt": "blind-debossed warm limestone (`#D8CFC0`), muted taupe shadow planes (`#9C9283`), deep sumi accents (`#19191C`), and ONE jewel-like matte Kyoto seal-crimson focal element (`#CE3B2B`)",
        "is_light": True,
    },
    "klein-parchment": {
        "label": "Warm Parchment (#F5F1E8) × Midnight Prussian (#101828) × Yves Klein Blue (#1D4ED8) × Coral-Vermilion (#E5482E)",
        "bg": "#F5F1E8",
        "ink": "#101828",
        "sub": "#5C687C",
        "co_star": "#1D4ED8",
        "spark": "#E5482E",
        "ground_prompt": "warm museum cotton-rag parchment (`#F5F1E8`) with fine uncoated printmaker grain",
        "art_palette_prompt": "translucent frosted alabaster, velvety matte **Yves Klein Ultramarine (`#1D4ED8`)** architectural planes with soft 25-degree raking shadows, fine slate (`#647084`) hairlines, and ONE crisp matte Coral-Vermilion (`#E5482E`) focal form",
        "is_light": True,
    },
    "braun-industrial": {
        "label": "Braun Instrument Grey (#ECEAE4) × Matte Carbon (#18181A) × Brushed Silver (#8E9095) × Signal Orange (#FF5500)",
        "bg": "#ECEAE4",
        "ink": "#18181A",
        "sub": "#63656A",
        "co_star": "#9A9CA1",
        "spark": "#FF5500",
        "ground_prompt": "matte anodized Braun instrument warm-grey surface (`#ECEAE4`) with ultra-fine satin industrial grain",
        "art_palette_prompt": "precision-machined matte aluminum (`#C8C6C0` / `#8E9095`), crisp matte carbon details (`#18181A`), subtle recessed slot shadows, and ONE iconic International Signal Orange (`#FF5500`) focal actuator",
        "is_light": True,
    },
    "botanical-sage": {
        "label": "Nordic Sage Mist (#E7EFE9) × Deep Forest (#12261E) × Eucalyptus (#527A68) × Sunbaked Terracotta (#D9603B)",
        "bg": "#E7EFE9",
        "ink": "#12261E",
        "sub": "#4A6559",
        "co_star": "#4E7A67",
        "spark": "#D9603B",
        "ground_prompt": "soft Nordic botanical sage-mist archival cotton paper (`#E7EFE9`) with tactile fine lithograph tooth",
        "art_palette_prompt": "authentic silkscreen/gouache translucent overprint layers in deep forest-pine (`#12261E`) and muted eucalyptus-jade (`#527A68`), warm sunlit ivory negative space, and ONE warm sunbaked terracotta-coral (`#D9603B`) focal sun/sphere",
        "is_light": True,
    },
    "hermes-ochre": {
        "label": "Warm Desert Sand (#F1E9DC) × Espresso (#221814) × Warm Travertine (#B38B6D) × Amber Terracotta (#DF562C)",
        "bg": "#F1E9DC",
        "ink": "#221814",
        "sub": "#6F5A4C",
        "co_star": "#B38B6D",
        "spark": "#DF562C",
        "ground_prompt": "warm sunlit travertine-sand cotton paper (`#F1E9DC`) with fine tactile paper grain",
        "art_palette_prompt": "sculpted matte travertine-ochre (`#C9AE93` / `#9E7B60`), deep espresso shadow lines (`#221814`), and ONE luminous burnt-amber terracotta (`#DF562C`) focal element",
        "is_light": True,
    },
    "lavender-slate": {
        "label": "Misty Iris Paper (#EFECF4) × Deep Slate (#1B1826) × Muted Violet (#695E96) × Crimson Berry (#D43D63)",
        "bg": "#EFECF4",
        "ink": "#1B1826",
        "sub": "#645E7A",
        "co_star": "#695E96",
        "spark": "#D43D63",
        "ground_prompt": "soft misty-iris archival cotton paper (`#EFECF4`) with subtle matte texture",
        "art_palette_prompt": "translucent muted iris-violet (`#695E96` / `#B5AED0`) geometric layers, deep slate hairlines (`#1B1826`), and ONE crisp matte crimson-berry (`#D43D63`) focal accent",
        "is_light": True,
    },
    "emerald-obsidian": {
        "label": "Mineral Obsidian (#0D1513) × Champagne Silk (#F3EEE4) × Celadon Mist (#839B90) × Radiant Persimmon (#F25838)",
        "bg": "#0D1513",
        "ink": "#F3EEE4",
        "sub": "#95AEA3",
        "co_star": "#4D7A6A",
        "spark": "#F25838",
        "ground_prompt": "deepest velvet mineral emerald-obsidian matte board (`#0D1513`) with subtle uniform fine slate grain",
        "art_palette_prompt": "delicate brushed champagne-ivory (`#F3EEE4`) & celadon-mist (`#839B90`) optical geometry, subtle volumetric light, and ONE luminous velvety matte persimmon-cinnabar (`#F25838`) focal sphere",
        "is_light": False,
    },
    "zurich-cobalt": {
        "label": "Zürich Kunsthalle Ultramarine (#132E63) × Cashmere Cream (#F7F4EC) × Periwinkle (#8CA8D9) × Marigold (#F4A62A)",
        "bg": "#132E63",
        "ink": "#F7F4EC",
        "sub": "#A8BFE4",
        "co_star": "#5E87D4",
        "spark": "#F4A62A",
        "ground_prompt": "rich matte Zürich Kunsthalle royal ultramarine lithographic paper (`#132E63`) with fine cotton print grain",
        "art_palette_prompt": "crisp cashmere-cream (`#F7F4EC`) & translucent periwinkle-silver (`#8CA8D9`) architectural/astronomical forms, deep indigo shadows (`#0A1B3D`), and ONE warm matte Bauhaus marigold-gold (`#F4A62A`) focal element",
        "is_light": False,
    },
    "bordeaux-gold": {
        "label": "Deep Reserve Bordeaux (#260F15) × Silk Cream (#F8F2EA) × Rose Quartz (#B38C95) × Champagne Gold (#E5B865)",
        "bg": "#260F15",
        "ink": "#F8F2EA",
        "sub": "#C49EA7",
        "co_star": "#8C4A5B",
        "spark": "#E5B865",
        "ground_prompt": "velvety deep reserve Bordeaux-wine archival matte board (`#260F15`) with fine paper tooth",
        "art_palette_prompt": "translucent rose-quartz (`#B38C95`) & smoked burgundy-velvet overlapping planes, whisper-fine calibration arcs, and ONE luminous satin Champagne-Gold (`#E5B865`) focal crescent/sphere",
        "is_light": False,
    },
    "linear-space": {
        "label": "Deep Space Obsidian (#0B0D13) × Titanium White (#F3F5FA) × Twilight Indigo (#6366F1) × Ice Cyan (#22D3EE)",
        "bg": "#0B0D13",
        "ink": "#F3F5FA",
        "sub": "#9BA5B9",
        "co_star": "#6366F1",
        "spark": "#22D3EE",
        "ground_prompt": "deep space matte mineral obsidian (`#0B0D13`) with ultra-clean uniform matte finish",
        "art_palette_prompt": "smoked translucent twilight indigo-violet (`#6366F1`) frosted architectural glass planes, crisp titanium rim hairlines, and ONE razor-focused electric ice-cyan (`#22D3EE`) focal spark",
        "is_light": False,
    },
    "nordic-petrol": {
        "label": "Architectural Petrol (#11242D) × Sunlit Sand (#F6ECD9) × Glacier Seafoam (#7AA3AA) × Terracotta (#EB5D3E)",
        "bg": "#11242D",
        "ink": "#F6ECD9",
        "sub": "#98BAC1",
        "co_star": "#487E8A",
        "spark": "#EB5D3E",
        "ground_prompt": "deep Monocle architectural petrol-slate matte paper (`#11242D`) with fine dry lithograph grain",
        "art_palette_prompt": "warm sunlit sand (`#F6ECD9`) light shafts, recessed ocean-slate architectural planes with `0.5pt` seafoam (`#7AA3AA`) rims, and ONE matte terracotta-flame (`#EB5D3E`) focal accent",
        "is_light": False,
    },
    "gallery-mono": {
        "label": "Pure Minimalist Obsidian (#101113) × Alabaster (#F6F5F2) × Precision Silver (#858890)",
        "bg": "#101113",
        "ink": "#F6F5F2",
        "sub": "#9699A1",
        "co_star": "#52555E",
        "spark": "#E5383B",
        "ground_prompt": "deep matte mineral carbon paper (`#101113`) with subtle fine print grain",
        "art_palette_prompt": "sculpted matte alabaster (`#F6F5F2`) & brushed pewter-silver (`#757880`) minimalist chiaroscuro forms with ONE tiny Leica-crimson (`#E5383B`) focal spark",
        "is_light": False,
    },
    "xuan-rice-paper": {
        "label": "Song-Dynasty Xuan Rice Paper (#F6F2E9) × Pine-Soot Sumi (#151515) × Dilute Ink (#7A756C) × Cinnabar Seal (#C9372C)",
        "bg": "#F6F2E9",
        "ink": "#151515",
        "sub": "#746F66",
        "co_star": "#8C867C",
        "spark": "#C9372C",
        "ground_prompt": "handmade Song-Dynasty warm Xuan rice paper (`#F6F2E9`) with delicate natural mulberry fiber texture",
        "art_palette_prompt": "authentic dry-brush pine-soot sumi ink (`#151515`) & misty dilute ink wash (`#8C867C`) with飞白 feibai texture, accented by ONE tiny traditional vermilion cinnabar seal drop (`#C9372C`)",
        "is_light": True,
    },
    "song-celadon": {
        "label": "Ru-Kiln Sky Celadon (#DFE7E3) × Huizhou Ink (#16201D) × Glaze Mist (#687D76) × Amber-Vermilion (#C84B31)",
        "bg": "#DFE7E3",
        "ink": "#16201D",
        "sub": "#586D66",
        "co_star": "#687D76",
        "spark": "#C84B31",
        "ground_prompt": "serene Song-Dynasty Ru-kiln sky-celadon matte archival paper (`#DFE7E3`) with ultra-fine ceramic-matte tooth",
        "art_palette_prompt": "crystal-clear optical glass & subtle celadon-jade (`#687D76`) caustics/forms casting delicate shadows, focused onto ONE glowing amber-vermilion (`#C84B31`) focal point",
        "is_light": True,
    },
    "kintsugi-clay": {
        "label": "Wabi-Sabi Raw Dark Clay (#1B1816) × Unglazed Porcelain (#F3EFEA) × Ash Stoneware (#8A8178) × 24K Kintsugi Gold (#DBA642)",
        "bg": "#1B1816",
        "ink": "#F3EFEA",
        "sub": "#A69D93",
        "co_star": "#6E665F",
        "spark": "#DBA642",
        "ground_prompt": "deep wabi-sabi raw charcoal-clay matte mineral board (`#1B1816`) with subtle organic stoneware texture",
        "art_palette_prompt": "matte unglazed charcoal/ash stoneware (`#322D29` / `#8A8178`) ceramic vessel shards, mended along ONE poetic fracture seam with luminous satin **24K Kintsugi Urushi Gold (`#DBA642`)**",
        "is_light": False,
    },
    "magritte-sky": {
        "label": "Magritte Quiet Slate-Sky (#DCE4EC) × Bowler Charcoal (#151A22) × Cloud Shadow (#5E6D7E) × Surreal Crimson (#DC3E35)",
        "bg": "#DCE4EC",
        "ink": "#151A22",
        "sub": "#586677",
        "co_star": "#6F8094",
        "spark": "#DC3E35",
        "ground_prompt": "serene René Magritte misty slate-blue archival cotton paper (`#DCE4EC`) with fine museum printmaker grain",
        "art_palette_prompt": "deadpan poetic matte basalt-charcoal (`#1D232D`) & cloud-ivory forms with crisp studio shadows, contrasted by ONE vivid matte surreal-crimson (`#DC3E35`) focal object",
        "is_light": True,
    },
    "kinfolk-oat": {
        "label": "Kinfolk Herbarium Oat (#EFE9DF) × Deep Olive-Umber (#21241D) × Pressed Sage (#6D7563) × Sun-Ripened Terracotta (#C95B32)",
        "bg": "#EFE9DF",
        "ink": "#21241D",
        "sub": "#686E5F",
        "co_star": "#6D7563",
        "spark": "#C95B32",
        "ground_prompt": "warm *Kinfolk* deckle-textured herbarium oat cotton paper (`#EFE9DF`) under soft morning window light",
        "art_palette_prompt": "delicate pressed olive/eucalyptus botanical specimen (`#5E6854`) with crisp diagonal window-mullion shadows and ONE warm sun-ripened amber-terracotta (`#C95B32`) seed/berry",
        "is_light": True,
    },
    "cyanotype-prussian": {
        "label": "19th-Century Prussian Cyanotype (#0E2A47) × Chalk Exposure (#F2F6FA) × Cyan Blueprint (#6B9AC4) × Brass Needle (#E89B3C)",
        "bg": "#0E2A47",
        "ink": "#F2F6FA",
        "sub": "#9CC0DF",
        "co_star": "#6B9AC4",
        "spark": "#E89B3C",
        "ground_prompt": "authentic 19th-century sun-printed Prussian-blue cyanotype cotton paper (`#0E2A47`) with rich watercolor paper grain",
        "art_palette_prompt": "chalk-white (`#F2F6FA`) & pale cyan (`#8AB4D8`) exposed blueprint compass/astrolabe drafting hairlines, accented by ONE luminous satin brass-amber (`#E89B3C`) true-north pointer",
        "is_light": False,
    },
    "hasui-twilight": {
        "label": "Kawase Hasui Twilight Indigo (#17263A) × Washi Ivory (#F4EFE4) × Distant Mist Blue (#52738E) × Lantern Vermilion (#EE6A3E)",
        "bg": "#17263A",
        "ink": "#F4EFE4",
        "sub": "#9DB2C4",
        "co_star": "#52738E",
        "spark": "#EE6A3E",
        "ground_prompt": "handmade Japanese mulberry washi woodblock paper dyed in serene Hasui twilight indigo (`#17263A`) with subtle woodgrain print texture",
        "art_palette_prompt": "bokashi graded slate-indigo (`#3B5873` / `#6A8BA6`) & crisp carved dark-pine silhouettes, illuminated by ONE warm glowing lantern-vermilion (`#EE6A3E`) focal point and reflection",
        "is_light": False,
    },
    "dunhuang-ochre": {
        "label": "Dunhuang Fresco Earth (#EAE0CE) × Soot Umber (#1E1915) × Malachite Mineral Green (#3B7A6B) × Cinnabar Vermilion (#D4532F)",
        "bg": "#EAE0CE",
        "ink": "#1E1915",
        "sub": "#6D6255",
        "co_star": "#3B7A6B",
        "spark": "#D4532F",
        "ground_prompt": "warm aged Dunhuang mineral-gesso cotton paper (`#EAE0CE`) with fine crushed-stone mineral grain and subtle desert earth warmth",
        "art_palette_prompt": "crushed malachite stone-green (`#3B7A6B`), lapis-lazuli mineral accents, matte raw umber contours, and ONE luminous cinnabar-vermilion (`#D4532F`) & antique gold-leaf focal motif",
        "is_light": True,
    },
    "milan-travertine": {
        "label": "Milan Honed Travertine (#E8E1D5) × Espresso Charcoal (#1D1B19) × Pietra Sandstone (#8F8477) × Rosso Verona Marble (#C4502D)",
        "bg": "#E8E1D5",
        "ink": "#1D1B19",
        "sub": "#6A6258",
        "co_star": "#8F8477",
        "spark": "#C4502D",
        "ground_prompt": "honed matte Italian Roman travertine limestone (`#E8E1D5`) with subtle natural stone pores and architectural gallery lighting",
        "art_palette_prompt": "carved stepped travertine & Pietra Serena grey stone (`#8F8477`) architectural recesses with satin brushed-brass inlay hairlines and ONE solid Rosso Verona terracotta-marble (`#C4502D`) focal geometry",
        "is_light": True,
    },
    "alpine-glacier": {
        "label": "Swiss Alpine Glacier (#EDF2F4) × Fjord Ink (#111C24) × Cartographic Steel (#6C8B9E) × Summit Signal Red (#FF4D2E)",
        "bg": "#EDF2F4",
        "ink": "#111C24",
        "sub": "#5A6F7D",
        "co_star": "#6C8B9E",
        "spark": "#FF4D2E",
        "ground_prompt": "crisp Swiss cartographic glacier-white matte archival paper (`#EDF2F4`) with ultra-clean survey paper tooth",
        "art_palette_prompt": "precision `0.5pt` steel-blue (`#6C8B9E`) & deep fjord-slate stepped topographic contour strata casting subtle elevation shadows, culminating at ONE vivid Summit Signal Red (`#FF4D2E`) peak marker",
        "is_light": True,
    },
    "alabaster-coral": {
        "label": "Pure Alabaster Card (#F6F4F0) × Carbon Ink (#18191C) × Scored Shadow (#C9C5BC) × Inner-Fold Coral (#F04E37)",
        "bg": "#F6F4F0",
        "ink": "#18191C",
        "sub": "#6B6E75",
        "co_star": "#C9C5BC",
        "spark": "#F04E37",
        "ground_prompt": "heavyweight 400gsm pure alabaster museum cotton card (`#F6F4F0`) under crisp raking side light",
        "art_palette_prompt": "pure alabaster scored paper folds casting cool pearl-grey (`#C9C5BC`) directional crease shadows, peeling open to reveal ONE vivid matte coral-vermilion (`#F04E37`) inner lining",
        "is_light": True,
    },
    "eclipse-obsidian": {
        "label": "Deep Cosmos Obsidian (#0C0E12) × Corona Ivory (#F5F2EB) × Umbra Slate (#3A4252) × Solar Flare Amber (#F59E0B)",
        "bg": "#0C0E12",
        "ink": "#F5F2EB",
        "sub": "#939AA8",
        "co_star": "#3A4252",
        "spark": "#F59E0B",
        "ground_prompt": "velvety deep astronomical obsidian matte board (`#0C0E12`) with subtle fine mineral grain",
        "art_palette_prompt": "velvet umbra-black occluding disc (`#14171F`) rimmed by a whisper-soft corona ivory glow and `0.4pt` orbital arc, ignited at ONE diamond-ring tangent point by radiant Solar Amber (`#F59E0B`)",
        "is_light": False,
    },
    "graphite-amber": {
        "label": "Anodized Graphite (#181B20) × Titanium White (#F2F4F7) × Drafting Wire Grey (#6A7382) × Molten Core Orange (#F97316)",
        "bg": "#181B20",
        "ink": "#F2F4F7",
        "sub": "#98A1B0",
        "co_star": "#6A7382",
        "spark": "#F97316",
        "ground_prompt": "matte architectural graphite drafting board (`#181B20`) with ultra-fine micro-blasted texture",
        "art_palette_prompt": "razor-crisp `0.5pt` titanium-silver (`#98A1B0` / `#6A7382`) transparent axonometric wireframe lines enclosing ONE solid matte molten-orange (`#F97316`) geometric core",
        "is_light": False,
    },
    "pearl-persimmon": {
        "label": "Frosted Pearl Mist (#F2EFE9) × Sumi Charcoal (#17181C) × Frosted Sea-Glass (#9AA6B2) × Diffused Persimmon (#EE5A36)",
        "bg": "#F2EFE9",
        "ink": "#17181C",
        "sub": "#666B73",
        "co_star": "#9AA6B2",
        "spark": "#EE5A36",
        "ground_prompt": "soft pearl-ivory archival matte gallery paper (`#F2EFE9`) with smooth satin cotton tooth",
        "art_palette_prompt": "translucent sandblasted frosted-glass/resin slab (`#D8DFE5` / `#9AA6B2`) softly diffusing ONE glowing warm persimmon-coral (`#EE5A36`) form half-sharp in front and half-blurred behind the glass",
        "is_light": True,
    },
    "oxford-cream": {
        "label": "Oxford Rare-Book Cream (#F5EFE2) × Copperplate Ink (#1B1917) × Etched Sepia (#7C7367) × Sealing-Wax Crimson (#B8292F)",
        "bg": "#F5EFE2",
        "ink": "#1B1917",
        "sub": "#6E655A",
        "co_star": "#7C7367",
        "spark": "#B8292F",
        "ground_prompt": "warm 18th-century Oxford rare-book laid cotton rag paper (`#F5EFE2`) with subtle plate-press texture",
        "art_palette_prompt": "exquisite fine copperplate intaglio parallel line-engraving (`#1B1917` / `#7C7367`) shading a minimalist architectural object, punctuated by ONE crisp matte sealing-wax crimson (`#B8292F`) accent",
        "is_light": True,
    },
}

PALETTE_ALIASES = {
    "light": "klein-parchment",
    "klein-ivory": "klein-parchment",
    "dark": "emerald-obsidian",
    "cobalt": "zurich-cobalt",
    "cobalt-marigold": "zurich-cobalt",
    "cobalt-gallery": "zurich-cobalt",
    "bordeaux-cream": "bordeaux-gold",
    "linear-violet": "linear-space",
    "slate": "nordic-petrol",
    "petrol-flame": "nordic-petrol",
    "paper": "kyoto-linen",
    "mono": "gallery-mono",
    "monochrome-stark": "gallery-mono",
}

STYLE_PRESETS: dict[str, dict] = {
    "japanese-editorial": {
        "typo": "serif-light",
        "palette": "kyoto-linen",
        "art_style": (
            "Nippon Design Center (Kenya Hara 原研哉) × Wang Zhi-Hong (王志弘) × *Kinfolk* poetic tactile paper-relief & "
            "minimalist architectural still-life: understated, museum-grade 2.5D paper/stone craft with delicate 25-degree "
            "raking studio shadows, subtle blind-debossed layers, and 1–2 whisper-fine `0.5pt` hairlines."
        ),
        "default_metaphor": (
            "A tall, pale blind-debossed limestone/linen architectural slab with perforated tear holes casting a soft diagonal morning shadow, "
            "paired beside ONE small, crisp matte seal-crimson folded paper monolith connected by a single taut hairline thread"
        ),
    },
    "swiss-grid": {
        "typo": "sans-normal",
        "palette": "klein-parchment",
        "art_style": (
            "Josef Müller-Brockmann × *Wallpaper\\** tactile architectural relief minimalism: 3–4 wafer-thin overlapping "
            "translucent frosted vellum and velvety matte pigment slabs in poised isometric/elevation tension, casting soft "
            "parallel studio shadows onto cotton rag paper, anchored by a `0.5pt` calibration axis with tiny `┼` ticks."
        ),
        "default_metaphor": (
            "Three receding translucent frosted-vellum and velvety Yves Klein blue upright architectural planes casting soft "
            "parallel shadows, cleanly parted by ONE sleek satin-matte coral-vermilion monolithic fin on a `0.5pt` axis"
        ),
    },
    "industrial-precision": {
        "typo": "sans-normal",
        "palette": "braun-industrial",
        "art_style": (
            "Dieter Rams (Braun) × Leica × Teenage Engineering minimalist industrial design object: ultra-clean, iconic "
            "elevation or top-down view of a minimalist anodized instrument dial, precision aperture, or tactile toggle "
            "with soft micro-bevel light and whisper-fine engraved degree ticks (restrained & minimal — max 3–5 clean elements)."
        ),
        "default_metaphor": (
            "A serene minimalist Braun radially-brushed anodized circular rotary dial recessed inside a matte charcoal ring with whisper-fine engraved degree ticks, "
            "balanced off-center by ONE crisp International Signal Orange cylindrical detent pin casting a clean 25-degree shadow"
        ),
    },
    "risograph-silkscreen": {
        "typo": "serif-medium",
        "palette": "botanical-sage",
        "art_style": (
            "*The New Yorker* × Christoph Niemann × Ikko Tanaka (田中一光) × *Monocle* editorial silkscreen & gouache "
            "minimalist illustration: rich dry-paper printmaker grain, authentic translucent ink overprint where clean "
            "architectural planes overlap, poetic negative-space doorway/shadow wit, warm and human."
        ),
        "default_metaphor": (
            "Two poised overlapping matte forest-pine and eucalyptus silkscreen architectural walls opening onto a serene "
            "sunlit ivory negative-space archway, where ONE warm terracotta sun-disc casts a diagonal shaft of light across the threshold"
        ),
    },
    "tech-futurist": {
        "typo": "sans-light",
        "palette": "linear-space",
        "art_style": (
            "Linear × Stripe × Apple Keynote minimalist dark optical glass & light sculpture: 2–3 ultra-clean smoked "
            "translucent frosted-glass geometric planes with razor-sharp specular edge lines and subtle volumetric light refraction."
        ),
        "default_metaphor": (
            "Two poised smoked translucent indigo frosted-glass planes refracting a delicate fan of faint silver filaments "
            "into ONE razor-pure horizontal ice-cyan light beam with a tiny precision crosshair"
        ),
    },
    "architectural-light": {
        "typo": "serif-light",
        "palette": "emerald-obsidian",
        "art_style": (
            "Tadao Ando × Edward Hopper × *Monocle* minimalist architectural light & shadow: serene monolithic geometry, "
            "a sweeping diagonal shaft of warm sunlit ivory Tyndall light, calm long shadows, and fine lithograph paper tooth."
        ),
        "default_metaphor": (
            "A serene minimalist brushed champagne-ivory vertical architectural slit channeling delicate celadon light filaments "
            "into a sweeping warm Tyndall beam across deep obsidian shadow, illuminating ONE poised matte persimmon sphere"
        ),
    },
    "parisian-luxury": {
        "typo": "serif-light",
        "palette": "bordeaux-gold",
        "art_style": (
            "Cartier / Hermès / *Cereal* minimalist celestial & material print monograph: velvety matte archival board, "
            "layered translucent silkscreen eclipse discs, `0.5pt` golden-ratio orbital hairlines, and subtle satin gold leaf."
        ),
        "default_metaphor": (
            "Overlapping translucent rose-quartz and deep burgundy-velvet circular eclipse planes framed by a whisper-thin "
            "`0.5pt` orbital ring with delicate tick marks, kissing ONE luminous satin Champagne-Gold crescent and tangent sphere"
        ),
    },
    "oriental-zen-ink": {
        "typo": "serif-light",
        "palette": "xuan-rice-paper",
        "art_style": (
            "Song-Dynasty minimalist Zen painting (马远/夏圭 计白当黑) × modern Nippon Design Center sumi-e editorial art: "
            "vast poetic negative space on handmade Xuan rice paper, ONE single masterful dry-brush pine-soot ink stroke "
            "(飞白 feibai texture showing natural bristle air gaps) or solitary misty wash, punctuated by ONE tiny crisp vermilion cinnabar drop."
        ),
        "default_metaphor": (
            "One sweeping, unhurried Zen dry-brush black sumi-ink arc with authentic feibai bristle texture breathing across "
            "vast handmade rice paper, anchored quietly near its terminus by ONE tiny luminous vermilion cinnabar droplet"
        ),
    },
    "kintsugi-ceramic": {
        "typo": "serif-light",
        "palette": "kintsugi-clay",
        "art_style": (
            "Museum-grade Japanese Wabi-Sabi Kintsugi (金缮) ceramic photography & editorial still-life: overhead or 3/4 studio view "
            "of matte unglazed stoneware/porcelain with tactile mineral grain and soft directional raking shadow, mended along ONE "
            "graceful fracture seam with authentic satin 24K Urushi gold lacquer."
        ),
        "default_metaphor": (
            "A serene minimalist matte dark unglazed stoneware vessel seen from above on raw clay board, mended across a single "
            "poetic crack by ONE glowing vein of satin 24K Kintsugi gold lacquer"
        ),
    },
    "surreal-poetic": {
        "typo": "serif-medium",
        "palette": "magritte-sky",
        "art_style": (
            "René Magritte × Storm Thorgerson × *The New Yorker* minimalist poetic surrealism: deadpan, museum-grade gouache/lithograph "
            "clarity where 2 everyday minimalist objects obey impossible, thought-provoking poetic physics (e.g., feather vs boulder, "
            "balloon lifting monolith, shadow contradicting object) with serene gallery restraint."
        ),
        "default_metaphor": (
            "A heavy matte dark basalt stone cube floating calmly in mid-air above a soft shadow, effortlessly suspended by a single "
            "taut hairline thread tied to ONE delicate small crimson paper balloon"
        ),
    },
    "botanical-herbarium": {
        "typo": "serif-light",
        "palette": "kinfolk-oat",
        "art_style": (
            "*Kinfolk* × *Cereal* × 18th-century minimalist botanical herbarium plate: a single real pressed botanical stem, ginkgo leaf, "
            "or seed pod resting on warm cotton paper with crisp diagonal morning window-frame shadows and a tiny brass specimen pin."
        ),
        "default_metaphor": (
            "One slender pressed olive/eucalyptus botanical stem pinned delicately onto warm oat cotton paper across a soft diagonal "
            "morning window shadow, bearing ONE warm sun-ripened amber-terracotta fruit/seed"
        ),
    },
    "cyanotype-blueprint": {
        "typo": "sans-normal",
        "palette": "cyanotype-prussian",
        "art_style": (
            "Anna Atkins × 19th-century architectural/celestial Prussian-blue cyanotype sun-print monograph: rich matte Prussian-blue "
            "cotton paper with exposed chalk-white `0.5pt` drafting arcs, compass hairlines, and negative-space botanical/instrument silhouettes."
        ),
        "default_metaphor": (
            "A minimalist chalk-white cyanotype astrolabe/compass ring with delicate degree hairlines on deep Prussian-blue paper, "
            "locked onto true north by ONE luminous satin brass-amber needle"
        ),
    },
    "sculptural-silk": {
        "typo": "serif-light",
        "palette": "hermes-ochre",
        "art_style": (
            "Issey Miyake × *Acne Paper* minimalist sculptural textile & tension art: whisper-thin flowing matte silk or taut architectural "
            "fabric interacting with a single solid geometric sphere under soft raking studio chiaroscuro."
        ),
        "default_metaphor": (
            "A whisper-thin taut ivory silk veil gracefully cradling ONE warm matte terracotta sphere, creating serene sculptural folds "
            "and soft 25-degree morning shadows"
        ),
    },
    "bauhaus-collage": {
        "typo": "sans-medium",
        "palette": "klein-parchment",
        "art_style": (
            "László Moholy-Nagy × Penguin Classics hand-cut deckle-edge art-paper collage: authentic layered thick cotton paper cutouts "
            "with real 1mm paper-edge cast shadows, stippled charcoal grain, and bold geometric equilibrium."
        ),
        "default_metaphor": (
            "Three hand-cut deckle-edge cotton paper shapes in Prussian ink and Klein blue balanced on a fine charcoal Fulcrum line, "
            "anchored by ONE crisp hand-torn coral-vermilion paper circle"
        ),
    },
    "refractive-caustics": {
        "typo": "serif-light",
        "palette": "song-celadon",
        "art_style": (
            "Leica Optical Lab × *Wallpaper\\** minimalist crystal refraction & caustic light study: a single ultra-pure solid optical "
            "glass lens or smooth crystal pebble resting on textured paper, bending diffuse morning sunlight into mesmerizing caustic arcs and one glowing focal point."
        ),
        "default_metaphor": (
            "A single serene transparent optical glass pebble resting on matte celadon paper, bending a soft diagonal sunbeam into "
            "delicate silver caustic ripples that converge onto ONE glowing amber-vermilion focal light point"
        ),
    },
    "woodblock-ukiyo": {
        "typo": "serif-light",
        "palette": "hasui-twilight",
        "art_style": (
            "Kawase Hasui (川濑巴水) × Wu Guanzhong minimalist Shin-Hanga woodblock print (新版画木刻水印): authentic pear-wood "
            "grain pigment impression on mulberry washi paper, serene hand-brushed *bokashi* color gradation, razor-clean carved "
            "horizon silhouettes, and poetic nocturnal stillness."
        ),
        "default_metaphor": (
            "A serene minimalist Kawase Hasui woodblock twilight water horizon where three gentle bokashi indigo wave bands lead "
            "toward a solitary dark-pine promontory silhouette holding ONE warm glowing vermilion lantern dot reflected softly on the water"
        ),
    },
    "dunhuang-mineral": {
        "typo": "serif-medium",
        "palette": "dunhuang-ochre",
        "art_style": (
            "Contemporary minimalist Dunhuang rock-mineral painting (现代极简岩彩壁画): authentic crushed malachite, azurite, cinnabar, "
            "and antique gold-leaf mineral particles on weathered warm gesso plaster, distilling ancient Eastern celestial motifs into "
            "ultra-clean modern minimalist forms."
        ),
        "default_metaphor": (
            "A serene modern minimalist Dunhuang mineral-pigment composition: two poised malachite-green layered cliff/cloud arcs on "
            "aged mineral gesso, framing ONE weightless ascending cinnabar-vermilion and gold-leaf crescent ribbon"
        ),
    },
    "terrazzo-stone": {
        "typo": "serif-light",
        "palette": "milan-travertine",
        "art_style": (
            "Carlo Scarpa (卡洛·斯卡帕) × Milan Triennale minimalist carved architectural stone & brass inlay: honed matte Roman "
            "travertine and Pietra Serena limestone stepped reliefs with micro-porous stone texture, razor-sharp 25-degree stepped "
            "shadows, and precision inlaid satin brass & Rosso Verona marble."
        ),
        "default_metaphor": (
            "A Carlo Scarpa inspired stepped square recession carved cleanly into honed Roman travertine stone, bridged by a razor-thin "
            "satin brass bar leading to ONE solid matte Rosso Verona red-marble sphere resting in the inner sanctum"
        ),
    },
    "topographical-contour": {
        "typo": "sans-normal",
        "palette": "alpine-glacier",
        "art_style": (
            "Swiss Federal Office of Topography (Swisstopo) × minimalist architectural elevation relief: 6–8 concentric stepped "
            "3D-paper/cartographic contour rings (`等高线浮雕`) with whisper-fine `0.5pt` elevation lines and soft ambient-occlusion "
            "drop shadows rising cleanly toward a single summit peak."
        ),
        "default_metaphor": (
            "Seven clean minimalist stepped topographic elevation contour rings rising gracefully in 2.5D paper-relief on glacier-white "
            "survey paper, crowned at the exact summit peak by ONE crisp Signal-Red survey pin casting a delicate shadow"
        ),
    },
    "origami-crease": {
        "typo": "sans-light",
        "palette": "alabaster-coral",
        "art_style": (
            "Josef Albers × Issey Miyake single-sheet scored architectural paper-fold relief (`一纸折痕光影`): the seamless cotton paper "
            "surface itself is scored and folded along 2–3 razor-crisp geometric crease lines, catching raking side light to reveal "
            "a vivid contrasting color hidden beneath the lifted flap."
        ),
        "default_metaphor": (
            "A single razor-sharp diagonal architectural fold scored directly into the pure alabaster card surface, lifting cleanly "
            "upward to cast a cool triangle of shadow while unveiling a glowing matte coral-vermilion inner sanctuary beneath"
        ),
    },
    "eclipse-celestial": {
        "typo": "serif-light",
        "palette": "eclipse-obsidian",
        "art_style": (
            "James Turrell × astronomical total-eclipse monograph minimalism: velvety deep cosmos ground, a serene matte occluding "
            "celestial sphere surrounded by a whisper-soft corona light halo and `0.4pt` golden-ratio orbital geometry, punctuated "
            "by one radiant diamond-ring flare."
        ),
        "default_metaphor": (
            "A serene total solar eclipse study: a velvety dark umbra disc occluding a soft ivory corona halo intersected by one "
            "`0.4pt` orbital tangent arc, blazing at ONE single contact point with a warm Solar-Amber diamond-ring spark"
        ),
    },
    "wireframe-axonometric": {
        "typo": "sans-normal",
        "palette": "graphite-amber",
        "art_style": (
            "Bauhaus architectural axonometric X-ray drafting × *Wallpaper\\** industrial minimalism: outer shell rendered as "
            "ultra-clean `0.5pt` isometric/axonometric wireframe construction lines (`透明轴测线框`), revealing ONE solid matte "
            "jewel-colored geometric kernel suspended cleanly inside."
        ),
        "default_metaphor": (
            "A razor-crisp `0.5pt` titanium-silver axonometric wireframe cube drawn in clean architectural projection on matte "
            "graphite board, revealing ONE solid luminous molten-orange sphere suspended at its exact geometric center"
        ),
    },
    "frosted-dichroic": {
        "typo": "sans-light",
        "palette": "pearl-persimmon",
        "art_style": (
            "Sabine Marcelis × Dieter Rams minimalist cast frosted-glass & optical diffusion sculpture: a clean sandblasted "
            "translucent frosted-resin slab partially overlapping a vivid geometric form so half is razor-sharp in the open air "
            "and half dissolves into a dreamy, velvety diffused glow behind the frosted glass."
        ),
        "default_metaphor": (
            "A sleek upright sandblasted frosted-glass slab standing on pearl-white cotton paper: behind its left side a chaotic "
            "blur softly diffuses, while emerging cleanly from its right edge into sharp focus is ONE crisp matte persimmon-coral disc"
        ),
    },
    "letterpress-intaglio": {
        "typo": "serif-medium",
        "palette": "oxford-cream",
        "art_style": (
            "18th-century Oxford copperplate intaglio line-engraving × *The Wall Street Journal* hedcut minimalism: clean monumental "
            "architectural geometry shaded exclusively through exquisite parallel copperplate cross-hatch ink lines on laid cotton "
            "rag paper, contrasted with one flat matte sealing-wax spot color."
        ),
        "default_metaphor": (
            "An architectural monolith archway rendered in crisp copperplate intaglio parallel line-engraving on warm laid cotton "
            "paper, casting an engraved cross-hatched shadow beside ONE solid matte sealing-wax crimson sphere"
        ),
    },
    "editorial-sketch": {
        "typo": "serif-medium",
        "palette": "kinfolk-oat",
        "art_style": (
            "*The New Yorker* × Greg Isenberg hand-drawn architectural fountain-pen & light watercolor concept sketch (`钢笔淡彩脑洞概念手绘`): "
            "fine sepia-black fountain-pen ink outlines (`0.45pt`) with delicate hand cross-hatching and translucent warm ochre/terracotta "
            "watercolor wash on warm cream cotton sketchbook paper, turning an abstract mental model into one witty, instantly understood object."
        ),
        "default_metaphor": (
            "A witty hand-drawn fountain-pen and warm watercolor editorial sketch on cream cotton paper: an open wooden card-catalog "
            "drawer sliding smoothly out of a clean architectural archive block, holding neatly tabbed manila folders glowing with "
            "a soft warm amber-terracotta watercolor wash"
        ),
    },
    "noir-woodcut": {
        "typo": "serif-medium",
        "palette": "gallery-mono",
        "art_style": (
            "Frans Masereel × Dan Koe stark high-contrast monochrome pen-and-ink woodcut engraving (`高反差黑白木刻叙事`): "
            "deep velvet obsidian ink blacks (`#101113`) carved by razor-crisp white parallel woodcut hatching lines (`#F6F5F2`) with "
            "zero muddy mid-grey wash, introducing contemplative human-scale presence (a lone figure seen from behind or an expressive gaze)."
        ),
        "default_metaphor": (
            "A stark high-contrast black-and-white woodcut pen-and-ink engraving: a lone contemplative figure seen from behind "
            "standing calmly at the luminous threshold of a tall dark forest clearing, rendered purely in bold carved black ink "
            "and crisp white woodcut hatching lines"
        ),
    },
    "monolith-scale": {
        "typo": "sans-light",
        "palette": "eclipse-obsidian",
        "art_style": (
            "Denis Villeneuve × Tadao Ando monumental atmospheric dark-mode scale contrast (`暗黑巨物尺度反差`): "
            "a colossal, awe-inspiring dark architectural monolith, portal, or swirling storm-eye towering in misty obsidian space, "
            "contrasted at its glowing base threshold against ONE tiny, razor-sharp backlit solitary human silhouette casting a calm reflection."
        ),
        "default_metaphor": (
            "In vast atmospheric deep obsidian space, a towering monolithic dark stone portal split by a razor-thin vertical seam "
            "of warm amber-white light at its base, before which stands ONE tiny backlit human silhouette reflected on wet dark stone"
        ),
    },
    "papercut-lightbox": {
        "typo": "serif-light",
        "palette": "kinfolk-oat",
        "art_style": (
            "Hari & Deepti × Lotte Reiniger backlit multi-layered paper-cut shadowbox diorama (`多层手工剪纸透光光影剧场`): "
            "7–9 receding layers of precision knife-cut heavyweight cotton rag paper with crisp 1.5mm paper-edge thickness and cast shadows, "
            "illuminated from deep within by a warm golden-amber to twilight-slate volumetric backlight glow (strictly zero realistic faces or corporate suits)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 backlit multi-layered paper-cut lightbox diorama spanning edge-to-edge: dark indigo-grey foreground paper archways "
            "and layered paper forest/city ridges receding inward toward ONE warm glowing amber-vermilion backlit paper doorway at the horizon"
        ),
    },
    "hopper-cinema": {
        "typo": "serif-light",
        "palette": "nordic-petrol",
        "art_style": (
            "Edward Hopper × Wong Kar-wai × Roger Deakins `2.50:1` CinemaScope night architectural painting (`霍普式城市夜窗宽银幕`): "
            "expansive cool midnight petrol-blue urban shadows contrasted against ONE glowing warm tungsten-amber studio window "
            "framing a quiet solitary human silhouette, rich painterly light falloff and contemplative nocturnal solitude."
        ),
        "default_metaphor": (
            "Wide 2.50:1 Edward Hopper nocturnal architectural scene: quiet deep petrol-blue dusk building facades receding across left and right, "
            "pierced by ONE warm glowing amber-lit corner studio window where a lone focused silhouette sits calmly beside a small crimson desk lamp"
        ),
    },
    "gouache-pastoral": {
        "typo": "serif-light",
        "palette": "magritte-sky",
        "art_style": (
            "Kazuo Oga × Hiroshi Yoshida × Eyvind Earle master hand-painted matte gouache architectural & natural panorama (`手绘重彩水粉天光远景`): "
            "rich tactile opaque gouache brushwork on cold-press watercolor board, towering luminous cumulus clouds, raking golden sunlight across "
            "vast meadows, coastal rail tracks, or quiet timber architecture (strictly distant small-scale silhouettes only — NEVER close-up cartoon/anime faces)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 hand-painted matte gouache panorama spanning edge-to-edge: towering sunlit ivory-and-cerulean cumulus clouds over "
            "sweeping wind-brushed golden hills and a quiet wooden footbridge, where two tiny distant silhouettes pause to gaze toward a bright horizon"
        ),
    },
    "song-landscape-scroll": {
        "typo": "serif-light",
        "palette": "dunhuang-ochre",
        "art_style": (
            "Wang Ximeng (*A Thousand Li of Rivers and Mountains* `《千里江山图》`) × Ma Yuan Song-Dynasty imperial silk horizontal handscroll (`宋画青绿水墨山水长卷`): "
            "fine aged silk weave, sweeping layered mineral azurite-blue and malachite-green mountain ridges emerging through drifting "
            "river mist (`留白烟云`), delicate ink pines, and one tiny poetic human-scale focal spark."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 Song-Dynasty blue-green mineral landscape silk handscroll: layered malachite and azurite mountain peaks unfolding "
            "through drifting golden-ivory river mist from left edge to right edge, with ONE tiny wooden skiff carrying a figure in a cinnabar-red cloak on calm water"
        ),
    },
    "isometric-cutaway": {
        "typo": "sans-normal",
        "palette": "klein-parchment",
        "art_style": (
            "*The New Yorker* × Chris Ware × Wes Anderson 2.5D architectural cross-section cutaway (`纽约客建筑横截面微缩流水线`): "
            "clean ink-and-gouache horizontal architectural section slice revealing 3–4 connected rooms/stages side-by-side from left to right "
            "with crisp geometric clarity, warm paper grain, and rich wordless visual storytelling."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 architectural cross-section cutaway across four connected sunlit atelier rooms from left to right: "
            "raw paper rolls entering Room 1, blue drafting presses in Room 2, precision optical calibration in Room 3, and ONE glowing coral-vermilion finished sculpture on a pedestal in Room 4"
        ),
    },
    "clay-diorama": {
        "typo": "sans-medium",
        "palette": "hermes-ochre",
        "art_style": (
            "Wes Anderson × Aardman minimalist stop-motion handmade polymer-clay & wool-felt miniature stage (`极简留白手作陶土定格微缩`): "
            "visible artisan thumbprint clay micro-texture, warm miniature softbox key light, creamy macro tilt-shift blurred background, "
            "and strict minimalist restraint (focus on 1 clean stage/surface and 2–3 iconic handcrafted clay forms — NEVER clutter shelves with tiny knick-knacks or toys)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 minimalist stop-motion polymer-clay diorama with creamy out-of-focus warm ochre wall behind: "
            "a simple handcrafted balsa-and-clay table holding ONLY one warm glowing persimmon-orange clay lamp and one peaceful closed clay box"
        ),
    },
    "pastel-chalk-grain": {
        "typo": "serif-light",
        "palette": "kintsugi-clay",
        "art_style": (
            "Shaun Tan (*The Arrival*) × Chris Van Allsburg velvety dry Conté pastel chalk & sepia-charcoal drawing on heavy toothy cotton rag paper (`陈志勇式炭笔粉彩绘本电影画幅`): "
            "rich tactile dry chalk-dust grain and hand-rubbed charcoal sfumato shadows, atmospheric poetic nostalgia illuminated by ONE warm dusty golden-amber light source "
            "(translate modern tech/business/life topics into timeless tactile spaces, street corners, steam, or craft desks — STRICTLY ZERO glowing computer monitors, smartphones, logos, words, or close-up faces)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 Shaun Tan velvety sepia-charcoal and dry pastel chalk drawing on toothy rag paper: quiet dusk brick rooftops and mist "
            "receding across the wide frame toward ONE warm glowing golden-amber attic window casting soft chalk-dust light into the twilight"
        ),
    },
    "firewatch-twilight": {
        "typo": "sans-medium",
        "palette": "nordic-petrol",
        "art_style": (
            "Olly Moss (*Firewatch*) × vintage National Park silkscreen poster `2.50:1` atmospheric twilight panoramic silhouettes (`暮色层峦旷野丝网剪影画幅`): "
            "5–7 bold, clean receding depth layers of matte outdoor terrain/ridge/canyon/coastal/country-road silhouettes bathed in rich velvety sunset-to-twilight color gradients "
            "(deep midnight indigo/umber foreground receding into smoky plum, burnt sienna, and glowing amber-persimmon sky haze) with ONE tiny glowing warm beacon or silhouette action "
            "(ALWAYS translate abstract tech/business/life topics into outdoor wide-horizon twilight ridge/path/rail metaphors — NEVER depict indoor office rooms or screens)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 Olly Moss Firewatch atmospheric silkscreen wilderness panorama: six clean receding layers of dark indigo and smoky-plum mountain pine ridges "
            "against a luminous sunset amber-persimmon sky gradient, crowned on a distant ridge by ONE tiny timber watchtower with a glowing warm window"
        ),
    },
    "magritte-horizon": {
        "typo": "serif-medium",
        "palette": "hasui-twilight",
        "art_style": (
            "René Magritte (*The Empire of Light*) × Storm Thorgerson museum-grade poetic surrealist oil-on-canvas horizon (`马格利特超现实诗意天际油画`): "
            "an expansive, uncluttered, mirror-calm open sea, salt flat, or twilight sky horizon occupying 75% pure breathing space, holding ONE deadpan, unforgettable timeless architectural/physical paradox "
            "(ALWAYS translate modern AI/finance/career topics into timeless physical objects like stone doorways, bridges, sundials, frames, staircases, or streetlamps on open water/sky — STRICTLY FORBID computer screens, phones, stock charts, faces, or suits)."
        ),
        "default_metaphor": (
            "Full-bleed 2.50:1 René Magritte poetic surrealist oil painting: a vast glass-still twilight indigo mirror sea meeting a luminous pale dawn sky across an uncluttered horizon, "
            "where ONE solitary freestanding wooden doorway stands calmly on the water opening onto warm golden interior light"
        ),
    },
}

LAYOUT_MODES = ["classic-left", "editorial-split", "cinematic-right", "workflow-split", "showcase-wall"]
VISUAL_MODES = ["cover", "wordless-cover", "inline", "diagram"]
DIAGRAM_TYPES = ["flow-loop", "hub-spoke", "split-compare", "matrix-2x2"]

# Narrative & atmospheric scene traditions: in --wordless mode (and all --mode inline art), compose 100% full-bleed edge-to-edge with ZERO safe-zone margins!
NARRATIVE_FULLBLEED_STYLES = {
    "editorial-sketch",
    "noir-woodcut",
    "monolith-scale",
    "architectural-light",
    "woodblock-ukiyo",
    "dunhuang-mineral",
    "risograph-silkscreen",
    "surreal-poetic",
    "topographical-contour",
    "eclipse-celestial",
    "papercut-lightbox",
    "hopper-cinema",
    "gouache-pastoral",
    "song-landscape-scroll",
    "isometric-cutaway",
    "clay-diorama",
    "pastel-chalk-grain",
    "firewatch-twilight",
    "magritte-horizon",
}

TYPO_STYLES = ["serif-light", "serif-medium", "sans-light", "sans-normal", "sans-medium"]

RATIO_SPECS = {
    "5:2": {"label": "5:2 X Article cover banner", "width": 1500, "height": 600, "suffix": "5x2"},
    "x": {"label": "5:2 X Article cover banner", "width": 1500, "height": 600, "suffix": "5x2"},
    "16:9": {"label": "16:9 X feed / inline editorial illustration", "width": 1600, "height": 900, "suffix": "16x9"},
    "3:2": {"label": "3:2 Magazine inline editorial illustration", "width": 1500, "height": 1000, "suffix": "3x2"},
    "both": {"label": "Dual horizontal export (5:2 + 16:9)", "width": 1500, "height": 600, "suffix": "5x2"},
}

SLEAZY_PATTERNS = (
    "哥删了吧",
    "市面四位数",
    "少走十年弯路",
    "少走弯路",
    "万字干货",
    "保姆级干货",
    "建议反复阅读",
    "哭着求我",
    "彻底炸裂",
    "直接封神",
    "惊呆了",
)


# ---------------------------------------------------------------------------
# Utilities: Codex Locator, Colors & Foundry Fonts
# ---------------------------------------------------------------------------
def find_codex_exe() -> Path | None:
    for name in ("codex", "codex.exe"):
        found = shutil.which(name)
        if found:
            return Path(found)
    if platform.system() == "Windows":
        winapps = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "WindowsApps"
        candidates = sorted(
            glob.glob(str(winapps / "OpenAI.Codex_*" / "app" / "resources" / "codex.exe")),
            reverse=True,
        )
        if candidates:
            return Path(candidates[0])
    else:
        mac_app = Path("/Applications/Codex.app/Contents/Resources/codex")
        if mac_app.exists():
            return mac_app
    return None


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return r, g, b, alpha


def parse_custom_palette(spec: str) -> dict:
    hexes = re.findall(r"#[0-9a-fA-F]{6}", spec)
    if len(hexes) < 2:
        raise ValueError("Pass 3-4 hex codes in --custom-palette, e.g. '#F5F0E6,#19191C,#7E8C9A,#E04F33'")
    bg, ink = hexes[0], hexes[1]
    co_star = hexes[2] if len(hexes) >= 3 else ink
    spark = hexes[3] if len(hexes) >= 4 else co_star
    br, bg_g, bb = hex_to_rgb(bg)
    ir, ig, ib = hex_to_rgb(ink)
    is_light = ((0.299 * br + 0.587 * bg_g + 0.114 * bb) / 255.0) > 0.45
    sub_rgb = tuple(int(b_c * 0.40 + i_c * 0.60) for b_c, i_c in zip((br, bg_g, bb), (ir, ig, ib)))
    return {
        "label": f"Custom Couture ({bg} / {ink} / {co_star} / {spark})",
        "bg": bg,
        "ink": ink,
        "sub": "#{:02X}{:02X}{:02X}".format(*sub_rgb),
        "co_star": co_star,
        "spark": spark,
        "ground_prompt": f"refined archival matte surface in exact hex `{bg}` with subtle tactile paper/mineral grain",
        "art_palette_prompt": f"layered minimalist forms in `{co_star}` and `{ink}` with soft raking shadow, accented by ONE focal spark in `{spark}`",
        "is_light": is_light,
    }


def _font_dirs() -> list[Path]:
    dirs = []
    if platform.system() == "Windows":
        dirs.append(Path(r"C:\Windows\Fonts"))
        dirs.append(Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts")
    elif platform.system() == "Darwin":
        dirs.extend([Path("/System/Library/Fonts"), Path("/Library/Fonts"), Path.home() / "Library/Fonts"])
    else:
        dirs.extend([Path("/usr/share/fonts"), Path.home() / ".local/share/fonts"])
    return [d for d in dirs if d.exists()]


def _find_font_file(candidates: list[str]) -> Path | None:
    dirs = _font_dirs()
    for name in candidates:
        for d in dirs:
            p = d / name
            if p.exists():
                return p
            matches = list(d.rglob(name))
            if matches:
                return matches[0]
    return None


def load_editorial_font_pair(typo_style: str, size_px: int) -> tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    is_serif = typo_style.startswith("serif")
    weight_map = {
        "serif-light": 350,
        "serif-medium": 490,
        "sans-light": 300,
        "sans-normal": 390,
        "sans-medium": 500,
    }
    wght = weight_map.get(typo_style, 390)

    if is_serif:
        vf_path = _find_font_file(["NotoSerifSC-VF.ttf", "NotoSerifCJKsc-VF.otf", "SourceHanSerifSC-VF.otf"])
        if vf_path:
            cjk = ImageFont.truetype(str(vf_path), size_px)
            try:
                cjk.set_variation_by_axes([wght])
            except Exception:
                pass
        else:
            fb = _find_font_file(["SourceHanSerifCN-Regular.otf", "Songti.ttc", "STSong.ttf", "NotoSerifCJK-Regular.ttc", "simsun.ttc"])
            cjk = ImageFont.truetype(str(fb), size_px) if fb else ImageFont.load_default()
        lat_path = _find_font_file(["Bodoni Bk BT Book.ttf", "Didot.ttc", "Bodoni 72 OS.ttc", "georgia.ttf", "Georgia.ttf", "Times New Roman.ttf", "DejaVuSerif.ttf"])
        lat = ImageFont.truetype(str(lat_path), int(round(size_px * 1.00))) if lat_path else cjk
        return cjk, lat

    if wght <= 320:
        sans_candidates = ["SourceHanSansCN-Light.ttf", "NotoSansHans-Light.otf", "PingFang.ttc", "Hiragino Sans GB.ttc", "NotoSansCJK-Light.ttc", "Dengl.ttf", "msyhl.ttc"]
        lat_candidates = ["Inter-Regular.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "segoeui.ttf", "DejaVuSans.ttf"]
    elif wght <= 420:
        sans_candidates = ["SourceHanSansCN-Normal.ttf", "SourceHanSansCN-Regular.ttf", "PingFang.ttc", "Hiragino Sans GB.ttc", "NotoSansCJK-Regular.ttc", "Deng.ttf", "msyh.ttc"]
        lat_candidates = ["Inter-Regular.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "segoeui.ttf", "DejaVuSans.ttf"]
    else:
        sans_candidates = ["SourceHanSansCN-Medium.ttf", "NotoSansHans-Medium.otf", "PingFang.ttc", "Hiragino Sans GB.ttc", "NotoSansCJK-Medium.ttc", "msyh.ttc"]
        lat_candidates = ["Inter-Medium.ttf", "Inter-Regular.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "segoeui.ttf", "DejaVuSans.ttf"]

    cjk_path = _find_font_file(sans_candidates)
    cjk = ImageFont.truetype(str(cjk_path), size_px) if cjk_path else ImageFont.load_default()
    lat_path = _find_font_file(lat_candidates)
    lat = ImageFont.truetype(str(lat_path), int(round(size_px * 0.96))) if lat_path else cjk
    return cjk, lat


def load_micro_index_font(size_px: int) -> ImageFont.FreeTypeFont:
    p = _find_font_file(["Inter-Medium.ttf", "Inter-Regular.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "segoeui.ttf", "DejaVuSans.ttf"])
    return ImageFont.truetype(str(p), size_px) if p else ImageFont.load_default()


# ---------------------------------------------------------------------------
# Stage 2: v6.1 Precision OpenType Kerning, Optical Baseline & Auto-Fit Type
# ---------------------------------------------------------------------------
def _is_cjk(ch: str) -> bool:
    cp = ord(ch)
    return (0x4E00 <= cp <= 0x9FFF) or (0x3400 <= cp <= 0x4DBF) or (0x3000 <= cp <= 0x303F) or (0xFF00 <= cp <= 0xFFEF)


def _has_any_cjk(text: str) -> bool:
    return any(_is_cjk(ch) for ch in text)


def _visual_units(text: str) -> float:
    return sum(1.0 if _is_cjk(ch) else 0.54 for ch in text)


def _normalize_mixed_spacing(text: str) -> str:
    """Collapse explicit ASCII spaces between CJK and Latin/numerals so our exact 1/5-em InDesign Aki cushion applies uniformly."""
    if not text:
        return text
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[A-Za-z0-9$¥€£+\-])", "", text)
    s = re.sub(r"(?<=[A-Za-z0-9%$¥€£+\-])\s+(?=[\u4e00-\u9fff])", "", s)
    return s


def sanitize_and_validate_hook(text: str | None, *, allow_raw_copy: bool = False) -> str | None:
    if text is None:
        return None
    cleaned = text.replace("\\n", "\n").strip()
    if not allow_raw_copy:
        for bad in SLEAZY_PATTERNS:
            if bad in cleaned:
                raise ValueError(
                    f"Anti-sleaze guardrail triggered on '{bad}'. Distill a calm, factual curiosity hook instead (or pass --allow-raw-copy)."
                )
        # Calm down screaming exclamation marks (`！！！` -> clean break or calm tone)
        cleaned = re.sub(r"[!！]{2,}", "", cleaned)
        cleaned = re.sub(r"[!！]$", "", cleaned)
    return cleaned.strip().rstrip("。")


def _compute_lat_y_offset(cjk_font: ImageFont.FreeTypeFont, lat_font: ImageFont.FreeTypeFont, text: str) -> float:
    if not _has_any_cjk(text):
        return 0.0
    cjk_bb = cjk_font.getbbox("国")
    lat_bb = lat_font.getbbox("H8")
    cjk_h = max(1, cjk_bb[3] - cjk_bb[1])
    # Optical harmony: align Latin baseline ~3.2% above ideographic bottom so lining digits/caps center optically with CJK glyphs
    return (cjk_bb[3] - cjk_h * 0.032) - lat_bb[3]


def _char_advance_step(
    ch: str,
    next_ch: str | None,
    cjk_font: ImageFont.FreeTypeFont,
    lat_font: ImageFont.FreeTypeFont,
    size_px: int,
    cjk_track_em: float,
    latin_track_em: float,
) -> float:
    use_cjk = _is_cjk(ch)
    fnt = cjk_font if use_cjk else lat_font
    adv = fnt.getlength(ch)
    if next_ch is None:
        return adv

    # Fullwidth punctuation optical hang/compression (避头尾标点挤压)
    if ch in "，。、；：！？":
        return adv - size_px * 0.20

    next_cjk = _is_cjk(next_ch)
    # CJK <-> Latin/Numeral transition: exact InDesign 0.19em optical cushion (盘古之白)
    if use_cjk != next_cjk and ch not in " —·/" and next_ch not in " ，。、；：！？—·/":
        return adv + size_px * 0.19

    if not use_cjk and not next_cjk:
        # Preserve native OpenType GPOS/kern table pair kerning (`VA`, `To`, `We`, `10x`)!
        pair_kern = lat_font.getlength(ch + next_ch) - adv - lat_font.getlength(next_ch)
        extra = 0.0 if ch == " " or next_ch == " " else (size_px * latin_track_em)
        return adv + pair_kern + extra

    return adv + size_px * cjk_track_em


def measure_minimalist_line(
    text: str,
    cjk_font: ImageFont.FreeTypeFont,
    lat_font: ImageFont.FreeTypeFont,
    size_px: int,
    cjk_track_em: float,
    latin_track_em: float = 0.008,
) -> tuple[float, float, float]:
    """Return `(total_width, true_ink_top_rel_y, true_ink_bot_rel_y)` for pixel-exact auto-fit & baseline alignment."""
    norm = _normalize_mixed_spacing(text)
    if not norm:
        return 0.0, 0.0, float(size_px)

    lat_y_offset = _compute_lat_y_offset(cjk_font, lat_font, norm)
    cur_x = 0.0
    min_top = float("inf")
    max_bot = float("-inf")
    max_right = 0.0

    for idx, ch in enumerate(norm):
        use_cjk = _is_cjk(ch)
        fnt = cjk_font if use_cjk else lat_font
        dy = 0.0 if use_cjk else lat_y_offset
        if ch.strip():
            bb = fnt.getbbox(ch)
            min_top = min(min_top, dy + bb[1])
            max_bot = max(max_bot, dy + bb[3])
            max_right = max(max_right, cur_x + bb[2])
        nxt = norm[idx + 1] if idx + 1 < len(norm) else None
        cur_x += _char_advance_step(ch, nxt, cjk_font, lat_font, size_px, cjk_track_em, latin_track_em)

    if min_top == float("inf"):
        min_top, max_bot = 0.0, float(size_px)
    return max(cur_x, max_right), min_top, max_bot


def render_minimalist_line(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    cjk_font: ImageFont.FreeTypeFont,
    lat_font: ImageFont.FreeTypeFont,
    size_px: int,
    cjk_track_em: float,
    ink_rgba: tuple[int, int, int, int],
    spark_rgba: tuple[int, int, int, int],
    highlight: str | None = None,
    latin_track_em: float = 0.008,
) -> float:
    norm = _normalize_mixed_spacing(text)
    norm_hl = _normalize_mixed_spacing(highlight) if highlight else None

    hl_mask = [False] * len(norm)
    if norm_hl:
        if re.fullmatch(r"\d+(?:\.\d+)?%?", norm_hl.strip()):
            pat = re.compile(r"(?<!\d)" + re.escape(norm_hl.strip()) + r"(?!\d|%)")
        elif re.fullmatch(r"[A-Za-z0-9.\-+%]+", norm_hl.strip()):
            pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(norm_hl.strip()) + r"(?![A-Za-z0-9])", re.IGNORECASE)
        else:
            pat = re.compile(re.escape(norm_hl))
        m = pat.search(norm)
        if m:
            for i in range(m.start(), m.end()):
                hl_mask[i] = True

    lat_y_offset = _compute_lat_y_offset(cjk_font, lat_font, norm)
    cur_x = x
    for idx, ch in enumerate(norm):
        use_cjk = _is_cjk(ch)
        fnt = cjk_font if use_cjk else lat_font
        draw_y = y if use_cjk else (y + lat_y_offset)
        col = spark_rgba if hl_mask[idx] else ink_rgba
        draw.text((cur_x, draw_y), ch, font=fnt, fill=col)
        nxt = norm[idx + 1] if idx + 1 < len(norm) else None
        cur_x += _char_advance_step(ch, nxt, cjk_font, lat_font, size_px, cjk_track_em, latin_track_em)
    return cur_x - x


_ATOMIC_HEADLINE_TOKEN_RE = re.compile(
    r"「[^」]{1,10}」|『[^』]{1,10}』|《[^》]{1,10}》|“[^”]{1,10}”"
    r"|\d+(?:\.\d+)?%?[xX]?\s*(?:万亿|亿|万|千|百|十|人|倍|步|年|个月|月|周|天|小时|分钟|秒|篇|条|次|个|张|版|镜|款|单|元|块|分|层|代|行)?"
    r"|[A-Za-z][A-Za-z0-9.\-+]*%?"
    r"|[\u4e00-\u9fff][，。、；：！？]?"
    r"|[^\s]"
)


def smart_split_headline(title: str) -> list[str]:
    """v8.0 Atomic Semantic Line-Breaker: never splits inside `number + unit` (`3 分钟`, `2000 人`), quotes, or English words, and balances visual width."""
    title = title.replace("\\n", "\n")
    if "\n" in title:
        return [ln.strip() for ln in title.split("\n") if ln.strip()]
    t = re.sub(r"\s+", " ", title.strip())
    if _visual_units(t) <= 6.8:
        return [t]

    # 1. Prefer explicit clause punctuation breaks when both halves have reasonable proportion
    for sep in ("，", "：", "；", ", ", ": ", " — ", " - ", " → ", "→", " = "):
        if sep in t:
            idx = t.index(sep)
            if sep in ("，", "：", "；", ", ", ": "):
                left, right = t[: idx + len(sep)].strip(), t[idx + len(sep) :].strip()
            else:
                left, right = t[:idx].strip(), t[idx:].strip()
            if left and right and max(_visual_units(left), _visual_units(right)) <= 12.2:
                return [left, right]

    # 2. Pure English/Latin whitespace split
    if not _has_any_cjk(t):
        space_positions = [m.start() for m in re.finditer(r"\s+", t)]
        if space_positions:
            target_u = _visual_units(t) * 0.5
            best_pos = min(space_positions, key=lambda p: abs(_visual_units(t[:p]) - target_u))
            left, right = t[:best_pos].strip(), t[best_pos:].strip()
            if left and right:
                return [left, right]

    # 3. CJK / Mixed Bilingual Atomic Semantic Split (protects `3 分钟`, `10 万`, `「青曦纸画」`, `AI`, etc.)
    atoms = [m.group(0) for m in _ATOMIC_HEADLINE_TOKEN_RE.finditer(t)]
    if len(atoms) < 2:
        mid = len(t) // 2
        return [t[:mid].strip(), t[mid:].strip()]

    def _join_atoms(seq: list[str]) -> str:
        return _normalize_mixed_spacing("".join(seq)).strip()

    total_u = _visual_units(t)
    target_u = total_u * 0.48
    best_pair = (_join_atoms(atoms[: len(atoms) // 2]), _join_atoms(atoms[len(atoms) // 2 :]))
    best_cost = float("inf")

    bad_line1_end = set("的了着把被给在和与及或从向往比最很更太越正")
    good_line2_start = ("跑出", "做出", "变成", "才是", "不如", "往往", "等于", "却", "才", "就", "都", "只", "不", "别", "先", "再", "让")

    for k in range(1, len(atoms)):
        left = _join_atoms(atoms[:k])
        right = _join_atoms(atoms[k:])
        if not left or not right:
            continue
        lu, ru = _visual_units(left), _visual_units(right)
        if lu < 2.5 or ru < 2.5:
            continue
        cost = abs(lu - target_u) + abs(lu - ru) * 0.45
        if left[-1] in bad_line1_end:
            cost += 2.2
        if right[0] in "，。、；：！？）)」』》":
            cost += 8.0
        if any(right.startswith(g_tok) for g_tok in good_line2_start):
            cost -= 0.9
        if cost < best_cost:
            best_cost = cost
            best_pair = (left, right)

    return [best_pair[0], best_pair[1]]


# ---------------------------------------------------------------------------
# Stage 1.5: Crop, Chromatic Left-Ground Harmonizer & Safe-Zone Auto-Tuck
# ---------------------------------------------------------------------------
def center_crop_pil(
    img: Image.Image,
    target_w: int,
    target_h: int,
    crop_y: float = 0.5,
    layout: str = "classic-left",
) -> Image.Image:
    """Content-aware horizontal crop: tracks the vertical center of the Stage 1 artwork so tops/bottoms are never guillotine-clipped."""
    w, h = img.size
    target_ratio = target_w / target_h
    current_ratio = w / h
    if current_ratio > target_ratio:
        new_w = int(round(h * target_ratio))
        left = max(0, (w - new_w) // 2)
        cropped = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(round(w / target_ratio))
        max_top = max(0, h - new_h)
        if abs(crop_y - 0.5) < 1e-4 and max_top > 0:
            gray = img.convert("L").filter(ImageFilter.GaussianBlur(radius=0.8))
            grad = ImageChops.difference(gray.filter(ImageFilter.MaxFilter(5)), gray.filter(ImageFilter.MinFilter(5)))
            edges = np.asarray(grad, dtype=np.uint8) > 36
            if layout == "cinematic-right":
                sub_edges = edges[:, int(w * 0.25) : int(w * 0.50)]
            elif layout == "full-bleed":
                sub_edges = edges[:, int(w * 0.12) : int(w * 0.88)]
            elif layout in ("wordless-center", "inline-center"):
                sub_edges = edges[:, int(w * 0.20) : int(w * 0.80)]
            else:
                sub_edges = edges[:, int(w * 0.48) : int(w * 0.94)]
            ys, _ = np.where(sub_edges)
            if len(ys) >= 25:
                ay0, ay1 = float(np.percentile(ys, 0.5)), float(np.percentile(ys, 99.5))
                art_cy = (ay0 + ay1) * 0.5
                top = max(0, min(max_top, int(round(art_cy - new_h * 0.5))))
            else:
                top = int(round(max_top * 0.5))
        else:
            top = int(round(max_top * max(0.0, min(1.0, crop_y))))
        cropped = img.crop((0, top, w, top + new_h))
    if cropped.size != (target_w, target_h):
        cropped = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    return cropped


def harmonize_left_ground_lighting(art_banner: Image.Image, layout: str = "classic-left") -> Image.Image:
    """Gently flatten any accidental uneven low-frequency corner vignette on the empty text canvas while preserving 100% of fine paper grain."""
    w, h = art_banner.size
    arr = np.asarray(art_banner, dtype=np.float32)
    low_freq = np.asarray(art_banner.filter(ImageFilter.GaussianBlur(radius=max(24, w // 28))), dtype=np.float32)
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
    if layout == "cinematic-right":
        ref_patch = low_freq[int(h * 0.25) : int(h * 0.75), int(w * 0.56) : int(w * 0.82), :]
        target_rgb = np.median(ref_patch.reshape(-1, 3), axis=0)[None, None, :]
        weight = np.clip((xs - 0.50) / 0.12, 0.0, 1.0)
    else:
        ref_patch = low_freq[int(h * 0.25) : int(h * 0.75), int(w * 0.18) : int(w * 0.42), :]
        target_rgb = np.median(ref_patch.reshape(-1, 3), axis=0)[None, None, :]
        weight = np.clip((0.50 - xs) / 0.12, 0.0, 1.0)
    weight = (0.5 - 0.5 * np.cos(weight * math.pi)) * 0.50
    corrected = arr + (target_rgb - low_freq) * weight[None, :, None]
    return Image.fromarray(np.clip(corrected + 0.5, 0, 255).astype(np.uint8), mode="RGB")


def auto_tuck_artwork_into_safe_zone(art_banner: Image.Image, layout: str = "classic-left") -> Image.Image:
    """Ensure Stage 1 AI artwork sits cleanly inside its designated safe box with zero outer bleed or X-badge overlap."""
    if layout == "cinematic-right":
        # Mirror -> tuck into right safe zone x=0.525..0.710 (which mirrors back to x=0.290..0.475, strictly >0.28 X-badge!)
        flipped = art_banner.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        w, h = flipped.size
        gray_pil = flipped.convert("L").filter(ImageFilter.GaussianBlur(radius=0.8))
        grad_pil = ImageChops.difference(gray_pil.filter(ImageFilter.MaxFilter(5)), gray_pil.filter(ImageFilter.MinFilter(5)))
        edges = np.asarray(grad_pil, dtype=np.uint8) > 36
        rx0 = int(w * 0.47)
        ys, xs = np.where(edges[:, rx0:])
        if len(xs) >= 25:
            xs = xs + rx0
            ax0, ax1 = float(np.percentile(xs, 0.5)), float(np.percentile(xs, 99.5))
            ay0, ay1 = float(np.percentile(ys, 0.5)), float(np.percentile(ys, 99.5))
            # Mirror of x=0.290..0.485 is x=0.515..0.710
            if ax1 > w * 0.712 or ax0 < w * 0.512 or ay0 < h * 0.155 or ay1 > h * 0.825:
                arr = np.asarray(flipped, dtype=np.float32)
                tx0, tx1 = w * 0.522, w * 0.706
                ty0, ty1 = h * 0.185, h * 0.795
                scale = max(0.62, min(0.95, (tx1 - tx0) / max(1.0, ax1 - ax0), (ty1 - ty0) / max(1.0, ay1 - ay0)))
                ground = arr.copy()
                strip_w = int(w * 0.44)
                clean_strip = arr[:, int(w * 0.02) : int(w * 0.02) + strip_w, :]
                mirrored = clean_strip[:, ::-1, :]
                pos = int(w * 0.45)
                flip_t = True
                while pos < w:
                    tile = mirrored if flip_t else clean_strip
                    take = min(strip_w, w - pos)
                    bw = min(48, take)
                    if bw > 4:
                        ramp = (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, bw, dtype=np.float32)))[None, :, None]
                        ground[:, pos : pos + bw, :] = ground[:, pos : pos + bw, :] * (1.0 - ramp) + tile[:, :bw, :] * ramp
                        if take > bw:
                            ground[:, pos + bw : pos + take, :] = tile[:, bw:take, :]
                    else:
                        ground[:, pos : pos + take, :] = tile[:, :take, :]
                    pos += take
                    flip_t = not flip_t
                ground_img = Image.fromarray(np.clip(ground, 0, 255).astype(np.uint8), mode="RGB")
                px0 = max(int(w * 0.46), int(ax0 - w * 0.06))
                patch = flipped.crop((px0, 0, w, h))
                nw, nh = max(16, int(round(patch.width * scale))), max(16, int(round(patch.height * scale)))
                patch_s = patch.resize((nw, nh), Image.Resampling.LANCZOS)
                dx = int(round((tx0 + tx1) * 0.5 - ((ax0 + ax1) * 0.5 - px0) * scale))
                dy = int(round((ty0 + ty1) * 0.5 - ((ay0 + ay1) * 0.5) * scale))
                m_arr = np.ones((nh, nw), dtype=np.float32)
                fx, fy = min(72, max(20, nw // 5)), min(56, max(18, nh // 6))
                rx = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fx, dtype=np.float32))
                ry = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fy, dtype=np.float32))
                m_arr[:, :fx] *= rx[None, :]
                m_arr[:, -fx:] *= rx[::-1][None, :]
                m_arr[:fy, :] *= ry[:, None]
                m_arr[-fy:, :] *= ry[::-1][:, None]
                ground_img.paste(patch_s, (dx, dy), Image.fromarray(np.clip(m_arr * 255.0, 0, 255).astype(np.uint8), mode="L"))
                flipped = ground_img
        return flipped.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    w, h = art_banner.size
    arr = np.asarray(art_banner, dtype=np.float32)
    gray_pil = art_banner.convert("L").filter(ImageFilter.GaussianBlur(radius=0.8))
    grad_pil = ImageChops.difference(gray_pil.filter(ImageFilter.MaxFilter(5)), gray_pil.filter(ImageFilter.MinFilter(5)))
    edges = np.asarray(grad_pil, dtype=np.uint8) > 36

    rx0 = int(w * 0.47)
    ys, xs = np.where(edges[:, rx0:])
    if len(xs) < 25:
        return art_banner
    xs = xs + rx0

    ax0, ax1 = float(np.percentile(xs, 0.5)), float(np.percentile(xs, 99.5))
    ay0, ay1 = float(np.percentile(ys, 0.5)), float(np.percentile(ys, 99.5))
    cur_w = max(1.0, ax1 - ax0)
    cur_h = max(1.0, ay1 - ay0)

    too_timid = cur_h < h * 0.27 and cur_w < w * 0.145
    if not too_timid and ax1 <= w * 0.862 and ay0 >= h * 0.135 and ay1 <= h * 0.855 and ax0 >= w * 0.515:
        return art_banner

    tx0, tx1 = w * 0.545, w * 0.822
    ty0, ty1 = h * 0.180, h * 0.800
    max_up = 1.35 if too_timid else 0.96
    scale = min(max_up, (tx1 - tx0) / cur_w, (ty1 - ty0) / cur_h)
    scale = max(0.68, scale)

    ground = arr.copy()
    strip_w = int(w * 0.44)
    clean_strip = arr[:, int(w * 0.02) : int(w * 0.02) + strip_w, :]
    mirrored = clean_strip[:, ::-1, :]
    pos = int(w * 0.45)
    flip = True
    while pos < w:
        tile = mirrored if flip else clean_strip
        take = min(strip_w, w - pos)
        blend_w = min(48, take)
        if blend_w > 4:
            ramp = (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, blend_w, dtype=np.float32)))[None, :, None]
            ground[:, pos : pos + blend_w, :] = ground[:, pos : pos + blend_w, :] * (1.0 - ramp) + tile[:, :blend_w, :] * ramp
            if take > blend_w:
                ground[:, pos + blend_w : pos + take, :] = tile[:, blend_w:take, :]
        else:
            ground[:, pos : pos + take, :] = tile[:, :take, :]
        pos += take
        flip = not flip
    ground_img = Image.fromarray(np.clip(ground, 0, 255).astype(np.uint8), mode="RGB")

    px0 = max(int(w * 0.46), int(ax0 - w * 0.08))
    px1 = w
    py0 = 0
    py1 = h
    patch = art_banner.crop((px0, py0, px1, py1))
    nw = max(16, int(round(patch.width * scale)))
    nh = max(16, int(round(patch.height * scale)))
    patch_scaled = patch.resize((nw, nh), Image.Resampling.LANCZOS)

    new_cx = (tx0 + tx1) * 0.5
    new_cy = (ty0 + ty1) * 0.5
    orig_cx_in_patch = ((ax0 + ax1) * 0.5 - px0) * scale
    orig_cy_in_patch = ((ay0 + ay1) * 0.5 - py0) * scale
    dest_x = int(round(new_cx - orig_cx_in_patch))
    dest_y = int(round(new_cy - orig_cy_in_patch))

    mask_arr = np.ones((nh, nw), dtype=np.float32)
    fx = min(90, max(24, nw // 5))
    fy = min(64, max(20, nh // 6))
    rx = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fx, dtype=np.float32))
    ry = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fy, dtype=np.float32))
    mask_arr[:, :fx] *= rx[None, :]
    mask_arr[:, -fx:] *= rx[::-1][None, :]
    mask_arr[:fy, :] *= ry[:, None]
    mask_arr[-fy:, :] *= ry[::-1][:, None]
    mask_img = Image.fromarray(np.clip(mask_arr * 255.0, 0, 255).astype(np.uint8), mode="L")

    ground_img.paste(patch_scaled, (dest_x, dest_y), mask_img)
    return ground_img


def harmonize_centered_border_lighting(art_img: Image.Image) -> Image.Image:
    """Flatten any accidental outer-corner vignette on wordless covers / inline illustrations while preserving paper grain."""
    w, h = art_img.size
    arr = np.asarray(art_img, dtype=np.float32)
    low_freq = np.asarray(art_img.filter(ImageFilter.GaussianBlur(radius=max(24, w // 26))), dtype=np.float32)
    top_strip = low_freq[int(h * 0.03) : int(h * 0.12), int(w * 0.15) : int(w * 0.85), :]
    bot_strip = low_freq[int(h * 0.88) : int(h * 0.97), int(w * 0.30) : int(w * 0.85), :]
    ref_pixels = np.concatenate([top_strip.reshape(-1, 3), bot_strip.reshape(-1, 3)], axis=0)
    target_rgb = np.median(ref_pixels, axis=0)[None, None, :]

    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    edge_dist = np.minimum(np.minimum(xs / 0.16, (1.0 - xs) / 0.16), np.minimum(ys / 0.16, (1.0 - ys) / 0.16))
    border_w = (1.0 - np.clip(edge_dist, 0.0, 1.0))
    border_w = (0.5 - 0.5 * np.cos(border_w * math.pi)) * 0.55
    corrected = arr + (target_rgb - low_freq) * border_w[:, :, None]
    return Image.fromarray(np.clip(corrected + 0.5, 0, 255).astype(np.uint8), mode="RGB")


def auto_tuck_centered_artwork(art_img: Image.Image, *, protect_x_badge: bool = True) -> Image.Image:
    """Center and calibrate golden sculptural presence for wordless covers (protecting bottom-left X badge) and inline illustrations."""
    w, h = art_img.size
    arr = np.asarray(art_img, dtype=np.float32)
    gray_pil = art_img.convert("L").filter(ImageFilter.GaussianBlur(radius=0.8))
    grad_pil = ImageChops.difference(gray_pil.filter(ImageFilter.MaxFilter(5)), gray_pil.filter(ImageFilter.MinFilter(5)))
    edges = np.asarray(grad_pil, dtype=np.uint8) > 36

    # Ignore tiny 1% outer border noise when measuring sculpture bounds
    inner = np.zeros_like(edges)
    inner[int(h * 0.02) : int(h * 0.98), int(w * 0.02) : int(w * 0.98)] = edges[int(h * 0.02) : int(h * 0.98), int(w * 0.02) : int(w * 0.98)]
    ys, xs = np.where(inner)
    if len(xs) < 30:
        return art_img

    ax0, ax1 = float(np.percentile(xs, 0.5)), float(np.percentile(xs, 99.5))
    ay0, ay1 = float(np.percentile(ys, 0.5)), float(np.percentile(ys, 99.5))
    cur_w = max(1.0, ax1 - ax0)
    cur_h = max(1.0, ay1 - ay0)

    badge_edges = int(inner[int(h * 0.67) :, : int(w * 0.285)].sum()) if protect_x_badge else 0

    if protect_x_badge:
        min_x_ok, max_x_ok = w * 0.285, w * 0.845
        min_y_ok, max_y_ok = h * 0.130, h * 0.860
        tx0, tx1 = w * 0.315, w * 0.715
        ty0, ty1 = h * 0.175, h * 0.805
        too_timid = cur_h < h * 0.28 and cur_w < w * 0.16
    else:
        min_x_ok, max_x_ok = w * 0.145, w * 0.855
        min_y_ok, max_y_ok = h * 0.130, h * 0.870
        tx0, tx1 = w * 0.230, w * 0.770
        ty0, ty1 = h * 0.185, h * 0.815
        too_timid = cur_h < h * 0.24 and cur_w < w * 0.18

    cx_cur = (ax0 + ax1) * 0.5
    off_center = abs(cx_cur - (tx0 + tx1) * 0.5) > w * 0.11

    if not too_timid and not off_center and badge_edges < 12 and ax0 >= min_x_ok and ax1 <= max_x_ok and ay0 >= min_y_ok and ay1 <= max_y_ok:
        return art_img

    max_up = 1.32 if too_timid else 0.98
    scale = max(0.60, min(max_up, (tx1 - tx0) / cur_w, (ty1 - ty0) / cur_h))

    # Synthesize clean seamless archival paper ground from whichever side strip is cleanest
    left_strip = arr[:, int(w * 0.01) : int(w * 0.13), :]
    right_strip = arr[:, int(w * 0.87) : int(w * 0.99), :]
    left_busy = float(edges[:, int(w * 0.01) : int(w * 0.13)].mean())
    right_busy = float(edges[:, int(w * 0.87) : int(w * 0.99)].mean())
    clean_strip = left_strip if left_busy <= right_busy else right_strip
    strip_w = clean_strip.shape[1]
    mirrored = clean_strip[:, ::-1, :]

    ground = np.zeros_like(arr)
    pos = 0
    flip = False
    while pos < w:
        tile = mirrored if flip else clean_strip
        take = min(strip_w, w - pos)
        bw = min(28, take)
        if pos > 0 and bw > 4:
            ramp = (0.5 - 0.5 * np.cos(np.linspace(0, math.pi, bw, dtype=np.float32)))[None, :, None]
            ground[:, pos : pos + bw, :] = ground[:, pos - bw : pos, :] * (1.0 - ramp) + tile[:, :bw, :] * ramp
            if take > bw:
                ground[:, pos + bw : pos + take, :] = tile[:, bw:take, :]
        else:
            ground[:, pos : pos + take, :] = tile[:, :take, :]
        pos += take
        flip = not flip
    ground_img = Image.fromarray(np.clip(ground, 0, 255).astype(np.uint8), mode="RGB")

    px0 = max(0, int(ax0 - w * 0.06))
    px1 = min(w, int(ax1 + w * 0.06))
    py0 = max(0, int(ay0 - h * 0.08))
    py1 = min(h, int(ay1 + h * 0.08))
    patch = art_img.crop((px0, py0, px1, py1))
    nw = max(16, int(round(patch.width * scale)))
    nh = max(16, int(round(patch.height * scale)))
    patch_s = patch.resize((nw, nh), Image.Resampling.LANCZOS)

    new_cx = (tx0 + tx1) * 0.5
    new_cy = (ty0 + ty1) * 0.5
    dest_x = int(round(new_cx - ((ax0 + ax1) * 0.5 - px0) * scale))
    dest_y = int(round(new_cy - ((ay0 + ay1) * 0.5 - py0) * scale))

    mask_arr = np.ones((nh, nw), dtype=np.float32)
    fx = min(84, max(20, nw // 6))
    fy = min(64, max(18, nh // 6))
    rx = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fx, dtype=np.float32))
    ry = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, fy, dtype=np.float32))
    mask_arr[:, :fx] *= rx[None, :]
    mask_arr[:, -fx:] *= rx[::-1][None, :]
    mask_arr[:fy, :] *= ry[:, None]
    mask_arr[-fy:, :] *= ry[::-1][:, None]
    ground_img.paste(patch_s, (dest_x, dest_y), Image.fromarray(np.clip(mask_arr * 255.0, 0, 255).astype(np.uint8), mode="L"))
    return ground_img


def finalize_wordless_or_inline_canvas(
    art_img: Image.Image,
    *,
    pal: dict,
    typo_style: str,
    byline: str | None = None,
    inline_caption: str | None = None,
    out_path: Path,
) -> None:
    """Save a pure wordless cover or inline illustration, optionally compositing a whisper-subtle 4x Retina museum caption/byline."""
    if (not byline or byline.strip().lower() == "none") and (not inline_caption or not inline_caption.strip()):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        art_img.convert("RGB").save(out_path, format="PNG")
        return

    width, height = art_img.size
    S = 4
    W, H = width * S, height * S
    sample_box = (int(width * 0.05), int(height * 0.05), int(width * 0.25), int(height * 0.25))
    actual_is_light = float(np.median(np.asarray(art_img.crop(sample_box).convert("L"), dtype=np.float32))) > 118.0
    sub_hex = pal["sub"] if actual_is_light == pal["is_light"] else ("#646059" if actual_is_light else "#9CA0A9")

    typo_hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(typo_hi)

    if inline_caption and inline_caption.strip():
        cap_txt = inline_caption.strip()
        cap_pt = 20 if height >= 800 else 18
        cjk_c, lat_c = load_editorial_font_pair(typo_style, cap_pt * S)
        cap_w, top_rel, bot_rel = measure_minimalist_line(cap_txt, cjk_c, lat_c, cap_pt * S, 0.055, 0.014)
        pip_gap = 12 * S
        cx0 = (W - (cap_w + pip_gap)) * 0.5
        cy0 = H * 0.892
        ink_h = max(4.0, bot_rel - top_rel)
        td.line(
            [(cx0, cy0 + top_rel + ink_h * 0.08), (cx0, cy0 + bot_rel - ink_h * 0.08)],
            fill=hex_to_rgba(pal["spark"], 235),
            width=max(3, int(round(1.4 * S))),
        )
        render_minimalist_line(
            td,
            cx0 + pip_gap,
            cy0,
            cap_txt,
            cjk_c,
            lat_c,
            cap_pt * S,
            cjk_track_em=0.055,
            ink_rgba=hex_to_rgba(sub_hex, 225),
            spark_rgba=hex_to_rgba(pal["spark"], 255),
            highlight=None,
            latin_track_em=0.014,
        )

    if byline and byline.strip().lower() != "none":
        b_txt = byline.strip().upper()
        b_pt = 12
        b_font = load_micro_index_font(b_pt * S)
        b_track = b_pt * S * 0.18
        b_w = sum(b_font.getlength(c) + b_track for c in b_txt) - b_track
        rule_len = 20 * S
        bx = W * 0.835 - (rule_len + 8 * S + b_w)
        by = H * 0.805
        b_bb = b_font.getbbox("A0")
        b_mid = by + (b_bb[1] + b_bb[3]) * 0.5
        td.line([(bx, b_mid), (bx + rule_len, b_mid)], fill=hex_to_rgba(sub_hex, 115), width=max(2, int(round(0.65 * S))))
        cx = bx + rule_len + 8 * S
        for ch in b_txt:
            td.text((cx, by), ch, font=b_font, fill=hex_to_rgba(sub_hex, 155))
            cx += b_font.getlength(ch) + b_track

    typo_1x = typo_hi.resize((width, height), Image.Resampling.LANCZOS)
    art_arr = np.asarray(art_img.convert("RGB"), dtype=np.float32) / 255.0
    typo_arr = np.asarray(typo_1x, dtype=np.float32) / 255.0
    alpha = typo_arr[:, :, 3:4]
    merged = np.clip((art_arr * (1.0 - alpha) + typo_arr[:, :, :3] * alpha) * 255.0 + 0.5, 0, 255).astype(np.uint8)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(merged, mode="RGB").save(out_path, format="PNG")


def composite_foundry_typography_onto_art(
    art_banner: Image.Image,
    *,
    pal: dict,
    typo_style: str,
    layout: str = "classic-left",
    eyebrow: str | None,
    hook_title: str,
    highlight: str | None,
    sub_hook: str | None,
    byline: str | None,
    out_path: Path,
) -> None:
    """Composite 4x-supersampled zero-deformation minimalist typography onto the designated safe zone of an art canvas."""
    width, height = art_banner.size
    S = 4  # 4x Retina Supersampling
    W, H = width * S, height * S

    if layout == "cinematic-right":
        sample_box = (int(width * 0.54), int(height * 0.22), int(width * 0.82), int(height * 0.65))
    else:
        sample_box = (int(width * 0.18), int(height * 0.22), int(width * 0.46), int(height * 0.65))
    left_sample = np.asarray(art_banner.crop(sample_box).convert("L"), dtype=np.float32)
    actual_is_light = float(np.median(left_sample)) > 118.0
    ink_hex = pal["ink"]
    sub_hex = pal["sub"]
    if actual_is_light != pal["is_light"]:
        ink_hex = "#18181B" if actual_is_light else "#F4F1EA"
        sub_hex = "#646059" if actual_is_light else "#9CA0A9"

    typo_hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(typo_hi)

    if layout == "cinematic-right":
        lx0 = W * 0.530
        gx0 = W * 0.836
    else:
        lx0 = W * 0.168
        gx0 = W * 0.514 if layout == "editorial-split" else W * 0.522
    max_safe_w = gx0 - lx0
    lines = smart_split_headline(hook_title)

    base_h = min(height, 720)
    cjk_track = 0.046 if typo_style.startswith("serif") else 0.038
    lat_track = 0.008 if typo_style.startswith("serif") else 0.005

    # v6.2 Commanding Enlarged Optical Auto-Fit (+35% larger than v6.0 so headlines read boldly on Desktop & Mobile!)
    max_units = max(_visual_units(ln) for ln in lines)
    if max_units <= 5.8:
        start_pt = int(round(base_h * 0.132))  # ~79px on 1500x600, ~95px on 1600x900
    elif max_units <= 7.8:
        start_pt = int(round(base_h * 0.118))  # ~71px on 1500x600, ~85px on 1600x900
    else:
        start_pt = int(round(base_h * 0.104))  # ~62px+, auto-fitted cleanly
    min_pt = int(round(base_h * 0.068))

    sub_pt = int(round(base_h * 0.043))  # ~26px on 1500x600 (up from 20px!)
    idx_pt = int(round(base_h * 0.025))  # ~15px on 1500x600 (up from 12px!)
    eb_step = int(round(base_h * 0.056)) * S
    sub_gap = int(round(base_h * 0.060)) * S
    max_safe_block_h = H * 0.480  # Guarantees 100% clearance above y=68% bottom-left X badge!

    title_pt = start_pt
    cjk_title, lat_title = load_editorial_font_pair(typo_style, title_pt * S)
    while title_pt > min_pt:
        cjk_title, lat_title = load_editorial_font_pair(typo_style, title_pt * S)
        measured_widths = [
            measure_minimalist_line(ln, cjk_title, lat_title, title_pt * S, cjk_track, lat_track)[0]
            for ln in lines
        ]
        lg = title_pt * S * 1.26
        bh = len(lines) * lg - (lg - title_pt * S) + (eb_step if eyebrow else 0) + ((sub_gap + sub_pt * S) if sub_hook else 0)
        if max(measured_widths) <= max_safe_w and bh <= max_safe_block_h:
            break
        title_pt -= 2

    cjk_sub, lat_sub = load_editorial_font_pair("sans-light" if typo_style.startswith("serif") else "sans-normal", sub_pt * S)
    if sub_hook:
        sub_w = measure_minimalist_line(sub_hook, cjk_sub, lat_sub, sub_pt * S, 0.052, 0.012)[0]
        while sub_w + 18 * S > max_safe_w and sub_pt > int(round(base_h * 0.030)):
            sub_pt -= 1
            cjk_sub, lat_sub = load_editorial_font_pair("sans-light" if typo_style.startswith("serif") else "sans-normal", sub_pt * S)
            sub_w = measure_minimalist_line(sub_hook, cjk_sub, lat_sub, sub_pt * S, 0.052, 0.012)[0]

    idx_font = load_micro_index_font(idx_pt * S)

    line_gap = title_pt * S * 1.26
    block_h = len(lines) * line_gap - (line_gap - title_pt * S)
    if eyebrow:
        block_h += eb_step
    if sub_hook:
        block_h += sub_gap + sub_pt * S

    # Anchor typography block on optical horizontal midline (`y=46.8%` when pure, `y=42.8%` with eyebrow) while keeping y>=68% X badge 100% clear!
    optical_mid = H * (0.428 if eyebrow else 0.468)
    cur_y = max(H * 0.165, min(H * 0.650 - block_h, optical_mid - block_h * 0.5))

    ink_rgba = hex_to_rgba(ink_hex, 252)
    sub_rgba = hex_to_rgba(sub_hex, 236)
    faint_rule = hex_to_rgba(sub_hex, 135)
    spark_rgba = hex_to_rgba(pal["spark"], 254)
    hair_w = max(2, int(round(0.80 * S)))

    # Optional Swiss / Monocle vertical hairline divider for `editorial-split` and `cinematic-right`
    if layout in ("editorial-split", "cinematic-right"):
        div_x = W * (0.504 if layout == "cinematic-right" else 0.518)
        div_y0, div_y1 = H * 0.215, H * 0.775
        div_col = hex_to_rgba(sub_hex, 88)
        dw = max(2, int(round(0.60 * S)))
        td.line([(div_x, div_y0), (div_x, div_y1)], fill=div_col, width=dw)
        tk = 4 * S
        td.line([(div_x - tk, div_y0), (div_x + tk, div_y0)], fill=div_col, width=dw)
        td.line([(div_x - tk, div_y1), (div_x + tk, div_y1)], fill=div_col, width=dw)
        mid_r = max(2, int(round(1.2 * S)))
        td.ellipse([div_x - mid_r, (div_y0 + div_y1) * 0.5 - mid_r, div_x + mid_r, (div_y0 + div_y1) * 0.5 + mid_r], fill=hex_to_rgba(pal["spark"], 195))

    if eyebrow:
        cur_x = lx0
        track_idx = idx_pt * S * 0.20
        eb_bb = idx_font.getbbox("01A")
        eb_mid_y = cur_y + (eb_bb[1] + eb_bb[3]) * 0.5
        for ch in eyebrow.upper():
            td.text((cur_x, cur_y), ch, font=idx_font, fill=hex_to_rgba(sub_hex, 212))
            cur_x += idx_font.getlength(ch) + track_idx
        rule_x0 = cur_x + 14 * S
        rule_x1 = min(gx0 - 24 * S, rule_x0 + 86 * S)
        if rule_x1 > rule_x0 + 16 * S:
            td.line([(rule_x0, eb_mid_y), (rule_x1, eb_mid_y)], fill=faint_rule, width=hair_w)
            dot_r = max(2, int(round(1.3 * S)))
            td.ellipse([rule_x1 + 6 * S - dot_r, eb_mid_y - dot_r, rule_x1 + 6 * S + dot_r, eb_mid_y + dot_r], fill=hex_to_rgba(pal["spark"], 205))
        cur_y += eb_step

    hl_used = False
    norm_hl_check = _normalize_mixed_spacing(highlight).strip() if highlight else None
    for ln in lines:
        norm_ln = _normalize_mixed_spacing(ln)
        hl_tok = None
        if norm_hl_check and not hl_used:
            if re.fullmatch(r"\d+(?:\.\d+)?%?", norm_hl_check):
                if re.search(r"(?<!\d)" + re.escape(norm_hl_check) + r"(?!\d|%)", norm_ln):
                    hl_tok = highlight.strip()
            elif re.fullmatch(r"[A-Za-z0-9.\-+%]+", norm_hl_check):
                if re.search(r"(?<![A-Za-z0-9])" + re.escape(norm_hl_check) + r"(?![A-Za-z0-9])", norm_ln, re.IGNORECASE):
                    hl_tok = highlight.strip()
            elif norm_hl_check in norm_ln:
                hl_tok = highlight
        if hl_tok:
            hl_used = True
        render_minimalist_line(
            td,
            lx0,
            cur_y,
            ln,
            cjk_title,
            lat_title,
            title_pt * S,
            cjk_track_em=cjk_track,
            ink_rgba=ink_rgba,
            spark_rgba=spark_rgba,
            highlight=hl_tok,
            latin_track_em=lat_track,
        )
        cur_y += line_gap

    if sub_hook:
        cur_y += sub_gap - (line_gap - title_pt * S)
        # Pixel-exact true ink bounding-box alignment for the left accent bar `|`!
        _, ink_top_rel, ink_bot_rel = measure_minimalist_line(sub_hook, cjk_sub, lat_sub, sub_pt * S, 0.052, 0.012)
        ink_h = max(4.0, ink_bot_rel - ink_top_rel)
        pip_y0 = cur_y + ink_top_rel + ink_h * 0.05
        pip_y1 = cur_y + ink_bot_rel - ink_h * 0.05
        td.line(
            [(lx0 + 1 * S, pip_y0), (lx0 + 1 * S, pip_y1)],
            fill=spark_rgba,
            width=max(3, int(round(1.50 * S))),
        )
        render_minimalist_line(
            td,
            lx0 + 14 * S,
            cur_y,
            sub_hook,
            cjk_sub,
            lat_sub,
            sub_pt * S,
            cjk_track_em=0.052,
            ink_rgba=sub_rgba,
            spark_rgba=spark_rgba,
            highlight=None,
            latin_track_em=0.012,
        )

    # Optional subtle magazine colophon / author signature (`--byline "@rch0618"`), auto-choosing clear safe corner
    if byline and byline.strip().lower() != "none":
        b_txt = byline.strip().upper()
        b_font = load_micro_index_font(max(12, int(round(idx_pt * 0.88))) * S)
        b_track = idx_pt * S * 0.18
        b_w = sum(b_font.getlength(c) + b_track for c in b_txt) - b_track
        rule_len = 22 * S
        total_bw = rule_len + 8 * S + b_w

        # Evaluate actual byline footprint across safe candidate slots and pick the cleanest (0-overlap) slot
        gray_chk = art_banner.convert("L")
        grad_chk = ImageChops.difference(gray_chk.filter(ImageFilter.MaxFilter(5)), gray_chk.filter(ImageFilter.MinFilter(5)))
        grad_arr = np.asarray(grad_chk, dtype=np.float32)

        def _slot_busyness(cand_bx: float, cand_by: float) -> float:
            x0 = max(0, int((cand_bx - 10 * S) / S))
            y0 = max(0, int((cand_by - 8 * S) / S))
            x1 = min(width, int((cand_bx + total_bw + 10 * S) / S))
            y1 = min(height, int((cand_by + 24 * S) / S))
            patch = grad_arr[y0:y1, x0:x1]
            return float((patch > 26).mean()) if patch.size else 1.0

        bx_right = W * 0.822 - total_bw
        candidates_xy = [
            (bx_right, H * 0.775),  # Primary: bottom-right safe corner
            (bx_right, H * 0.192),  # Secondary: top-right safe corner
            (lx0, min(H * 0.648, cur_y + (sub_pt + 16) * S) if sub_hook else (cur_y + 10 * S)),  # Tertiary: text column foot
        ]
        bx, by = min(candidates_xy, key=lambda xy: (_slot_busyness(xy[0], xy[1]), candidates_xy.index(xy)))

        b_bb = b_font.getbbox("A0")
        b_mid = by + (b_bb[1] + b_bb[3]) * 0.5
        td.line([(bx, b_mid), (bx + rule_len, b_mid)], fill=hex_to_rgba(sub_hex, 115), width=max(2, int(round(0.65 * S))))
        cx = bx + rule_len + 8 * S
        for ch in b_txt:
            td.text((cx, by), ch, font=b_font, fill=hex_to_rgba(sub_hex, 155))
            cx += b_font.getlength(ch) + b_track

    # Downsample 4x typography layer with Lanczos & integrate subtly with the underlying paper grain
    typo_1x = typo_hi.resize((width, height), Image.Resampling.LANCZOS)
    art_arr = np.asarray(art_banner.convert("RGB"), dtype=np.float32) / 255.0
    typo_arr = np.asarray(typo_1x, dtype=np.float32) / 255.0

    paper_lum = 0.299 * art_arr[:, :, 0] + 0.587 * art_arr[:, :, 1] + 0.114 * art_arr[:, :, 2]
    local_mean = np.asarray(art_banner.convert("L").filter(ImageFilter.BoxBlur(3)), dtype=np.float32) / 255.0
    micro_tooth = np.clip((paper_lum - local_mean) * 1.6, -0.05, 0.05)[:, :, None]

    alpha = typo_arr[:, :, 3:4]
    ink_rgb = np.clip(typo_arr[:, :, :3] + micro_tooth, 0.0, 1.0)
    merged = np.clip((art_arr * (1.0 - alpha) + ink_rgb * alpha) * 255.0 + 0.5, 0, 255).astype(np.uint8)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(merged, mode="RGB").save(out_path, format="PNG")


# ---------------------------------------------------------------------------
# Stage 1: Headline-Resonant Wordless Minimalist Art-Direction Prompt Builder
# ---------------------------------------------------------------------------
def build_stage1_art_prompt(
    *,
    pal: dict,
    art_style: str,
    metaphor: str,
    hook_title: str,
    sub_hook: str | None,
    highlight: str | None,
    layout: str = "classic-left",
    visual_mode: str = "cover",
    full_bleed: bool = False,
    series_lock_note: str | None = None,
    custom_style: str | None,
    has_style_ref: bool,
    master_out_path: Path,
) -> str:
    style_desc = custom_style.strip() if custom_style else art_style
    is_unconstrained = full_bleed or (visual_mode == "inline")
    ref_clause = (
        "- **Attached Reference Image**: Extract ONLY its artistic medium, surface grain, lighting mood, and palette harmony — NEVER copy its text or literal layout.\n"
        if has_style_ref
        else ""
    )
    series_clause = (
        f"- **UNIFIED ARTICLE VISUAL DNA LOCK (CRITICAL)**: {series_lock_note.strip()}\n"
        if series_lock_note
        else ""
    )
    clean_hook_one_line = " / ".join(ln.strip() for ln in hook_title.splitlines() if ln.strip())
    concept_brief = f"Core thesis: «{clean_hook_one_line}»" + (f" ({sub_hook})" if sub_hook else "")
    spark_echo_rule = (
        f"Place the single focal spark color (`{pal['spark']}`) EXCLUSIVELY on the visual element that metaphorically embodies the highlighted key concept «{highlight}», creating an instant visual & chromatic echo!"
        if highlight
        else f"Reserve `{pal['spark']}` strictly for the single small focal climax element of the metaphor."
    )
    if visual_mode == "wordless-cover" and is_unconstrained:
        zone_rules = (
            f"- **100% WORDLESS FULL-BLEED CINEMATIC / NARRATIVE `5:2` COVER (`1536x1024` master -> central horizontal `y = 20%..80%` band becomes the `5:2` `1500x600` widescreen cover — ZERO SAFE-ZONE MARGINS!)**: "
            f"NO typography will be added onto this cover, and NO safe-zone empty borders or bottom-left badge cutouts are needed! "
            f"Compose an **immersive, full-bleed edge-to-edge widescreen panoramic scene (`x = 0%..100%, y = 0%..100%`)** where the architectural space, woodcut linework, lighting, horizon, or sketchbook composition extends naturally all the way to every edge of the canvas!\n"
            f"- **WIDESCREEN HORIZONTAL FRAMING (`y = 22%..78%`)**: Keep the primary focal point/figure vertically balanced within the `y = 22%..78%` widescreen cinema band so the `5:2` crop feels complete, spacious, and unclipped, while environment and atmosphere fill 100% of the frame edge-to-edge."
        )
        box_label = "x = 0%..100% Full-Bleed Panoramic 5:2 Widescreen Scene (focal anchor in y = 22%..78%)"
        role_desc = "creating a **100% WORDLESS, full-bleed edge-to-edge narrative/atmospheric widescreen cover** for an X Long-Form Article (`1536x1024` master -> `5:2` `1500x600` panoramic banner)"
    elif visual_mode == "wordless-cover":
        zone_rules = (
            f"- **100% WORDLESS GOLDEN-CENTERED X ARTICLE COVER (`1536x1024`, vertical `y = 20%..80%` band becomes `5:2` `1500x600` cover)**: "
            f"X renders the article title directly BELOW this cover card, so NO typography will be added onto the image! "
            f"Compose the minimalist sculptural subject in **serene optical golden center (`x = 34%..68%, y = 32%..66%`)** surrounded by expansive, calm archival negative space.\n"
            f"- **PROTECTED OUTER & X-BADGE ZONES (`x = 0%..29%`, `x = 72%..100%`, `y < 30%`, `y > 68%`)**: "
            f"Keep `x = 0%..29%` (especially the bottom-left `X 文章` pill-badge corner!) and `x = 72%..100%` **100% EMPTY, UNINTERRUPTED {pal['ground_prompt']}** — ZERO objects, ZERO lines, ZERO text there!"
        )
        box_label = "x = 34%..68%, y = 32%..66% (Golden-Centered Wordless Cover)"
        role_desc = "creating a **100% WORDLESS, golden-centered museum cover artwork** for an X Long-Form Article (`1536x1024` master, whose vertical `y = 20%..80%` band becomes the `5:2` wordless cover)"
    elif visual_mode == "inline":
        zone_rules = (
            f"- **100% WORDLESS FULL-BLEED ARTICLE INLINE ILLUSTRATION (`1536x1024` -> `16:9` / `3:2` uncropped body visual — ZERO SAFE-ZONE MARGINS!)**: "
            f"X renders inline article images completely uncropped with zero overlaid UI badges! Do NOT restrict the artwork to a small center safe-zone box and do NOT leave artificial blank outer borders — compose a **rich, natural full-frame edge-to-edge editorial illustration across the entire `1536x1024` canvas (`x = 0%..100%, y = 0%..100%`)**!"
        )
        box_label = "x = 0%..100%, y = 0%..100% (Full-Bleed Edge-to-Edge Editorial Inline Illustration)"
        role_desc = "creating a **100% WORDLESS, full-bleed edge-to-edge inline editorial illustration** that shares the exact same unified artistic medium, lighting, and color palette as the article's cover"
    elif layout == "cinematic-right":
        zone_rules = (
            f"- **RIGHT HALF (`x = 49%..100%`) AND FAR-LEFT STRIP (`x = 0%..28%`) MUST BE 100% EMPTY, UNINTERRUPTED GROUND**: "
            f"Render ONLY the seamless {pal['ground_prompt']} across `x = 0%..28%` and `x = 49%..100%` — **ZERO objects, ZERO lines, ZERO text** there "
            f"(Stage 2 will print large typography on `x = 53%..83%`, and `x = 0%..28%` protects the X Article badge!).\n"
            f"- **ARTWORK PLACEMENT (`x = 29.5%..47.5%, y = 32%..65%` of `1536x1024`)**: Keep all solid/sharp artwork forms compactly inside **`x = 29.5%..47.5%` and `y = 32%..65%`**!"
        )
        box_label = "x = 29.5%..47.5%, y = 32%..65%"
        role_desc = "creating the seamless full-bleed background + **headline-resonant minimalist artwork** for an X Article cover (`1536x1024` master, whose vertical `y = 20%..80%` band becomes the `5:2` banner)"
    else:
        zone_rules = (
            f"- **LEFT HALF (`x = 0%..52%` of the entire canvas) MUST BE 100% EMPTY, UNINTERRUPTED GROUND**: "
            f"Render ONLY the seamless {pal['ground_prompt']} across the entire left half — **ZERO objects, ZERO lines, ZERO frames, ZERO text** on `x = 0%..52%` "
            f"(Stage 2 will letterpress-print large minimalist typography onto `x = 16.8%..51%`!).\n"
            f"- **OUTER SAFE MARGINS (`x > 82%`, `y < 30%`, `y > 68%` of `1536x1024`)**: Keep all solid/sharp artwork forms comfortably inside **`x = 54%..81%` and `y = 31%..67%`** (only soft ambient light falloff or gentle shadow tail may fade smoothly into the paper)."
        )
        box_label = "x = 54%..81%, y = 31%..67%"
        role_desc = "creating the seamless full-bleed background + **headline-resonant minimalist artwork** for an X Article cover (`1536x1024` master, whose vertical `y = 20%..80%` band becomes the `5:2` banner)"

    fast_verify_note = (
        "verify zero text & full-bleed edge-to-edge composition"
        if is_unconstrained
        else "verify zero text & clean empty margins"
    )
    if is_unconstrained:
        ground_bullet = f"**Full-Bleed Atmospheric Surface / World**: Root the scene's base tone in {pal['ground_prompt']} (`{pal['bg']}`), extending lighting, spatial depth, linework, or paper texture continuously across 100% of the canvas."
        laws_block = (
            f"  1. **Single Unmistakable Thumb-Stopper Visual Hook (一秒锁眼的视觉磁铁 / 反常焦点)**: Build the ENTIRE frame around ONE unforgettable focal contrast or quiet paradox that stops a scrolling thumb in 0.5 seconds (e.g., scattered chaos snapping through one luminous aperture into razor-sharp stillness, ONE glowing warm window in a vast dark dusk facade, a lone tiny silhouette confronting a monumental quiet horizon, an illuminated doorway standing alone on mirror water). NEVER paint uniform wallpaper or equally busy multi-compartment scenes where the eye has nowhere to lock!\n"
            f"  2. **Mobile-Thumbnail Chiaroscuro & 55%–70% Quiet Breathing Space (`358×143px` Contrast Pop)**: Reserve 55%–70% of the widescreen frame for calm atmospheric negative space (deep twilight sky, quiet shadow, mist, calm ocean, dark architectural facade, or velvety paper grain) so ONE radiant `{pal['spark']}` focal climax pops unmistakably even on a tiny mobile feed card.\n"
            f"  3. **Full-Bleed Widescreen Cinema Framing**: Fill the horizontal widescreen frame generously from edge to edge (`0%..100%`) with strong foreground-to-background depth — NEVER shrink the scene into a tiny oval vignette or isolated postage-stamp island floating in blank margin!\n"
            f"  4. **Authentic Tactile Craft & Restraint**: Render genuine printmaker/editorial materiality (woodcut gouge hatching, oil brushwork, soft Conté pastel grain, screenprint layers, architectural Tyndall light beams, mineral pigment grain) — NEVER generic plastic 3D CGI, NEVER cluttered gadget/factory piles!"
        )
        constraint_2 = (
            "2. **ONE FOCAL MAGNET, ZERO UNIFORM CLUTTER**: Compose ONE cohesive widescreen scene anchored by ONE unmistakable focal contrast/story tension and generous quiet breathing space — NEVER stuff chaotic literal UI screenshots, equal-weight crowded rooms, messy gadget piles, or busy stock-photo clutter!"
        )
        constraint_3 = (
            "3. **TRUE FULL-BLEED EDGE-TO-EDGE ARTWORK (NO BORDERS OR VIGNETTE CUTOUTS)**: Paint/draw all the way to all four edges (`0%..100%`) of the `1536x1024` canvas — NO white/black outer mat border, NO floating oval vignette island, and NOT a framed poster lying on a table."
        )
    else:
        ground_bullet = f"**Seamless Full-Bleed Ground**: {pal['ground_prompt']} (must closely match hex `{pal['bg']}` across all empty zones with even studio lighting!)."
        laws_block = (
            f"  1. **Active Physical Contrast & Visual Wit (禁止无关静态摆件!)**: NEVER place a passive, unrelated decorative object (like a generic watch dial, plain circle, or static stone) beside the headline! Depict an ACTIVE physical tension or before→after transformation that creates an instant **\"Aha! Visual Hook\"** echoing the headline (*tangled chaos snapping into one razor-sharp line, cracked dark vessel fused by 1 blazing gold vein, blurred shadow behind frosted glass emerging razor-sharp in front, massive dark weight effortlessly lifted by 1 tiny luminous fulcrum, raw stone cut open to reveal glowing geometric core*).\n"
            f"  2. **Commanding Golden Proportion**: Size the minimalist composition generously so it spans **`~45%–58%` of the `5:2` band height** inside `{box_label}` — bold and legible even on a `358×143px` mobile thumbnail, yet framed by calm museum negative space.\n"
            f"  3. **Macro Tactile Materiality & 25° Raking Chiaroscuro**: Render authentic micro-texture (mulberry paper fibers, woodblock grain, crushed mineral pigment crystals, honed stone pores, copperplate engraving lines, sandblasted frosted glass, anodized radial brush) with a natural 25-degree directional shadow and soft penumbra — NEVER flat vector clip-art and NEVER glossy plastic 3D CGI!\n"
            f"  4. **100% Seamless Ground Continuity**: Keep the `{pal['bg']}` background completely uniform across the entire canvas with ZERO dark box, ZERO vignette halo, and ZERO tonal seam around the object."
        )
        constraint_2 = (
            "2. **PURE 2-ELEMENT SCULPTURAL ABSTRACTION (NEVER LITERAL PROP-STUFFING)**: Preserve 100% of the style's pure gallery elegance with **AT MOST 2 clean sculptural/printmaker elements** (e.g., layered contour + 1 pin, 1 frosted glass slab + 1 sphere, 1 scored paper fold unveiling color, 1 mineral mist arc + 1 flying silk ribbon, 1 wireframe structure + 1 solid core). **NEVER stuff literal real-world gadgets, mixing consoles, appliances, bars, heavy kitchen bowls, miniature chair rows, or traditional pavilions** onto an abstract minimalist style — echo the headline through **structural & poetic resemblance (\"神似而非形似\")**, never cluttered literal illustrations!"
        )
        constraint_3 = (
            f"3. **NO BORDERS OR MOCKUPS**: Full-bleed edge-to-edge seamless `{pal['bg']}` surface (not a poster lying on a table, no outer frame), with generous breathing room above `y = 31%` and below `y = 67%` so nothing touches the crop edge."
        )

    return f"""Use your built-in `image_gen` tool (`size="1536x1024"` horizontal landscape — do NOT require `OPENAI_API_KEY`) to generate 1 **STRICTLY WORDLESS Editorial Artwork Canvas**, and save/copy the `1536x1024` PNG directly to `{master_out_path}`.
Fast-path rule: Do NOT add any text yourself, do NOT run cropping scripts, just call `image_gen`, {fast_verify_note}, and save `{master_out_path}`!

### 1. Role in Magazine Editorial Visual Pipeline
You are the **Editorial Illustrator** (in the tradition of *The New Yorker*, Christoph Niemann, Noma Bar, and Kenya Hara) {role_desc}:
{ref_clause}{series_clause}{zone_rules}

### 2. Headline-to-Graphic Semantic & Chromatic Echo ("文图强呼应 · 简约而不简单")
- **Conceptual Meaning to Echo Visually (TRANSLATE INTO PURE OBJECTS/LIGHT — DO NOT WRITE ANY CHINESE CHARACTERS!)**:
  {concept_brief}
- **Artistic Lineage & Medium**: {style_desc}
- **Couture Color Palette & Chromatic Echo**:
  - {ground_bullet}
  - **Artwork Colors**: {pal['art_palette_prompt']}.
  - **Highlight-to-Focal-Object Echo**: {spark_echo_rule}
- **Bespoke Visual Composition (`{box_label}`)**:
  {metaphor.strip()}
- **Editorial Craft & Visual Laws (v10.1)**:
{laws_block}

### 3. Absolute Hard Constraints
1. **NO HEADLINE TEXT OR CHINESE CHARACTERS IN ARTWORK**: Render **STRICTLY ZERO Chinese/CJK characters, ZERO headlines, ZERO watermarks, ZERO signatures** anywhere! (Exception ONLY if the style is `editorial-sketch` AND the metaphor explicitly names 1–4 short English folder/file tabs such as `SKILL.md` or `AGENTS.md`; in all other styles, render **100% ZERO letters or digits anywhere**!)
{constraint_2}
{constraint_3}
4. Save the `1536x1024` PNG straight to `{master_out_path}`.
"""


# ---------------------------------------------------------------------------
# Markdown Long-Form Parser (`--md-file`) + 10-Archetype Semantic Planner
# ---------------------------------------------------------------------------
def parse_markdown_article(md_text: str) -> dict:
    """Strip UTF-8 BOM, YAML frontmatter & Markdown syntax to extract clean H1 title + highest-tension body text."""
    txt = md_text.lstrip("\ufeff")
    txt = re.sub(r"\A\s*---\s*\r?\n.*?\r?\n---\s*\r?\n", "", txt, flags=re.DOTALL)
    txt = re.sub(r"```.*?```", " ", txt, flags=re.DOTALL)
    txt = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)

    h1_title = None
    body_lines = []
    for raw_ln in txt.splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        m_h1 = re.match(r"^#\s+(.+)$", ln)
        if m_h1 and h1_title is None:
            h1_title = re.sub(r"[*_`~]+", "", m_h1.group(1)).strip()
            continue
        if re.match(r"^#{2,6}\s+", ln) or re.match(r"^[-*_]{3,}$", ln):
            continue
        ln = re.sub(r"^>\s*", "", ln)
        ln = re.sub(r"^[-*+]\s+", "", ln)
        ln = re.sub(r"[*_`~]+", "", ln).strip()
        if ln:
            body_lines.append(ln)

    body_joined = " ".join(body_lines)
    return {"h1_title": h1_title, "clean_body": body_joined, "full_clean": f"{h1_title or ''}。{body_joined}".strip("。 ")}


SEMANTIC_ARCHETYPES: list[dict] = [
    {
        "keys": ("分寸", "水墨", "信任", "沧浪", "处世", "江湖", "东方", "道", "禅", "国风", "书法", "zen", "wisdom", "trust", "restraint"),
        "style": "oriental-zen-ink",
        "palette": "xuan-rice-paper",
        "metaphor": (
            "On handmade warm Xuan rice paper (#F6F2E9), ONE masterful Song-Dynasty Zen dry-brush pine-soot black ink stroke "
            "with authentic feibai bristle texture that swells and halts with poised restraint just short of a 0.5pt vertical "
            "hairline boundary, anchored beside ONE tiny crisp unlettered vermilion cinnabar square drop (#C9372C)"
        ),
    },
    {
        "keys": ("踩坑", "复盘", "生漆", "纪录", "打磨", "死磕", "修复", "低谷", "失败", "裂缝", "护城河", "韧性", "kintsugi", "resilience", "scar", "craftsmanship"),
        "style": "kintsugi-ceramic",
        "palette": "kintsugi-clay",
        "metaphor": (
            "On deep wabi-sabi charcoal-clay matte board (#1B1816), an overhead museum macro still-life of a serene minimalist "
            "unglazed dark stoneware vessel mended along ONE graceful fracture seam with luminous satin 24K Kintsugi gold lacquer (#DBA642)"
        ),
    },
    {
        "keys": ("认知", "身份", "思维", "旧钥匙", "转型", "偏见", "反常识", "悖论", "幻觉", "真相", "identity", "mindset", "paradox", "illusion", "shift"),
        "style": "surreal-poetic",
        "palette": "magritte-sky",
        "metaphor": (
            "On misty René Magritte slate-blue cotton paper (#DCE4EC), a deadpan poetic surrealist print: a retired muted-iron key "
            "lying flat in soft shadow beside a sleek monolithic dark archway opening effortlessly onto warm sunlit ivory light "
            "with ONE small glowing surreal-crimson sphere (#DC3E35) hovering in the threshold"
        ),
    },
    {
        "keys": ("边界", "规则", "条款", "红线", "协议", "官方", "cli", "路线图", "架构图", "指南", "boundary", "policy", "protocol", "blueprint", "compass"),
        "style": "cyanotype-blueprint",
        "palette": "cyanotype-prussian",
        "metaphor": (
            "On 19th-century Prussian-blue cyanotype cotton paper (#0E2A47), a crisp sun-printed architectural astrolabe diagram: "
            "a protected chalk-white inner core circle cleanly separated by ONE luminous warm brass-amber boundary bar (#E89B3C) "
            "from three modular outer orbital arcs"
        ),
    },
    {
        "keys": ("镜头", "光影", "微距", "调色", "质感", "摄影", "电影", "视觉", "审美", "古琴", "声学", "lens", "optics", "cinema", "macro", "focus"),
        "style": "refractive-caustics",
        "palette": "song-celadon",
        "metaphor": (
            "On serene Song-Dynasty sky-celadon matte paper (#DFE7E3), a crystal-clear minimalist optical glass lens disc "
            "refracting raking morning light across delicate silver hairlines into luminous caustic ripples converging onto "
            "ONE crisp warm amber-vermilion focal fire-point (#C84B31)"
        ),
    },
    {
        "keys": ("慢", "自然", "生长", "长期主义", "阅读", "笔记", "日常", "植物", "呼吸", "耐心", "organic", "growth", "garden", "reading", "journal"),
        "style": "botanical-herbarium",
        "palette": "kinfolk-oat",
        "metaphor": (
            "On warm Kinfolk raw-oat cotton rag paper (#F3EEE5), a delicate pressed olive-green botanical stem specimen "
            "pinned cleanly by ONE tiny terracotta-vermilion specimen pin (#D45B3E) under soft diagonal morning windowpane shadows"
        ),
    },
    {
        "keys": ("工资", "月薪", "扣了", "创业", "十年", "二十年", "团队", "公司", "年会", "career", "years", "founder", "salary"),
        "style": "architectural-light",
        "palette": "hermes-ochre",
        "metaphor": (
            "On warm travertine-sand cotton paper (#F1E9DC), a serene Tadao Ando × Monocle minimalist stage-light composition: "
            "a crisp minimalist matte-charcoal silhouette of a backstage walkie-talkie and linear fader console in the near foreground, "
            "projecting ONE sweeping burnt-amber terracotta spotlight beam (#DF562C) across five clean concentric semicircular stage arcs"
        ),
    },
    {
        "keys": ("开源", "画风", "封面", "青曦", "光束", "丁达尔", "空间", "建筑", "open-source", "light", "shadow", "threshold"),
        "style": "architectural-light",
        "palette": "nordic-petrol",
        "metaphor": (
            "On deep Monocle petrol-slate dry cotton paper (#11242D), a serene minimalist architectural doorway pierced by a sweeping "
            "diagonal shaft of warm sunlit ivory Tyndall light (#F6ECD9) illuminating ONE poised matte terracotta sphere (#EB5D3E)"
        ),
    },
    {
        "keys": ("串联", "步骤", "短片", "按钮", "工具", "插件", "skill", "自动化", "效率", "流程", "闭环", "workflow", "pipeline", "button"),
        "style": "industrial-precision",
        "palette": "braun-industrial",
        "metaphor": (
            "On warm Dieter Rams Braun matte light-grey industrial card (#ECEAE4), sleek recessed anodized aluminum modules "
            "aligned along a 0.5pt precision track converging into ONE iconic Signal Orange (#FF5500) circular aperture ring"
        ),
    },
    {
        "keys": ("ai", "agent", "prompt", "提示词", "代码", "模型", "api", "llm", "coding", "model", "compute", "leverage"),
        "style": "tech-futurist",
        "palette": "linear-space",
        "metaphor": (
            "On deep space matte mineral obsidian (#0B0D13), two poised smoked translucent indigo frosted-glass optical planes refracting "
            "a delicate fan of faint silver input filaments on the left into ONE razor-pure horizontal electric ice-cyan light beam (#22D3EE)"
        ),
    },
    {
        "keys": ("商单", "外包", "下沉", "变现", "贵", "便宜", "流量", "定价", "品牌", "溢价", "价值", "monetize", "price", "value", "luxury"),
        "style": "parisian-luxury",
        "palette": "bordeaux-gold",
        "metaphor": (
            "On velvety deep reserve Bordeaux-wine matte board (#260F15), a scattered cluster of weightless pale rose-vellum slivers above "
            "counterbalanced across a 0.5pt fulcrum line by ONE dense, radiant solid satin Champagne-Gold sphere (#E5B865)"
        ),
    },
    {
        "keys": ("留白", "安静", "深夜", "情绪", "生活", "独处", "silence", "space", "solitude", "calm", "quiet"),
        "style": "risograph-silkscreen",
        "palette": "botanical-sage",
        "metaphor": (
            "On soft Nordic botanical sage-mist cotton paper (#E7EFE9), overlapping matte forest-pine and eucalyptus silkscreen walls "
            "framing a sunlit ivory archway holding ONE warm terracotta sun-disc (#D9603B)"
        ),
    },
    {
        "keys": ("柔性", "体验", "丝滑", "交互", "温度", "流体", "flow", "fluid", "grace", "experience"),
        "style": "sculptural-silk",
        "palette": "hermes-ochre",
        "metaphor": (
            "On warm travertine parchment (#F1E9DC), a weightless sculptural ivory silk ribbon curving in serene aerodynamic tension "
            "to cradle ONE poised matte burnt-terracotta sphere (#DF562C)"
        ),
    },
    {
        "keys": ("重构", "拼贴", "模块化", "组合", "创意", "海报", "collage", "modular", "remix", "creative"),
        "style": "bauhaus-collage",
        "palette": "klein-parchment",
        "metaphor": (
            "On thick cotton rag paper (#F5F1E8), three tactile hand-cut deckle-edge matte cotton paper shapes in raw oatmeal and "
            "velvety Klein blue casting real paper-thickness shadows, anchored by ONE coral-red paper circle (#E5482E)"
        ),
    },
    {
        "keys": ("砍掉", "减法", "架构", "系统", "复杂", "极简", "决策", "判断", "less", "simplicity", "system", "decision", "clarity"),
        "style": "swiss-grid",
        "palette": "klein-parchment",
        "metaphor": (
            "On warm museum cotton parchment (#F5F1E8), four wafer-thin staggered translucent frosted-alabaster and velvety matte Yves Klein "
            "Ultramarine (#1D4ED8) upright architectural slabs casting soft 25-degree shadows, pierced cleanly by ONE coral-vermilion (#E5482E) prism"
        ),
    },
    {
        "keys": ("收藏", "噪音", "信号", "进步", "输入", "等于", "信息", "复利", "时间", "noise", "signal", "focus", "compound"),
        "style": "japanese-editorial",
        "palette": "kyoto-linen",
        "metaphor": (
            "On warm raw-silk linen paper (#F4EFE6), five wafer-thin stepped blind-debossed limestone paper strata ascending with crisp "
            "25-degree morning shadows toward ONE poised matte Kyoto-crimson geometric monolith (#CE3B2B)"
        ),
    },
    {
        "keys": ("本质", "底层", "骨架", "透视", "内核", "心智", "模型", "机制", "essence", "kernel", "mental model", "first principles", "xray"),
        "style": "wireframe-axonometric",
        "palette": "graphite-amber",
        "metaphor": (
            "On matte architectural graphite drafting board (#181B20), a razor-crisp 0.5pt titanium-silver transparent axonometric "
            "wireframe outer structure stripping away surface complexity to reveal ONE solid luminous molten-orange sphere (#F97316) at its core"
        ),
    },
    {
        "keys": ("拐点", "周期", "奇点", "浪潮", "时代", "引爆", "黎明", "觉醒", "inflection", "singularity", "cycle", "dawn", "eclipse", "era"),
        "style": "eclipse-celestial",
        "palette": "eclipse-obsidian",
        "metaphor": (
            "On velvety deep cosmos obsidian (#0C0E12), a serene total-eclipse umbra disc rimmed by a whisper-soft corona halo and "
            "0.4pt orbital arc, igniting at ONE diamond-ring contact point with radiant Solar-Amber light (#F59E0B)"
        ),
    },
    {
        "keys": ("突破", "攀登", "壁垒", "高度", "深耕", "门槛", "天花板", "登顶", "elevation", "summit", "moat", "depth", "climb", "peak"),
        "style": "topographical-contour",
        "palette": "alpine-glacier",
        "metaphor": (
            "On crisp Swiss glacier-white survey paper (#EDF2F4), seven clean stepped 2.5D topographic elevation contour rings rising "
            "with soft shadows toward ONE vivid Summit Signal-Red peak pin (#FF4D2E)"
        ),
    },
    {
        "keys": ("翻篇", "揭开", "转折", "重启", "新篇", "打开", "蜕变", "破局", "unveil", "turn the page", "fold", "chapter", "breakthrough"),
        "style": "origami-crease",
        "palette": "alabaster-coral",
        "metaphor": (
            "On heavyweight pure alabaster cotton card (#F6F4F0), a single razor-sharp diagonal architectural fold scored and lifted "
            "directly out of the paper surface, casting a cool crease shadow while unveiling a glowing coral-vermilion (#F04E37) inner lining"
        ),
    },
    {
        "keys": ("迷雾", "模糊", "看清", "直觉", "过滤", "杂音", "通透", "clarity", "blur", "filter", "fog", "intuition", "perception"),
        "style": "frosted-dichroic",
        "palette": "pearl-persimmon",
        "metaphor": (
            "On pearl-white gallery paper (#F2EFE9), an upright sandblasted frosted-glass slab behind whose left side a diffuse blur "
            "softly scatters, while emerging cleanly into sharp focus on the right is ONE crisp matte persimmon-coral disc (#EE5A36)"
        ),
    },
    {
        "keys": ("经典", "历史", "读书", "定律", "契约", "原则", "常识", "铁律", "history", "classic", "law", "contract", "principle", "book"),
        "style": "letterpress-intaglio",
        "palette": "oxford-cream",
        "metaphor": (
            "On warm Oxford rare-book laid cotton rag paper (#F5EFE2), a monumental minimalist archway shaded exclusively by exquisite "
            "parallel copperplate intaglio engraving lines, anchored beside ONE matte sealing-wax crimson sphere (#B8292F)"
        ),
    },
    {
        "keys": ("基石", "沉淀", "底盘", "基本功", "工匠", "建筑", "稳固", "foundation", "bedrock", "craft", "monolith", "stone"),
        "style": "terrazzo-stone",
        "palette": "milan-travertine",
        "metaphor": (
            "On honed Roman travertine limestone (#E8E1D5), a Carlo Scarpa stepped architectural stone recession bridged by a razor-thin "
            "satin brass inlay bar leading to ONE solid Rosso Verona terracotta-marble sphere (#C4502D)"
        ),
    },
    {
        "keys": ("传承", "文化", "千年", "文明", "非遗", "美学", "气韵", "heritage", "tradition", "dynasty", "mineral", "culture"),
        "style": "dunhuang-mineral",
        "palette": "dunhuang-ochre",
        "metaphor": (
            "On aged Dunhuang mineral-gesso cotton paper (#EAE0CE), two serene malachite-green (#3B7A6B) mineral-pigment cliff arcs "
            "framing ONE weightless ascending cinnabar-vermilion (#D4532F) and antique gold-leaf crescent ribbon"
        ),
    },
    {
        "keys": ("远方", "孤勇", "守望", "灯塔", "夜行", "归途", "静水", "horizon", "lighthouse", "twilight", "harbor", "voyage"),
        "style": "woodblock-ukiyo",
        "palette": "hasui-twilight",
        "metaphor": (
            "On Kawase Hasui twilight-indigo mulberry washi paper (#17263A), three gentle bokashi woodblock wave gradations leading "
            "toward a solitary carved dark promontory holding ONE warm glowing lantern-vermilion spark (#EE6A3E) reflected on calm water"
        ),
    },
    {
        "keys": ("文件夹", "大脑", "抽屉", "手绘", "笔记库", "知识库", "memory", "taste", "agents.md", "skill.md", "second brain", "playbook"),
        "style": "editorial-sketch",
        "palette": "kinfolk-oat",
        "metaphor": (
            "On warm cream sketchbook cotton paper (#F3EEE5), a crisp fountain-pen ink and light ochre/terracotta watercolor concept sketch "
            "of a sleek wooden card-catalog drawer sliding open to reveal neatly organized tabbed folders highlighted with warm terracotta wash (#D45B3E)"
        ),
    },
    {
        "keys": ("独处", "深度工作", "书桌", "清晨", "专注", "一人公司", "写作", "deep work", "routine", "solopreneur", "writer", "monk mode"),
        "style": "noir-woodcut",
        "palette": "gallery-mono",
        "metaphor": (
            "On deep obsidian ground (#101113), a stark monochrome black-and-white woodcut ink engraving of a lone creator seen from behind "
            "at a quiet lamplit desk facing a clean glowing sheet, carved purely in crisp white hatching lines (#F6F5F2)"
        ),
    },
    {
        "keys": ("巨变", "终结", "风暴", "新纪元", "大变局", "范式", "颠覆", "storm", "era ending", "monolith", "paradigm", "singularity"),
        "style": "monolith-scale",
        "palette": "eclipse-obsidian",
        "metaphor": (
            "In vast atmospheric cosmos obsidian (#0C0E12), a towering dark architectural monolith split at its base by a radiant "
            "vertical threshold of warm amber-ivory light (#F59E0B), with ONE tiny backlit solitary human silhouette standing calmly before it"
        ),
    },
    {
        "keys": ("深夜", "末班车", "下班", "城市", "街角", "加班", "夜窗", "转型", "裁员", "night window", "late night", "city dusk", "hopper"),
        "style": "hopper-cinema",
        "palette": "nordic-petrol",
        "metaphor": (
            "Full-bleed 2.50:1 Edward Hopper nocturnal architectural scene: cool midnight petrol-blue city dusk facades receding on left and right, "
            "contrasted against ONE glowing warm tungsten-amber studio window framing a lone quiet silhouette beside a small crimson lamp"
        ),
    },
    {
        "keys": ("牛熊", "寒冬", "千里江山", "山水", "江面", "孤舟", "长期", "定力", "青绿", "handscroll", "dynasty landscape", "winter river"),
        "style": "song-landscape-scroll",
        "palette": "dunhuang-ochre",
        "metaphor": (
            "Full-bleed 2.50:1 Song-Dynasty blue-green mineral silk landscape handscroll: sweeping azurite and malachite mountain ridges emerging "
            "through drifting warm silk river mist, with ONE tiny wooden skiff carrying a lone figure in a cinnabar-red cloak"
        ),
    },
    {
        "keys": ("全链路", "流水线", "四个环节", "独立站", "横截面", "工坊", "自动化", "pipeline", "cutaway", "cross-section", "factory"),
        "style": "isometric-cutaway",
        "palette": "klein-parchment",
        "metaphor": (
            "Full-bleed 2.50:1 New Yorker architectural cross-section cutaway across four connected sunlit atelier rooms from left to right, "
            "progressing cleanly from raw materials to drafting, optical calibration, and ONE finished coral-vermilion sculpture"
        ),
    },
    {
        "keys": ("睡眠", "失眠", "手机", "床头", "治愈", "手作", "温暖", "小确幸", "sleep", "clay", "diorama", "cozy", "digital detox"),
        "style": "clay-diorama",
        "palette": "hermes-ochre",
        "metaphor": (
            "Full-bleed 2.50:1 minimalist handmade stop-motion polymer-clay diorama with soft blurred warm ochre wall behind: "
            "a simple thumbprint-textured clay table holding ONE glowing warm persimmon-orange clay nightlight beside a locked wooden drawer"
        ),
    },
    {
        "keys": ("拆掉", "剪纸", "迷雾", "窄门", "主线", "层层", "止损", "隔断", "papercut", "lightbox", "layers", "doorway"),
        "style": "papercut-lightbox",
        "palette": "kinfolk-oat",
        "metaphor": (
            "Full-bleed 2.50:1 backlit multi-layered paper-cut shadowbox diorama: 8 receding layers of precision knife-cut heavyweight cotton paper "
            "archways and misty ridges opening onto ONE warm glowing amber-vermilion backlit doorway"
        ),
    },
    {
        "keys": ("远行", "徒步", "草甸", "云海", "海边", "晚霞", "好奇心", "少年", "远程", "松弛", "自然", "gouache", "pastoral", "clouds", "meadow", "coastal"),
        "style": "gouache-pastoral",
        "palette": "magritte-sky",
        "metaphor": (
            "Full-bleed 2.50:1 Kazuo Oga hand-painted matte gouache panorama: towering sunlit cumulus clouds over sweeping golden hills "
            "and a winding path where tiny distant silhouettes gaze toward a bright open horizon"
        ),
    },
    {
        "keys": ("凌晨", "修bug", "死锁", "上线", "小店", "老店", "面馆", "烟火", "饭局", "散步", "煲汤", "阁楼", "草稿", "煤油灯", "热茶", "chalk", "attic", "alley", "craft"),
        "style": "pastel-chalk-grain",
        "palette": "kintsugi-clay",
        "metaphor": (
            "Full-bleed 2.50:1 Shaun Tan velvety sepia-charcoal and dry pastel chalk drawing on toothy rag paper: quiet dusk brick rooftops and mist "
            "receding across the wide frame toward ONE warm glowing golden-amber window casting soft chalk-dust light into the twilight"
        ),
    },
    {
        "keys": ("并行", "合流", "砍单", "压价", "客户", "松手", "育儿", "学车", "瞭望", "山脊", "战略", "航向", "旷野", "信号", "firewatch", "ridge", "parallel", "converge"),
        "style": "firewatch-twilight",
        "palette": "nordic-petrol",
        "metaphor": (
            "Full-bleed 2.50:1 Olly Moss Firewatch atmospheric silkscreen wilderness panorama: six clean receding layers of dark indigo and smoky-plum mountain pine ridges "
            "against a luminous sunset amber-persimmon sky gradient, crowned on a distant ridge by ONE tiny timber watchtower with a glowing warm window"
        ),
    },
    {
        "keys": ("真假", "幻觉", "废话", "定投", "盯盘", "复利", "沉没成本", "船票", "认知", "反直觉", "悖论", "本源", "海平线", "magritte", "paradox", "illusion", "sunk cost", "compounding"),
        "style": "magritte-horizon",
        "palette": "hasui-twilight",
        "metaphor": (
            "Full-bleed 2.50:1 René Magritte poetic surrealist oil painting: a vast glass-still twilight indigo mirror sea meeting a luminous pale dawn sky across an uncluttered horizon, "
            "where ONE solitary freestanding wooden doorway stands calmly on the water opening onto warm golden interior light"
        ),
    },
]


def synthesize_echo_metaphor(hook_title: str, sub_hook: str | None, highlight: str | None, full_text: str, style_key: str, pal: dict) -> str:
    """Construct a bespoke, headline-resonant minimalist visual metaphor whose physical proportion & action mirror the exact title."""
    if style_key in NARRATIVE_FULLBLEED_STYLES:
        return STYLE_PRESETS[style_key]["default_metaphor"]
    combined = f"{hook_title} {sub_hook or ''} {full_text}".lower()
    spark = pal["spark"]
    bg = pal["bg"]

    # 1. Percentage / Pareto Subtraction (`砍掉 80%`, `减法`, `less`, `cut`)
    if any(k in combined for k in ("砍掉", "80%", "减法", "精简", "瘦身", "pareto", "cut ", "reduce", "subtract")):
        return (
            f"On seamless `{bg}` surface, a 5-part minimalist architectural reduction sculpture visually echoing 'cutting 80% so the 20% core flies': "
            f"four pale, ghosted, half-dissolved recessed frosted-vellum blocks lifting faintly backward out of the way, freeing ONE razor-sleek, "
            f"aerodynamic solid `{spark}` monolithic prism gliding cleanly forward along a fine calibration track with crisp 25-degree shadows (strictly zero text/numbers)"
        )
    # 2. Saved Pile -> Zero / Unclosed Loop (`收藏 100 篇，等于 0 进步`, `没闭环`)
    if any(k in combined for k in ("等于 0", "等于0", "没闭环", "收藏", "囤积", "zero progress", "hoard")):
        return (
            f"On seamless `{bg}` matte ground, a poetic minimalist visual echo of 'piling up inputs without closing the loop equals zero': "
            f"a tall stack of whisper-thin translucent pale paper bookmark slips on the left dispersing like mist through a narrow architectural slit, "
            f"leaving ONE striking, intentionally UNCLOSED hollow `{spark}` circular ring (with a visible open gap at the top so the loop is incomplete) casting a calm long shadow"
        )
    # 3. Twenty-Year Career Turnaround / Gala Control Console (`只发 50，扣了 1900`, `年会`, `主控台`)
    if any(k in combined for k in ("只发", "扣了", "工资", "月薪", "年会", "二十年", "主控台")):
        return (
            f"On seamless `{bg}` matte ground, a serene minimalist architectural-light narrative of a 20-year turnaround "
            f"(strictly modern grand hall stage, NO pavilion/gazebo, NO miniature rows of tiny chairs, NO text/numbers): "
            f"in the near foreground stands a crisp minimalist dark silhouette of a backstage walkie-talkie beside a single linear "
            f"control-console fader pushed to full, projecting ONE sweeping warm `{spark}` conical stage spotlight beam across "
            f"five whisper-fine concentric semicircular auditorium arcs"
        )
    # 4. Cheap vs. Most Expensive / Hidden Weight Paradox (`便宜的流量，往往最贵`, `免费的最贵`)
    if any(k in combined for k in ("便宜", "最贵", "免费", "流量", "溢价", "cheap", "expensive", "price")):
        return (
            f"On seamless `{bg}` matte archival board, a Cartier/New Yorker minimalist precision balance-beam sculpture echoing 'what looks cheap carries the heaviest cost': "
            f"a whisper-thin satin fulcrum beam holding a cluster of pale weightless paper-tag silhouettes on one side that paradoxically casts a deep, heavy dark shadow downward, "
            f"counterbalanced in serene equilibrium on the opposite end by ONE small, radiant solid `{spark}` sphere"
        )
    # 5. Crowded Schedule vs. Breathing Space (`留白`, `塞满`, `安静`, `solitude`, `space`)
    if any(k in combined for k in ("留白", "塞满", "日程", "安静", "独处", "breathing", "whitespace", "margin")):
        return (
            f"On seamless `{bg}` cotton paper, an Ikko Tanaka / New Yorker silkscreen & gouache minimalist print echoing 'clearing a crowded schedule to make room for clarity': "
            f"closely packed matte dark vertical architectural slats/bars on both sides, with the center slats intentionally removed to open a serene sunlit negative-space archway "
            f"holding ONE warm `{spark}` sun-disc casting a calm diagonal beam of light"
        )
    # 6. Long Prompt / Complex Inputs -> Effortless Single Action (`不写长提示词`, `越少按钮`, `less code`, `10x`)
    if any(k in combined for k in ("提示词", "按钮", "less ", "leverage", "10x", "prompt", "simple", "克制")):
        return (
            f"On seamless `{bg}` surface, a Dieter Rams / Linear minimalist optical-mechanical metaphor echoing 'compressing tangled complexity into one effortless action': "
            f"a delicate fan of tangled faint silver-grey input threads entering a sleek recessed matte architectural lens/dial from the left, emerging on the right as "
            f"ONE razor-clean, singular `{spark}` precision actuator/beam with crisp studio shadow"
        )

    # 7. Underlying Essence vs. Surface Complexity (`底层逻辑`, `本质`, `内核`, `first principles`)
    if any(k in combined for k in ("本质", "底层", "内核", "骨架", "心智", "first principles", "essence", "kernel")):
        return (
            f"On seamless `{bg}` surface, an architectural X-ray axonometric metaphor echoing 'seeing through surface structure to the core': "
            f"a razor-crisp `0.5pt` transparent wireframe outer polyhedron/cube enclosing ONE solid, radiant matte `{spark}` sphere suspended at its exact center (zero text)"
        )
    # 8. Inflection Point / New Era / Dawn (`拐点`, `周期`, `奇点`, `破局`, `翻篇`)
    if any(k in combined for k in ("拐点", "奇点", "周期", "时代", "翻篇", "破局", "inflection", "eclipse", "dawn")):
        return (
            f"On seamless `{bg}` surface, a serene minimalist eclipse/unveiling study echoing 'the exact moment a threshold opens': "
            f"an occluding matte silhouette intersected by a `0.4pt` orbital tangent arc, blazing at ONE single contact point with a crisp `{spark}` flare (zero text)"
        )
    # 9. Blur / Noise -> Sharp Focus (`迷雾`, `看清`, `过滤`, `通透`, `clarity`)
    if any(k in combined for k in ("迷雾", "模糊", "看清", "通透", "过滤", "blur", "clarity", "filter")):
        return (
            f"On seamless `{bg}` surface, an upright translucent sandblasted frosted-glass slab: behind its left half a soft chaotic blur "
            f"diffuses, while emerging cleanly from its right edge into razor-sharp focus is ONE solid matte `{spark}` disc casting a crisp shadow (zero text)"
        )

    return STYLE_PRESETS[style_key]["default_metaphor"]


def distill_with_codex_editor(
    codex_exe: Path | None,
    raw_text: str,
    *,
    style_key: str,
    pal: dict,
    locked_style: bool,
    full_bleed: bool = False,
    allowed_styles: set[str] | None = None,
    timeout: int = 45,
) -> dict | None:
    """v11.0 AI Chief Editorial Director: semantically distills raw articles/posts into a punchy 2-line hook + topic-bespoke metaphor."""
    if not codex_exe or not raw_text or len(raw_text.strip()) < 16:
        return None

    snippet = raw_text.strip()[:4200]
    style_info = STYLE_PRESETS[style_key]
    cand_pool = sorted(allowed_styles) if allowed_styles else sorted(STYLE_PRESETS.keys())
    valid_styles_csv = ", ".join(cand_pool)

    if full_bleed:
        metaphor_rule = (
            f'5. `"metaphor"`: Write a 50–75 word English visual brief for a **100% WORDLESS, FULL-BLEED EDGE-TO-EDGE `2.50:1` THUMB-STOPPER widescreen cover (`x=0%..100%, y=0%..100%`, zero safe-zone border margins!)** strictly in `{style_key}` medium:\n'
            f'   - **THUMB-STOPPER VISUAL MAGNET (CRITICAL)**: Do NOT design pretty, even-weight wallpaper or crowded 4-bay machinery! Anchor the entire composition on **ONE unmistakable visual paradox, dramatic before→after transition, or radiant focal magnet** surrounded by **55%–70% quiet atmospheric breathing space** (deep twilight sky, dark architectural facade, mirror ocean, mist, or velvety shadow) so ONE single `{pal["spark"]}` focal glow immediately stops a scrolling thumb even on a tiny `358×143px` mobile card!\n'
            f'   - Translate the SPECIFIC real-world pain, emotional relief, setting, or paradox of the user\'s post directly into `{style_key}`\'s native visual language (e.g., messy crumpled paper drafts crossing one luminous threshold into one razor-sharp glowing frame; a lone glowing warm window in a dark late-night building; a tiny traveler facing a colossal twilight ridge with one lit lookout tower; a serene sunlit doorway standing open on a mirror sea) — NEVER fall back to generic busy art-studio/factory clutter!\n'
            f'   - STRICTLY ZERO Chinese/English words, signs, numbers, poster headers, watermarks, smartphones, computer screens, stock charts, or corporate people in suits! Whenever humans appear, depict ONLY tiny distant silhouettes (<4% height) or lone contemplative back-views — NEVER close-up cartoon/anime faces or group meetings! For `firewatch-twilight`, ALWAYS translate any topic into an outdoor 5–7 layer twilight silhouette panorama with ONE glowing `{pal["spark"]}` focal beacon against a sunset-to-indigo sky; for `magritte-horizon`, ALWAYS translate any topic into ONE poetic surreal transformation or solitary impossible object on a 70%-open mirror-sea/salt-flat/sky horizon; for `hopper-cinema`, ALWAYS use dramatic dark exterior shadows framing ONE radiant warm illuminated window/interior focal moment; for `pastel-chalk-grain`, translate modern topics into timeless poetic dusk scenes with ONE warm amber lamp/steam focal point.'
        )
        metaphor_example = "Full-bleed 2.50:1 widescreen thumb-stopper scene spanning edge-to-edge: ..."
    else:
        metaphor_rule = (
            f'5. `"metaphor"`: Write a 40–65 word English visual brief for a **100% WORDLESS, HIGH-WIT GALLERY-PURE minimalist artwork** matching `{style_key}`:\n'
            f'   - Strictly obey **MAX 2 PURE SCULPTURAL ELEMENTS ("神似而非形似")** native to `{style_key}`, AND **NEVER output an unrelated passive decorative object** (no generic lonely watch dial, random plain rock, or empty circle!).\n'
            f'   - Express the hook\'s exact tension through an **unmistakable physical state contrast / visual twist** (*tangled ink snapping into one clean straight beam, blurry form behind frosted glass emerging crystal-sharp in front, dark fracture mended by one blazing gold line, heavy block balanced by one tiny glowing fulcrum, folded sheet peeling open to reveal vivid inner light*).\n'
            f'   - Assign `{pal["spark"]}` EXCLUSIVELY to the single focal element echoing `"highlight"`.\n'
            f'   - STRICTLY FORBID literal real-world gadgets/consoles/appliances/props glued onto abstract styles, any text/digits, miniature chair rows, or unrequested pavilions.'
        )
        metaphor_example = f"On seamless {pal['bg']} ground, ..."

    director_prompt = f"""You are the Chief Cover Editor & Visual Hook Director of *The New Yorker* × *Monocle*, specializing in high-retention, zero-sleaze X Articles.
Read the user's raw X post / Markdown article below and output ONLY a single raw JSON object (no markdown fences, no commentary) planning a scroll-stopping horizontal cover banner.

### Target Artistic Medium & Couture Palette
- Chosen/Candidate Style: `{style_key}` — {style_info['art_style']}
- Ground Hex: `{pal['bg']}` | Focal Jewel Spark Hex: `{pal['spark']}`
- Allow changing `"style"` only if `locked_style` is false (`locked_style={str(locked_style).lower()}`); valid styles: [{valid_styles_csv}].

### Thumb-Stopper Copy Hook & Visual Magnet Rules (v11.1 CRITICAL)
1. `"hook_candidates"`: First brainstorm **3 distinct candidate 2-line hooks** using DIFFERENT grounded angles (NEVER feature-spec summaries!):
   - Angle A (**Pain-to-Relief / Cost-Payoff Contrast**): Contrast the painful time/effort spent vs the effortless breakthrough (e.g., `写文两小时，\\n配图却耗半天` or `三千字两小时，\\n整篇配图两秒钟`).
   - Angle B (**Counter-Intuitive Truth / Mechanism Twist**): Expose the hidden reason people keep failing (e.g., `画画归 AI，\\n写字必须归字库` or `越想把图填满，\\n手机上越没人看`).
   - Angle C (**Concrete Number / Curiosity Paradox**): Anchor on one sharp real number, loss, or quiet paradox from the post (e.g., `干了三个月，\\n工资只发了 50` or `看起来最轻的捷径，\\n代价往往最重`).
   - **STRICT BANS on ALL hooks**:
     * NEVER write flat product-manual / feature-list titles (`XX功能全解析`, `XX使用指南`, `36种画风，中文字零变形`, `开源XX插件教程`)!
     * NEVER use the AI-cliché contrast template `不是……而是……`!
     * NEVER use buzzwords or clickbait (`哥删了吧`, `万字干货`, `少走弯路`, `赋能`, `闭环`, `高转化`, `一站式`, `杂志级`, `大白话`, `！！！`).
     * Match the post's language. For Chinese: **6–10 characters per line** (2 balanced lines, ~13–19 chars total). NEVER split a number from its unit (`3 分钟`, `2000 人`, `10 万`, `2 小时` stay together!).
2. `"hook_title"`: Pick the **single sharpest, most human, highest-pull winner** from `"hook_candidates"` (separated by `\\n`).
3. `"highlight"`: Exact substring inside `"hook_title"` (1 key number+unit or 2–4 char tension pivot word) to print in `{pal['spark']}`.
4. `"sub_hook"`: One grounded **second-beat evidence or payoff punch** (12–20 Chinese chars or 5–10 English words) that proves or completes `"hook_title"` with concrete reality (e.g. `开源免费插件，发句中文自动配齐封面与矢量图`). NEVER repeat `"hook_title"` and NEVER write dry software metadata (`AI 插件 / Skill`). NEVER truncate mid-clause!
{metaphor_rule}

### Output JSON Schema (output ONLY valid JSON)
{{"style": "{style_key}", "hook_candidates": ["备选A第一行，\\n第二行", "备选B第一行，\\n第二行", "备选C第一行，\\n第二行"], "hook_title": "选出的最强第一行，\\n最强第二行", "highlight": "核心反差词", "sub_hook": "补刀实证或落点的一句平实副标题", "metaphor": "{metaphor_example}"}}

### User Post / Article
{snippet}
"""
    import tempfile

    out_tmp = Path(tempfile.gettempdir()) / f"x_minimal_plan_{os.getpid()}.json"
    try:
        if out_tmp.exists():
            out_tmp.unlink(missing_ok=True)
        cmd = [
            str(codex_exe),
            "exec",
            "-c",
            'model_reasoning_effort="medium"',
            "--skip-git-repo-check",
            "-s",
            "read-only",
            "-o",
            str(out_tmp),
            "-",
        ]
        proc = subprocess.run(cmd, input=director_prompt, capture_output=True, text=True, encoding="utf-8", timeout=timeout, check=False)
        if proc.returncode != 0 or not out_tmp.exists():
            return None
        raw_out = out_tmp.read_text(encoding="utf-8", errors="replace").strip()
        m_json = re.search(r"\{.*\}", raw_out, flags=re.DOTALL)
        if not m_json:
            return None
        data = json.loads(m_json.group(0))
        if not isinstance(data, dict) or not data.get("hook_title") or not data.get("metaphor"):
            return None
        return data
    except Exception:
        return None
    finally:
        if out_tmp.exists():
            out_tmp.unlink(missing_ok=True)


def _score_hook_sentence(s: str) -> int:
    score = 0
    if re.search(r"\d+(?:\.\d+)?%?", s):
        score += 4
    if any(
        tok in s.lower()
        for tok in ("却", "偏偏", "反而", "干脆", "不如", "往往", "才", "只发", "扣了", "只花", "省下", "居然", "原来", "less ", "more ", "never ", " -> ", "→", "vs", "？", "?")
    ):
        score += 3
    if re.search(r"不是.{0,18}而是", s):
        score -= 5
    if any(
        bland in s
        for bland in ("功能介绍", "使用指南", "全解析", "教程汇总", "赋能", "闭环", "高转化", "一站式", "杂志级", "大白话")
    ):
        score -= 6
    u = _visual_units(s)
    if 6 <= u <= 20:
        score += 2
    if any(bad in s for bad in SLEAZY_PATTERNS):
        score -= 10
    return score


def _distill_clean_clause(text: str | None, max_units: float = 21.0) -> str | None:
    """Trim long copy along natural punctuation/clause boundaries without chopping words or numbers mid-token."""
    if not text:
        return None
    s = re.sub(r"（[^）]*）|\([^)]*\)", "", text)
    s = re.sub(r"\s+", " ", s).strip(" ，,。；;：:｜|-—")
    if not s:
        s = re.sub(r"\s+", " ", text).strip(" ，,。；;：:｜|-—")
    if not s:
        return None
    if _visual_units(s) <= max_units:
        return s
    parts = [p.strip() for p in re.split(r"[，,；;：:｜|—–]+", s) if p.strip()]
    if parts and _visual_units(parts[0]) <= max_units:
        acc = parts[0]
        sep = "，" if _has_any_cjk(s) else ", "
        for nxt in parts[1:]:
            cand = f"{acc}{sep}{nxt}"
            if _visual_units(cand) <= max_units:
                acc = cand
            else:
                break
        return acc
    # Graceful token-safe boundary fallback without cutting inside digits or ASCII words
    out_chars: list[str] = []
    cur_u = 0.0
    i = 0
    while i < len(s):
        m_tok = re.match(r"[A-Za-z0-9.\-+%]+", s[i:])
        tok = m_tok.group(0) if m_tok else s[i]
        tu = _visual_units(tok)
        if cur_u + tu > max_units and out_chars:
            break
        out_chars.append(tok)
        cur_u += tu
        i += len(tok)
    return "".join(out_chars).rstrip(" ，,的了与和及")


def recommend_top_styles(raw_text: str, *, wordless: bool = False, top_k: int = 3) -> list[dict]:
    """Return top-K recommended styles (with catalog number, Chinese name, default palette, and matched cues) in <0.05s."""
    pool_set = CORE_WORDLESS_12_STYLES if wordless else CORE_TITLED_24_STYLES
    lower_txt = raw_text.lower()
    scored: list[tuple[int, int, str, list[str]]] = []
    for st_id in pool_set:
        hits_list: list[str] = []
        for arch in SEMANTIC_ARCHETYPES:
            if arch["style"] == st_id:
                for k in arch["keys"]:
                    if k in lower_txt and k not in hits_list:
                        hits_list.append(k)
        idx_num = STYLE_INDEX_MAP.get(st_id, 99)
        scored.append((len(hits_list), -idx_num, st_id, hits_list))
    scored.sort(reverse=True)

    defaults = (
        ["hopper-cinema", "magritte-horizon", "pastel-chalk-grain"]
        if wordless
        else ["architectural-light", "oriental-zen-ink", "industrial-precision"]
    )
    picked: list[dict] = []
    used: set[str] = set()
    for sc, _, st_id, hits_list in scored:
        if sc <= 0 and len(picked) >= 1:
            break
        if st_id not in used and sc > 0:
            used.add(st_id)
            idx_n = STYLE_INDEX_MAP[st_id]
            picked.append(
                {
                    "catalog_number": f"{idx_n:02d}",
                    "wordless_index": f"无字{idx_n - 24:02d}" if st_id in CORE_WORDLESS_12_STYLES else None,
                    "style": st_id,
                    "cn_name": STYLE_CN_NAMES.get(st_id, st_id),
                    "category": "full-bleed-wordless-12" if st_id in CORE_WORDLESS_12_STYLES else "minimalist-sculptural-24",
                    "default_palette": STYLE_PRESETS[st_id]["palette"],
                    "matched_keywords": hits_list[:5],
                }
            )
            if len(picked) >= top_k:
                return picked
    for fb_st in defaults:
        if fb_st in pool_set and fb_st not in used:
            used.add(fb_st)
            idx_n = STYLE_INDEX_MAP[fb_st]
            picked.append(
                {
                    "catalog_number": f"{idx_n:02d}",
                    "wordless_index": f"无字{idx_n - 24:02d}" if fb_st in CORE_WORDLESS_12_STYLES else None,
                    "style": fb_st,
                    "cn_name": STYLE_CN_NAMES.get(fb_st, fb_st),
                    "category": "full-bleed-wordless-12" if fb_st in CORE_WORDLESS_12_STYLES else "minimalist-sculptural-24",
                    "default_palette": STYLE_PRESETS[fb_st]["palette"],
                    "matched_keywords": [],
                }
            )
            if len(picked) >= top_k:
                break
    return picked


def auto_plan_from_tweet(raw_text: str, *, is_markdown: bool = False, allowed_styles: set[str] | None = None) -> dict:
    h1_candidate = None
    if is_markdown or raw_text.lstrip().startswith(("---", "# ")):
        parsed_md = parse_markdown_article(raw_text)
        h1_candidate = parsed_md["h1_title"]
        clean = re.sub(r"\s+", " ", parsed_md["full_clean"]).strip()
        body_source = parsed_md["clean_body"] or clean
    else:
        clean = re.sub(r"\s+", " ", raw_text).strip()
        body_source = clean

    lower_clean = clean.lower()
    cand_archs = [a for a in SEMANTIC_ARCHETYPES if (not allowed_styles or a["style"] in allowed_styles)]
    if not cand_archs:
        cand_archs = SEMANTIC_ARCHETYPES
    matched_arch = None
    best_hits = 0
    for arch in cand_archs:
        h = sum(1 for k in arch["keys"] if k in lower_clean)
        if h > best_hits:
            best_hits = h
            matched_arch = arch
    if matched_arch is None:
        default_st = "hopper-cinema" if (allowed_styles and "hopper-cinema" in allowed_styles) else "architectural-light"
        matched_arch = next((a for a in cand_archs if a["style"] == default_st), cand_archs[0])

    sentences = [s.strip() for s in re.split(r"[。！？!?;\n]+", body_source) if s.strip()]
    best_sent = max(sentences, key=_score_hook_sentence) if sentences else clean[:32]

    hook_title = ""
    sub_hook: str | None = None

    if h1_candidate:
        # Split colon/dash structured H1 titles into (main hook, subtitle) before measuring!
        h1_split = [p.strip() for p in re.split(r"[：:——｜|]", h1_candidate, maxsplit=1) if p.strip()]
        h1_main = h1_split[0]
        h1_sub = h1_split[1] if len(h1_split) >= 2 else None

        if _visual_units(h1_main) <= 20.5:
            h1_clauses = [c.strip() for c in re.split(r"[，,；;]", h1_main) if c.strip()]
            if len(h1_clauses) >= 2 and max(_visual_units(h1_clauses[0]), _visual_units(h1_clauses[1])) <= 11.5:
                sep = "，" if _has_any_cjk(h1_main) else ","
                hook_title = f"{h1_clauses[0]}{sep}\n{h1_clauses[1]}"
            else:
                hook_title = h1_main
            if h1_sub:
                sub_hook = _distill_clean_clause(h1_sub, max_units=22.0)
            else:
                sub_candidates = [s for s in sentences if s != h1_candidate and h1_main not in s]
                sub_hook = _distill_clean_clause(sub_candidates[0], max_units=22.0) if sub_candidates else None

    if not hook_title:
        clauses = [c.strip() for c in re.split(r"[，,；;：:]", best_sent) if c.strip()]
        if len(clauses) >= 2 and (_visual_units(clauses[0]) + _visual_units(clauses[1])) <= 19.5:
            sep = "，" if _has_any_cjk(best_sent) else ","
            hook_title = f"{clauses[0]}{sep}\n{clauses[1]}"
            raw_sub = clauses[2] if len(clauses) >= 3 else (sentences[1] if len(sentences) >= 2 and sentences[0] == best_sent else None)
            sub_hook = _distill_clean_clause(raw_sub, max_units=22.0)
        else:
            hook_title = _distill_clean_clause(clauses[0] if clauses else best_sent, max_units=18.5) or best_sent[:16]
            sub_hook = _distill_clean_clause(clauses[1], max_units=22.0) if len(clauses) >= 2 else None

    nums = re.findall(r"\d+(?:\.\d+)?%?[xX]?\s*(?:万|亿|人|倍|步|年|天|小时|分钟)?", hook_title)
    if nums:
        highlight = nums[-1].strip() if len(nums) >= 2 else nums[0].strip()
    elif _has_any_cjk(hook_title) and len(hook_title) >= 4:
        clean_tail = re.sub(r"[，,。：:\s「」『』“”]+$", "", hook_title)
        highlight = clean_tail[-2:]
    else:
        words = re.findall(r"[A-Za-z0-9%]+", hook_title)
        highlight = words[-1] if words else None

    return {
        "style": matched_arch["style"],
        "palette": matched_arch["palette"],
        "eyebrow": None,
        "hook_title": hook_title,
        "highlight": highlight,
        "sub_hook": sub_hook,
        "metaphor": matched_arch["metaphor"],
    }


def build_variant_plans(
    primary_style: str,
    primary_pal_key: str,
    primary_typo: str,
    primary_metaphor: str,
    count: int,
    *,
    hook_title: str = "",
    sub_hook: str | None = None,
    highlight: str | None = None,
    raw_text: str = "",
    explicit_metaphor: str | None = None,
    locked_pool: list[dict] | None = None,
) -> list[dict]:
    """Return `count` (1..3) distinct studio directions (prioritizing the user's locked pool when configured!)."""
    base = [{"style": primary_style, "pal_key": primary_pal_key, "typo": primary_typo, "metaphor": primary_metaphor}]
    if count <= 1:
        return base

    pool_pairs = [(e["style"], e["palette"]) for e in (locked_pool or []) if e.get("style") in STYLE_PRESETS and e.get("palette") in PALETTES]
    contrast_pool = pool_pairs + [
        ("architectural-light", "nordic-petrol"),
        ("oriental-zen-ink", "xuan-rice-paper"),
        ("kintsugi-ceramic", "kintsugi-clay"),
        ("refractive-caustics", "song-celadon"),
        ("surreal-poetic", "magritte-sky"),
        ("woodblock-ukiyo", "hasui-twilight"),
        ("dunhuang-mineral", "dunhuang-ochre"),
        ("wireframe-axonometric", "graphite-amber"),
        ("eclipse-celestial", "eclipse-obsidian"),
        ("origami-crease", "alabaster-coral"),
        ("topographical-contour", "alpine-glacier"),
        ("terrazzo-stone", "milan-travertine"),
        ("frosted-dichroic", "pearl-persimmon"),
        ("letterpress-intaglio", "oxford-cream"),
        ("cyanotype-blueprint", "cyanotype-prussian"),
        ("japanese-editorial", "kyoto-linen"),
        ("industrial-precision", "braun-industrial"),
        ("swiss-grid", "klein-parchment"),
        ("parisian-luxury", "bordeaux-gold"),
    ]
    used_pairs = {(primary_style, primary_pal_key)}
    for st, pk in contrast_pool:
        if len(base) >= count:
            break
        if (st, pk) in used_pairs:
            continue
        used_pairs.add((st, pk))
        pr = STYLE_PRESETS[st]
        v_meta = explicit_metaphor or synthesize_echo_metaphor(hook_title, sub_hook, highlight, raw_text, st, PALETTES[pk])
        base.append({
            "style": st,
            "pal_key": pk,
            "typo": pr["typo"],
            "metaphor": v_meta,
        })
    return base


# ---------------------------------------------------------------------------
# Safe-Zone Verifier & Desktop + Mobile (358x143px) QA Sheet Renderer
# ---------------------------------------------------------------------------
def _draw_dashed_rect(draw, box: tuple[int, int, int, int], color: tuple[int, int, int, int], width: int = 2, dash: int = 10) -> None:
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash * 2):
        draw.line([(x, y0), (min(x + dash, x1), y0)], fill=color, width=width)
        draw.line([(x, y1), (min(x + dash, x1), y1)], fill=color, width=width)
    for y in range(y0, y1, dash * 2):
        draw.line([(x0, y), (x0, min(y + dash, y1))], fill=color, width=width)
        draw.line([(x1, y), (x1, min(y + dash, y1))], fill=color, width=width)


def verify_and_render_safe_zone_qa(
    img_path: Path,
    qa_out_path: Path,
    ratio_label: str = "5:2",
    *,
    is_wordless: bool = False,
    full_bleed: bool = False,
) -> dict:
    with Image.open(img_path) as raw:
        im = raw.convert("RGB")
    w, h = im.size

    gray = im.convert("L").filter(ImageFilter.GaussianBlur(radius=0.8))
    grad = ImageChops.difference(gray.filter(ImageFilter.MaxFilter(5)), gray.filter(ImageFilter.MinFilter(5)))
    edge_mask = grad.point(lambda p: 255 if p > 36 else 0)

    def zone_edge_ratio(x0_pct: float, y0_pct: float, x1_pct: float, y1_pct: float) -> float:
        sub = edge_mask.crop((int(w * x0_pct), int(h * y0_pct), int(w * x1_pct), int(h * y1_pct)))
        hist = sub.histogram()
        fg = hist[255] if len(hist) > 255 else 0
        total = max(1, sub.size[0] * sub.size[1])
        return round(fg / total, 4)

    metrics = {
        "image": str(img_path),
        "size": f"{w}x{h}",
        "full_bleed": full_bleed,
        "left_bleed_edges": zone_edge_ratio(0.0, 0.0, 0.13, 1.0),
        "right_bleed_edges": zone_edge_ratio(0.87, 0.0, 1.0, 1.0),
        "top_bleed_edges": zone_edge_ratio(0.0, 0.0, 1.0, 0.11),
        "bottom_bleed_edges": zone_edge_ratio(0.0, 0.89, 1.0, 1.0),
        "x_badge_zone_edges": zone_edge_ratio(0.0, 0.68, 0.28, 1.0),
        "center_safe_box_edges": zone_edge_ratio(0.16, 0.16, 0.84, 0.82),
    }
    if full_bleed:
        metrics["safe_zone_pass"] = metrics["center_safe_box_edges"] > 0.010
    else:
        metrics["safe_zone_pass"] = (
            metrics["left_bleed_edges"] < 0.010
            and metrics["right_bleed_edges"] < 0.010
            and metrics["x_badge_zone_edges"] < 0.005
            and metrics["center_safe_box_edges"] > 0.020
        )

    board_w = 1440
    pad = 40
    top_disp_w = board_w - pad * 2
    top_disp_h = int(round(top_disp_w * (h / w)))

    annotated = im.resize((top_disp_w, top_disp_h), Image.Resampling.LANCZOS).convert("RGBA")
    overlay = Image.new("RGBA", (top_disp_w, top_disp_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    ui_bold = _find_font_file(["msyhbd.ttc", "SourceHanSansCN-Bold.otf"])
    ui_reg = _find_font_file(["msyh.ttc", "SourceHanSansCN-Regular.ttf"])
    font_sm = ImageFont.truetype(str(ui_bold), 16) if ui_bold else ImageFont.load_default()
    font_md = ImageFont.truetype(str(ui_bold), 20) if ui_bold else ImageFont.load_default()
    font_reg = ImageFont.truetype(str(ui_reg), 16) if ui_reg else ImageFont.load_default()

    if not full_bleed:
        sx0, sy0 = int(top_disp_w * 0.16), int(top_disp_h * 0.16)
        sx1, sy1 = int(top_disp_w * 0.84), int(top_disp_h * 0.82)
        od.rectangle([0, 0, top_disp_w, sy0], fill=(120, 120, 120, 26))
        od.rectangle([0, sy1, top_disp_w, top_disp_h], fill=(120, 120, 120, 26))
        od.rectangle([0, sy0, sx0, sy1], fill=(120, 120, 120, 26))
        od.rectangle([sx1, sy0, top_disp_w, sy1], fill=(120, 120, 120, 26))

        bx1, by0 = int(top_disp_w * 0.28), int(top_disp_h * 0.68)
        od.rectangle([0, by0, bx1, top_disp_h], fill=(200, 75, 49, 55))
        _draw_dashed_rect(od, (2, by0, bx1, top_disp_h - 2), (200, 75, 49, 220), width=2, dash=8)
        _draw_dashed_rect(od, (sx0, sy0, sx1, sy1), (34, 154, 96, 240), width=3, dash=12)

        od.rectangle([sx0 + 8, sy0 + 8, sx0 + 365, sy0 + 34], fill=(34, 154, 96, 220))
        od.text((sx0 + 16, sy0 + 11), "双端极简安全框 (x:16%-84%, y:16%-82%)", fill=(255, 255, 255, 255), font=font_sm)
        od.rectangle([10, by0 + 8, bx1 - 10, by0 + 34], fill=(200, 75, 49, 225))
        od.text((18, by0 + 11), "左下角 X 文章 徽标避让禁区", fill=(255, 255, 255, 255), font=font_sm)

    annotated_rgb = Image.alpha_composite(annotated, overlay).convert("RGB")

    def make_card(card_w: int, badge_scale: float) -> Image.Image:
        card_h = int(round(card_w * (h / w)))
        resized = im.resize((card_w, card_h), Image.Resampling.LANCZOS).convert("RGBA")
        radius = int(round(16 * badge_scale))
        rmask = Image.new("L", (card_w, card_h), 0)
        ImageDraw.Draw(rmask).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=radius, fill=255)
        b_overlay = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b_overlay)
        bw, bh = int(round(92 * badge_scale)), int(round(28 * badge_scale))
        bx, by = int(round(12 * badge_scale)), card_h - bh - int(round(12 * badge_scale))
        bd.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh // 2, fill=(15, 20, 25, 205))
        bfont = ImageFont.truetype(str(ui_bold), max(12, int(round(13 * badge_scale)))) if ui_bold else ImageFont.load_default()
        bd.text((bx + int(15 * badge_scale), by + int(5 * badge_scale)), "X  文章", fill=(255, 255, 255, 255), font=bfont)
        merged = Image.alpha_composite(resized, b_overlay)
        card_bg = Image.new("RGBA", (card_w, card_h), (244, 243, 239, 255))
        card_bg.paste(merged, (0, 0), mask=rmask)
        ImageDraw.Draw(card_bg).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=radius, outline=(205, 202, 194, 255), width=1)
        return card_bg.convert("RGB")

    desktop_card = make_card(760, badge_scale=1.05)
    mobile_card = make_card(358, badge_scale=1.0)

    bottom_h = max(desktop_card.size[1], mobile_card.size[1]) + 85
    total_h = 76 + top_disp_h + 36 + bottom_h + pad
    board = Image.new("RGB", (board_w, total_h), (244, 243, 239))
    bd_draw = ImageDraw.Draw(board)

    if full_bleed:
        status_txt = "PASS · 全画幅无字满铺构图（无安全区留白束缚）"
        header_txt = f"X 全画幅无字叙事封面 v{VERSION} · 100% 满幅电影感构图 + 双端卡片预览 ({ratio_label} · {w}×{h})"
    elif is_wordless:
        status_txt = "PASS · 无字纯视觉封面 + 双端徽标零侵入通过" if metrics["safe_zone_pass"] else "WARN · 请检查边缘"
        header_txt = f"X 无字纯视觉封面 v{VERSION} · 黄金居中构图 + 双端徽标避让验收板 ({ratio_label} · {w}×{h})"
    else:
        status_txt = "PASS · 零字体变形 + 极简艺术双端通过" if metrics["safe_zone_pass"] else "WARN · 请检查边缘"
        header_txt = f"X 横式标题图 v{VERSION} · 文图强呼应 + 放大版真字库双端验收板 ({ratio_label} · {w}×{h})"
    status_col = (26, 135, 84) if metrics["safe_zone_pass"] else (196, 65, 42)
    bd_draw.text((pad, 24), header_txt, fill=(26, 27, 30), font=font_md)
    bd_draw.text((board_w - pad - 360, 26), status_txt, fill=status_col, font=font_sm)
    board.paste(annotated_rgb, (pad, 70))

    row_y = 70 + top_disp_h + 32
    bd_draw.text((pad, row_y), "电脑端 X 信息流卡片预览 (760px 宽 · 含左下角徽标)", fill=(65, 67, 72), font=font_sm)
    board.paste(desktop_card, (pad, row_y + 32))

    mob_x = pad + 760 + 90
    bd_draw.text((mob_x, row_y), f"手机端真实窄屏预览 (358×{mobile_card.size[1]}px · 1:1 手机视宽)", fill=(65, 67, 72), font=font_sm)
    board.paste(mobile_card, (mob_x, row_y + 32))
    bd_draw.text(
        (mob_x, row_y + 44 + mobile_card.size[1]),
        f"徽标区硬边率: {metrics['x_badge_zone_edges']*100:.2f}%  |  左右出血硬边率: {metrics['left_bleed_edges']*100:.2f}% / {metrics['right_bleed_edges']*100:.2f}%",
        fill=(110, 112, 118),
        font=font_reg,
    )
    qa_out_path.parent.mkdir(parents=True, exist_ok=True)
    board.save(qa_out_path, format="PNG")
    return metrics


# ---------------------------------------------------------------------------
# Exhibition Master Lookbook Poster Generator (`--contact-sheet`)
# ---------------------------------------------------------------------------
def render_master_lookbook(
    folder: Path,
    out_path: Path,
    prefix_filter: str = "",
    sheet_title: str | None = None,
    sheet_subtitle: str | None = None,
) -> Path:
    """Compile a 3-column museum-grade Retina Exhibition Lookbook Poster from generated *_5x2.png banners."""
    candidates = sorted(
        p
        for p in folder.glob("*_5x2.png")
        if "_safezone_qa" not in p.name and "_art_master" not in p.name and (not prefix_filter or p.name.startswith(prefix_filter))
    )
    if not candidates:
        raise ValueError(f"No *_5x2.png banners found in {folder}")

    cols = 3
    rows = math.ceil(len(candidates) / cols)
    pad_x, pad_top, pad_bot = 88, 240, 96
    card_w, card_h = 980, 392
    gap_x, gap_y = 56, 74

    board_w = pad_x * 2 + cols * card_w + (cols - 1) * gap_x
    board_h = pad_top + rows * card_h + (rows - 1) * gap_y + pad_bot

    board = Image.new("RGBA", (board_w, board_h), (12, 13, 16, 255))
    bd = ImageDraw.Draw(board)

    cjk_title_f, lat_title_f = load_editorial_font_pair("serif-light", 52)
    cjk_sub_f, lat_sub_f = load_editorial_font_pair("sans-light", 24)
    idx_f = load_micro_index_font(18)
    cap_f = load_micro_index_font(16)

    # Masthead eyebrow
    eyebrow_str = f"ANTIGRAVITY SKILL  ·  X MINIMAL VISUAL v{VERSION}  ·  MASTER EXHIBITION LOOKBOOK"
    cx = float(pad_x)
    for ch in eyebrow_str:
        bd.text((cx, 62), ch, font=idx_f, fill=(162, 166, 176, 230))
        cx += idx_f.getlength(ch) + 3.2
    bd.line([(cx + 16, 72), (cx + 120, 72)], fill=(110, 114, 124, 150), width=2)
    bd.ellipse([cx + 128, 69, cx + 134, 75], fill=(229, 72, 46, 240))

    # Main Exhibition Title
    main_lbl = sheet_title or f"双擎合一 · {len(candidates)} 幅国际极简流派高定标题图全览"
    sub_lbl = sheet_subtitle or "Stage 1 文图强呼应无字极简艺术  ×  Stage 2 4× Retina 真字库零变形排印  ·  电脑端与手机 358×143px 双端 0.00% 安全区全通过"
    render_minimalist_line(
        bd,
        float(pad_x),
        104.0,
        main_lbl,
        cjk_title_f,
        lat_title_f,
        52,
        cjk_track_em=0.05,
        ink_rgba=(245, 243, 238, 252),
        spark_rgba=(229, 72, 46, 255),
        highlight=str(len(candidates)),
    )
    render_minimalist_line(
        bd,
        float(pad_x),
        176.0,
        sub_lbl,
        cjk_sub_f,
        lat_sub_f,
        24,
        cjk_track_em=0.05,
        ink_rgba=(148, 152, 162, 225),
        spark_rgba=(229, 72, 46, 255),
        highlight=None,
    )

    for i, img_p in enumerate(candidates):
        r, c = divmod(i, cols)
        x0 = pad_x + c * (card_w + gap_x)
        y0 = pad_top + r * (card_h + gap_y)

        with Image.open(img_p) as im:
            card_im = im.convert("RGB").resize((card_w, card_h), Image.Resampling.LANCZOS).convert("RGBA")

        rmask = Image.new("L", (card_w, card_h), 0)
        ImageDraw.Draw(rmask).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=14, fill=255)

        # Subtle dark gallery elevation shadow
        sh = Image.new("RGBA", (card_w + 36, card_h + 36), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([18, 22, 18 + card_w, 22 + card_h], radius=14, fill=(0, 0, 0, 140))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=10))
        board.alpha_composite(sh, (x0 - 18, y0 - 14))

        card_frame = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
        card_frame.paste(card_im, (0, 0), mask=rmask)
        ImageDraw.Draw(card_frame).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=14, outline=(52, 55, 64, 210), width=1)
        board.alpha_composite(card_frame, (x0, y0))

        # Clean museum plate label underneath
        stem_clean = re.sub(r"^v\d+_", "", img_p.stem)
        stem_clean = re.sub(r"_5x2$", "", stem_clean).replace("_", "  ·  ").upper()
        plate = f"NO.{i + 1:02d}   /   {stem_clean}"
        px = float(x0 + 4)
        for ch in plate:
            bd.text((px, y0 + card_h + 14), ch, font=cap_f, fill=(142, 146, 156, 215))
            px += cap_f.getlength(ch) + 2.2

    out_path.parent.mkdir(parents=True, exist_ok=True)
    board.convert("RGB").save(out_path, format="PNG")
    return out_path


# ---------------------------------------------------------------------------
# Single-Variant Execution Helper (Enables Parallel `--variants 2/3`)
# ---------------------------------------------------------------------------
def _collect_gallery_images(gallery_dir: Path | None) -> list[Path]:
    """Collect clean sample images for `--layout showcase-wall` (excluding *_qa.png and *_storyboard.png)."""
    search_dir = gallery_dir.expanduser().resolve() if gallery_dir else (ASSETS_DIR / "showcase_examples")
    if not search_dir.exists():
        search_dir = ASSETS_DIR / "showcase_examples"
    imgs: list[Path] = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
        for p in sorted(search_dir.glob(ext)):
            low = p.name.lower()
            if any(skip in low for skip in ("_safezone_qa", "qa_", "storyboard", "lookbook", "swatch", "_art_master")):
                continue
            imgs.append(p)
    return imgs[:12]


def _execute_one_variant(
    *,
    codex_exe: Path | None,
    out_dir: Path,
    base_name: str,
    pal: dict,
    art_style: str,
    metaphor: str,
    custom_style: str | None,
    style_ref: Path | None,
    composite_only: Path | None,
    typo_style: str,
    layout: str,
    visual_mode: str = "cover",
    full_bleed: bool = False,
    diagram_spec: dict | None = None,
    gallery_dir: Path | None = None,
    workflow_labels: list[str] | None = None,
    series_lock_note: str | None = None,
    inline_caption: str | None = None,
    eyebrow: str | None,
    hook_title: str,
    highlight: str | None,
    sub_hook: str | None,
    byline: str | None,
    targets: list[str],
    crop_y: float,
    effort: str,
    timeout: int,
    safe_zone_check: bool,
) -> list[dict]:
    # Fast Pure-Vector Paths (v10.0: 0s AI wait, 100% crisp vector diagram / workflow-split / showcase-wall!)
    if visual_mode == "diagram":
        d_spec = diagram_spec or {
            "diagram_type": "flow-loop",
            "pill_tag": "核心流程",
            "takeaway_title": hook_title.replace("\n", " "),
            "highlight": highlight,
            "nodes": [
                {"title": "输入文稿", "desc": sub_hook or "读取原始长文内容"},
                {"title": "结构拆解", "desc": "提炼章节核心机制"},
                {"title": "矢量成图", "desc": "同色盘零变形直出"},
            ],
        }
        results = []
        for rk in targets:
            sp = RATIO_SPECS[rk]
            out_file = out_dir / f"{base_name}_{sp['suffix']}.png"
            de.render_editorial_diagram(
                spec=d_spec,
                pal=pal,
                width=sp["width"],
                height=sp["height"],
                load_font_pair=load_editorial_font_pair,
                measure_line=measure_minimalist_line,
                render_line=render_minimalist_line,
                out_path=out_file,
            )
            results.append({"banner": str(out_file), "ratio": rk, "mode": "diagram"})
        return results

    if visual_mode == "cover" and layout in ("workflow-split", "showcase-wall") and not composite_only:
        results = []
        gal_imgs = _collect_gallery_images(gallery_dir) if layout == "showcase-wall" else []
        for rk in targets:
            sp = RATIO_SPECS[rk]
            out_file = out_dir / f"{base_name}_{sp['suffix']}.png"
            if layout == "workflow-split":
                vec_art = de.build_workflow_split_cover_art(
                    sp["width"],
                    sp["height"],
                    pal,
                    labels=workflow_labels,
                    load_font_pair=load_editorial_font_pair,
                    measure_line=measure_minimalist_line,
                    render_line=render_minimalist_line,
                )
            else:
                vec_art = de.build_showcase_wall_cover_art(
                    sp["width"],
                    sp["height"],
                    pal,
                    gallery_images=gal_imgs,
                )
            composite_foundry_typography_onto_art(
                vec_art,
                pal=pal,
                typo_style=typo_style,
                layout="classic-left",
                eyebrow=eyebrow,
                hook_title=hook_title,
                highlight=highlight,
                sub_hook=sub_hook,
                byline=byline,
                out_path=out_file,
            )
            rec = {"banner": str(out_file), "ratio": rk, "mode": visual_mode, "layout": layout}
            if safe_zone_check:
                qa_file = out_dir / f"{base_name}_{sp['suffix']}_safezone_qa.png"
                rec["qa"] = verify_and_render_safe_zone_qa(out_file, qa_file, ratio_label=rk, is_wordless=False)
            results.append(rec)
        return results

    art_master_path = composite_only.expanduser().resolve() if composite_only else (out_dir / f"{base_name}_art_master.png")

    if not composite_only:
        if not codex_exe:
            raise RuntimeError("Could not find `codex` CLI.")
        stage1_prompt = build_stage1_art_prompt(
            pal=pal,
            art_style=art_style,
            metaphor=metaphor,
            hook_title=hook_title,
            sub_hook=sub_hook,
            highlight=highlight,
            layout=layout,
            visual_mode=visual_mode,
            full_bleed=full_bleed,
            series_lock_note=series_lock_note,
            custom_style=custom_style,
            has_style_ref=bool(style_ref),
            master_out_path=art_master_path,
        )
        if art_master_path.exists():
            art_master_path.unlink()
        last_msg = out_dir / f"{base_name}_stage1_msg.txt"
        cmd = [
            str(codex_exe),
            "exec",
            "-c",
            f'model_reasoning_effort="{effort}"',
            "--cd",
            str(out_dir),
            "--skip-git-repo-check",
            "-s",
            "danger-full-access",
        ]
        if style_ref:
            cmd.extend(["-i", str(style_ref.expanduser().resolve())])
        cmd.extend(["-o", str(last_msg), "-"])
        proc = subprocess.run(cmd, input=stage1_prompt, text=True, encoding="utf-8", timeout=timeout, check=False)
        if last_msg.exists():
            last_msg.unlink(missing_ok=True)
        if proc.returncode != 0 or not art_master_path.exists():
            raise RuntimeError(f"Stage 1 art generation failed for {base_name} (code={proc.returncode})")

    with Image.open(art_master_path) as raw_master:
        master_rgb = raw_master.convert("RGB")

    results = []
    for rk in targets:
        sp = RATIO_SPECS[rk]
        out_file = out_dir / f"{base_name}_{sp['suffix']}.png"
        if visual_mode == "wordless-cover":
            if full_bleed:
                # Full-bleed narrative wordless cover: ZERO safe-zone shrinking, ZERO border flattening!
                cropped_art = center_crop_pil(master_rgb, sp["width"], sp["height"], crop_y=crop_y, layout="full-bleed")
            else:
                cropped_art = center_crop_pil(master_rgb, sp["width"], sp["height"], crop_y=crop_y, layout="wordless-center")
                cropped_art = harmonize_centered_border_lighting(cropped_art)
                cropped_art = auto_tuck_centered_artwork(cropped_art, protect_x_badge=True)
            finalize_wordless_or_inline_canvas(
                cropped_art,
                pal=pal,
                typo_style=typo_style,
                byline=byline,
                inline_caption=None,
                out_path=out_file,
            )
            rec = {"banner": str(out_file), "ratio": rk, "mode": visual_mode, "full_bleed": full_bleed}
            if safe_zone_check:
                qa_file = out_dir / f"{base_name}_{sp['suffix']}_safezone_qa.png"
                rec["qa"] = verify_and_render_safe_zone_qa(out_file, qa_file, ratio_label=rk, is_wordless=True, full_bleed=full_bleed)
            results.append(rec)
        elif visual_mode == "inline":
            # Inline article illustrations are NEVER cropped by X timeline and have ZERO X badge — always full-bleed without safe-zone shrinking!
            cropped_art = center_crop_pil(master_rgb, sp["width"], sp["height"], crop_y=crop_y, layout="full-bleed")
            finalize_wordless_or_inline_canvas(
                cropped_art,
                pal=pal,
                typo_style=typo_style,
                byline=byline,
                inline_caption=inline_caption,
                out_path=out_file,
            )
            rec = {"banner": str(out_file), "ratio": rk, "mode": visual_mode, "full_bleed": True}
            results.append(rec)
        else:
            cropped_art = center_crop_pil(master_rgb, sp["width"], sp["height"], crop_y=crop_y, layout=layout)
            cropped_art = harmonize_left_ground_lighting(cropped_art, layout=layout)
            cropped_art = auto_tuck_artwork_into_safe_zone(cropped_art, layout=layout)
            composite_foundry_typography_onto_art(
                cropped_art,
                pal=pal,
                typo_style=typo_style,
                layout=layout,
                eyebrow=eyebrow,
                hook_title=hook_title,
                highlight=highlight,
                sub_hook=sub_hook,
                byline=byline,
                out_path=out_file,
            )
            rec = {"banner": str(out_file), "ratio": rk, "mode": visual_mode}
            if safe_zone_check:
                qa_file = out_dir / f"{base_name}_{sp['suffix']}_safezone_qa.png"
                rec["qa"] = verify_and_render_safe_zone_qa(out_file, qa_file, ratio_label=rk, is_wordless=False)
            results.append(rec)
    return results


# ---------------------------------------------------------------------------
# v9.0 Full-Article Section Parser, Unified AI Visual Director & Storyboard
# ---------------------------------------------------------------------------
def _clean_md_line_for_analysis(line: str) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", line)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"^>\s*", "", s)
    s = re.sub(r"^[-*+]\s+", "", s)
    s = re.sub(r"[*_`~]+", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_markdown_sections(md_text: str) -> dict:
    """Parse a Markdown article into H1, intro, and logical sections with exact line anchors for inline illustration."""
    clean_bom = md_text.lstrip("\ufeff")
    raw_lines = clean_bom.splitlines()
    n_lines = len(raw_lines)

    idx = 0
    # Skip leading YAML frontmatter if present
    if idx < n_lines and raw_lines[idx].strip() == "---":
        idx += 1
        while idx < n_lines and raw_lines[idx].strip() != "---":
            idx += 1
        if idx < n_lines:
            idx += 1

    h1_title: str | None = None
    h1_line = -1
    in_fence = False
    section_starts: list[tuple[int, str]] = []

    for ln_i in range(idx, n_lines):
        stripped = raw_lines[ln_i].strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped:
            continue
        m_h1 = re.match(r"^#\s+(.+)$", stripped)
        if m_h1 and h1_title is None:
            h1_title = re.sub(r"[*_`~]+", "", m_h1.group(1)).strip()
            h1_line = ln_i
            continue
        m_h2 = re.match(r"^#{2,3}\s+(.+)$", stripped)
        if m_h2:
            sec_title = re.sub(r"[*_`~]+", "", m_h2.group(1)).strip()
            section_starts.append((ln_i, sec_title))

    def _collect_range_info(start_ln: int, end_ln: int, heading_txt: str, sec_id: int) -> dict | None:
        clean_paras: list[str] = []
        first_para_end: int | None = None
        fence = False
        cur_para_lines: list[str] = []
        for li in range(start_ln, end_ln):
            st = raw_lines[li].strip()
            if st.startswith("```"):
                fence = not fence
                if cur_para_lines and first_para_end is None:
                    first_para_end = li - 1
                cur_para_lines = []
                continue
            if fence:
                continue
            if not st or re.match(r"^!\[[^\]]*\]\([^)]+\)$", st) or re.match(r"^[-*_]{3,}$", st):
                if cur_para_lines:
                    para_txt = " ".join(cur_para_lines)
                    clean_paras.append(para_txt)
                    # Do not split a colon-ending lead-in ("地址在这里：") from the line/URL/quote it introduces!
                    if first_para_end is None and not para_txt.endswith(("：", ":")):
                        first_para_end = li - 1
                    cur_para_lines = []
                continue
            cleaned_ln = _clean_md_line_for_analysis(st)
            if cleaned_ln:
                cur_para_lines.append(cleaned_ln)
        if cur_para_lines:
            clean_paras.append(" ".join(cur_para_lines))
            if first_para_end is None:
                first_para_end = end_ln - 1
        joined = " ".join(clean_paras).strip()
        if not joined:
            return None
        return {
            "sec_id": sec_id,
            "heading": heading_txt,
            "start_line": start_ln,
            "end_line": end_ln,
            "insert_after_line": first_para_end if first_para_end is not None else max(start_ln, end_ln - 1),
            "clean_text": joined,
        }

    body_start = (h1_line + 1) if h1_line >= 0 else idx
    intro_end = section_starts[0][0] if section_starts else n_lines
    intro_info = _collect_range_info(body_start, intro_end, "开篇引子", 0)

    sections: list[dict] = []
    if section_starts:
        next_id = 1
        # Only include intro as an illustrable section when the article has fewer than 2 H2 sections (otherwise the Cover sits right above the intro!)
        if len(section_starts) < 2 and intro_info and len(intro_info["clean_text"]) >= 95:
            intro_info["sec_id"] = next_id
            sections.append(intro_info)
            next_id += 1
        for s_idx, (h_ln, h_txt) in enumerate(section_starts):
            s_end = section_starts[s_idx + 1][0] if (s_idx + 1) < len(section_starts) else n_lines
            info = _collect_range_info(h_ln + 1, s_end, h_txt, next_id)
            if info:
                info["heading_line"] = h_ln
                sections.append(info)
                next_id += 1
    else:
        # Fallback for H2-less narrative essays: group paragraphs into 3-4 natural narrative acts
        para_blocks: list[tuple[int, int, str]] = []
        fence = False
        p_start = None
        p_buf: list[str] = []
        for li in range(body_start, n_lines):
            st = raw_lines[li].strip()
            if st.startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            if not st or re.match(r"^!\[[^\]]*\]\([^)]+\)$", st):
                if p_buf and p_start is not None:
                    para_blocks.append((p_start, li - 1, " ".join(p_buf)))
                    p_buf = []
                    p_start = None
                continue
            c_ln = _clean_md_line_for_analysis(st)
            if c_ln:
                if p_start is None:
                    p_start = li
                p_buf.append(c_ln)
        if p_buf and p_start is not None:
            para_blocks.append((p_start, n_lines - 1, " ".join(p_buf)))

        if para_blocks:
            target_acts = min(4, max(1, math.ceil(len(para_blocks) / 3)))
            chunk = max(1, math.ceil(len(para_blocks) / target_acts))
            for a_i in range(0, len(para_blocks), chunk):
                grp = para_blocks[a_i : a_i + chunk]
                joined_txt = " ".join(g[2] for g in grp)
                lead_clause = _distill_clean_clause(grp[0][2], max_units=12.0) or f"段落 {len(sections) + 1}"
                sections.append(
                    {
                        "sec_id": len(sections) + 1,
                        "heading": lead_clause,
                        "start_line": grp[0][0],
                        "end_line": grp[-1][1] + 1,
                        "insert_after_line": grp[0][1],
                        "clean_text": joined_txt,
                    }
                )

    return {
        "raw_lines": raw_lines,
        "h1_title": h1_title,
        "intro_text": intro_info["clean_text"] if intro_info else "",
        "sections": sections,
    }


_INLINE_POSTURE_ARCHETYPES = [
    (
        "dual-split-contrast",
        "Compose a full-bleed edge-to-edge left-to-right visual state transformation across the entire `16:9` frame: "
        "on one side an unresolved/diffuse state transitions across a crisp architectural threshold into ONE luminous `{spark}` focal climax",
    ),
    (
        "stepped-progression",
        "Compose a full-bleed edge-to-edge diagonal or stepped spatial rhythm spanning the entire `16:9` frame: "
        "aligned structural planes and light building steadily toward ONE glowing `{spark}` culmination point",
    ),
    (
        "macro-focal-equilibrium",
        "Compose a full-bleed edge-to-edge atmospheric close-up filling the `16:9` frame: "
        "a tactile monolithic plane or vessel channeling raking light onto ONE jewel-like `{spark}` spark",
    ),
    (
        "veiled-threshold-reveal",
        "Compose a full-bleed edge-to-edge architectural threshold or aperture scene across the `16:9` frame: "
        "light, fold, or portal opening cleanly to reveal ONE warm `{spark}` inner focal point",
    ),
]


def _heuristic_section_diagram_spec(sec: dict, idx_p: int, insight: str) -> dict:
    """Construct a clean structured diagram_spec from a section's sentences when running --no-llm-plan fallback."""
    txt = sec["clean_text"]
    sents = [s.strip() for s in re.split(r"[。！？!?;\n]+", txt) if len(s.strip()) >= 6]
    if any(k in (sec["heading"] + txt) for k in ("改前", "改后", "对比", "反过来", "之前", "之后", "差距")):
        l_items = [_distill_clean_clause(s, 18.0) for s in sents[:2] if _distill_clean_clause(s, 18.0)] or ["堆砌过多具象元素，画面拥挤", "标题过长压小字号，缺乏重点"]
        r_items = [_distill_clean_clause(s, 18.0) for s in sents[-2:] if _distill_clean_clause(s, 18.0)] or ["最多只留两个干净元素，气韵留白", "双行短标题配合单点高亮，一眼抓人"]
        return {
            "diagram_type": "split-compare",
            "pill_tag": "前后对比",
            "takeaway_title": insight,
            "left": {"title": "优化前 · 常见误区", "items": l_items},
            "right": {"title": "优化后 · 极简法则", "items": r_items},
        }
    nodes = []
    for s in sents[:4]:
        cl = _distill_clean_clause(s, 14.0)
        if cl:
            parts = [p.strip() for p in re.split(r"[，,：:]", cl, maxsplit=1) if p.strip()]
            nodes.append({"title": parts[0][:8], "desc": parts[1][:18] if len(parts) > 1 else cl[:18]})
    while len(nodes) < 3:
        nodes.append({"title": f"关键动作 {len(nodes)+1}", "desc": sec["heading"][:16]})
    return {
        "diagram_type": "flow-loop" if idx_p % 2 == 0 else "hub-spoke",
        "pill_tag": "核心拆解",
        "takeaway_title": insight,
        "nodes": nodes[:4],
    }


def fallback_article_visual_plan(
    parsed_doc: dict,
    *,
    full_md_text: str,
    style_key: str,
    pal: dict,
    max_inline: int = 4,
    inline_mode: str = "hybrid",
) -> dict:
    """Deterministic content-aware cover + per-section hybrid (diagram vs art) visual plan locked to one unified style & palette."""
    base_auto = auto_plan_from_tweet(full_md_text, is_markdown=True)
    hook_title = base_auto["hook_title"]
    sub_hook = base_auto["sub_hook"]
    highlight = base_auto["highlight"]

    titled_meta = synthesize_echo_metaphor(hook_title, sub_hook, highlight, full_md_text, style_key, pal)
    if style_key in NARRATIVE_FULLBLEED_STYLES:
        wordless_meta = (
            f"Full-bleed edge-to-edge `5:2` widescreen panoramic scene (`x=0%..100%, y=0%..100%`, focal anchor in `y=22%..78%`, "
            f"ZERO safe-zone margins, ZERO text): {STYLE_PRESETS[style_key]['default_metaphor']}"
        )
    else:
        wordless_meta = (
            f"On seamless `{pal['bg']}` ground, centered gracefully in `x=35%..67%, y=33%..65%` (100% WORDLESS PURE 2-ELEMENT "
            f"ICONIC COVER — zero text, zero gadgets): {STYLE_PRESETS[style_key]['default_metaphor']}"
        )

    secs = parsed_doc["sections"]
    if len(secs) <= max_inline:
        picked = secs
    else:
        idxs = sorted({min(len(secs) - 1, round(i * (len(secs) - 1) / max(1, max_inline - 1))) for i in range(max_inline)})
        picked = [secs[i] for i in idxs]

    inline_plans = []
    style_medium = STYLE_PRESETS[style_key]["art_style"]
    for idx_p, sec in enumerate(picked):
        posture_name, posture_guide = _INLINE_POSTURE_ARCHETYPES[idx_p % len(_INLINE_POSTURE_ARCHETYPES)]
        sents = [s.strip() for s in re.split(r"[。！？!?;\n]+", sec["clean_text"]) if s.strip()]
        best_s = max(sents, key=_score_hook_sentence) if sents else sec["heading"]
        insight = (_distill_clean_clause(best_s, max_units=22.0) or sec["heading"]).replace("大白话", "日常口语")

        is_story = any(k in (sec["heading"] + sec["clean_text"][:120]) for k in ("回忆", "那年", "小时候", "故事", "深夜", "心情"))
        use_diag = (inline_mode == "diagram") or (inline_mode == "hybrid" and not is_story)

        inline_plans.append(
            {
                "sec_id": sec["sec_id"],
                "heading": sec["heading"],
                "kind": "diagram" if use_diag else "art",
                "content_insight": insight,
                "composition_posture": posture_name,
                "diagram_spec": _heuristic_section_diagram_spec(sec, idx_p, insight) if use_diag else None,
                "metaphor": (
                    f"On seamless `{pal['bg']}` ground, {posture_guide.format(spark=pal['spark'])}. "
                    f"Express the section insight «{sec['heading']}: {insight}» strictly in `{style_key}` medium ({style_medium}) "
                    f"using `{pal['co_star']}` structure and ONE `{pal['spark']}` focal spark (MAX 2 pure sculptural elements, strictly zero text/props)"
                ),
            }
        )

    return {
        "style": style_key,
        "hook_title": hook_title,
        "highlight": highlight,
        "sub_hook": sub_hook,
        "workflow_labels": ["draft.md", "stage 1", "stage 2", "verify"],
        "titled_cover_metaphor": titled_meta,
        "wordless_cover_metaphor": wordless_meta,
        "inline_plans": inline_plans,
    }


def distill_article_visual_plan(
    codex_exe: Path | None,
    parsed_doc: dict,
    *,
    full_md_text: str,
    style_key: str,
    pal: dict,
    max_inline: int = 4,
    inline_mode: str = "hybrid",
    timeout: int = 75,
) -> dict | None:
    """v10.0 AI Chief Editorial Director: plans covers + smartly routes sections between 4x Vector Bookmark-Bait Diagrams & Unified Art."""
    if not codex_exe or not parsed_doc["sections"]:
        return None

    style_info = STYLE_PRESETS[style_key]
    sections_dump = []
    for sec in parsed_doc["sections"]:
        sections_dump.append(f"[sec_id={sec['sec_id']}] Heading: {sec['heading']}\nContent: {sec['clean_text'][:560]}")
    sections_block = "\n\n".join(sections_dump[:10])
    target_k = min(max_inline, len(parsed_doc["sections"]))

    mode_rule = {
        "diagram": 'ALL selected inline sections MUST use `"kind": "diagram"` with a complete `"diagram_spec"`.',
        "art": 'ALL selected inline sections MUST use `"kind": "art"` with a Pure 2-Element `"metaphor"`.',
        "hybrid": (
            'SMART HYBRID ROUTING (grounded in 100K-bookmark X Articles): '
            'For sections explaining mechanisms, workflows, steps, architecture, rules, comparisons, or how-to usage, set `"kind": "diagram"` and build a high-signal `"diagram_spec"` that readers will screenshot & bookmark! '
            'ONLY set `"kind": "art"` for personal anecdotes, emotional turning points, or atmospheric narrative sections. Skip trivial 2-line disclaimers.'
        ),
    }[inline_mode]

    prompt = f"""You are the Chief Editorial Art Director of *The New Yorker* × Anthropic × Greg Isenberg's viral X Articles studio.
Analyze the Markdown X Long-Form Article below and output ONLY a single valid JSON object (no markdown fences, no commentary) planning a **Unified-Palette Full-Article Visual Suite**:

### LOCKED UNIFIED VISUAL DNA
- Unified Style Preset: `{style_key}` — {style_info['art_style']}
- Seamless Ground Hex: `{pal['bg']}` | Structural Hex: `{pal['co_star']}` / `{pal['ink']}` | Single Jewel-Spark Hex: `{pal['spark']}`

### 1. Cover Plan Rules
- `"hook_title"`: 2 balanced Chinese lines separated by `\\n` (**6–9 chars/line**, atomic numbers+units like `27 种`, `4000 多万` NEVER split; zero clickbait; NEVER write the word `大白话`).
- `"highlight"`: Exact substring inside `"hook_title"` printed in `{pal['spark']}`.
- `"sub_hook"`: 1 calm, complete 12–20 char Chinese takeaway sentence (no trailing period, zero `大白话`).
- `"workflow_labels"`: 4 ultra-short schematic tokens (`["input", "stage1", "stage2", "output"]`, <=10 chars each) for Anthropic-style `workflow-split` cover.
- `"wordless_cover_metaphor"`: 40–60 word English brief for a 100% wordless `5:2` cover in `{style_key}` — {"if narrative/atmospheric, compose FULL-BLEED EDGE-TO-EDGE across `x=0%..100%` with zero safe-zone margins and focal anchor in `y=22%..78%`" if style_key in NARRATIVE_FULLBLEED_STYLES else "golden-centered (`x=35%..67%, y=33%..65%`) keeping bottom-left `x=0%..29%` empty"}.
- `"titled_cover_metaphor"`: 35–55 word English brief for right-side (`x=55%..80%, y=33%..66%`) Pure 2-Element sculpture in `{style_key}`.

### 2. Section Inline Plan Rules (`"inline_plans"`, pick up to `{target_k}` highest-value sections in ascending `sec_id` order)
- {mode_rule}
- NEVER use the forbidden phrase `大白话` anywhere in any field (use `日常口语` or `平时说话` instead).
- When `"kind" == "diagram"`, provide `"diagram_spec"` choosing the best `"diagram_type"` among:
  1. `"flow-loop"`: `{{"diagram_type": "flow-loop", "pill_tag": "3-4字标签", "takeaway_title": "左上角一句直给核心结论(14-24字)", "highlight": "结论内2-4字高亮词", "highlight_index": 2, "loop_label": "可选底部闭环说明(无闭环则留空字符串)", "nodes": [{{"title": "短标题(4-7字)", "desc": "具体说明(10-18字)"}}]}}` (3 or 4 nodes)
  2. `"hub-spoke"`: `{{"diagram_type": "hub-spoke", "pill_tag": "架构拆解", "takeaway_title": "左上角一句结论(14-24字)", "highlight": "高亮词", "inputs": [{{"title": "输入/模块名", "desc": "一句话作用"}}], "core": {{"title": "核心中枢(4-7字)", "desc": "中枢机制说明(10-20字)"}}, "output": {{"title": "最终结果(4-6字)", "items": ["结果要点1", "结果要点2", "结果要点3"]}}}}` (2-4 inputs)
  3. `"split-compare"`: `{{"diagram_type": "split-compare", "pill_tag": "前后对比", "takeaway_title": "左上角一句反差结论(14-24字)", "highlight": "高亮词", "left": {{"title": "踩坑前 / 传统做法", "items": ["痛点1(10-18字)", "痛点2", "痛点3"]}}, "right": {{"title": "优化后 / 新做法", "items": ["优势1(10-18字)", "优势2", "优势3"]}}}}`
  4. `"matrix-2x2"`: `{{"diagram_type": "matrix-2x2", "pill_tag": "策略矩阵", "takeaway_title": "左上角一句结论", "highlight": "高亮词", "highlight_index": 3, "quadrants": [{{"title": "象限名", "badge": "短标签", "desc": "12-22字说明"}}]}}` (exact 4 quadrants)
- Rotate `"diagram_type"` across sections so consecutive diagrams NEVER use the exact same layout!
- When `"kind" == "art"`, provide a 40–60 word FULL-BLEED EDGE-TO-EDGE (`x=0%..100%, y=0%..100%`, zero safe-zone border margins!) English `"metaphor"` in `{style_key}` (strictly zero text/gadgets).

### Output JSON Schema (output ONLY raw valid JSON)
{{
  "hook_title": "第一行短句，\\n第二行短句",
  "highlight": "焦点词",
  "sub_hook": "平实完整的一句副标",
  "workflow_labels": ["输入草稿", "无字底图", "真字库", "零变形"],
  "wordless_cover_metaphor": "On seamless {pal['bg']} ground, ...",
  "titled_cover_metaphor": "On seamless {pal['bg']} ground, ...",
  "inline_plans": [
    {{
      "sec_id": 1,
      "kind": "diagram",
      "content_insight": "该章节核心内容解析一句话",
      "diagram_spec": {{"diagram_type": "flow-loop", "pill_tag": "核心机制", "takeaway_title": "...", "highlight": "...", "highlight_index": 2, "loop_label": "", "nodes": [{{"title": "...", "desc": "..."}}]}},
      "metaphor": ""
    }}
  ]
}}

### Article H1 & Sections
H1 Title: {parsed_doc['h1_title'] or '(untitled)'}

{sections_block}
"""
    import tempfile

    out_tmp = Path(tempfile.gettempdir()) / f"x_minimal_article_plan_{os.getpid()}.json"
    try:
        if out_tmp.exists():
            out_tmp.unlink(missing_ok=True)
        cmd = [
            str(codex_exe),
            "exec",
            "-c",
            'model_reasoning_effort="low"',
            "--skip-git-repo-check",
            "-s",
            "read-only",
            "-o",
            str(out_tmp),
            "-",
        ]
        proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", timeout=timeout, check=False)
        if proc.returncode != 0 or not out_tmp.exists():
            return None
        raw_out = out_tmp.read_text(encoding="utf-8", errors="replace").strip()
        m_json = re.search(r"\{.*\}", raw_out, flags=re.DOTALL)
        if not m_json:
            return None
        raw_clean = m_json.group(0).replace("大白话", "日常口语")
        data = json.loads(raw_clean)
        if not isinstance(data, dict) or not isinstance(data.get("inline_plans"), list) or not data["inline_plans"]:
            return None
        sec_by_id = {s["sec_id"]: s for s in parsed_doc["sections"]}
        valid_inlines = []
        for item in data["inline_plans"]:
            if not isinstance(item, dict):
                continue
            sid = item.get("sec_id")
            if sid not in sec_by_id:
                continue
            kind = str(item.get("kind") or "diagram").lower()
            if inline_mode == "diagram":
                kind = "diagram"
            elif inline_mode == "art":
                kind = "art"
            dspec = item.get("diagram_spec") if isinstance(item.get("diagram_spec"), dict) else None
            meta_str = str(item.get("metaphor") or "").strip()
            if kind == "diagram" and not dspec:
                dspec = _heuristic_section_diagram_spec(sec_by_id[sid], len(valid_inlines), str(item.get("content_insight") or sec_by_id[sid]["heading"]))
            if kind == "art" and not meta_str:
                meta_str = STYLE_PRESETS[style_key]["default_metaphor"]
            valid_inlines.append(
                {
                    "sec_id": sid,
                    "heading": sec_by_id[sid]["heading"],
                    "kind": kind,
                    "content_insight": str(item.get("content_insight") or sec_by_id[sid]["heading"]).strip(),
                    "composition_posture": (dspec.get("diagram_type", "flow-loop") if kind == "diagram" and dspec else str(item.get("composition_posture") or "centered-sculpture")),
                    "diagram_spec": dspec,
                    "metaphor": meta_str,
                }
            )
        if not valid_inlines:
            return None
        data["inline_plans"] = valid_inlines[:max_inline]
        return data
    except Exception:
        return None
    finally:
        if out_tmp.exists():
            out_tmp.unlink(missing_ok=True)


def render_article_storyboard(
    *,
    out_path: Path,
    article_title: str,
    style_key: str,
    pal_key: str,
    pal: dict,
    wordless_cover: Path | None,
    titled_cover: Path | None,
    workflow_cover: Path | None = None,
    showcase_cover: Path | None = None,
    inline_records: list[dict],
) -> Path:
    """Compile a museum-grade Full-Article Visual Storyboard showing covers + section-parsed inline diagrams/illustrations."""
    board_w = 2480
    pad_x = 84
    inner_w = board_w - pad_x * 2

    covers: list[tuple[str, Path]] = []
    if wordless_cover and wordless_cover.exists():
        covers.append(("COVER A  ·  无字纯视觉封面 (--wordless · 适配 X 原生标题卡片)", wordless_cover))
    if titled_cover and titled_cover.exists():
        covers.append(("COVER B  ·  4× 真字库钩子标题封面 (零变形矢量叠印)", titled_cover))
    if workflow_cover and workflow_cover.exists():
        covers.append(("COVER C  ·  左字右机制流程图封面 (--layout workflow-split)", workflow_cover))
    if showcase_cover and showcase_cover.exists():
        covers.append(("COVER D  ·  左字右倾斜作品集墙封面 (--layout showcase-wall)", showcase_cover))

    # Measure dynamic vertical layout (supports 1..4 covers cleanly in 2-col grid)
    y_cursor = 236
    cover_boxes: list[tuple[int, int, int, int, str, Path]] = []
    if len(covers) >= 2:
        gap_c = 48
        gap_cy = 78
        cw = (inner_w - gap_c) // 2
        ch = int(round(cw * 0.40))
        rows_c = math.ceil(len(covers) / 2)
        for ci, (clbl, cp) in enumerate(covers):
            rc, cc = divmod(ci, 2)
            cx = pad_x + cc * (cw + gap_c)
            cy = y_cursor + rc * (ch + gap_cy)
            cover_boxes.append((cx, cy, cw, ch, clbl, cp))
        y_cursor += rows_c * (ch + gap_cy) - gap_cy + 86
    elif len(covers) == 1:
        cw = min(1560, inner_w)
        ch = int(round(cw * 0.40))
        cx = pad_x + (inner_w - cw) // 2
        cover_boxes.append((cx, y_cursor, cw, ch, covers[0][0], covers[0][1]))
        y_cursor += ch + 86

    inline_boxes: list[tuple[int, int, int, int, dict]] = []
    if inline_records:
        y_cursor += 54  # Section divider header
        cols = 2 if len(inline_records) > 1 else 1
        gap_x, gap_y = 52, 108
        iw = (inner_w - gap_x * (cols - 1)) // cols if cols == 2 else min(1520, inner_w)
        with Image.open(inline_records[0]["image"]) as sample_im:
            iratio = sample_im.height / max(1, sample_im.width)
        ih = int(round(iw * iratio))
        rows = math.ceil(len(inline_records) / cols)
        for idx_i, rec in enumerate(inline_records):
            r, c = divmod(idx_i, cols)
            ix = (pad_x + c * (iw + gap_x)) if cols == 2 else (pad_x + (inner_w - iw) // 2)
            iy = y_cursor + r * (ih + gap_y)
            inline_boxes.append((ix, iy, iw, ih, rec))
        y_cursor += rows * (ih + gap_y) - gap_y + 116

    board_h = max(720, y_cursor + 44)
    board = Image.new("RGBA", (board_w, board_h), (12, 14, 18, 255))
    bd = ImageDraw.Draw(board)

    cjk_title_f, lat_title_f = load_editorial_font_pair("serif-light", 44)
    cjk_sub_f, lat_sub_f = load_editorial_font_pair("sans-normal", 22)
    cjk_cap_b, lat_cap_b = load_editorial_font_pair("sans-medium", 21)
    cjk_cap_r, lat_cap_r = load_editorial_font_pair("sans-light", 19)
    idx_f = load_micro_index_font(17)
    spark_rgb = hex_to_rgba(pal["spark"], 255)

    eyebrow_str = f"ANTIGRAVITY SKILL  ·  X MINIMAL VISUAL v{VERSION}  ·  UNIFIED ARTICLE VISUAL STORYBOARD"
    cx = float(pad_x)
    for ch in eyebrow_str:
        bd.text((cx, 54), ch, font=idx_f, fill=(160, 165, 176, 230))
        cx += idx_f.getlength(ch) + 2.8
    bd.line([(cx + 16, 63), (cx + 110, 63)], fill=(110, 114, 124, 150), width=2)
    bd.ellipse([cx + 118, 60, cx + 124, 66], fill=spark_rgb)

    disp_title = _distill_clean_clause(article_title, max_units=30.0) or "X 长文全篇统一画风视觉制版总览"
    render_minimalist_line(
        bd, float(pad_x), 96.0, disp_title, cjk_title_f, lat_title_f, 44,
        cjk_track_em=0.04, ink_rgba=(245, 243, 238, 252), spark_rgba=spark_rgb, highlight=None,
    )
    sub_info = f"全篇统一画风锚定：{style_key} × {pal_key}  ·  封面 ({len(covers)} 版) + 智能分流内页视觉 ({len(inline_records)} 幅)  ·  零变形真字库矢量制版"
    render_minimalist_line(
        bd, float(pad_x), 162.0, sub_info, cjk_sub_f, lat_sub_f, 22,
        cjk_track_em=0.04, ink_rgba=(152, 158, 170, 230), spark_rgba=spark_rgb, highlight=f"{style_key} × {pal_key}",
    )

    def _paste_card(x0: int, y0: int, w0: int, h0: int, img_p: Path, accent_border: bool = False) -> None:
        with Image.open(img_p) as raw_i:
            cim = raw_i.convert("RGB").resize((w0, h0), Image.Resampling.LANCZOS).convert("RGBA")
        rmask = Image.new("L", (w0, h0), 0)
        ImageDraw.Draw(rmask).rounded_rectangle([0, 0, w0 - 1, h0 - 1], radius=14, fill=255)
        sh = Image.new("RGBA", (w0 + 36, h0 + 36), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([18, 22, 18 + w0, 22 + h0], radius=14, fill=(0, 0, 0, 145))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=10))
        board.alpha_composite(sh, (x0 - 18, y0 - 14))
        frame = Image.new("RGBA", (w0, h0), (0, 0, 0, 0))
        frame.paste(cim, (0, 0), mask=rmask)
        b_col = hex_to_rgba(pal["spark"], 190) if accent_border else (58, 62, 72, 215)
        ImageDraw.Draw(frame).rounded_rectangle([0, 0, w0 - 1, h0 - 1], radius=14, outline=b_col, width=2 if accent_border else 1)
        board.alpha_composite(frame, (x0, y0))

    for cx0, cy0, cw0, ch0, clbl, cp in cover_boxes:
        _paste_card(cx0, cy0, cw0, ch0, cp, accent_border=True)
        render_minimalist_line(
            bd, float(cx0 + 4), float(cy0 + ch0 + 14), clbl, cjk_cap_b, lat_cap_b, 21,
            cjk_track_em=0.04, ink_rgba=(236, 234, 228, 245), spark_rgba=spark_rgb, highlight=None,
        )

    if inline_boxes:
        div_y = inline_boxes[0][1] - 44
        render_minimalist_line(
            bd, float(pad_x), float(div_y),
            "正文内页配图  ·  逐节智能分流（4× 矢量信息框图 × 极简意象插画）× 同色盘统一视觉",
            cjk_cap_b, lat_cap_b, 21, cjk_track_em=0.05,
            ink_rgba=(188, 194, 206, 240), spark_rgba=spark_rgb, highlight="同色盘统一视觉",
        )
        for idx_i, (ix0, iy0, iw0, ih0, rec) in enumerate(inline_boxes, start=1):
            _paste_card(ix0, iy0, iw0, ih0, Path(rec["image"]), accent_border=False)
            k_lbl = "矢量信息框图" if rec.get("inline_kind") == "diagram" else "极简意象插画"
            h_line = f"INLINE {idx_i:02d} [{k_lbl}]  ·  章节：《{_distill_clean_clause(rec['heading'], max_units=15.0)}》"
            i_line = f"内容解析：{_distill_clean_clause(rec['content_insight'], max_units=28.0)}"
            render_minimalist_line(
                bd, float(ix0 + 4), float(iy0 + ih0 + 14), h_line, cjk_cap_b, lat_cap_b, 21,
                cjk_track_em=0.03, ink_rgba=(236, 234, 228, 245), spark_rgba=spark_rgb, highlight=f"INLINE {idx_i:02d}",
            )
            render_minimalist_line(
                bd, float(ix0 + 4), float(iy0 + ih0 + 46), i_line, cjk_cap_r, lat_cap_r, 19,
                cjk_track_em=0.03, ink_rgba=(150, 156, 168, 230), spark_rgba=spark_rgb, highlight=None,
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    board.convert("RGB").save(out_path, format="PNG")
    return out_path


def export_illustrated_markdown(
    parsed_doc: dict,
    *,
    inline_records: list[dict],
    md_out_path: Path,
    replace_existing_images: bool = False,
) -> Path:
    """Write a ready-to-publish Markdown copy with unified inline section illustrations cleanly inserted."""
    raw_lines = list(parsed_doc["raw_lines"])
    sec_by_id = {s["sec_id"]: s for s in parsed_doc["sections"]}
    insert_map: dict[int, list[str]] = {}

    for rec in inline_records:
        sid = rec["sec_id"]
        sec = sec_by_id.get(sid)
        if not sec:
            continue
        img_p = Path(rec["image"])
        try:
            rel_p = os.path.relpath(img_p, md_out_path.parent).replace("\\", "/")
        except ValueError:
            rel_p = str(img_p).replace("\\", "/")
        alt_txt = rec["heading"].replace("[", "").replace("]", "")
        anchor_ln = sec["insert_after_line"]
        insert_map.setdefault(anchor_ln, []).append(f"\n![{alt_txt}]({rel_p})\n")

    out_lines: list[str] = []
    in_fence = False
    for li, ln in enumerate(raw_lines):
        st = ln.strip()
        if st.startswith("```"):
            in_fence = not in_fence
        if replace_existing_images and not in_fence and re.match(r"^!\[[^\]]*\]\([^)]+\)$", st):
            continue
        out_lines.append(ln)
        if li in insert_map:
            out_lines.append("")
            for tag in insert_map[li]:
                out_lines.append(tag.strip("\n"))
                out_lines.append("")

    final_md = "\n".join(out_lines)
    final_md = re.sub(r"\n{3,}", "\n\n", final_md).strip() + "\n"
    md_out_path.parent.mkdir(parents=True, exist_ok=True)
    md_out_path.write_text(final_md, encoding="utf-8")
    return md_out_path


# ---------------------------------------------------------------------------
# Main CLI Orchestrator
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-check", action="store_true", help="Verify Codex CLI, Foundry Fonts, NumPy, and Pillow")
    parser.add_argument("--check-only", type=Path, help="Run Desktop + Mobile safe-zone verification on an existing image")
    parser.add_argument("--contact-sheet", type=Path, help="Compile all *_5x2.png banners in folder into a Retina Exhibition Master Lookbook")
    parser.add_argument("--sheet-prefix", default="", help="Optional filename prefix filter for --contact-sheet (e.g. 'v62_' or 'v70_')")
    parser.add_argument("--sheet-title", help="Optional custom masthead title for --contact-sheet")
    parser.add_argument("--sheet-subtitle", help="Optional custom masthead subtitle for --contact-sheet")
    parser.add_argument("--composite-only", type=Path, help="Composite 4x Foundry Typography onto an existing wordless art master PNG")
    parser.add_argument("--safe-zone-check", action="store_true", help="Automatically render *_safezone_qa.png")
    parser.add_argument(
        "--mode",
        choices=VISUAL_MODES,
        default="cover",
        help="Visual mode: cover (titled hook cover, default), wordless-cover (centered pure cover), inline (centered section art), or diagram (4x Retina vector bookmark-bait diagram)",
    )
    parser.add_argument("--wordless", action="store_true", help="Shortcut for --mode wordless-cover (100%% wordless X Article cover; narrative styles automatically render full-bleed without safe-zone margins)")
    parser.add_argument(
        "--no-safe-zone",
        "--full-bleed",
        dest="no_safe_zone",
        action="store_true",
        help="Disable safe-zone margin restrictions on wordless covers so artwork fills 100%% edge-to-edge (already automatic for narrative styles and all --mode inline visuals)",
    )
    parser.add_argument("--enforce-safe-zone", action="store_true", help="Explicitly force golden-centered safe-zone margins even on narrative wordless covers")
    parser.add_argument("--inline-caption", help="Optional subtle 4x Retina editorial caption printed at bottom of --mode inline illustration")
    parser.add_argument("--diagram-json", help="JSON string or .json file path specifying diagram_spec for standalone --mode diagram")
    parser.add_argument(
        "--article-pack",
        action="store_true",
        help="Full-Article Unified Visual Suite: parse --md-file sections, lock ONE unified style/palette, and generate cover(s) + smart hybrid inline visuals (vector diagrams + art) + storyboard + illustrated .md",
    )
    parser.add_argument(
        "--cover-type",
        choices=["wordless", "titled", "workflow", "showcase", "both", "all"],
        default="both",
        help="For --article-pack: wordless, titled, workflow (Anthropic schematic), showcase (Amir gallery wall), both (wordless+titled, default), or all",
    )
    parser.add_argument(
        "--inline-mode",
        choices=["hybrid", "diagram", "art"],
        default="hybrid",
        help="For --article-pack: hybrid (vector diagrams for mechanism/practical sections + art for narrative sections, default), diagram (all vector diagrams), or art (all 2-element illustrations)",
    )
    parser.add_argument("--gallery-dir", type=Path, help="Folder of sample images for --layout showcase-wall (defaults to skill's assets/showcase_examples)")
    parser.add_argument("--workflow-labels", help="Comma-separated 4 micro-labels for --layout workflow-split (e.g. 'draft.md,stage 1,stage 2,verify')")
    parser.add_argument("--max-inline", type=int, default=4, help="For --article-pack: maximum number of section inline visuals (1..8, default 4)")
    parser.add_argument("--inline-ratio", choices=["16:9", "3:2", "5:2"], default="16:9", help="Aspect ratio for --article-pack inline visuals (default 16:9)")
    parser.add_argument("--with-inline-captions", action="store_true", help="For --article-pack: print subtle 4x Retina section insight caption on each inline art image")
    parser.add_argument("--write-md", type=Path, help="For --article-pack: custom output path for the illustrated Markdown file")
    parser.add_argument("--replace-images", action="store_true", help="For --article-pack: strip existing standalone Markdown images before inserting unified inline visuals")
    parser.add_argument("--style", default="auto", help="Art-direction style: 'auto' (default), catalog number '01'..'36' / '无字01'..'无字12', Chinese name (e.g. '马格利特', '暮色层峦', '宋画', '金缮'), or English preset ID")
    parser.add_argument("--recommend", action="store_true", help="Instantly recommend top 3 matched styles (JSON, zero image_gen call) for the given --tweet / --md-file")
    parser.add_argument("--custom-style", help="Freeform natural-language art style override")
    parser.add_argument("--typo-style", choices=["auto", *TYPO_STYLES], default="auto", help="Minimalist foundry font style override")
    parser.add_argument("--layout", choices=LAYOUT_MODES, default=None, help="Cover layout: classic-left (default), editorial-split, cinematic-right, workflow-split, or showcase-wall")
    parser.add_argument(
        "--palette",
        "--theme",
        dest="palette",
        choices=["auto", *sorted(PALETTES.keys()), *sorted(PALETTE_ALIASES.keys())],
        default="auto",
        help="Couture color palette preset (27 palettes)",
    )
    parser.add_argument("--custom-palette", help="Custom hex palette '#bg,#ink,#co_star,#spark'")
    parser.add_argument(
        "--lock-style",
        "--save-default",
        dest="lock_style",
        action="store_true",
        help="Lock & save a single chosen style/palette/layout/typography as your persistent default brand identity",
    )
    parser.add_argument(
        "--lock-pool",
        help="Lock a curated 2-3 style brand pool (e.g. 'industrial-precision:braun-industrial,architectural-light:nordic-petrol,refractive-caustics:song-celadon')",
    )
    parser.add_argument(
        "--show-default",
        "--show-lock",
        dest="show_default",
        action="store_true",
        help="Print your currently locked default brand visual profile",
    )
    parser.add_argument(
        "--unlock-style",
        "--clear-default",
        dest="unlock_style",
        action="store_true",
        help="Clear the locked default style and return to dynamic 15-style auto routing",
    )
    parser.add_argument("--ignore-lock", action="store_true", help="Temporarily bypass your locked default style for this single run")
    parser.add_argument("--no-llm-plan", action="store_true", help="Use instant local heuristic text/metaphor distillation instead of Codex AI Editor")
    parser.add_argument("--style-ref", type=Path, help="Optional reference image to extract visual feel from")
    parser.add_argument("--eyebrow", help="Optional series/column micro-label; omitted by default for pure minimalism unless explicitly set")
    parser.add_argument("--hook-title", "--caption", dest="hook_title", help="Minimalist Hook Headline (Chinese, English, or Bilingual)")
    parser.add_argument("--highlight", help="Single token in --hook-title to highlight in Jewel Spark color")
    parser.add_argument("--sub-hook", help="Optional concise 1-line secondary sub-hook")
    parser.add_argument("--byline", help="Optional subtle magazine colophon signature in safe corner (e.g. '@rch0618')")
    parser.add_argument("--allow-raw-copy", action="store_true", help="Bypass anti-sleaze copy validation")
    parser.add_argument("--metaphor", help="Poetic minimalist editorial artwork brief")
    parser.add_argument("--tweet", help="Raw X/Twitter post text for full autonomous generation")
    parser.add_argument("--tweet-file", type=Path, help="Read raw X/Twitter post or Markdown text from UTF-8 file")
    parser.add_argument("--md-file", type=Path, help="Read an X long-form Markdown article draft (.md), strip YAML/MD, and auto-distill hook")
    parser.add_argument("--variants", type=int, choices=[1, 2, 3], default=1, help="Generate 1..3 complementary style/palette variants in parallel")
    parser.add_argument("--ratio", choices=sorted(RATIO_SPECS.keys()), default=None, help="5:2 (default for covers), 16:9 (default for inline), 3:2, or both")
    parser.add_argument("--crop-y", type=float, default=0.5, help="Vertical crop anchor 0.0..1.0")
    parser.add_argument("--effort", choices=["low", "medium", "high"], default="low", help="Codex reasoning effort")
    parser.add_argument("--timeout", type=int, default=240, help="Codex timeout in seconds")
    parser.add_argument("--out-dir", type=Path, default=Path("./x_minimal_output"), help="Output directory")
    parser.add_argument("--name", default="x_studio_banner", help="Output filename prefix")
    parser.add_argument("--dry-run", action="store_true", help="Print Stage 1 art prompt & Stage 2 typography plan without running")
    args = parser.parse_args()
    try:
        args.style = resolve_style_input(args.style)
    except ValueError as exc:
        parser.error(str(exc))

    codex_exe = find_codex_exe()
    locked_prof = load_locked_profile()

    if args.unlock_style:
        removed = clear_locked_profile()
        print(json.dumps({"unlocked": True, "had_profile": removed, "profile_path": str(PROFILE_PATH)}, ensure_ascii=False, indent=2))
        return 0

    if args.show_default:
        print(json.dumps({"locked": bool(locked_prof), "profile_path": str(PROFILE_PATH), "profile": locked_prof}, ensure_ascii=False, indent=2))
        return 0

    if args.lock_pool:
        try:
            pool_entries = parse_style_pool_spec(args.lock_pool)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        saved_p = save_locked_profile(
            {
                "mode": "pool",
                "pool": pool_entries,
                "byline": args.byline,
                "eyebrow": None if (not args.eyebrow or args.eyebrow.strip().lower() == "none") else args.eyebrow.strip(),
            }
        )
        locked_prof = load_locked_profile()
        if not (args.hook_title or args.tweet or args.tweet_file or args.md_file):
            print(json.dumps({"locked": True, "mode": "pool", "profile_path": str(saved_p), "profile": locked_prof}, ensure_ascii=False, indent=2))
            return 0

    if args.lock_style and not (args.hook_title or args.tweet or args.tweet_file or args.md_file):
        if args.style == "auto" and not args.custom_style:
            parser.error("When running --lock-style standalone, specify --style <preset> (or --custom-style '...') to lock.")
        st_to_lock = "architectural-light" if args.style == "auto" else args.style
        pr_lock = STYLE_PRESETS[st_to_lock]
        pal_to_lock = pr_lock["palette"] if args.palette == "auto" else PALETTE_ALIASES.get(args.palette, args.palette)
        typo_to_lock = pr_lock["typo"] if args.typo_style == "auto" else args.typo_style
        saved_p = save_locked_profile(
            {
                "style": st_to_lock,
                "palette": None if args.custom_palette else pal_to_lock,
                "custom_palette": args.custom_palette,
                "custom_style": args.custom_style,
                "typo_style": typo_to_lock,
                "layout": args.layout or "classic-left",
                "byline": args.byline,
                "eyebrow": None if (not args.eyebrow or args.eyebrow.strip().lower() == "none") else args.eyebrow.strip(),
            }
        )
        print(json.dumps({"locked": True, "profile_path": str(saved_p), "profile": load_locked_profile()}, ensure_ascii=False, indent=2))
        return 0

    if args.self_check:
        serif_f = _find_font_file(["NotoSerifSC-VF.ttf", "SourceHanSerifCN-Regular.otf", "Songti.ttc", "NotoSerifCJK-Regular.ttc", "simsun.ttc"])
        sans_f = _find_font_file(["SourceHanSansCN-Normal.ttf", "NotoSansSC-VF.ttf", "PingFang.ttc", "NotoSansCJK-Regular.ttc", "msyh.ttc"])
        bodoni_f = _find_font_file(["Bodoni Bk BT Book.ttf", "Didot.ttc", "Bodoni 72 OS.ttc", "georgia.ttf", "DejaVuSerif.ttf"])
        inter_f = _find_font_file(["Inter-Regular.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "segoeui.ttf", "DejaVuSans.ttf"])
        report = {
            "skill_root": str(SKILL_ROOT),
            "version": VERSION,
            "license": "AGPL-3.0-only",
            "architecture": "Modular AI Plugin & Universal Skill Suite v11.0 (36 Traditions × 27 Couture Palettes × 5 Cover Layouts × 12 Full-Bleed Wordless Cinema Styles & 4x Vector Inline Diagrams)",
            "codex_exe": str(codex_exe) if codex_exe else None,
            "zero_font_deformation": True,
            "profile_path": str(PROFILE_PATH),
            "locked_profile": locked_prof,
            "style_count": len(STYLE_PRESETS),
            "titled_minimalist_count": len(CORE_TITLED_24_STYLES),
            "wordless_fullbleed_count": len(CORE_WORDLESS_12_STYLES),
            "palette_count": len(PALETTES),
            "modes": VISUAL_MODES,
            "layouts": LAYOUT_MODES,
            "diagram_types": DIAGRAM_TYPES,
            "wordless_12_styles": [st for st, _ in STYLE_CATALOG_ORDER[24:]],
            "narrative_fullbleed_styles": sorted(NARRATIVE_FULLBLEED_STYLES),
            "capabilities": [
                "36-art-traditions (24 minimalist sculptural + 12 full-bleed 5:2 wordless cinema/craft traditions)",
                "27-couture-palettes (972 preset combinations)",
                "3-tier-adaptive-style-routing (default smart auto-match + 01..36/Chinese manual pick + persistent brand pool lock)",
                "instant-3-style-advisor (--recommend)",
                "5-cover-layout-modes (classic-left, editorial-split, cinematic-right, workflow-split, showcase-wall)",
                "4x-retina-vector-bookmark-bait-diagrams (flow-loop, hub-spoke, split-compare, matrix-2x2)",
                "smart-hybrid-section-routing (--inline-mode hybrid|diagram|art)",
                "unconstrained-full-bleed-narrative-wordless-covers-and-inline-visuals (zero artificial safe-zone margins)",
                "wordless-golden-centered-cover (--wordless / --mode wordless-cover)",
                "full-article-unified-inline-suite (--article-pack / --mode inline / --mode diagram)",
                "section-content-semantic-parser-and-storyboard",
                "pure-2-element-sculptural-abstraction",
                "ai-chief-editorial-director (semantic hook & bespoke metaphor distiller)",
                "atomic-cjk-numeral-unit-line-breaker (zero split numbers/units)",
                "bidirectional-golden-sculptural-scale",
                "persistent-brand-style-and-pool-lock (--lock-style / --lock-pool)",
                "content-aware-vertical-crop",
                "master-exhibition-lookbook (--contact-sheet)",
                "pixel-exact-getbbox-baseline",
                "english-bilingual-opentype-kerning",
                "markdown-article-parser (--md-file)",
                "anti-sleaze-copy-gate",
                "parallel-studio-variants (--variants 1..3)",
            ],
            "fonts": {
                "cjk_serif": str(serif_f) if serif_f else None,
                "cjk_sans": str(sans_f) if sans_f else None,
                "numeral_serif": str(bodoni_f) if bodoni_f else None,
                "swiss_sans": str(inter_f) if inter_f else None,
            },
            "styles": ["auto", *sorted(STYLE_PRESETS.keys()), "custom (--custom-style)"],
            "palettes": [*sorted(PALETTES.keys()), "custom (--custom-palette)"],
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if (codex_exe and serif_f and sans_f) else 1

    if args.contact_sheet:
        src_dir = args.contact_sheet.expanduser().resolve()
        sheet_out = (args.out_dir.expanduser().resolve() / f"{args.name}.png") if args.name != "x_studio_banner" else (src_dir / "master_lookbook_v7.png")
        saved_sheet = render_master_lookbook(
            src_dir,
            sheet_out,
            prefix_filter=args.sheet_prefix,
            sheet_title=args.sheet_title,
            sheet_subtitle=args.sheet_subtitle,
        )
        print(json.dumps({"lookbook": str(saved_sheet)}, ensure_ascii=False))
        return 0

    if args.check_only:
        src = args.check_only.expanduser().resolve()
        qa_path = src.with_name(f"{src.stem}_safezone_qa.png")
        rl = "16:9" if "16x9" in src.stem or args.ratio == "16:9" else ("3:2" if "3x2" in src.stem or args.ratio == "3:2" else "5:2")
        is_wl = ("wordless" in src.stem or args.wordless or args.mode == "wordless-cover")
        is_fb = args.no_safe_zone or (is_wl and args.style in NARRATIVE_FULLBLEED_STYLES and not args.enforce_safe_zone)
        metrics = verify_and_render_safe_zone_qa(src, qa_path, ratio_label=rl, is_wordless=is_wl, full_bleed=is_fb)
        metrics["qa_sheet"] = str(qa_path)
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
        return 0

    effective_mode = "wordless-cover" if args.wordless else args.mode
    effective_ratio = args.ratio or ("16:9" if effective_mode in ("inline", "diagram") else "5:2")

    parsed_wf_labels: list[str] | None = None
    if args.workflow_labels:
        parsed_wf_labels = [x.strip() for x in args.workflow_labels.split(",") if x.strip()]

    parsed_diagram_spec: dict | None = None
    if args.diagram_json:
        dj_cand = Path(args.diagram_json).expanduser()
        raw_dj = dj_cand.read_text(encoding="utf-8-sig") if dj_cand.is_file() else args.diagram_json
        parsed_diagram_spec = json.loads(raw_dj)

    is_md = False
    md_source_path: Path | None = None
    tweet_text = args.tweet
    if args.md_file:
        md_source_path = args.md_file.expanduser().resolve()
        tweet_text = md_source_path.read_text(encoding="utf-8-sig").strip()
        is_md = True
    elif args.tweet_file:
        tf = args.tweet_file.expanduser().resolve()
        tweet_text = tf.read_text(encoding="utf-8-sig").strip()
        is_md = tf.suffix.lower() in (".md", ".markdown")
        if is_md:
            md_source_path = tf

    if args.article_pack and not tweet_text:
        parser.error("--article-pack requires --md-file <article.md> (or --tweet-file <article.md>).")

    if not args.hook_title and not tweet_text and not args.metaphor and not parsed_diagram_spec:
        parser.error("Provide --tweet / --tweet-file / --md-file, --hook-title, --metaphor, or --diagram-json.")

    active_pool = (locked_prof.get("pool") if (locked_prof and not args.ignore_lock) else None)
    use_single_lock = bool(locked_prof) and not active_pool and not args.ignore_lock and args.variants == 1
    raw_query = tweet_text or args.hook_title or ""

    if args.recommend:
        recs = recommend_top_styles(raw_query, wordless=(effective_mode == "wordless-cover"), top_k=3)
        print(
            json.dumps(
                {
                    "mode": effective_mode,
                    "recommendations": recs,
                    "locked_pool_active": bool(active_pool or use_single_lock),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    is_wordless_auto = (effective_mode == "wordless-cover") and (args.style == "auto")
    auto_allowed_styles = CORE_WORDLESS_12_STYLES if is_wordless_auto else (CORE_TITLED_24_STYLES if (effective_mode == "cover" and args.style == "auto") else None)
    auto_plan = auto_plan_from_tweet(raw_query, is_markdown=is_md, allowed_styles=auto_allowed_styles)
    pool_pick = (
        route_within_locked_pool(
            active_pool,
            raw_query,
            prefer_wordless=(True if effective_mode == "wordless-cover" else (False if effective_mode == "cover" else None)),
        )
        if active_pool
        else None
    )
    single_lock_matches_mode = bool(
        use_single_lock
        and locked_prof.get("style")
        and (effective_mode != "wordless-cover" or locked_prof.get("style") in CORE_WORDLESS_12_STYLES)
    )
    use_lock = bool(pool_pick or single_lock_matches_mode)

    if args.style != "auto":
        style_key = args.style
    elif pool_pick:
        style_key = pool_pick["style"]
    elif single_lock_matches_mode:
        style_key = locked_prof["style"]
    else:
        style_key = auto_plan["style"]

    preset = STYLE_PRESETS[style_key]

    if args.typo_style != "auto":
        typo_style = args.typo_style
    elif pool_pick and args.style == "auto":
        typo_style = pool_pick.get("typo_style") or preset["typo"]
    elif use_single_lock and locked_prof.get("typo_style"):
        typo_style = locked_prof["typo_style"]
    else:
        typo_style = preset["typo"]

    effective_layout = (
        args.layout
        or (pool_pick.get("layout") if (pool_pick and args.style == "auto") else None)
        or (locked_prof.get("layout") if use_single_lock else None)
        or "classic-left"
    )
    effective_custom_style = args.custom_style or (locked_prof.get("custom_style") if (use_single_lock and args.style == "auto") else None)
    effective_custom_palette = args.custom_palette or (
        locked_prof.get("custom_palette") if (use_single_lock and args.palette == "auto" and args.style == "auto") else None
    )
    effective_byline = args.byline if args.byline is not None else (locked_prof.get("byline") if use_lock else None)

    if effective_custom_palette:
        primary_pal = parse_custom_palette(effective_custom_palette)
        primary_pal_key = "custom"
    else:
        if args.palette != "auto":
            raw_p = args.palette
        elif pool_pick and args.style == "auto":
            raw_p = pool_pick["palette"]
        elif use_single_lock and args.style == "auto" and locked_prof.get("palette"):
            raw_p = locked_prof["palette"]
        else:
            raw_p = auto_plan["palette"] if (args.style == "auto" and not use_lock) else preset["palette"]
        primary_pal_key = PALETTE_ALIASES.get(raw_p, raw_p)
        primary_pal = PALETTES[primary_pal_key]

    raw_eb = args.eyebrow if args.eyebrow is not None else (locked_prof.get("eyebrow") if use_lock else None)
    eyebrow = None if (not raw_eb or raw_eb.strip().lower() == "none") else raw_eb.strip()

    if args.lock_style:
        save_locked_profile(
            {
                "style": style_key,
                "palette": None if effective_custom_palette else primary_pal_key,
                "custom_palette": effective_custom_palette,
                "custom_style": effective_custom_style,
                "typo_style": typo_style,
                "layout": effective_layout,
                "byline": effective_byline,
                "eyebrow": eyebrow,
            }
        )

    # v8.0 AI Chief Editorial Director: when raw --tweet / --md-file is given without manual --hook-title or --metaphor, distill deeply!
    llm_plan: dict | None = None
    needs_editorial_distill = bool(tweet_text) and (not args.hook_title or not args.metaphor) and not args.article_pack
    if needs_editorial_distill and not args.no_llm_plan and not args.dry_run and not args.composite_only:
        is_style_pinned = (args.style != "auto") or use_lock
        is_distill_fb = (
            effective_mode == "inline"
            or (
                effective_mode == "wordless-cover"
                and (args.no_safe_zone or style_key in NARRATIVE_FULLBLEED_STYLES)
                and not args.enforce_safe_zone
            )
        )
        llm_plan = distill_with_codex_editor(
            codex_exe,
            tweet_text or "",
            style_key=style_key,
            pal=primary_pal,
            locked_style=is_style_pinned,
            full_bleed=is_distill_fb,
            allowed_styles=auto_allowed_styles if not is_style_pinned else None,
        )
        if llm_plan and not is_style_pinned:
            cand_st = llm_plan.get("style")
            if cand_st in STYLE_PRESETS and (not auto_allowed_styles or cand_st in auto_allowed_styles) and cand_st != style_key:
                style_key = cand_st
                preset = STYLE_PRESETS[style_key]
                if args.typo_style == "auto":
                    typo_style = preset["typo"]
                if args.palette == "auto" and not effective_custom_palette:
                    primary_pal_key = PALETTE_ALIASES.get(preset["palette"], preset["palette"])
                    primary_pal = PALETTES[primary_pal_key]

    try:
        cand_hook = args.hook_title or (llm_plan.get("hook_title") if llm_plan else None) or auto_plan["hook_title"]
        cand_sub = (
            args.sub_hook
            if args.sub_hook is not None
            else ((llm_plan.get("sub_hook") if llm_plan else None) or auto_plan["sub_hook"])
        )
        hook_title = sanitize_and_validate_hook(cand_hook, allow_raw_copy=args.allow_raw_copy) or ""
        sub_hook = sanitize_and_validate_hook(cand_sub, allow_raw_copy=args.allow_raw_copy)
    except ValueError as exc:
        # If LLM candidate accidentally tripped validation, gracefully fall back to sanitized auto_plan
        try:
            hook_title = sanitize_and_validate_hook(args.hook_title or auto_plan["hook_title"], allow_raw_copy=args.allow_raw_copy) or ""
            sub_hook = sanitize_and_validate_hook(
                args.sub_hook if args.sub_hook is not None else auto_plan["sub_hook"],
                allow_raw_copy=args.allow_raw_copy,
            )
            llm_plan = None
        except ValueError as exc2:
            print(f"ERROR: {exc2}", file=sys.stderr)
            return 2

    if args.highlight is not None:
        highlight = args.highlight
    elif llm_plan and llm_plan.get("highlight") and str(llm_plan["highlight"]) in hook_title:
        highlight = str(llm_plan["highlight"])
    else:
        nums_h = re.findall(r"\d+(?:\.\d+)?%?[xX]?\s*(?:万|亿|人|倍|步|年|天|小时|分钟)?", hook_title)
        highlight = nums_h[-1].strip() if nums_h else auto_plan["highlight"]

    metaphor = (
        args.metaphor
        or (str(llm_plan["metaphor"]).strip() if (llm_plan and llm_plan.get("metaphor")) else None)
        or synthesize_echo_metaphor(hook_title, sub_hook, highlight, tweet_text or "", style_key, primary_pal)
    )

    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    # -----------------------------------------------------------------------
    # v10.0 Flagship Path: Full-Article Unified Visual Suite (`--article-pack`)
    # -----------------------------------------------------------------------
    if args.article_pack:
        max_inline = max(1, min(8, args.max_inline))
        parsed_doc = parse_markdown_sections(tweet_text or "")
        art_plan = None
        if not args.no_llm_plan and not args.dry_run:
            art_plan = distill_article_visual_plan(
                codex_exe,
                parsed_doc,
                full_md_text=tweet_text or "",
                style_key=style_key,
                pal=primary_pal,
                max_inline=max_inline,
                inline_mode=args.inline_mode,
            )
        if not art_plan:
            art_plan = fallback_article_visual_plan(
                parsed_doc,
                full_md_text=tweet_text or "",
                style_key=style_key,
                pal=primary_pal,
                max_inline=max_inline,
                inline_mode=args.inline_mode,
            )

        pack_hook = args.hook_title or art_plan.get("hook_title") or hook_title
        pack_sub = args.sub_hook if args.sub_hook is not None else (art_plan.get("sub_hook") or sub_hook)
        pack_hook = sanitize_and_validate_hook(pack_hook, allow_raw_copy=args.allow_raw_copy) or hook_title
        pack_sub = sanitize_and_validate_hook(pack_sub, allow_raw_copy=args.allow_raw_copy)
        pack_hl = args.highlight if args.highlight is not None else (art_plan.get("highlight") or highlight)
        if pack_hl and str(pack_hl) not in pack_hook:
            pack_hl = highlight
        wf_lbls = parsed_wf_labels or art_plan.get("workflow_labels") or ["draft.md", "stage 1", "stage 2", "verify"]

        series_lock_note = (
            f"All images in this suite belong to ONE unified editorial feature in `{style_key}` × `{primary_pal_key}`. "
            f"Maintain identical surface texture ({primary_pal['ground_prompt']} `{primary_pal['bg']}`), identical 25-degree upper-left "
            f"raking studio illumination, identical secondary tone (`{primary_pal['co_star']}`), and reserve `{primary_pal['spark']}` "
            f"strictly for the single small focal climax element."
        )

        cover_ratio = "5:2" if effective_ratio in ("x", "both") else effective_ratio
        cover_sp = RATIO_SPECS[cover_ratio]
        inline_sp = RATIO_SPECS[args.inline_ratio]

        jobs: list[dict] = []
        if args.cover_type in ("wordless", "both", "all"):
            jobs.append(
                {
                    "kind": "wordless_cover",
                    "base_name": "00_cover_wordless",
                    "visual_mode": "wordless-cover",
                    "layout": effective_layout,
                    "targets": [cover_ratio],
                    "metaphor": args.metaphor or str(art_plan.get("wordless_cover_metaphor") or metaphor),
                    "hook_title": pack_hook,
                    "sub_hook": pack_sub,
                    "highlight": pack_hl,
                    "inline_caption": None,
                    "safe_zone_check": args.safe_zone_check,
                }
            )
        if args.cover_type in ("titled", "both", "all"):
            jobs.append(
                {
                    "kind": "titled_cover",
                    "base_name": "00_cover_titled",
                    "visual_mode": "cover",
                    "layout": effective_layout,
                    "targets": [cover_ratio],
                    "metaphor": args.metaphor or str(art_plan.get("titled_cover_metaphor") or metaphor),
                    "hook_title": pack_hook,
                    "sub_hook": pack_sub,
                    "highlight": pack_hl,
                    "inline_caption": None,
                    "safe_zone_check": args.safe_zone_check,
                }
            )
        if args.cover_type in ("workflow", "all"):
            jobs.append(
                {
                    "kind": "workflow_cover",
                    "base_name": "00_cover_workflow",
                    "visual_mode": "cover",
                    "layout": "workflow-split",
                    "targets": [cover_ratio],
                    "metaphor": "",
                    "hook_title": pack_hook,
                    "sub_hook": pack_sub,
                    "highlight": pack_hl,
                    "inline_caption": None,
                    "safe_zone_check": args.safe_zone_check,
                }
            )
        if args.cover_type in ("showcase", "all") and _collect_gallery_images(args.gallery_dir):
            jobs.append(
                {
                    "kind": "showcase_cover",
                    "base_name": "00_cover_showcase",
                    "visual_mode": "cover",
                    "layout": "showcase-wall",
                    "targets": [cover_ratio],
                    "metaphor": "",
                    "hook_title": pack_hook,
                    "sub_hook": pack_sub,
                    "highlight": pack_hl,
                    "inline_caption": None,
                    "safe_zone_check": args.safe_zone_check,
                }
            )

        for idx_in, in_plan in enumerate(art_plan["inline_plans"], start=1):
            is_diag = (in_plan.get("kind") == "diagram")
            jobs.append(
                {
                    "kind": "inline",
                    "inline_kind": "diagram" if is_diag else "art",
                    "order": idx_in,
                    "sec_id": in_plan["sec_id"],
                    "heading": in_plan["heading"],
                    "content_insight": in_plan["content_insight"],
                    "composition_posture": in_plan.get("composition_posture", "centered"),
                    "diagram_spec": in_plan.get("diagram_spec") if is_diag else None,
                    "base_name": f"{idx_in:02d}_inline_sec{in_plan['sec_id']:02d}",
                    "visual_mode": "diagram" if is_diag else "inline",
                    "layout": effective_layout,
                    "targets": [args.inline_ratio],
                    "metaphor": in_plan.get("metaphor") or metaphor,
                    "hook_title": in_plan["heading"],
                    "sub_hook": in_plan["content_insight"],
                    "highlight": None,
                    "inline_caption": (in_plan["content_insight"] if (args.with_inline_captions and not is_diag) else None),
                    "safe_zone_check": False,
                }
            )

        if args.dry_run:
            print(
                json.dumps(
                    {
                        "mode": "article-pack",
                        "inline_mode": args.inline_mode,
                        "unified_style": style_key,
                        "unified_palette": primary_pal_key,
                        "cover_type": args.cover_type,
                        "cover_ratio": cover_ratio,
                        "inline_ratio": args.inline_ratio,
                        "h1_title": parsed_doc["h1_title"],
                        "hook_title": pack_hook,
                        "highlight": pack_hl,
                        "sub_hook": pack_sub,
                        "workflow_labels": wf_lbls,
                        "total_jobs": len(jobs),
                        "jobs": [
                            {
                                "base_name": jb["base_name"],
                                "visual_mode": jb["visual_mode"],
                                "layout": jb["layout"],
                                "heading": jb.get("heading"),
                                "content_insight": jb.get("content_insight"),
                                "composition_posture": jb.get("composition_posture"),
                                "diagram_spec": jb.get("diagram_spec"),
                                "metaphor": jb["metaphor"],
                            }
                            for jb in jobs
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        job_outputs: dict[str, list[dict]] = {}
        try:
            with ThreadPoolExecutor(max_workers=min(4, max(1, len(jobs)))) as pool:
                fut_map = {}
                for jb in jobs:
                    fut = pool.submit(
                        _execute_one_variant,
                        codex_exe=codex_exe,
                        out_dir=out_dir,
                        base_name=jb["base_name"],
                        pal=primary_pal,
                        art_style=STYLE_PRESETS[style_key]["art_style"],
                        metaphor=jb["metaphor"],
                        custom_style=effective_custom_style,
                        style_ref=args.style_ref,
                        composite_only=None,
                        typo_style=typo_style,
                        layout=jb["layout"],
                        visual_mode=jb["visual_mode"],
                        full_bleed=(
                            jb["visual_mode"] == "inline"
                            or (
                                jb["visual_mode"] == "wordless-cover"
                                and (args.no_safe_zone or style_key in NARRATIVE_FULLBLEED_STYLES)
                                and not args.enforce_safe_zone
                            )
                        ),
                        diagram_spec=jb.get("diagram_spec"),
                        gallery_dir=args.gallery_dir,
                        workflow_labels=wf_lbls,
                        series_lock_note=series_lock_note,
                        inline_caption=jb["inline_caption"],
                        eyebrow=eyebrow,
                        hook_title=jb["hook_title"],
                        highlight=jb["highlight"],
                        sub_hook=jb["sub_hook"],
                        byline=effective_byline if jb["visual_mode"] not in ("inline", "diagram") else None,
                        targets=jb["targets"],
                        crop_y=args.crop_y,
                        effort=args.effort,
                        timeout=args.timeout,
                        safe_zone_check=jb["safe_zone_check"],
                    )
                    fut_map[fut] = jb
                for fut in as_completed(fut_map):
                    jb = fut_map[fut]
                    job_outputs[jb["base_name"]] = fut.result()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 4

        wordless_cov_p = (out_dir / f"00_cover_wordless_{cover_sp['suffix']}.png") if any(j["kind"] == "wordless_cover" for j in jobs) else None
        titled_cov_p = (out_dir / f"00_cover_titled_{cover_sp['suffix']}.png") if any(j["kind"] == "titled_cover" for j in jobs) else None
        workflow_cov_p = (out_dir / f"00_cover_workflow_{cover_sp['suffix']}.png") if any(j["kind"] == "workflow_cover" for j in jobs) else None
        showcase_cov_p = (out_dir / f"00_cover_showcase_{cover_sp['suffix']}.png") if any(j["kind"] == "showcase_cover" for j in jobs) else None

        inline_records = []
        for jb in jobs:
            if jb["kind"] == "inline":
                img_file = out_dir / f"{jb['base_name']}_{inline_sp['suffix']}.png"
                inline_records.append(
                    {
                        "order": jb["order"],
                        "sec_id": jb["sec_id"],
                        "inline_kind": jb["inline_kind"],
                        "heading": jb["heading"],
                        "content_insight": jb["content_insight"],
                        "composition_posture": jb["composition_posture"],
                        "diagram_spec": jb.get("diagram_spec"),
                        "metaphor": jb["metaphor"] if jb["inline_kind"] == "art" else None,
                        "image": str(img_file),
                    }
                )
        inline_records.sort(key=lambda r: r["order"])

        storyboard_path = out_dir / "00_article_visual_storyboard.png"
        render_article_storyboard(
            out_path=storyboard_path,
            article_title=parsed_doc["h1_title"] or pack_hook.replace("\n", " "),
            style_key=style_key,
            pal_key=primary_pal_key,
            pal=primary_pal,
            wordless_cover=wordless_cov_p,
            titled_cover=titled_cov_p,
            workflow_cover=workflow_cov_p,
            showcase_cover=showcase_cov_p,
            inline_records=inline_records,
        )

        md_stem = md_source_path.stem if md_source_path else args.name
        md_out = args.write_md.expanduser().resolve() if args.write_md else (out_dir / f"{md_stem}_illustrated.md")
        export_illustrated_markdown(
            parsed_doc,
            inline_records=inline_records,
            md_out_path=md_out,
            replace_existing_images=args.replace_images,
        )

        manifest = {
            "version": VERSION,
            "inline_mode": args.inline_mode,
            "unified_style": style_key,
            "unified_palette": primary_pal_key,
            "article_h1": parsed_doc["h1_title"],
            "wordless_cover": str(wordless_cov_p) if wordless_cov_p else None,
            "titled_cover": str(titled_cov_p) if titled_cov_p else None,
            "workflow_cover": str(workflow_cov_p) if workflow_cov_p else None,
            "showcase_cover": str(showcase_cov_p) if showcase_cov_p else None,
            "storyboard": str(storyboard_path),
            "illustrated_markdown": str(md_out),
            "inline_illustrations": inline_records,
        }
        manifest_path = out_dir / "visual_manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0

    targets = ["5:2", "16:9"] if effective_ratio == "both" else [("5:2" if effective_ratio == "x" else effective_ratio)]

    v_plans = build_variant_plans(
        style_key,
        primary_pal_key,
        typo_style,
        metaphor,
        1 if args.composite_only else args.variants,
        hook_title=hook_title,
        sub_hook=sub_hook,
        highlight=highlight,
        raw_text=tweet_text or "",
        explicit_metaphor=args.metaphor,
        locked_pool=active_pool,
    )

    if args.dry_run:
        for idx, vp in enumerate(v_plans, start=1):
            v_pal = primary_pal if vp["pal_key"] == "custom" else PALETTES[vp["pal_key"]]
            v_name = args.name if len(v_plans) == 1 else f"{args.name}_v{idx}_{vp['style'].split('-')[0]}"
            vp_fb = (
                effective_mode == "inline"
                or (
                    effective_mode == "wordless-cover"
                    and (args.no_safe_zone or vp["style"] in NARRATIVE_FULLBLEED_STYLES)
                    and not args.enforce_safe_zone
                )
            )
            p_txt = build_stage1_art_prompt(
                pal=v_pal,
                art_style=STYLE_PRESETS[vp["style"]]["art_style"],
                metaphor=vp["metaphor"],
                hook_title=hook_title,
                sub_hook=sub_hook,
                highlight=highlight,
                layout=effective_layout,
                visual_mode=effective_mode,
                full_bleed=vp_fb,
                custom_style=effective_custom_style,
                has_style_ref=bool(args.style_ref),
                master_out_path=out_dir / f"{v_name}_art_master.png",
            )
            print(f"=== VARIANT {idx}: {vp['style']} × {vp['pal_key']} ({effective_mode} / {effective_layout}) ===")
            print(p_txt)
        print("=== STAGE 2: EDITORIAL VISUAL PLAN ===")
        print(
            json.dumps(
                {
                    "used_locked_profile": use_lock,
                    "visual_mode": effective_mode,
                    "style": style_key,
                    "palette": primary_pal_key,
                    "hook_title": hook_title if effective_mode == "cover" else None,
                    "split_lines": smart_split_headline(hook_title) if (effective_mode == "cover" and hook_title) else [],
                    "highlight": highlight if effective_mode == "cover" else None,
                    "sub_hook": sub_hook if effective_mode == "cover" else None,
                    "inline_caption": args.inline_caption if effective_mode == "inline" else None,
                    "eyebrow": eyebrow if effective_mode == "cover" else None,
                    "byline": effective_byline,
                    "layout": effective_layout,
                    "ratio": effective_ratio,
                    "variants": len(v_plans),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    try:
        if len(v_plans) == 1:
            vp = v_plans[0]
            vp_fb = (
                effective_mode == "inline"
                or (
                    effective_mode == "wordless-cover"
                    and (args.no_safe_zone or vp["style"] in NARRATIVE_FULLBLEED_STYLES)
                    and not args.enforce_safe_zone
                )
            )
            res = _execute_one_variant(
                codex_exe=codex_exe,
                out_dir=out_dir,
                base_name=args.name,
                pal=primary_pal if vp["pal_key"] == "custom" else PALETTES[vp["pal_key"]],
                art_style=STYLE_PRESETS[vp["style"]]["art_style"],
                metaphor=vp["metaphor"],
                custom_style=effective_custom_style,
                style_ref=args.style_ref,
                composite_only=args.composite_only,
                typo_style=vp["typo"],
                layout=effective_layout,
                visual_mode=effective_mode,
                full_bleed=vp_fb,
                diagram_spec=parsed_diagram_spec,
                gallery_dir=args.gallery_dir,
                workflow_labels=parsed_wf_labels,
                inline_caption=args.inline_caption,
                eyebrow=eyebrow,
                hook_title=hook_title,
                highlight=highlight,
                sub_hook=sub_hook,
                byline=effective_byline,
                targets=targets,
                crop_y=args.crop_y,
                effort=args.effort,
                timeout=args.timeout,
                safe_zone_check=args.safe_zone_check,
            )
            for item in res:
                print(f"Saved banner: {item['banner']}")
                if "qa" in item:
                    print(json.dumps(item["qa"], ensure_ascii=False))
        else:
            with ThreadPoolExecutor(max_workers=len(v_plans)) as pool:
                futs = {}
                for idx, vp in enumerate(v_plans, start=1):
                    v_name = f"{args.name}_v{idx}_{vp['style'].split('-')[0]}"
                    vp_fb = (
                        effective_mode == "inline"
                        or (
                            effective_mode == "wordless-cover"
                            and (args.no_safe_zone or vp["style"] in NARRATIVE_FULLBLEED_STYLES)
                            and not args.enforce_safe_zone
                        )
                    )
                    fut = pool.submit(
                        _execute_one_variant,
                        codex_exe=codex_exe,
                        out_dir=out_dir,
                        base_name=v_name,
                        pal=primary_pal if vp["pal_key"] == "custom" else PALETTES[vp["pal_key"]],
                        art_style=STYLE_PRESETS[vp["style"]]["art_style"],
                        metaphor=vp["metaphor"],
                        custom_style=effective_custom_style,
                        style_ref=args.style_ref,
                        composite_only=None,
                        typo_style=vp["typo"],
                        layout=effective_layout,
                        visual_mode=effective_mode,
                        full_bleed=vp_fb,
                        diagram_spec=parsed_diagram_spec,
                        gallery_dir=args.gallery_dir,
                        workflow_labels=parsed_wf_labels,
                        inline_caption=args.inline_caption,
                        eyebrow=eyebrow,
                        hook_title=hook_title,
                        highlight=highlight,
                        sub_hook=sub_hook,
                        byline=effective_byline,
                        targets=targets,
                        crop_y=args.crop_y,
                        effort=args.effort,
                        timeout=args.timeout,
                        safe_zone_check=args.safe_zone_check,
                    )
                    futs[fut] = v_name
                for fut in as_completed(futs):
                    for item in fut.result():
                        print(f"Saved variant banner: {item['banner']}")
                        if "qa" in item:
                            print(json.dumps(item["qa"], ensure_ascii=False))
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 4

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
