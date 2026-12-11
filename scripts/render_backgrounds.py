"""
Renders one branded background image per report page (2560x1440, shown at 1280x720),
plus the brand logo. Icons: Lucide (ISC licence) - https://lucide.dev

Usage: python scripts/render_backgrounds.py <path-to-lucide-icons-folder>
"""
import io, math, os, sys
import cairo, cairosvg
sys.path.insert(0, os.path.dirname(__file__))
from design import *

S = 2  # render scale
ICONS = sys.argv[1] if len(sys.argv) > 1 else "node_modules/lucide-static/icons"
OUT = os.path.join(os.path.dirname(__file__), "..", "HRAnalytics.Report", "StaticResources", "RegisteredResources")
ART = os.path.join(os.path.dirname(__file__), "..", "docs", "design")

def rgb(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def card(c, x, y, w, h, r=12, fill=BRAND["panel"]):
    for i in range(6, 0, -1):  # soft shadow
        rrect(c, x - i * 0.5, y - i * 0.5 + 2, w + i, h + i, r + i * 0.5)
        c.set_source_rgba(*rgb("#6B5B3A", 0.007 * (7 - i))); c.fill()
    rrect(c, x, y, w, h, r); c.set_source_rgba(*rgb(fill)); c.fill_preserve()
    c.set_source_rgba(*rgb(BRAND["line"])); c.set_line_width(1); c.stroke()

_cache = {}
def icon(c, name, x, y, size, color, stroke=2.0):
    key = (name, size, color, stroke)
    if key not in _cache:
        svg = open(os.path.join(ICONS, name + ".svg")).read()
        svg = svg.replace("currentColor", color).replace('stroke-width="2"', f'stroke-width="{stroke}"')
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=int(size * S), output_height=int(size * S))
        _cache[key] = cairo.ImageSurface.create_from_png(io.BytesIO(png))
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(_cache[key], x * S, y * S); c.paint(); c.restore()

def text(c, s, x, y, size, color, weight="Regular", spacing=0.0, anchor="left"):
    fam = {"Regular": "Inter", "Medium": "Inter Medium", "SemiBold": "Inter SemiBold", "Bold": "Inter Bold"}[weight]
    bold = weight == "Bold"
    c.select_font_face("Inter" if bold else fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); c.set_source_rgba(*rgb(color))
    if spacing == 0:
        tw = c.text_extents(s).x_advance
        c.move_to(x - (tw / 2 if anchor == "center" else 0), y); c.show_text(s); return
    widths = [c.text_extents(ch).x_advance + spacing for ch in s]
    cx = x - (sum(widths) / 2 if anchor == "center" else 0)
    for ch, wd in zip(s, widths):
        c.move_to(cx, y); c.show_text(ch); cx += wd

def sadu_band(c, x, y, w, h):
    """Sadu-weave inspired band: alternating triangles in red / gold / navy."""
    c.rectangle(x, y, w, h); c.set_source_rgba(*rgb(BRAND["navy"])); c.fill()
    cols = [BRAND["sadu_red"], BRAND["gold"], BRAND["canvas"], BRAND["gold"]]
    tw = h * 2; i = 0; cx = x
    while cx < x + w:
        c.move_to(cx, y + h); c.line_to(cx + tw / 2, y); c.line_to(cx + tw, y + h); c.close_path()
        c.set_source_rgba(*rgb(cols[i % len(cols)])); c.fill()
        cx += tw; i += 1

def star8(c, cx, cy, r, color, inner=None):
    """Eight-point Najdi star: two squares rotated 45deg."""
    for rot in (0, math.pi / 4):
        c.save(); c.translate(cx, cy); c.rotate(rot)
        c.rectangle(-r * 0.707, -r * 0.707, r * 1.414, r * 1.414); c.restore()
    c.set_source_rgba(*rgb(color)); c.fill()
    if inner:
        c.save(); c.translate(cx, cy); c.rotate(math.pi / 4)
        c.rectangle(-r * 0.32, -r * 0.32, r * 0.64, r * 0.64); c.restore()
        c.set_source_rgba(*rgb(inner)); c.fill()

def logo(c, cx, cy):
    star8(c, cx, cy, 17, BRAND["gold"], inner=BRAND["navy"])
    text(c, "NAJD", cx, cy + 34, 9.5, "#FFFFFF", "Bold", spacing=1.6, anchor="center")
    text(c, "INDUSTRIAL", cx, cy + 45, 5.6, "#9DBDC2", "Medium", spacing=0.9, anchor="center")

def watermark(c):
    """Very faint star lattice in the bottom-right of the canvas."""
    c.save()
    for gx in range(0, 9):
        for gy in range(0, 6):
            px, py = 900 + gx * 56 + (28 if gy % 2 else 0), 470 + gy * 56
            star8(c, px, py, 10, "#E9E2D3")
    c.restore()

def render_page(pi, page):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * S, H * S)
    c = cairo.Context(surf); c.scale(S, S)
    c.set_source_rgba(*rgb(BRAND["canvas"])); c.paint()

    # sidebar
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb(BRAND["navy"])); g.add_color_stop_rgba(1, *rgb(BRAND["navy2"]))
    c.rectangle(0, 0, SIDEBAR_W, H); c.set_source(g); c.fill()
    logo(c, SIDEBAR_W / 2, 30)
    for i, ((x, y, w, h), p) in enumerate(zip(nav_boxes(), PAGES)):
        active = i == pi
        if active:
            rrect(c, x, y, w, h, 10); c.set_source_rgba(1, 1, 1, 0.10); c.fill()
            rrect(c, 0, y + 12, 4, h - 24, 2); c.set_source_rgba(*rgb(BRAND["gold"])); c.fill()
        col = BRAND["gold"] if active else "#8FB3B8"
        icon(c, p["nav_icon"], x + w / 2 - 11, y + 11, 22, col, 1.8)
        text(c, p["nav"], x + w / 2, y + h - 10, 7.6, "#FFFFFF" if active else "#8FB3B8",
             "SemiBold" if active else "Medium", anchor="center")
    sadu_band(c, 0, H - 10, SIDEBAR_W, 10)
    text(c, "HR ANALYTICS", SIDEBAR_W / 2, H - 22, 5.8, "#5F8B91", "SemiBold", spacing=0.8, anchor="center")

    # top sadu band over content
    sadu_band(c, SIDEBAR_W, 0, W - SIDEBAR_W, 5)

    # header
    text(c, page["title"], X0, HEADER_Y + 24, 21, BRAND["navy"], "Bold")
    c.rectangle(X0, HEADER_Y + 33, 34, 3); c.set_source_rgba(*rgb(BRAND["gold"])); c.fill()
    text(c, page["subtitle"] + "   ·   Najd Industrial Group   ·   2022 – 2025", X0 + 42, HEADER_Y + 37.5, 9.5, BRAND["muted"])

    # slicer boxes
    for (x, y, w, h), (label, ic, *_r) in zip(slicer_boxes(), SLICERS):
        card(c, x, y, w, h, r=9)
        icon(c, ic, x + 10, y + 7, 12, BRAND["gold"], 2.2)
        text(c, label, x + 27, y + 16.5, 7, BRAND["muted"], "SemiBold", spacing=0.8)

    # KPI tiles
    for (x, y, w, h), (_m, label, ic, tone) in zip(kpi_boxes(), page["kpis"]):
        fg, tint = TONES[tone]
        card(c, x, y, w, h, r=12)
        c.save(); rrect(c, x, y, w, h, 12); c.clip()
        c.rectangle(x, y, 4, h); c.set_source_rgba(*rgb(fg)); c.fill(); c.restore()
        cx, cy = x + 34, y + h / 2
        c.arc(cx, cy, 21, 0, 2 * math.pi); c.set_source_rgba(*rgb(tint)); c.fill()
        icon(c, ic, cx - 11, cy - 11, 22, fg, 2.0)

    # chart panels
    for row in ("row1", "row2"):
        boxes = row_boxes(ROW1 if row == "row1" else ROW2)
        for (x, y, w, h), v in zip(boxes, page[row]):
            card(c, x, y, w, h, r=14)
            c.arc(x + 25, y + 20, 12, 0, 2 * math.pi); c.set_source_rgba(*rgb(BRAND["teal_l"])); c.fill()
            icon(c, v["icon"], x + 17, y + 12, 16, BRAND["teal"], 2.2)
            text(c, v["title"], x + 44, y + 24.5, 12, BRAND["ink"], "SemiBold")
    os.makedirs(OUT, exist_ok=True)
    fn = f"bg_{pi + 1}_{page['key']}.png"
    surf.write_to_png(os.path.join(OUT, fn))
    return fn

def render_logo():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 520, 160); c = cairo.Context(surf); c.scale(2, 2)
    star8(c, 40, 40, 28, BRAND["gold"], inner=BRAND["navy"])
    text(c, "NAJD", 84, 44, 30, BRAND["navy"], "Bold", spacing=3)
    text(c, "INDUSTRIAL GROUP", 85, 62, 10.5, BRAND["gold"], "SemiBold", spacing=2.2)
    os.makedirs(ART, exist_ok=True); surf.write_to_png(os.path.join(ART, "najd-logo.png"))

if __name__ == "__main__":
    files = [render_page(i, p) for i, p in enumerate(PAGES)]
    render_logo()
    print("rendered:", files)
