"""Beyond Fiction TV profile logo, 2048x2048 (downscaled copies too). Same cartoon style as the series."""
import math, sys
import cairocffi as cairo

S = 2048
CX = CY = S / 2
FONT = "Montserrat"
CYAN, NAVY_T, NAVY_B = (0.40, 0.90, 1.0), (0.10, 0.07, 0.30), (0.03, 0.03, 0.12)
GOLD, ORANGE, WHITE = (1.0, 0.80, 0.20), (1.0, 0.55, 0.20), (1, 1, 1)


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def arc_text(c, s, radius, size, rgb, top=True, spacing=1.0, stroke=0):
    """Letters along a circle around (CX,CY). top=True reads left->right over the top."""
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    widths = [c.text_extents(ch)[4] * spacing for ch in s]
    total = sum(widths) / radius  # radians
    a = -math.pi / 2 - total / 2 if top else math.pi / 2 + total / 2
    for ch, w in zip(s, widths):
        da = w / radius
        mid = a + da / 2 if top else a - da / 2
        c.save()
        c.translate(CX + radius * math.cos(mid), CY + radius * math.sin(mid))
        c.rotate(mid + math.pi / 2 if top else mid - math.pi / 2)
        xb, yb, ew, eh, xa, ya = c.text_extents(ch)
        c.move_to(-xa / 2, eh / 2 if not top else eh / 2 - eh * 0.0)
        c.move_to(-xa / 2, (eh / 2) if top else (eh / 2))
        c.text_path(ch)
        if stroke:
            c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgb(*rgb); c.fill()
        c.restore()
        a = a + da if top else a - da


def draw(with_text=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    # background: radial night sky filling the square (platforms crop to a circle)
    g = cairo.RadialGradient(CX, CY * 0.9, 50, CX, CY, S * 0.72)
    g.add_color_stop_rgb(0, 0.22, 0.13, 0.48); g.add_color_stop_rgb(0.55, *NAVY_T); g.add_color_stop_rgb(1, *NAVY_B)
    c.set_source(g); c.paint()
    # scattered stars
    for i in range(90):
        x, y = (i * 389.7) % S, (i * 211.3 + 97) % S
        r = 3 + (i % 4) * 2.2
        c.set_source_rgba(1, 1, 0.9, 0.35 + 0.5 * ((i * 7) % 10) / 10); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # ring of stars (the "moving stars" from Ep 1)
    for i in range(36):
        a = i / 36 * 2 * math.pi
        rr = 560 + 18 * math.sin(i * 1.7)
        c.set_source_rgba(1, 1, 0.92, 0.9); c.arc(CX + rr * math.cos(a), CY + 70 + 0.42 * rr * math.sin(a), 9 + (i % 3) * 4, 0, 2 * math.pi); c.fill()
    # light beam from the saucer down to the phone
    sx, sy = CX, CY - 330
    bg = cairo.LinearGradient(0, sy, 0, CY + 420)
    bg.add_color_stop_rgba(0, *CYAN, 0.55); bg.add_color_stop_rgba(1, *CYAN, 0.0)
    c.set_source(bg); c.move_to(sx - 90, sy + 40); c.line_to(sx + 90, sy + 40); c.line_to(sx + 360, CY + 420); c.line_to(sx - 360, CY + 420); c.close_path(); c.fill()
    # phone glow
    rg = cairo.RadialGradient(CX, CY + 200, 60, CX, CY + 200, 560)
    rg.add_color_stop_rgba(0, *CYAN, 0.55); rg.add_color_stop_rgba(0.5, *CYAN, 0.18); rg.add_color_stop_rgba(1, *CYAN, 0.0)
    c.set_source(rg); c.arc(CX, CY + 200, 560, 0, 2 * math.pi); c.fill()
    # phone body, tilted slightly
    c.save(); c.translate(CX, CY + 220); c.rotate(-0.12)
    c.set_source_rgb(0.08, 0.08, 0.12); rrect(c, -175, -290, 350, 580, 64); c.fill()
    pg = cairo.LinearGradient(0, -260, 0, 260)
    pg.add_color_stop_rgb(0, 0.55, 0.95, 1.0); pg.add_color_stop_rgb(1, 0.20, 0.65, 0.95)
    c.set_source(pg); rrect(c, -148, -262, 296, 524, 44); c.fill()
    # message bubbles on the screen
    c.set_source_rgba(1, 1, 1, 0.95); rrect(c, -115, -200, 200, 64, 30); c.fill()
    c.set_source_rgba(1, 0.80, 0.20, 0.95); rrect(c, -85, -110, 200, 64, 30); c.fill()
    c.set_source_rgba(1, 1, 1, 0.95); rrect(c, -115, -20, 150, 64, 30); c.fill()
    # "2090" on screen
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(92)
    xb, yb, ew, eh, xa, ya = c.text_extents("2090")
    c.move_to(-ew / 2 - xb, 150); c.text_path("2090"); c.set_source_rgb(0.05, 0.12, 0.30); c.fill()
    c.set_source_rgba(0, 0, 0, 0.0); c.restore()
    # flying saucer
    c.save(); c.translate(sx, sy); c.scale(1.3, 1.3)
    c.set_source_rgba(0, 0, 0, 0.35); c.save(); c.translate(0, 18); c.scale(1, 0.32); c.arc(0, 0, 300, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(0.72, 0.76, 0.86); c.save(); c.scale(1, 0.32); c.arc(0, 0, 300, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(0.55, 0.60, 0.72); c.save(); c.translate(0, 22); c.scale(1, 0.18); c.arc(0, 0, 280, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.62, 1.0, 0.95, 0.95); c.save(); c.translate(0, -50); c.scale(1, 0.72); c.arc(0, 0, 130, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.save(); c.translate(-45, -105); c.scale(1, 0.55); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); c.fill()
    for i in range(8):
        a = i / 8 * 2 * math.pi + 0.2
        c.set_source_rgb(*GOLD); c.arc(255 * math.cos(a), 66 * math.sin(a), 17, 0, 2 * math.pi); c.fill()
    c.restore()
    if with_text:
        # dark band behind the curved text so it reads on any crop
        c.set_source_rgba(0.02, 0.02, 0.08, 0.55); c.set_line_width(250)
        c.arc(CX, CY, 845, math.pi * 1.06, math.pi * 1.94); c.stroke()
        arc_text(c, "BEYOND FICTION", 838, 190, WHITE, top=True, spacing=1.04, stroke=22)
        # "TV" badge at the bottom
        c.set_source_rgb(*ORANGE); rrect(c, CX - 170, CY + 640, 340, 190, 95); c.fill()
        c.set_source_rgb(*GOLD); c.set_line_width(14); rrect(c, CX - 170, CY + 640, 340, 190, 95); c.stroke()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(150)
        xb, yb, ew, eh, xa, ya = c.text_extents("TV")
        c.move_to(CX - ew / 2 - xb, CY + 735 - eh / 2 - yb); c.text_path("TV"); c.set_source_rgb(*WHITE); c.fill()
    return surf


if __name__ == "__main__":
    out = sys.argv[1]
    draw(True).write_to_png(f"{out}/logo_2048.png")
    draw(False).write_to_png(f"{out}/icon_2048.png")
