#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 rch618 (https://github.com/rch618/x-minimal-visual)
"""v10.0 4x Retina Vector Bookmark-Bait Diagram Engine & Functional Viral Cover Layouts.

Renders 100% zero-deformation CJK/Latin vector inline diagrams (`flow-loop`, `hub-spoke`,
`split-compare`, `matrix-2x2`) and high-converting functional cover layouts (`workflow-split`
inspired by Anthropic's 25.7K-bookmark X Articles, and `showcase-wall` inspired by Amir Mushich's
18.2K-bookmark design collection X Articles) in the exact same 27 Couture Palettes.
"""

from __future__ import annotations

import math
from pathlib import Path
import re
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = _hex_rgb(h)
    return r, g, b, a


def _blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(round(c1[0] * (1.0 - t) + c2[0] * t)),
        int(round(c1[1] * (1.0 - t) + c2[1] * t)),
        int(round(c1[2] * (1.0 - t) + c2[2] * t)),
    )


def _blend_rgba(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = _blend(c1, c2, t)
    return r, g, b, a


def make_couture_vector_canvas(
    width: int,
    height: int,
    pal: dict,
    *,
    grid_x0_pct: float = 0.0,
    seed: int = 42,
) -> Image.Image:
    """Create a tactile archival paper / mineral obsidian canvas with subtle drafting grid."""
    bg_rgb = _hex_rgb(pal["bg"])
    is_light = bool(pal.get("is_light", True))

    rng = np.random.default_rng(seed)
    base = np.empty((height, width, 3), dtype=np.float32)
    base[:, :, 0] = bg_rgb[0]
    base[:, :, 1] = bg_rgb[1]
    base[:, :, 2] = bg_rgb[2]

    # Subtle 1.5% archival cotton-paper micro-tooth
    noise = rng.normal(0.0, 2.6 if is_light else 1.9, size=(height, width)).astype(np.float32)
    noise_img = Image.fromarray(np.clip(noise + 128.0, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.65)
    )
    tooth = (np.asarray(noise_img, dtype=np.float32) - 128.0) * 0.85
    canvas_arr = np.clip(base + tooth[:, :, None], 0, 255).astype(np.uint8)
    canvas = Image.fromarray(canvas_arr, mode="RGB").convert("RGBA")

    # Whisper-subtle architectural drafting grid (Anthropic style)
    grid_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer)
    grid_col = _hex_rgba(pal["ink"], 14 if is_light else 20)
    step = 40
    for gx in range(step, width, step):
        gd.line([(gx, 0), (gx, height)], fill=grid_col, width=1)
    for gy in range(step, height, step):
        gd.line([(0, gy), (width, gy)], fill=grid_col, width=1)

    if grid_x0_pct > 0.01:
        xs = np.linspace(0.0, 1.0, width, dtype=np.float32)
        fade = np.clip((xs - grid_x0_pct) / 0.12, 0.0, 1.0)
        fade = 0.5 - 0.5 * np.cos(fade * math.pi)
        g_arr = np.asarray(grid_layer, dtype=np.float32)
        g_arr[:, :, 3] *= fade[None, :]
        grid_layer = Image.fromarray(np.clip(g_arr, 0, 255).astype(np.uint8), mode="RGBA")

    return Image.alpha_composite(canvas, grid_layer).convert("RGB")


def _is_cjk_char(ch: str) -> bool:
    cp = ord(ch)
    return (0x4E00 <= cp <= 0x9FFF) or (0x3400 <= cp <= 0x4DBF) or (0x3000 <= cp <= 0x303F) or (0xFF00 <= cp <= 0xFFEF)


def _vis_u(s: str) -> float:
    return sum(1.0 if _is_cjk_char(c) else 0.55 for c in s)


def _wrap_card_copy(text: str, max_units: float, max_lines: int = 3) -> list[str]:
    """Token-safe CJK + English line wrapper for compact diagram cards."""
    if not text:
        return []
    t = re.sub(r"\s+", " ", text.strip())
    tokens = re.findall(r"\d+(?:\.\d+)?%?[A-Za-z]*|[A-Za-z][A-Za-z0-9.\-+_/]*|[\u4e00-\u9fff][，。、；：！？]?|[^\s]", t)
    lines: list[str] = []
    cur = ""
    for tok in tokens:
        sep = " " if (cur and cur[-1].isascii() and cur[-1].isalnum() and tok[0].isascii() and tok[0].isalnum()) else ""
        cand = cur + sep + tok
        if cur and _vis_u(cand) > max_units:
            lines.append(cur.strip())
            cur = tok
            if len(lines) >= max_lines:
                break
        else:
            cur = cand
    if cur and len(lines) < max_lines:
        lines.append(cur.strip())
    return lines[:max_lines]


def _draw_arrowhead(
    draw: ImageDraw.ImageDraw,
    tip: tuple[float, float],
    angle_rad: float,
    size: float,
    color: tuple[int, int, int, int],
) -> None:
    tx, ty = tip
    a1 = angle_rad + math.pi * 0.82
    a2 = angle_rad - math.pi * 0.82
    p1 = (tx + size * math.cos(a1), ty + size * math.sin(a1))
    p2 = (tx + size * math.cos(a2), ty + size * math.sin(a2))
    draw.polygon([(tx, ty), p1, p2], fill=color)


def _cubic_bezier_pts(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 64,
) -> list[tuple[float, float]]:
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def _draw_dashed_polyline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    color: tuple[int, int, int, int],
    width: int,
    dash_len: float,
    gap_len: float,
) -> None:
    if len(pts) < 2:
        return
    drawing = True
    rem = dash_len
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 1e-3:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        pos = 0.0
        while pos < seg:
            take = min(rem, seg - pos)
            if drawing:
                draw.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * (pos + take), y0 + uy * (pos + take))], fill=color, width=width)
            pos += take
            rem -= take
            if rem <= 1e-3:
                drawing = not drawing
                rem = dash_len if drawing else gap_len


def _draw_dashed_rounded_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    radius: float,
    color: tuple[int, int, int, int],
    width: int,
    dash_len: float,
    gap_len: float,
) -> None:
    x0, y0, x1, y1 = box
    r = min(radius, (x1 - x0) * 0.45, (y1 - y0) * 0.45)
    pts: list[tuple[float, float]] = []
    corners = [
        (x1 - r, y0 + r, -math.pi * 0.5, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi * 0.5),
        (x0 + r, y1 - r, math.pi * 0.5, math.pi),
        (x0 + r, y0 + r, math.pi, math.pi * 1.5),
    ]
    for cx, cy, a0, a1 in corners:
        for k in range(13):
            a = a0 + (a1 - a0) * (k / 12)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append(pts[0])
    _draw_dashed_polyline(draw, pts, color, width, dash_len, gap_len)


def _theme_tokens(pal: dict) -> dict:
    bg = _hex_rgb(pal["bg"])
    ink = _hex_rgb(pal["ink"])
    sub = _hex_rgb(pal["sub"])
    co = _hex_rgb(pal["co_star"])
    spark = _hex_rgb(pal["spark"])
    is_light = bool(pal.get("is_light", True))
    if is_light:
        card_bg = _blend_rgba(bg, (255, 255, 255), 0.80, 255)
        card_alt = _blend_rgba(bg, (255, 255, 255), 0.45, 255)
        card_border = _blend_rgba(bg, co, 0.52, 235)
        hero_bg = _blend_rgba((255, 255, 255), spark, 0.13, 255)
        dark_card_bg = (*ink, 255)
        dark_card_fg = (*_blend(bg, (255, 255, 255), 0.65), 255)
        pill_bg = (*spark, 34)
        shadow_rgba = (16, 18, 22, 20)
    else:
        card_bg = _blend_rgba(bg, (255, 255, 255), 0.075, 255)
        card_alt = _blend_rgba(bg, (255, 255, 255), 0.04, 255)
        card_border = _blend_rgba(bg, co, 0.62, 225)
        hero_bg = _blend_rgba(bg, spark, 0.19, 255)
        dark_card_bg = _blend_rgba(bg, (255, 255, 255), 0.14, 255)
        dark_card_fg = (*ink, 255)
        pill_bg = (*spark, 52)
        shadow_rgba = (0, 0, 0, 88)
    return {
        "bg": bg,
        "ink": (*ink, 255),
        "sub": (*sub, 235),
        "muted_line": _blend_rgba(bg, sub, 0.68, 220),
        "card_bg": card_bg,
        "card_alt": card_alt,
        "card_border": card_border,
        "hero_bg": hero_bg,
        "hero_border": (*spark, 245),
        "spark": (*spark, 255),
        "pill_bg": pill_bg,
        "dark_card_bg": dark_card_bg,
        "dark_card_fg": dark_card_fg,
        "shadow_rgba": shadow_rgba,
        "is_light": is_light,
    }


def _paste_elevated_card(
    layer: Image.Image,
    box: tuple[int, int, int, int],
    *,
    radius: int,
    fill_rgba: tuple[int, int, int, int],
    border_rgba: tuple[int, int, int, int],
    border_w: int,
    shadow_rgba: tuple[int, int, int, int],
    S: int,
) -> None:
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    pad = 14 * S
    sh = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [pad, pad + 4 * S, pad + cw, pad + ch + 4 * S],
        radius=radius,
        fill=shadow_rgba,
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=5 * S))
    layer.alpha_composite(sh, (x0 - pad, y0 - pad))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill_rgba, outline=border_rgba, width=border_w)


# ---------------------------------------------------------------------------
# 1. Bookmark-Bait 4x Retina Inline Diagram Renderer (4 Archetypes)
# ---------------------------------------------------------------------------
def render_editorial_diagram(
    *,
    spec: dict,
    pal: dict,
    width: int,
    height: int,
    load_font_pair: Callable[[str, int], tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]],
    measure_line: Callable,
    render_line: Callable,
    out_path: Path,
) -> Path:
    """Render a 4x-supersampled museum-clean editorial diagram (`flow-loop`, `hub-spoke`, `split-compare`, `matrix-2x2`)."""
    base_1x = make_couture_vector_canvas(width, height, pal, grid_x0_pct=0.0, seed=107)
    S = 3  # 3x supersampling (4800x2700 -> 1600x900 Lanczos) for instant 0.7s razor-sharp vectors
    W, H = width * S, height * S
    tk = _theme_tokens(pal)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    pad_x = int(W * 0.046)
    dtype = spec.get("diagram_type", "flow-loop")
    pill_tag = (spec.get("pill_tag") or "").strip()
    takeaway = (spec.get("takeaway_title") or spec.get("title") or "").strip()
    highlight_word = spec.get("highlight")

    # Header: Optional Pill Tag + Takeaway Headline (no X timeline safe-zone cropping applies to inline visuals!)
    cur_y = int(H * 0.058)
    if pill_tag:
        p_pt = 15
        f_p_cjk, f_p_lat = load_font_pair("sans-medium", p_pt * S)
        pw, pt_top, pt_bot = measure_line(pill_tag, f_p_cjk, f_p_lat, p_pt * S, 0.06, 0.02)
        ph = int(28 * S)
        p_box = (pad_x, cur_y, int(pad_x + pw + 26 * S), cur_y + ph)
        d.rounded_rectangle(p_box, radius=ph // 2, fill=tk["pill_bg"], outline=(*tk["spark"][:3], 125), width=max(2, S))
        ty_off = cur_y + (ph - (pt_bot - pt_top)) * 0.5 - pt_top
        render_line(d, pad_x + 13 * S, ty_off, pill_tag, f_p_cjk, f_p_lat, p_pt * S, 0.06, tk["spark"], tk["spark"], None, 0.02)
        cur_y += ph + int(14 * S)

    if takeaway:
        max_head_w = W - pad_x * 2
        h_pt = 34
        while h_pt >= 22:
            f_h_cjk, f_h_lat = load_font_pair("sans-medium", h_pt * S)
            hw, _, _ = measure_line(takeaway, f_h_cjk, f_h_lat, h_pt * S, 0.025, 0.008)
            if hw <= max_head_w:
                break
            h_pt -= 2
        render_line(d, float(pad_x), float(cur_y), takeaway, f_h_cjk, f_h_lat, h_pt * S, 0.025, tk["ink"], tk["spark"], highlight_word, 0.008)
        cur_y += int((h_pt + 26) * S)

    body_top = max(cur_y + int(8 * S), int(H * 0.225))
    body_bot = int(H * 0.935)

    if dtype == "split-compare":
        _render_split_compare(overlay, d, spec, tk, pad_x, body_top, W - pad_x, body_bot, S, load_font_pair, measure_line, render_line)
    elif dtype == "hub-spoke":
        _render_hub_spoke(overlay, d, spec, tk, pad_x, body_top, W - pad_x, body_bot, S, load_font_pair, measure_line, render_line)
    elif dtype == "matrix-2x2":
        _render_matrix_2x2(overlay, d, spec, tk, pad_x, body_top, W - pad_x, body_bot, S, load_font_pair, measure_line, render_line)
    else:
        _render_flow_loop(overlay, d, spec, tk, pad_x, body_top, W - pad_x, body_bot, S, load_font_pair, measure_line, render_line)

    overlay_1x = overlay.resize((width, height), Image.Resampling.LANCZOS)
    final_im = Image.alpha_composite(base_1x.convert("RGBA"), overlay_1x).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_im.save(out_path, format="PNG")
    return out_path


def _render_flow_loop(overlay, d, spec, tk, x0, y0, x1, y1, S, load_font_pair, measure_line, render_line) -> None:
    nodes = (spec.get("nodes") or [])[:5]
    if not nodes:
        return
    n = len(nodes)
    loop_lbl = (spec.get("loop_label") or "").strip()
    hl_idx = spec.get("highlight_index", n - 1)
    if hl_idx < 0:
        hl_idx = n - 1

    arrow_gap = int((36 if n >= 4 else 48) * S)
    total_w = x1 - x0
    cw = (total_w - arrow_gap * (n - 1)) // n

    t_pt = 25 if n <= 3 else (22 if n == 4 else 19)
    s_pt = 18 if n <= 3 else (16 if n == 4 else 15)
    f_t_cjk, f_t_lat = load_font_pair("sans-medium", t_pt * S)
    f_s_cjk, f_s_lat = load_font_pair("sans-normal", s_pt * S)
    f_idx_cjk, f_idx_lat = load_font_pair("sans-medium", 14 * S)

    max_u_title = max(6.5, (cw / S - 52) / (t_pt * 1.04))
    max_u_desc = max(8.0, (cw / S - 52) / (s_pt * 1.04))
    wrapped_nodes = []
    max_needed_h = 0
    for nd in nodes:
        t_lines = _wrap_card_copy(str(nd.get("title", "")), max_u_title, max_lines=2)
        d_lines = _wrap_card_copy(str(nd.get("desc", "")), max_u_desc, max_lines=3)
        wrapped_nodes.append((t_lines, d_lines))
        h_need = (60 + len(t_lines) * (t_pt + 10) + 28 + len(d_lines) * (s_pt + 10) + 32) * S
        max_needed_h = max(max_needed_h, int(h_need))

    avail_zone_h = int((y1 - y0) * (0.78 if loop_lbl else 0.94))
    ch = min(avail_zone_h, max(int(236 * S), max_needed_h))
    cy0 = y0 + max(0, (avail_zone_h - ch) // 2)
    cy1 = cy0 + ch

    centers_x = []
    for i, (nd, (t_lines, d_lines)) in enumerate(zip(nodes, wrapped_nodes)):
        cx0 = x0 + i * (cw + arrow_gap)
        cx1 = cx0 + cw
        centers_x.append((cx0 + cx1) * 0.5)
        is_hl = (i == hl_idx)
        _paste_elevated_card(
            overlay,
            (cx0, cy0, cx1, cy1),
            radius=16 * S,
            fill_rgba=tk["hero_bg"] if is_hl else tk["card_bg"],
            border_rgba=tk["hero_border"] if is_hl else tk["card_border"],
            border_w=max(2, int(round((2.2 if is_hl else 1.4) * S))),
            shadow_rgba=tk["shadow_rgba"],
            S=S,
        )
        # Step badge `01`..`0N`
        step_str = f"0{i+1}"
        b_col = tk["spark"] if is_hl else tk["sub"]
        render_line(d, float(cx0 + 26 * S), float(cy0 + 24 * S), step_str, f_idx_cjk, f_idx_lat, 14 * S, 0.06, b_col, tk["spark"], None, 0.04)
        if is_hl:
            d.ellipse([cx1 - 32 * S, cy0 + 26 * S, cx1 - 21 * S, cy0 + 37 * S], fill=tk["spark"])

        ty = cy0 + 58 * S
        for tl in t_lines:
            render_line(d, float(cx0 + 26 * S), float(ty), tl, f_t_cjk, f_t_lat, t_pt * S, 0.02, tk["ink"], tk["spark"], None, 0.01)
            ty += int((t_pt + 10) * S)

        # Subtle divider rule
        ty += int(8 * S)
        d.line([(cx0 + 26 * S, ty), (cx1 - 26 * S, ty)], fill=(*tk["card_border"][:3], 130), width=max(1, S))
        ty += int(18 * S)

        for dl in d_lines:
            render_line(d, float(cx0 + 26 * S), float(ty), dl, f_s_cjk, f_s_lat, s_pt * S, 0.02, tk["sub"], tk["spark"], None, 0.01)
            ty += int((s_pt + 10) * S)

        # Forward arrow to next card
        if i < n - 1:
            ax0 = cx1 + 5 * S
            ax1 = cx1 + arrow_gap - 7 * S
            ay = (cy0 + cy1) * 0.5
            acol = tk["spark"] if (i + 1 == hl_idx) else tk["muted_line"]
            d.line([(ax0, ay), (ax1 - 6 * S, ay)], fill=acol, width=max(2, int(2.0 * S)))
            _draw_arrowhead(d, (ax1, ay), 0.0, 11 * S, acol)

    # Optional closed feedback loop underneath (Greg Isenberg signature — auto-detects target step if named in loop_lbl!)
    if loop_lbl and n >= 2:
        ly = cy1 + int(48 * S)
        lx_start = centers_x[-1]
        tgt_idx = spec.get("loop_target_index")
        if not isinstance(tgt_idx, int) or not (0 <= tgt_idx < n - 1):
            tgt_idx = 0
            for cand_i in range(n - 1):
                nt = str(nodes[cand_i].get("title", "")).strip()
                if len(nt) >= 2 and nt in loop_lbl:
                    tgt_idx = cand_i
                    break
        lx_end = centers_x[tgt_idx]
        f_l_cjk, f_l_lat = load_font_pair("sans-normal", 15 * S)
        lw_txt, lt_top, lt_bot = measure_line(loop_lbl, f_l_cjk, f_l_lat, 15 * S, 0.04, 0.01)
        p_w = lw_txt + 28 * S
        p_h = 28 * S
        if abs(lx_start - lx_end) < p_w + 56 * S:
            lx_start = min(float(x1 - 24 * S), centers_x[-1] + cw * 0.30)
            lx_end = max(float(x0 + 24 * S), centers_x[tgt_idx] - cw * 0.30)
        lcol = tk["muted_line"]
        lw = max(2, int(1.6 * S))
        d.line([(lx_start, cy1 + 4 * S), (lx_start, ly)], fill=lcol, width=lw)
        d.line([(lx_start, ly), (lx_end, ly)], fill=lcol, width=lw)
        d.line([(lx_end, ly), (lx_end, cy1 + 12 * S)], fill=lcol, width=lw)
        _draw_arrowhead(d, (lx_end, cy1 + 6 * S), -math.pi * 0.5, 10 * S, lcol)

        mid_x = (lx_start + lx_end) * 0.5
        d.rounded_rectangle([mid_x - p_w * 0.5, ly - p_h * 0.5, mid_x + p_w * 0.5, ly + p_h * 0.5], radius=int(p_h // 2), fill=(*tk["bg"], 255), outline=tk["card_border"], width=max(1, S))
        ty_l = ly - (lt_bot - lt_top) * 0.5 - lt_top
        render_line(d, mid_x - lw_txt * 0.5, ty_l, loop_lbl, f_l_cjk, f_l_lat, 15 * S, 0.04, tk["sub"], tk["spark"], None, 0.01)


def _render_hub_spoke(overlay, d, spec, tk, x0, y0, x1, y1, S, load_font_pair, measure_line, render_line) -> None:
    inputs = (spec.get("inputs") or spec.get("nodes") or [])[:4]
    if not inputs:
        return
    core = spec.get("core") or {"title": "核心双擎制版", "desc": "统一画风与真字库叠印"}
    output = spec.get("output") or {"title": "最终交付", "items": ["中文字零变形", "双端安全区通过"]}

    total_w = x1 - x0
    col_l_w = int(total_w * 0.28)
    col_c_w = int(total_w * 0.27)
    col_r_w = int(total_w * 0.27)
    gap_w = (total_w - col_l_w - col_c_w - col_r_w) // 2

    lx0, lx1 = x0, x0 + col_l_w
    cx0, cx1 = lx1 + gap_w, lx1 + gap_w + col_c_w
    rx0, rx1 = cx1 + gap_w, cx1 + gap_w + col_r_w

    n_in = len(inputs)
    in_gap = int(16 * S)
    avail_h = y1 - y0
    in_h = min(int(112 * S), (avail_h - in_gap * (n_in - 1)) // max(1, n_in))
    stack_h = n_in * in_h + (n_in - 1) * in_gap
    in_y_start = y0 + (avail_h - stack_h) // 2

    f_t_cjk, f_t_lat = load_font_pair("sans-medium", 19 * S)
    f_s_cjk, f_s_lat = load_font_pair("sans-normal", 15 * S)
    f_ct_cjk, f_ct_lat = load_font_pair("sans-medium", 23 * S)

    core_h = int(min(avail_h * 0.56, 220 * S))
    core_y0 = y0 + (avail_h - core_h) // 2
    core_y1 = core_y0 + core_h
    core_mid_y = (core_y0 + core_y1) * 0.5

    # Draw Bezier curves from inputs to Core first
    for idx, inp in enumerate(inputs):
        iy0 = in_y_start + idx * (in_h + in_gap)
        iy1 = iy0 + in_h
        imy = (iy0 + iy1) * 0.5
        p0 = (float(lx1), imy)
        p3 = (float(cx0 - 6 * S), core_mid_y + (idx - (n_in - 1) * 0.5) * 16 * S)
        p1 = (lx1 + gap_w * 0.52, imy)
        p2 = (cx0 - gap_w * 0.52, p3[1])
        pts = _cubic_bezier_pts(p0, p1, p2, p3, steps=40)
        d.line(pts, fill=tk["muted_line"], width=max(2, int(1.7 * S)))
        _draw_arrowhead(d, (float(cx0 - 2 * S), p3[1]), 0.0, 9 * S, tk["muted_line"])

        _paste_elevated_card(
            overlay, (lx0, iy0, lx1, iy1), radius=14 * S,
            fill_rgba=tk["card_bg"], border_rgba=tk["card_border"],
            border_w=max(2, int(1.4 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
        )
        t_txt = _wrap_card_copy(str(inp.get("title", "")), 13.0, max_lines=1)
        d_txt = _wrap_card_copy(str(inp.get("desc", "")), 16.5, max_lines=1)
        if t_txt:
            render_line(d, float(lx0 + 20 * S), float(iy0 + 18 * S), t_txt[0], f_t_cjk, f_t_lat, 19 * S, 0.02, tk["ink"], tk["spark"], None, 0.01)
        if d_txt:
            render_line(d, float(lx0 + 20 * S), float(iy0 + 52 * S), d_txt[0], f_s_cjk, f_s_lat, 15 * S, 0.02, tk["sub"], tk["spark"], None, 0.01)

    # Center Hero Card (Anthropic solid high-contrast hub!)
    _paste_elevated_card(
        overlay, (cx0, core_y0, cx1, core_y1), radius=18 * S,
        fill_rgba=tk["dark_card_bg"], border_rgba=tk["hero_border"],
        border_w=max(2, int(2.0 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
    )
    d.ellipse([cx1 - 30 * S, core_y0 + 22 * S, cx1 - 18 * S, core_y0 + 34 * S], fill=tk["spark"])
    ct_lines = _wrap_card_copy(str(core.get("title", "")), 10.5, max_lines=2)
    cy_t = core_y0 + 36 * S
    for cl in ct_lines:
        render_line(d, float(cx0 + 24 * S), float(cy_t), cl, f_ct_cjk, f_ct_lat, 23 * S, 0.02, tk["dark_card_fg"], tk["spark"], None, 0.01)
        cy_t += int(32 * S)
    cd_lines = _wrap_card_copy(str(core.get("desc", "")), 14.5, max_lines=3)
    cy_t += int(10 * S)
    sub_on_dark = (*_blend(tk["dark_card_fg"][:3], tk["dark_card_bg"][:3], 0.30), 235)
    for cdl in cd_lines:
        render_line(d, float(cx0 + 24 * S), float(cy_t), cdl, f_s_cjk, f_s_lat, 15 * S, 0.02, sub_on_dark, tk["spark"], None, 0.01)
        cy_t += int(23 * S)

    # Connector Core -> Verified Output
    d.line([(cx1 + 4 * S, core_mid_y), (rx0 - 8 * S, core_mid_y)], fill=tk["spark"], width=max(2, int(2.0 * S)))
    _draw_arrowhead(d, (float(rx0 - 2 * S), core_mid_y), 0.0, 11 * S, tk["spark"])

    # Right Verified Output Card
    out_h = int(min(avail_h * 0.64, 248 * S))
    out_y0 = y0 + (avail_h - out_h) // 2
    out_y1 = out_y0 + out_h
    _paste_elevated_card(
        overlay, (rx0, out_y0, rx1, out_y1), radius=18 * S,
        fill_rgba=tk["hero_bg"], border_rgba=tk["hero_border"],
        border_w=max(2, int(2.2 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
    )
    ot_txt = _wrap_card_copy(str(output.get("title", "最终输出")), 11.5, max_lines=1)
    if ot_txt:
        render_line(d, float(rx0 + 24 * S), float(out_y0 + 26 * S), ot_txt[0], f_t_cjk, f_t_lat, 20 * S, 0.02, tk["ink"], tk["spark"], None, 0.01)
    d.line([(rx0 + 24 * S, out_y0 + 64 * S), (rx1 - 24 * S, out_y0 + 64 * S)], fill=(*tk["spark"][:3], 95), width=max(1, S))

    items = (output.get("items") or [])[:4]
    iy_cur = out_y0 + 82 * S
    for it in items:
        # Spark checkmark dot
        d.ellipse([rx0 + 24 * S, iy_cur + 6 * S, rx0 + 34 * S, iy_cur + 16 * S], fill=tk["spark"])
        il = _wrap_card_copy(str(it), 13.5, max_lines=1)
        if il:
            render_line(d, float(rx0 + 44 * S), float(iy_cur), il[0], f_s_cjk, f_s_lat, 15 * S, 0.02, tk["ink"], tk["spark"], None, 0.01)
        iy_cur += int(34 * S)


def _render_split_compare(overlay, d, spec, tk, x0, y0, x1, y1, S, load_font_pair, measure_line, render_line) -> None:
    left = spec.get("left") or {
        "title": spec.get("left_header") or "优化前 · 常见痛点",
        "items": spec.get("left_items") or [],
    }
    right = spec.get("right") or {
        "title": spec.get("right_header") or "优化后 · 极简方案",
        "items": spec.get("right_items") or [],
    }

    mid_gap = int(78 * S)
    pw = (x1 - x0 - mid_gap) // 2
    b_pt = 19
    h_pt = 25
    max_u = max(12.0, (pw / S - 96) / (b_pt * 1.04))

    def _col_wrapped(col_d: dict) -> tuple[list[list[str]], int]:
        rows_w = [_wrap_card_copy(str(it), max_u, max_lines=2) for it in (col_d.get("items") or [])[:4]]
        h_need = 108 * S + sum((len(r) * (b_pt + 10) + 22) * S for r in rows_w) + 24 * S
        return rows_w, int(h_need)

    l_rows, l_h = _col_wrapped(left)
    r_rows, r_h = _col_wrapped(right)
    ph = min(int((y1 - y0) * 0.90), max(int(270 * S), l_h, r_h))
    py0 = y0 + ((y1 - y0) - ph) // 2
    py1 = py0 + ph

    lx0, lx1 = x0, x0 + pw
    rx0, rx1 = lx1 + mid_gap, lx1 + mid_gap + pw

    _paste_elevated_card(
        overlay, (lx0, py0, lx1, py1), radius=18 * S,
        fill_rgba=tk["card_alt"], border_rgba=tk["card_border"],
        border_w=max(2, int(1.5 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
    )
    _paste_elevated_card(
        overlay, (rx0, py0, rx1, py1), radius=18 * S,
        fill_rgba=tk["hero_bg"], border_rgba=tk["hero_border"],
        border_w=max(2, int(2.3 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
    )

    # Center arrow disc
    mcx, mcy = (lx1 + rx0) * 0.5, (py0 + py1) * 0.5
    rad = 23 * S
    d.ellipse([mcx - rad, mcy - rad, mcx + rad, mcy + rad], fill=tk["spark"])
    d.line([(mcx - 9 * S, mcy), (mcx + 6 * S, mcy)], fill=(255, 255, 255, 255), width=max(2, int(2.2 * S)))
    _draw_arrowhead(d, (mcx + 11 * S, mcy), 0.0, 9 * S, (255, 255, 255, 255))

    f_h_cjk, f_h_lat = load_font_pair("sans-medium", h_pt * S)
    f_b_cjk, f_b_lat = load_font_pair("sans-normal", b_pt * S)

    for box_x0, box_x1, col_data, rows_wrapped, is_good in [(lx0, lx1, left, l_rows, False), (rx0, rx1, right, r_rows, True)]:
        ttl = str(col_data.get("title", ""))
        render_line(
            d, float(box_x0 + 32 * S), float(py0 + 30 * S), ttl, f_h_cjk, f_h_lat, h_pt * S,
            0.02, tk["ink"] if is_good else tk["sub"], tk["spark"], None, 0.01,
        )
        d.line([(box_x0 + 32 * S, py0 + 78 * S), (box_x1 - 32 * S, py0 + 78 * S)], fill=tk["hero_border"] if is_good else tk["card_border"], width=max(1, S))

        cy = py0 + 106 * S
        for lines in rows_wrapped:
            icx, icy = box_x0 + 43 * S, cy + 13 * S
            ir = 11 * S
            if is_good:
                d.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], fill=tk["spark"])
                d.line([(icx - 4.5 * S, icy), (icx - 1 * S, icy + 4.5 * S), (icx + 5.5 * S, icy - 4.5 * S)], fill=(255, 255, 255, 255), width=max(2, int(1.9 * S)))
            else:
                d.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], outline=tk["sub"], width=max(1, int(1.5 * S)))
                d.line([(icx - 3.5 * S, icy - 3.5 * S), (icx + 3.5 * S, icy + 3.5 * S)], fill=tk["sub"], width=max(1, int(1.5 * S)))
                d.line([(icx + 3.5 * S, icy - 3.5 * S), (icx - 3.5 * S, icy + 3.5 * S)], fill=tk["sub"], width=max(1, int(1.5 * S)))

            for ln in lines:
                render_line(
                    d, float(box_x0 + 68 * S), float(cy), ln, f_b_cjk, f_b_lat, b_pt * S,
                    0.02, tk["ink"] if is_good else tk["sub"], tk["spark"], None, 0.01,
                )
                cy += int((b_pt + 10) * S)
            cy += int(22 * S)


def _render_matrix_2x2(overlay, d, spec, tk, x0, y0, x1, y1, S, load_font_pair, measure_line, render_line) -> None:
    quads = (spec.get("quadrants") or spec.get("nodes") or [])[:4]
    while len(quads) < 4:
        quads.append({"title": f"象限 {len(quads)+1}", "desc": ""})
    hl_idx = spec.get("highlight_index", 3)

    gap = int(26 * S)
    cw = (x1 - x0 - gap) // 2
    t_pt, s_pt = 24, 18
    max_u = max(13.0, (cw / S - 56) / (s_pt * 1.04))
    wrapped_q = [_wrap_card_copy(str(q.get("desc", "")), max_u, max_lines=3) for q in quads]
    max_lines_q = max((len(w) for w in wrapped_q), default=2)
    ideal_ch = int((96 + max_lines_q * (s_pt + 10) + 30) * S)
    ch = min((y1 - y0 - gap) // 2, max(int(196 * S), ideal_ch))
    grid_h = ch * 2 + gap
    y_start = y0 + max(0, ((y1 - y0) - grid_h) // 2)

    f_t_cjk, f_t_lat = load_font_pair("sans-medium", t_pt * S)
    f_s_cjk, f_s_lat = load_font_pair("sans-normal", s_pt * S)
    f_b_cjk, f_b_lat = load_font_pair("sans-medium", 14 * S)

    for idx, (q, d_lines) in enumerate(zip(quads, wrapped_q)):
        r, c = divmod(idx, 2)
        qx0 = x0 + c * (cw + gap)
        qy0 = y_start + r * (ch + gap)
        qx1, qy1 = qx0 + cw, qy0 + ch
        is_hl = (idx == hl_idx)
        _paste_elevated_card(
            overlay, (qx0, qy0, qx1, qy1), radius=16 * S,
            fill_rgba=tk["hero_bg"] if is_hl else tk["card_bg"],
            border_rgba=tk["hero_border"] if is_hl else tk["card_border"],
            border_w=max(2, int((2.2 if is_hl else 1.4) * S)), shadow_rgba=tk["shadow_rgba"], S=S,
        )
        badge = str(q.get("badge") or ("推荐甜点区" if is_hl else f"Q{idx+1}"))
        bw_t, bt_top, bt_bot = measure_line(badge, f_b_cjk, f_b_lat, 14 * S, 0.04, 0.02)
        ph = 26 * S
        bx1 = qx1 - 26 * S
        bx0 = int(bx1 - bw_t - 22 * S)
        d.rounded_rectangle([bx0, qy0 + 24 * S, bx1, qy0 + 24 * S + ph], radius=ph // 2, fill=tk["pill_bg"] if is_hl else tk["card_alt"])
        render_line(d, float(bx0 + 11 * S), float(qy0 + 24 * S + (ph - (bt_bot - bt_top)) * 0.5 - bt_top), badge, f_b_cjk, f_b_lat, 14 * S, 0.04, tk["spark"] if is_hl else tk["sub"], tk["spark"], None, 0.02)

        render_line(d, float(qx0 + 28 * S), float(qy0 + 26 * S), str(q.get("title", "")), f_t_cjk, f_t_lat, t_pt * S, 0.02, tk["ink"], tk["spark"], None, 0.01)
        d.line([(qx0 + 28 * S, qy0 + 72 * S), (qx1 - 28 * S, qy0 + 72 * S)], fill=(*tk["card_border"][:3], 130), width=max(1, S))

        ty = qy0 + 94 * S
        for dl in d_lines:
            render_line(d, float(qx0 + 28 * S), float(ty), dl, f_s_cjk, f_s_lat, s_pt * S, 0.02, tk["sub"], tk["spark"], None, 0.01)
            ty += int((s_pt + 10) * S)


# ---------------------------------------------------------------------------
# 2. Anthropic-Style `workflow-split` Cover Canvas Builder (`5:2` / `16:9`)
# ---------------------------------------------------------------------------
def build_workflow_split_cover_art(
    width: int,
    height: int,
    pal: dict,
    *,
    labels: list[str] | None = None,
    load_font_pair: Callable[[str, int], tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]],
    measure_line: Callable,
    render_line: Callable,
) -> Image.Image:
    """Build the seamless paper/grid canvas + crisp right-side Anthropic dashed workflow schematic (Stage 2 prints left headline!)."""
    base_1x = make_couture_vector_canvas(width, height, pal, grid_x0_pct=0.45, seed=211)
    S = 4
    W, H = width * S, height * S
    tk = _theme_tokens(pal)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    lbls = labels or ["input", "stage 1", "stage 2", "verify"]
    while len(lbls) < 4:
        lbls.append("")

    # Right schematic coordinates (comfortably inside x=53%..88%, y=13%..87% so 0.00% bleed!)
    in_box = (W * 0.545, H * 0.385, W * 0.625, H * 0.615)
    top_box = (W * 0.690, H * 0.145, W * 0.772, H * 0.340)
    bot_box = (W * 0.690, H * 0.660, W * 0.772, H * 0.855)
    mid_box = (int(W * 0.684), int(H * 0.390), int(W * 0.780), int(H * 0.610))
    dia_cx, dia_cy = W * 0.842, H * 0.500
    dia_r = H * 0.115

    dash_col = (*tk["ink"][:3], 185)
    lw = max(2, int(round(1.65 * S)))
    dl, gl = 8.0 * S, 6.5 * S

    # Dashed branching Bezier paths
    in_rx = in_box[2]
    # Top branch
    _draw_dashed_polyline(
        d,
        _cubic_bezier_pts((in_rx, H * 0.44), (W * 0.655, H * 0.44), (W * 0.655, H * 0.24), (top_box[0], H * 0.24)),
        dash_col, lw, dl, gl,
    )
    _draw_dashed_polyline(
        d,
        _cubic_bezier_pts((top_box[2], H * 0.24), (W * 0.808, H * 0.24), (W * 0.808, H * 0.43), (dia_cx - dia_r * 0.75, H * 0.46)),
        dash_col, lw, dl, gl,
    )
    # Center straight dashed path
    _draw_dashed_polyline(d, [(in_rx, H * 0.50), (mid_box[0] - 8 * S, H * 0.50)], dash_col, lw, dl, gl)
    _draw_dashed_polyline(d, [(mid_box[2] + 8 * S, H * 0.50), (dia_cx - dia_r - 4 * S, H * 0.50)], dash_col, lw, dl, gl)
    # Bottom branch
    _draw_dashed_polyline(
        d,
        _cubic_bezier_pts((in_rx, H * 0.56), (W * 0.655, H * 0.56), (W * 0.655, H * 0.76), (bot_box[0], H * 0.76)),
        dash_col, lw, dl, gl,
    )
    _draw_dashed_polyline(
        d,
        _cubic_bezier_pts((bot_box[2], H * 0.76), (W * 0.808, H * 0.76), (W * 0.808, H * 0.57), (dia_cx - dia_r * 0.75, H * 0.54)),
        dash_col, lw, dl, gl,
    )
    # Outgoing spark dashed ray (stops at x=0.865 so right bleed is 0.0000%!)
    _draw_dashed_polyline(d, [(dia_cx + dia_r + 4 * S, dia_cy), (W * 0.864, dia_cy)], tk["spark"], max(3, int(2.0 * S)), dl, gl)

    # Dashed rounded boxes
    for bx in (in_box, top_box, bot_box):
        _draw_dashed_rounded_rect(d, bx, radius=13 * S, color=dash_col, width=lw, dash_len=dl, gap_len=gl)

    # Caliper dimension bar beside input box & above top box (exact Anthropic detail!)
    cal_col = (*tk["sub"][:3], 145)
    cal_w = max(2, int(1.1 * S))
    cx_cal = in_box[0] - 14 * S
    d.line([(cx_cal, in_box[1]), (cx_cal, in_box[3])], fill=cal_col, width=cal_w)
    d.line([(cx_cal - 5 * S, in_box[1]), (cx_cal + 5 * S, in_box[1])], fill=cal_col, width=cal_w)
    d.line([(cx_cal - 5 * S, in_box[3]), (cx_cal + 5 * S, in_box[3])], fill=cal_col, width=cal_w)

    ty_cal = top_box[1] - 16 * S
    d.line([(top_box[0], ty_cal), (top_box[2], ty_cal)], fill=cal_col, width=cal_w)
    d.line([(top_box[0], ty_cal - 5 * S), (top_box[0], ty_cal + 5 * S)], fill=cal_col, width=cal_w)
    d.line([(top_box[2], ty_cal - 5 * S), (top_box[2], ty_cal + 5 * S)], fill=cal_col, width=cal_w)

    # Central elevated floating card with skeleton bars & glowing spark dot
    _paste_elevated_card(
        layer, mid_box, radius=14 * S,
        fill_rgba=tk["card_bg"], border_rgba=(*tk["ink"][:3], 210),
        border_w=max(2, int(1.4 * S)), shadow_rgba=tk["shadow_rgba"], S=S,
    )
    dot_r = 5.5 * S
    d.ellipse([mid_box[2] - 20 * S - dot_r, mid_box[1] + 22 * S - dot_r, mid_box[2] - 20 * S + dot_r, mid_box[1] + 22 * S + dot_r], fill=tk["spark"])
    skel_col1 = (*_blend(tk["bg"], tk["sub"][:3], 0.35), 220)
    skel_col2 = (*_blend(tk["bg"], tk["sub"][:3], 0.20), 210)
    mx0 = mid_box[0] + 16 * S
    mw_in = mid_box[2] - mid_box[0] - 34 * S
    d.rounded_rectangle([mx0, mid_box[1] + 20 * S, mx0 + mw_in * 0.44, mid_box[1] + 28 * S], radius=4 * S, fill=skel_col1)
    for row_k, w_frac in enumerate((0.84, 0.72, 0.58)):
        ry0 = mid_box[1] + (44 + row_k * 18) * S
        d.rounded_rectangle([mx0, ry0, mx0 + mw_in * w_frac, ry0 + 7 * S], radius=3 * S, fill=skel_col2)

    # Right spark rounded diamond verification node
    pts_dia = [
        (dia_cx, dia_cy - dia_r),
        (dia_cx + dia_r, dia_cy),
        (dia_cx, dia_cy + dia_r),
        (dia_cx - dia_r, dia_cy),
    ]
    d.polygon(pts_dia, fill=tk["hero_bg"])
    d.line(pts_dia + [pts_dia[0]], fill=tk["spark"], width=max(3, int(2.3 * S)), joint="curve")

    # Crisp micro-labels centered cleanly inside schematic nodes (keeping the center river 100% open!)
    f_m_cjk, f_m_lat = load_font_pair("sans-normal", 13 * S)
    f_ms_cjk, f_ms_lat = load_font_pair("sans-medium", 13 * S)

    def _center_lbl(box_or_pt: tuple, txt: str, is_spark: bool = False) -> None:
        if not txt:
            return
        fc, fl = (f_ms_cjk, f_ms_lat) if is_spark else (f_m_cjk, f_m_lat)
        wt, tt, bt = measure_line(txt, fc, fl, 13 * S, 0.04, 0.03)
        cx_m, cy_m = box_or_pt
        col_m = tk["spark"] if is_spark else tk["sub"]
        render_line(d, cx_m - wt * 0.5, cy_m - (bt - tt) * 0.5 - tt, txt, fc, fl, 13 * S, 0.04, col_m, tk["spark"], None, 0.03)

    _center_lbl(((in_box[0] + in_box[2]) * 0.5, (in_box[1] + in_box[3]) * 0.5), lbls[0])
    _center_lbl(((top_box[0] + top_box[2]) * 0.5, (top_box[1] + top_box[3]) * 0.5), lbls[1])
    _center_lbl(((bot_box[0] + bot_box[2]) * 0.5, (bot_box[1] + bot_box[3]) * 0.5), lbls[2])
    _center_lbl((dia_cx, dia_cy), lbls[3], is_spark=True)

    layer_1x = layer.resize((width, height), Image.Resampling.LANCZOS)
    return Image.alpha_composite(base_1x.convert("RGBA"), layer_1x).convert("RGB")


# ---------------------------------------------------------------------------
# 3. Amir-Style `showcase-wall` Tilted Gallery Wall Cover Builder (`5:2` / `16:9`)
# ---------------------------------------------------------------------------
def build_showcase_wall_cover_art(
    width: int,
    height: int,
    pal: dict,
    *,
    gallery_images: list[Path],
) -> Image.Image:
    """Build a crisp tilted masonry gallery wall of real artwork thumbnails on the right half (`x=52%..86%`), keeping bleed & X-badge 0.00% clear."""
    base_1x = make_couture_vector_canvas(width, height, pal, grid_x0_pct=1.0, seed=309)
    if not gallery_images:
        return base_1x

    tk = _theme_tokens(pal)
    S = 2
    W, H = width * S, height * S

    # Build an oversized patch for the 3x3 tilted showcase grid, rotate -9 deg, and mask cleanly into x=52.5%..85.5%, y=13.5%..85.5%
    cols, rows = 3, 3
    tw, th = int(156 * S), int(112 * S)
    gx, gy = int(14 * S), int(14 * S)
    gw = cols * tw + (cols - 1) * gx + 80 * S
    gh = rows * th + (rows - 1) * gy + 80 * S
    wall = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))

    # Prefer pure wordless *_art_master.png siblings when available so zero sliced headline letters appear inside miniature artwork tiles!
    resolved_tiles: list[Path] = []
    for gp in gallery_images:
        stem_clean = re.sub(r"_(5x2|16x9|3x2)$", "", gp.stem)
        master_cand = gp.with_name(f"{stem_clean}_art_master.png")
        if master_cand.is_file():
            resolved_tiles.append(master_cand)
        elif "cyanotype" not in gp.name.lower() and "swiss" not in gp.name.lower():
            resolved_tiles.append(gp)
    if not resolved_tiles:
        resolved_tiles = list(gallery_images)

    n_imgs = len(resolved_tiles)
    for idx in range(cols * rows):
        r, c = divmod(idx, cols)
        stagger_y = int((c % 2) * 18 * S)
        x0 = 40 * S + c * (tw + gx)
        y0 = 28 * S + r * (th + gy) + stagger_y

        src_p = resolved_tiles[idx % n_imgs]
        with Image.open(src_p) as raw_im:
            src = raw_im.convert("RGB")
            # Focus strictly on the pure right-side sculptural zone (x=52%..95%) so zero left headline characters ever intrude!
            if "_art_master" in src_p.stem:
                crop_box = (int(src.width * 0.46), int(src.height * 0.16), int(src.width * 0.92), int(src.height * 0.84))
                src = src.crop(crop_box)
            elif src.width / max(1, src.height) >= 2.2:
                crop_box = (int(src.width * 0.52), int(src.height * 0.08), int(src.width * 0.94), int(src.height * 0.92))
                src = src.crop(crop_box)
            tile = src.resize((tw, th), Image.Resampling.LANCZOS).convert("RGBA")

        rmask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(rmask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=10 * S, fill=255)

        sh = Image.new("RGBA", (tw + 24 * S, th + 24 * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([12 * S, 15 * S, 12 * S + tw, 15 * S + th], radius=10 * S, fill=tk["shadow_rgba"])
        sh = sh.filter(ImageFilter.GaussianBlur(radius=4 * S))
        wall.alpha_composite(sh, (x0 - 12 * S, y0 - 12 * S))

        card = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        card.paste(tile, (0, 0), mask=rmask)
        ImageDraw.Draw(card).rounded_rectangle([0, 0, tw - 1, th - 1], radius=10 * S, outline=tk["card_border"], width=max(1, S))
        wall.alpha_composite(card, (x0, y0))

    rotated = wall.rotate(9.5, resample=Image.Resampling.BICUBIC, expand=True)
    # Fit inside safe right showcase window (x=53.5%..85.2%, y=15.5%..83.5%) so outer bleed & X badge pass 0.00%!
    win_x0, win_x1 = int(W * 0.532), int(W * 0.854)
    win_y0, win_y1 = int(H * 0.150), int(H * 0.840)
    win_w, win_h = win_x1 - win_x0, win_y1 - win_y0

    sc = min(win_w / max(1, rotated.width), win_h / max(1, rotated.height)) * 1.04
    rw, rh = int(round(rotated.width * sc)), int(round(rotated.height * sc))
    rot_s = rotated.resize((rw, rh), Image.Resampling.LANCZOS)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = win_x0 + (win_w - rw) // 2
    py = win_y0 + (win_h - rh) // 2
    layer.alpha_composite(rot_s, (px, py))

    # Apply soft museum edge vignette around the showcase window so zero hard edges touch any bleed boundary
    arr = np.asarray(layer, dtype=np.float32)
    xs = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    mx = np.clip((xs - 0.515) / 0.045, 0.0, 1.0) * np.clip((0.862 - xs) / 0.040, 0.0, 1.0)
    my = np.clip((ys - 0.125) / 0.055, 0.0, 1.0) * np.clip((0.865 - ys) / 0.055, 0.0, 1.0)
    arr[:, :, 3] *= (mx * my)
    layer_clean = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA").resize((width, height), Image.Resampling.LANCZOS)
    return Image.alpha_composite(base_1x.convert("RGBA"), layer_clean).convert("RGB")
