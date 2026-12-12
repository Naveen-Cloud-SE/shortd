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
    # glow rising from the book
    rg = cairo.RadialGradient(CX, CY + 60, 40, CX, CY + 60, 620)
    rg.add_color_stop_rgba(0, *CYAN, 0.45); rg.add_color_stop_rgba(0.5, 0.55, 0.45, 1.0, 0.18); rg.add_color_stop_rgba(1, *CYAN, 0.0)
    c.set_source(rg); c.arc(CX, CY + 60, 620, 0, 2 * math.pi); c.fill()
    # galaxy swirl coming out of the pages: spiral arms of stars
    for arm in range(3):
        for i in range(70):
            u = i / 70
            ang = arm * 2 * math.pi / 3 + u * 4.2
            r = 40 + 470 * u
            x = CX + r * math.cos(ang); y = CY - 40 + 0.62 * r * math.sin(ang)
            col = [(1, 1, 0.92), CYAN, (0.85, 0.65, 1.0)][i % 3]
            c.set_source_rgba(*col, 0.95 * (1 - 0.6 * u)); c.arc(x, y, 14 * (1 - 0.7 * u) + 3, 0, 2 * math.pi); c.fill()
    # bright core
    cg = cairo.RadialGradient(CX, CY - 40, 0, CX, CY - 40, 130)
    cg.add_color_stop_rgba(0, 1, 1, 1, 1); cg.add_color_stop_rgba(0.4, *CYAN, 0.8); cg.add_color_stop_rgba(1, *CYAN, 0)
    c.set_source(cg); c.arc(CX, CY - 40, 130, 0, 2 * math.pi); c.fill()
    # ringed planet, upper right
    px, py, pr = CX + 330, CY - 330, 120
    c.save(); c.translate(px, py); c.rotate(-0.35)
    c.set_source_rgb(*GOLD); c.set_line_width(26); c.save(); c.scale(1, 0.3); c.arc(0, 0, pr * 1.75, math.pi, 2 * math.pi); c.restore(); c.stroke()
    pgr = cairo.LinearGradient(-pr, -pr, pr, pr); pgr.add_color_stop_rgb(0, 1.0, 0.62, 0.30); pgr.add_color_stop_rgb(1, 0.85, 0.30, 0.35)
    c.set_source(pgr); c.arc(0, 0, pr, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.arc(-35, -40, 35, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*GOLD); c.save(); c.scale(1, 0.3); c.arc(0, 0, pr * 1.75, 0, math.pi); c.restore(); c.stroke()
    c.restore()
    # small moon, left
    c.set_source_rgb(0.80, 0.84, 0.95); c.arc(CX - 400, CY - 180, 48, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.6, 0.65, 0.8, 1); c.arc(CX - 412, CY - 170, 12, 0, 2 * math.pi); c.fill(); c.arc(CX - 385, CY - 198, 8, 0, 2 * math.pi); c.fill()
    # open book
    bx, by = CX, CY + 330
    c.set_source_rgb(0.75, 0.32, 0.12)  # cover
    c.move_to(bx - 470, by - 40); c.curve_to(bx - 300, by - 90, bx - 120, by - 60, bx, by + 30)
    c.curve_to(bx + 120, by - 60, bx + 300, by - 90, bx + 470, by - 40); c.line_to(bx + 470, by + 80)
    c.curve_to(bx + 300, by + 30, bx + 120, by + 60, bx, by + 150); c.curve_to(bx - 120, by + 60, bx - 300, by + 30, bx - 470, by + 80); c.close_path(); c.fill()
    for side in (-1, 1):  # page stacks
        for k, shade in enumerate([(0.90, 0.85, 0.75), (0.96, 0.92, 0.84), (1.0, 0.98, 0.93)]):
            o = 18 * (2 - k)
            c.set_source_rgb(*shade)
            c.move_to(bx, by + 10 - o * 0.3)
            c.curve_to(bx + side * 120, by - 100 - o, bx + side * 300, by - 130 - o, bx + side * (440 - o * 0.5), by - 80 - o)
            c.line_to(bx + side * (440 - o * 0.5), by + 40 - o)
            c.curve_to(bx + side * 300, by - 10 - o, bx + side * 120, by + 20 - o, bx, by + 110 - o * 0.3)
            c.close_path(); c.fill()
        c.set_source_rgba(0.55, 0.5, 0.45, 0.6); c.set_line_width(9)  # text lines on pages
        for j in range(3):
            yy = by - 50 + j * 42
            c.move_to(bx + side * 90, yy + 12); c.curve_to(bx + side * 180, yy - 30, bx + side * 280, yy - 40, bx + side * 370, yy - 20); c.stroke()
    c.set_source_rgba(0.5, 0.3, 0.2, 0.6); c.set_line_width(6); c.move_to(bx, by + 5); c.line_to(bx, by + 105); c.stroke()
    # sparkles drifting up from the pages
    for i in range(14):
        x = bx - 260 + (i * 41) % 520; y = by - 150 - (i * 67) % 260
        c.set_source_rgba(1, 0.9, 0.5, 0.9); c.arc(x, y, 6 + i % 4 * 2, 0, 2 * math.pi); c.fill()
    if with_text:
        # dark band behind the curved text so it reads on any crop
        c.set_source_rgba(0.02, 0.02, 0.08, 0.55); c.set_line_width(250)
        c.arc(CX, CY, 845, math.pi * 1.06, math.pi * 1.94); c.stroke()
        arc_text(c, "BEYOND FICTION", 838, 190, WHITE, top=True, spacing=1.04, stroke=22)
        # "TV" badge at the bottom
        c.set_source_rgb(*ORANGE); rrect(c, CX - 170, CY + 660, 340, 170, 85); c.fill()
        c.set_source_rgb(*GOLD); c.set_line_width(14); rrect(c, CX - 170, CY + 660, 340, 170, 85); c.stroke()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(150)
        xb, yb, ew, eh, xa, ya = c.text_extents("TV")
        c.move_to(CX - ew / 2 - xb, CY + 745 - eh / 2 - yb); c.text_path("TV"); c.set_source_rgb(*WHITE); c.fill()
    return surf


if __name__ == "__main__":
    out = sys.argv[1]
    draw(True).write_to_png(f"{out}/logo_2048.png")
    draw(False).write_to_png(f"{out}/icon_2048.png")
