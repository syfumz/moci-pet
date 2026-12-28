# Semua gambar Moci (karakter orisinal): telur, tiga tahap tumbuh, aksesori, latar, ikon.
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 1024
CX = 512
INK = (52, 30, 48, 255)
WHITE = (255, 255, 255, 255)

FACES = ['biasa', 'kedip', 'lirik', 'senang', 'lapar', 'ngantuk', 'sedih', 'tidur', 'kotor',
         'makan1', 'makan2', 'mandi1', 'mandi2',
         'kanan', 'semangat', 'kaget', 'pusing', 'cinta']
STAGES = ['bayi', 'anak', 'dewasa']
ACCS = ['polos', 'bunga', 'pita', 'topi', 'kacamata', 'mahkota']
COLORS = {  # badan, bayangan, garis, bagian dalam telinga, syal
    'putih': ((255, 247, 238), (246, 201, 190), (128, 76, 96), (255, 176, 188), (240, 98, 110)),
    'sakura': ((255, 215, 227), (241, 157, 190), (150, 66, 104), (255, 128, 168), (104, 160, 232)),
    'matcha': ((218, 241, 190), (158, 204, 132), (70, 106, 60), (246, 170, 150), (232, 140, 66)),
}
GEO = {  # pusat y, setengah lebar, tinggi atas, tinggi bawah, y mata, jarak mata, jari-jari mata
    'bayi': dict(cy=650, a=300, top=300, bot=250, ey=648, ex=122, er=66),
    'anak': dict(cy=630, a=330, top=350, bot=270, ey=604, ex=134, er=63),
    'dewasa': dict(cy=618, a=348, top=388, bot=284, ey=566, ex=138, er=58),
}

def layer():
    return Image.new('RGBA', (S, S), (0, 0, 0, 0))

def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))

def blob(cx, cy, a, top, bot, n=220):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        e = 2.05 if s < 0 else 3.0
        pts.append((cx + a * math.copysign(abs(c) ** (2 / (2.12 if s < 0 else e)), c),
                    cy + (top if s < 0 else bot) * math.copysign(abs(s) ** (2 / e), s)))
    return pts

def soft(im, box, color, blur, clip=None):
    # hanya alpha yang dikaburkan, supaya warnanya tidak berubah abu-abu
    a = Image.new('L', (S, S), 0)
    ImageDraw.Draw(a).ellipse(box, fill=color[3])
    a = a.filter(ImageFilter.GaussianBlur(blur))
    if clip is not None:
        a = ImageChops.multiply(a, clip)
    l = Image.new('RGBA', (S, S), color[:3] + (255,))
    l.putalpha(a)
    im.alpha_composite(l)

def paste_rot(im, part, center, angle):
    part = part.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(part, (int(center[0] - part.width / 2), int(center[1] - part.height / 2)))

def oval(im, center, w, h, fill, line, angle=0, width=18, inner=None):
    p = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.ellipse([20, 20, 20 + w, 20 + h], fill=fill + (255,), outline=line + (255,), width=width)
    if inner:
        d.ellipse([20 + w * .24, 20 + h * .2, 20 + w * .76, 20 + h * .78], fill=inner + (255,))
    paste_rot(im, p, center, angle)

def leaf(im, center, length, angle, line):
    w, h = length, int(length * .56)
    l = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(l)
    top = [(20 + w * i / 30, 20 + h / 2 - math.sin(math.pi * i / 30) ** .8 * h / 2) for i in range(31)]
    bot = [(20 + w * i / 30, 20 + h / 2 + math.sin(math.pi * i / 30) ** .8 * h / 2) for i in range(31)]
    d.polygon(top + bot[::-1], fill=(104, 190, 96, 255))
    d.polygon(top + [(20 + w, 20 + h / 2), (20, 20 + h / 2)], fill=(146, 220, 116, 255))
    d.line(top + bot[::-1] + [top[0]], fill=line + (255,), width=15, joint='curve')
    d.line([(36, 20 + h / 2), (w - 16, 20 + h / 2)], fill=(64, 138, 70, 255), width=9)
    paste_rot(im, l, center, angle)

def sparkle(d, x, y, r, color=(255, 230, 120, 255)):
    k = r * .26
    d.polygon([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r),
               (x - k, y + k), (x - r, y), (x - k, y - k)], fill=color)

def zed(d, x, y, s):
    for w, c in [(34, (70, 56, 130, 255)), (18, (214, 206, 255, 255))]:
        d.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], fill=c, width=w, joint='curve')

def drop(d, x, y, r, fill=(110, 190, 255, 255)):
    d.polygon([(x, y - r * 2), (x - r * .92, y - r * .4), (x + r * .92, y - r * .4)], fill=fill)
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    d.ellipse([x - r * .5, y - r * .2, x - r * .05, y + r * .35], fill=WHITE)

def heart(d, x, y, r, fill=(244, 76, 120, 255)):
    d.ellipse([x - r, y - r * .8, x + r * .06, y + r * .26], fill=fill)
    d.ellipse([x - r * .06, y - r * .8, x + r, y + r * .26], fill=fill)
    d.polygon([(x - r * .94, y), (x + r * .94, y), (x, y + r)], fill=fill)
    d.ellipse([x - r * .62, y - r * .55, x - r * .22, y - r * .15], fill=WHITE)

def bubbles(d, spots):
    for x, y, r in spots:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(212, 240, 255, 255), outline=(108, 176, 232, 255), width=11)
        d.ellipse([x - r * .55, y - r * .55, x - r * .1, y - r * .1], fill=WHITE)

def apple(im, d, x, y, r, line, bite=False):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(238, 82, 76, 255), outline=line + (255,), width=14)
    d.ellipse([x - r * .6, y - r * .6, x - r * .15, y - r * .15], fill=(255, 196, 186, 255))
    d.line([(x, y - r), (x + r * .2, y - r * 1.45)], fill=line + (255,), width=15)
    leaf(im, (x + r * .65, y - r * 1.2), int(r * 1.1), 24, line)

def thought(im, kind):
    """Balon pikiran di pojok kanan atas: apa yang dia mau."""
    d = ImageDraw.Draw(im)
    edge = (120, 100, 140, 255)
    for x, y, r in [(806, 408, 24), (848, 356, 36)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=edge, width=11)
    d.ellipse([754, 78, 1012, 320], fill=WHITE, outline=edge, width=13)
    im.alpha_composite(icon(kind, 172), (797, 113))

def draw(stage, color, face):
    g = GEO[stage]
    body_c, shade_c, line, inner, scarf = COLORS[color]
    tint = {'kotor': ((188, 158, 128), .42), 'tidur': ((188, 180, 255), .26), 'sedih': ((180, 204, 255), .34),
            'lapar': ((244, 224, 172), .3), 'ngantuk': ((214, 196, 236), .2)}.get(face)
    if tint:
        body_c, shade_c = mix(body_c, tint[0], tint[1]), mix(shade_c, tint[0], tint[1])
    cx, cy, a, top, bot = CX, g['cy'], g['a'], g['top'], g['bot']
    head, base = cy - top, cy + bot
    droop = face in ('sedih', 'lapar', 'ngantuk', 'tidur')
    happy = face in ('senang', 'mandi2')
    im = layer()
    soft(im, [cx - a + 10, base - 36, cx + a - 10, base + 52], (30, 20, 60, 100), 18)

    # tunas di kepala
    d = ImageDraw.Draw(im)
    stem = [(cx, head + 24), (cx + 4, head - 44), (cx + 20, head - 84)]
    for w, c in [(38, line), (16, (92, 170, 90))]:
        d.line(stem, fill=c + (255,), width=w, joint='curve')
    tip = head - 92
    if stage == 'bayi':
        leaf(im, (cx + 96, tip + (30 if droop else 0)), 170, -20 if droop else 22, line)
    else:
        big = 240 if stage == 'dewasa' else 214
        leaf(im, (cx + big * .52, tip + (26 if droop else -4)), big, -14 if droop else 22, line)
        leaf(im, (cx - big * .32, tip + (44 if droop else 18)), int(big * .7), 198 if droop else 150, line)
    if stage == 'dewasa':
        d = ImageDraw.Draw(im)
        fx, fy = cx + 16, tip + 8
        for k in range(5):
            t = -math.pi / 2 + k * 2 * math.pi / 5
            x, y = fx + math.cos(t) * 40, fy + math.sin(t) * 40
            d.ellipse([x - 36, y - 36, x + 36, y + 36], fill=(255, 168, 198, 255), outline=line + (255,), width=11)
        d.ellipse([fx - 27, fy - 27, fx + 27, fy + 27], fill=(255, 214, 90, 255), outline=line + (255,), width=10)

    # telinga
    if stage != 'bayi':
        w, h = (140, 176) if stage == 'anak' else (158, 214)
        for side in (-1, 1):
            oval(im, (cx + side * a * .64, head + top * .2 + (34 if droop else 0)), w, h, body_c, line,
                 -side * (62 if droop else 30), inner=inner)
    # kaki
    for side in (-1, 1):
        oval(im, (cx + side * a * .46, base - 6), 160, 96, shade_c, line)

    # badan
    shape = blob(cx, cy, a, top, bot)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).polygon(shape, fill=255)
    fill = Image.new('RGBA', (S, S), body_c + (255,))
    fill.putalpha(mask)
    im.alpha_composite(fill)
    rim = ImageChops.subtract(mask, ImageChops.offset(mask, -44, -70)).filter(ImageFilter.GaussianBlur(32))
    sh = Image.new('RGBA', (S, S), shade_c + (255,))
    sh.putalpha(ImageChops.multiply(rim, mask))
    im.alpha_composite(sh)
    soft(im, [cx - a * .72, head + 30, cx + a * .2, head + top * .82], (255, 255, 255, 190), 46, mask)
    if face != 'kotor':  # perut
        soft(im, [cx - a * .54, cy + bot * .1, cx + a * .54, cy + bot * 1.2], (255, 255, 255, 200), 8, mask)
    d = ImageDraw.Draw(im)
    d.line(shape + shape[:3], fill=line + (255,), width=20, joint='curve')
    gloss = Image.new('RGBA', (130, 90), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).ellipse([14, 20, 116, 70], fill=(255, 255, 255, 240))
    paste_rot(im, gloss, (cx - a * .58, head + top * .3), 40)

    ey, ex, er = g['ey'], (cx - g['ex'], cx + g['ex']), g['er']
    mouth = ey + er * 1.45

    # syal (dewasa)
    if stage == 'dewasa':
        sy = int(mouth + 104)
        band = Image.new('L', (S, S), 0)
        bd = ImageDraw.Draw(band)
        bd.chord([cx - a * 1.25, sy - 190, cx + a * 1.25, sy + 82], 0, 180, fill=255)
        bd.ellipse([cx - a * 1.25, sy - 170, cx + a * 1.25, sy + 14], fill=0)
        band = ImageChops.multiply(band, mask)
        scarf_l = Image.new('RGBA', (S, S), scarf + (255,))
        scarf_l.putalpha(band)
        im.alpha_composite(scarf_l)
        outline = ImageChops.subtract(band.filter(ImageFilter.MaxFilter(13)), band)
        ol = Image.new('RGBA', (S, S), line + (255,))
        ol.putalpha(ImageChops.multiply(outline, mask))
        im.alpha_composite(ol)
        d = ImageDraw.Draw(im)
        tail = [(cx + a * .42, sy + 40), (cx + a * .66, sy + 26), (cx + a * .74, sy + 136), (cx + a * .50, sy + 150)]
        d.polygon(tail, fill=scarf + (255,))
        d.line(tail + tail[:1], fill=line + (255,), width=13, joint='curve')

    # pipi
    for side in (-1, 1):
        px = cx + side * (g['ex'] + er * 1.25)
        py = ey + er * 1.2
        soft(im, [px - 62, py - 36, px + 62, py + 36], (255, 112, 142, 190), 10, mask)
        d = ImageDraw.Draw(im)
        for k in (-1, 0, 1):
            d.line([(px + k * 30 + 8, py - 15), (px + k * 30 - 8, py + 15)], fill=(226, 86, 122, 255), width=8)
    d = ImageDraw.Draw(im)

    def eye(x, look=0):
        w, h = er, er * 1.2
        d.ellipse([x - w, ey - h, x + w, ey + h], fill=INK)
        iris = Image.new('L', (S, S), 0)
        ImageDraw.Draw(iris).ellipse([x - w + 12, ey - h + 12, x + w - 12, ey + h - 12], fill=255)
        low = Image.new('L', (S, S), 0)
        ImageDraw.Draw(low).ellipse([x - w, ey + h * .18, x + w, ey + h * 1.7], fill=255)
        glow = Image.new('RGBA', (S, S), (150, 96, 190, 255))
        glow.putalpha(ImageChops.multiply(iris, low).filter(ImageFilter.GaussianBlur(7)))
        im.alpha_composite(glow)
        e = ImageDraw.Draw(im)
        x += look
        e.ellipse([x - w * .12, ey - h * .74, x + w * .66, ey - h * .08], fill=WHITE)
        e.ellipse([x - w * .56, ey + h * .28, x - w * .2, ey + h * .58], fill=WHITE)

    def arc(box, s, e, width=24):
        d.arc(box, s, e, fill=INK, width=width)

    def shut_happy():
        for x in ex:
            arc([x - er, ey - er * .45, x + er, ey + er * 1.3], 204, 336, 28)

    def smile_w(y):
        arc([cx - 50, y - 46, cx, y + 20], 20, 165, 20)
        arc([cx, y - 46, cx + 50, y + 20], 15, 160, 20)

    def open_mouth(y, w, h):
        d.chord([cx - w, y - h, cx + w, y + h], 0, 180, fill=INK)
        d.chord([cx - w * .55, y + h * .25, cx + w * .55, y + h * .98], 0, 360, fill=(250, 116, 140, 255))

    if face == 'tidur':
        for x in ex:
            arc([x - er, ey - er * 1.05, x + er, ey + er * .5], 28, 152, 26)
        d.ellipse([cx - 24, mouth - 20, cx + 24, mouth + 28], fill=INK)
        d.ellipse([cx + 36, mouth - 6, cx + 120, mouth + 78], fill=(196, 230, 255, 235), outline=(120, 180, 236, 255), width=9)
        zed(d, 806, 276, 78); zed(d, 904, 172, 56)
    elif face == 'senang':
        shut_happy()
        open_mouth(mouth - 18, 78, 90)
        sparkle(d, 100, 420, 56); sparkle(d, 928, 370, 46); sparkle(d, 872, 214, 30); sparkle(d, 196, 250, 26)
    elif face in ('makan1', 'makan2'):
        shut_happy()
        if face == 'makan1':
            open_mouth(mouth - 26, 70, 100)
        else:
            d.ellipse([cx - 34, mouth - 24, cx + 34, mouth + 34], fill=INK)
            for x, y in [(cx - 150, mouth + 30), (cx + 140, mouth + 8), (cx + 176, mouth + 60)]:
                d.ellipse([x, y, x + 28, y + 28], fill=(226, 168, 96, 255))
    elif face in ('mandi1', 'mandi2'):
        shut_happy()
        smile_w(mouth)
        if face == 'mandi1':
            bubbles(d, [(236, 420, 66), (324, 346, 46), (762, 466, 78), (700, 372, 40), (206, 800, 58),
                        (318, 872, 40), (812, 812, 66), (722, 876, 38), (902, 596, 28), (118, 570, 24)])
        else:
            bubbles(d, [(272, 372, 48), (380, 318, 58), (500, 292, 40), (736, 416, 52), (830, 540, 34),
                        (168, 690, 46), (262, 868, 62), (740, 850, 74), (880, 730, 40), (140, 480, 32)])
    elif face == 'cinta':
        for x in ex:
            heart(d, x, ey, er * 1.12)
        open_mouth(mouth - 14, 60, 72)
    elif face == 'pusing':
        for x in ex:
            for k in (-1, 1):
                d.line([(x - er * .75, ey - er * .75 * k), (x + er * .75, ey + er * .75 * k)], fill=INK, width=28)
        d.line([(cx - 60, mouth + 20), (cx - 30, mouth), (cx, mouth + 22), (cx + 30, mouth), (cx + 60, mouth + 20)],
               fill=INK, width=21, joint='curve')
        for x, y, r in [(150, 300, 46), (874, 320, 40), (806, 180, 28), (214, 170, 26)]:
            sparkle(d, x, y, r)
    else:
        if face == 'kedip':
            for x in ex:
                d.line([(x - er * .9, ey + 10), (x + er * .9, ey + 10)], fill=INK, width=26)
        elif face == 'ngantuk':
            for x in ex:
                d.chord([x - er, ey - er * .9, x + er, ey + er], 0, 180, fill=INK)
                d.ellipse([x + 6, ey + 8, x + 28, ey + 30], fill=WHITE)
                d.line([(x - er * 1.12, ey + 2), (x + er * 1.12, ey + 2)], fill=INK, width=22)
        elif face == 'lirik':
            eye(ex[0] - 18, -14); eye(ex[1] - 18, -14)
        elif face == 'kanan':
            eye(ex[0] + 18, 14); eye(ex[1] + 18, 14)
        else:
            eye(ex[0]); eye(ex[1])
        d = ImageDraw.Draw(im)
        if face == 'sedih':
            for side, x in zip((-1, 1), ex):
                d.line([(x - er, ey - er * 1.55 - side * 18), (x + er, ey - er * 1.55 + side * 18)], fill=line + (255,), width=22)
                drop(d, x + side * er * .7, ey + er * 1.75, 26)
            arc([cx - 50, mouth - 6, cx + 50, mouth + 70], 205, 335)
        elif face == 'lapar':
            open_mouth(mouth - 40, 56, 96)
            drop(d, cx + 74, mouth + 62, 24, (156, 212, 255, 255))
        elif face == 'semangat':
            open_mouth(mouth - 24, 62, 84)
        elif face == 'kaget':
            d.ellipse([cx - 40, mouth - 30, cx + 40, mouth + 62], fill=INK)
            drop(d, cx + a * .66, ey - 90, 30)
        elif face == 'ngantuk':
            d.ellipse([cx - 32, mouth - 24, cx + 32, mouth + 54], fill=INK)
        elif face == 'kotor':
            d.line([(cx - 66, mouth + 8), (cx - 33, mouth - 12), (cx, mouth + 14), (cx + 33, mouth - 12), (cx + 66, mouth + 8)],
                   fill=INK, width=21, joint='curve')
            for fx, fy, r in [(-.74, -.22, 46), (-.55, -.34, 22), (.66, .42, 50), (.5, .7, 28), (-.66, .6, 36), (.7, -.3, 20)]:
                x, y = cx + a * fx, cy + bot * fy
                d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=(150, 108, 78, 255))
            for x in (108, 912):
                d.line([(x, 560), (x + 28, 508), (x - 6, 462), (x + 24, 410)], fill=(158, 178, 104, 255), width=19, joint='curve')
        else:
            smile_w(mouth)

    # tangan (di depan badan)
    up = face in ('senang', 'mandi2', 'semangat', 'cinta', 'kaget')
    for side in (-1, 1):
        if face in ('makan1', 'makan2'):
            oval(im, (cx + side * 92, mouth + (132 if face == 'makan1' else 108)), 96, 120, body_c, line, side * 58)
        elif up:
            oval(im, (cx + side * (a + 8), cy - top * .12), 116, 172, body_c, line, side * 44)
        else:
            oval(im, (cx + side * (a - 6), cy + bot * .24), 112, 164, body_c, line, -side * 24)

    wants = {'lapar': 'makan', 'kotor': 'mandi', 'ngantuk': 'tidur', 'sedih': 'main'}.get(face)
    if wants:
        thought(im, wants)
    return im

def accessory(stage, name):
    """Lapisan terpisah yang ditumpuk di atas Moci."""
    g = GEO[stage]
    im = layer()
    if name == 'polos':
        return im
    d = ImageDraw.Draw(im)
    line = (96, 52, 74, 255)
    head = g['cy'] - g['top']
    x, y = CX - g['a'] * .5, head + 96
    if name == 'bunga':
        for k in range(5):
            t = -math.pi / 2 + k * 2 * math.pi / 5
            px, py = x + math.cos(t) * 56, y + math.sin(t) * 56
            d.ellipse([px - 50, py - 50, px + 50, py + 50], fill=(255, 136, 176, 255), outline=line, width=12)
        d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(255, 214, 88, 255), outline=line, width=12)
    elif name == 'pita':
        for side in (-1, 1):
            pts = [(x, y), (x + side * 122, y - 76), (x + side * 108, y + 72), (x, y)]
            d.polygon(pts, fill=(238, 70, 96, 255))
            d.line(pts, fill=line, width=16, joint='curve')
        d.ellipse([x - 42, y - 40, x + 42, y + 40], fill=(206, 44, 76, 255), outline=line, width=14)
    elif name == 'topi':
        hat = Image.new('RGBA', (320, 330), (0, 0, 0, 0))
        h = ImageDraw.Draw(hat)
        cone = [(40, 278), (160, 54), (280, 278)]
        h.polygon(cone, fill=(104, 128, 240, 255))
        for k, yy in enumerate((130, 210)):
            half = (yy - 54) * 120 / 224
            h.line([(160 - half, yy), (160 + half, yy + 14)], fill=(255, 214, 88, 255), width=26)
        h.line(cone + cone[:1], fill=line, width=16, joint='curve')
        h.ellipse([116, 16, 204, 100], fill=(255, 136, 176, 255), outline=line, width=13)
        h.rounded_rectangle([22, 256, 298, 306], radius=24, fill=WHITE, outline=line, width=13)
        paste_rot(im, hat, (CX - g['a'] * .44, head + 24), 26)
    elif name == 'kacamata':
        r = g['er'] * 1.5
        for side in (-1, 1):
            ex = CX + side * g['ex']
            d.ellipse([ex - r, g['ey'] - r, ex + r, g['ey'] + r], fill=(160, 220, 255, 40), outline=(64, 58, 120, 255), width=22)
            d.arc([ex - r + 34, g['ey'] - r + 34, ex + r - 34, g['ey'] + r - 34], 190, 250, fill=WHITE, width=16)
        d.arc([CX - g['ex'] + r - 24, g['ey'] - 44, CX + g['ex'] - r + 24, g['ey'] + 22], 200, 340, fill=(64, 58, 120, 255), width=22)
        for side in (-1, 1):
            d.line([(CX + side * (g['ex'] + r), g['ey'] - 8), (CX + side * (g['a'] - 8), g['ey'] - 40)], fill=(64, 58, 120, 255), width=20)
    elif name == 'mahkota':
        crown = Image.new('RGBA', (340, 290), (0, 0, 0, 0))
        c = ImageDraw.Draw(crown)
        pts = [(50, 236), (30, 70), (112, 140), (170, 36), (228, 140), (310, 70), (290, 236), (50, 236)]
        c.polygon(pts, fill=(255, 200, 56, 255))
        c.line(pts, fill=line, width=18, joint='curve')
        for px, py in [(30, 70), (170, 36), (310, 70)]:
            c.ellipse([px - 27, py - 27, px + 27, py + 27], fill=(126, 198, 255, 255), outline=line, width=10)
        c.ellipse([140, 156, 200, 216], fill=(238, 82, 104, 255), outline=line, width=10)
        paste_rot(im, crown, (CX - g['a'] * .48, head + 34), 22)
    return im

def egg(cracks):
    im = layer()
    soft(im, [240, 850, 784, 944], (30, 20, 60, 110), 18)
    line = (128, 76, 96, 255)
    shape = blob(CX, 590, 290, 390, 320)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).polygon(shape, fill=255)
    fill = Image.new('RGBA', (S, S), (255, 244, 226, 255))
    d = ImageDraw.Draw(fill)
    for x, y, r in [(350, 380, 66), (660, 500, 86), (420, 730, 92), (690, 790, 50), (270, 610, 44), (570, 290, 40)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(160, 214, 134, 255))
    fill.putalpha(mask)
    im.alpha_composite(fill)
    soft(im, [280, 240, 560, 560], (255, 255, 255, 170), 40, mask)
    d = ImageDraw.Draw(im)
    d.line(shape + shape[:3], fill=line, width=20, joint='curve')
    if cracks >= 1:
        d.line([(512, 206), (478, 300), (540, 350), (492, 440), (536, 494)], fill=line, width=18, joint='curve')
    if cracks >= 2:
        d.line([(226, 590), (320, 560), (376, 626), (462, 566), (540, 634), (628, 570), (706, 628), (798, 586)],
               fill=line, width=18, joint='curve')
        d.line([(536, 494), (610, 520), (640, 462)], fill=line, width=16, joint='curve')
        sparkle(d, 160, 330, 52); sparkle(d, 878, 280, 40)
    return im

def scene(w, h, kind, tema='taman'):
    """Latar: 'siang', 'sore', 'malam', atau 'hemat'. Sudut membulat."""
    W, H = w * 2, h * 2
    if kind == 'hemat':  # hampir seluruhnya hitam: piksel hitam AMOLED tidak menyala
        im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(im)
        d.arc([-W * .2, H * .88, W * 1.2, H * 1.9], 220, 320, fill=(58, 52, 96, 255), width=max(2, int(W * .008)))
        return im.resize((w, h), Image.LANCZOS)
    night = kind == 'malam'
    top, bot = {'siang': ((112, 184, 244), (214, 240, 255)), 'sore': ((248, 150, 128), (255, 222, 164)),
                'malam': ((28, 26, 68), (70, 58, 138))}[kind]
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix(top, bot, y / H) + (255,))
    u = W / 100
    if tema != 'taman':
        return finish_scene(theme(im, d, W, H, u, kind, tema), w, h)
    if night:
        rnd = random.Random(3)
        for _ in range(26):
            x, y, r = rnd.uniform(4, 96) * u, rnd.uniform(.04, .58) * H, rnd.uniform(.35, .9) * u
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, 255))
        moon = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(moon)
        cx, cy, r = 16 * u, .2 * H, 9 * u
        md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        md.ellipse([cx - r * .35, cy - r * 1.3, cx + r * 1.6, cy + r * .65], fill=0)
        im.paste((255, 236, 160, 255), (0, 0), moon)
        hills = [((58, 66, 120), -20, .66, 80), ((48, 92, 112), 30, .70, 130), ((40, 76, 98), -30, .79, 160)]
    else:
        if kind == 'sore':
            d.ellipse([72 * u, .46 * H, 94 * u, .46 * H + 22 * u], fill=(255, 236, 150, 255))
        cloud = (255, 236, 224, 255) if kind == 'sore' else WHITE
        for cx, cy, s in [(16, .2, 1.0), (82, .16, .7)]:
            for dx, dy, r in [(-7, 1, 5), (0, -1.5, 7), (7, 1, 5.5), (0, 2, 6)]:
                x, y, rr = (cx + dx * s) * u, cy * H + dy * s * u, r * s * u
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=cloud)
        hills = [((168, 222, 176), -20, .66, 80), ((140, 210, 132), 30, .70, 130), ((116, 194, 112), -30, .79, 160)]
        if kind == 'sore':
            hills = [(mix(c, (210, 140, 80), .3), x, y, wd) for c, x, y, wd in hills]
    for color, x, y, width in hills:
        d.ellipse([x * u, y * H, (x + width) * u, y * H + H], fill=color + (255,))
    for x, y in [(9, .86), (90, .83), (16, .94), (80, .93)]:
        cx, cy, r = x * u, y * H, 1.1 * u
        petal = (170, 160, 230, 255) if night else WHITE
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            d.ellipse([cx + dx * r - r, cy + dy * r - r, cx + dx * r + r, cy + dy * r + r], fill=petal)
        d.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], fill=(255, 204, 72, 255))
    return finish_scene(im, w, h)

def finish_scene(im, w, h):
    W, H = im.size
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=int(W * .13), fill=255)
    im.putalpha(mask)
    return im.resize((w, h), Image.LANCZOS)

def theme(im, d, W, H, u, kind, tema):
    """Latar dari toko: 'pantai', 'salju', atau 'angkasa'."""
    night = kind == 'malam'
    shade = lambda c: (mix(c, (30, 30, 80), .55) if night else mix(c, (230, 130, 90), .22) if kind == 'sore' else c) + (255,)
    rnd = random.Random(7)

    def dots(n, low, color, size):
        for _ in range(n):
            x, y, r = rnd.uniform(3, 97) * u, rnd.uniform(.03, low) * H, rnd.uniform(*size) * u
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)

    if tema == 'angkasa':
        for y in range(H):
            d.line([(0, y), (W, y)], fill=mix((12, 10, 36), (62, 34, 96), y / H) + (255,))
        dots(48, .72, (255, 250, 226, 255), (.25, .8))
        d.ellipse([70 * u, .12 * H, 88 * u, .12 * H + 18 * u], fill=(240, 160, 110, 255))
        d.arc([63 * u, .12 * H + 5 * u, 95 * u, .12 * H + 13 * u], -25, 205, fill=(255, 224, 170, 255), width=int(1.4 * u))
        d.ellipse([-25 * u, .76 * H, 125 * u, 1.7 * H], fill=(150, 146, 176, 255))
        for x, y, r in [(14, .88, 5), (38, .95, 3), (80, .9, 6), (62, .97, 2.5)]:
            d.ellipse([(x - r) * u, y * H - r * u * .45, (x + r) * u, y * H + r * u * .45], fill=(116, 112, 146, 255))
        return im
    if night:
        dots(24, .5, (255, 250, 220, 255), (.3, .8))
        d.ellipse([10 * u, .1 * H, 24 * u, .1 * H + 14 * u], fill=(255, 236, 160, 255))
    if tema == 'pantai':
        if not night:
            sun = (255, 214, 80, 255) if kind == 'siang' else (255, 150, 96, 255)
            d.ellipse([68 * u, .14 * H, 86 * u, .14 * H + 18 * u], fill=sun)
        d.rectangle([0, .56 * H, W, H], fill=shade((54, 164, 214)))
        for x, y in [(10, .61), (34, .66), (66, .6), (84, .68), (50, .72)]:
            d.arc([x * u, y * H, (x + 10) * u, y * H + 4 * u], 200, 340, fill=shade((210, 240, 255)), width=max(2, int(.8 * u)))
        d.ellipse([-30 * u, .76 * H, 130 * u, 1.6 * H], fill=shade((248, 216, 150)))
        d.line([(12 * u, .84 * H), (16 * u, .5 * H), (21 * u, .32 * H)], fill=shade((150, 104, 66)), width=int(2.6 * u), joint='curve')
        for box, a0, a1 in [((2, .3, 26, .5), 180, 300), ((16, .28, 40, .5), 240, 360), ((8, .2, 30, .46), 200, 330)]:
            d.chord([box[0] * u, box[1] * H, box[2] * u, box[3] * H], a0, a1, fill=shade((60, 160, 90)))
        for x, y in [(80, .9), (90, .84)]:
            d.chord([(x - 3) * u, y * H, (x + 3) * u, y * H + 6 * u], 180, 360, fill=shade((255, 150, 130)))
    else:  # salju
        d.ellipse([-20 * u, .64 * H, 60 * u, 1.6 * H], fill=shade((204, 222, 246)))
        d.ellipse([30 * u, .68 * H, 140 * u, 1.6 * H], fill=shade((226, 238, 252)))
        d.ellipse([-30 * u, .8 * H, 130 * u, 1.7 * H], fill=shade((248, 250, 255)))
        for x, base, s in [(11, .76, 1.0), (89, .78, .85), (22, .72, .6)]:
            d.rectangle([(x - 1.2 * s) * u, base * H - 3 * u, (x + 1.2 * s) * u, base * H + 2 * u], fill=shade((130, 92, 70)))
            for k in range(3):
                top = base * H - (20 - k * 5) * s * u
                half = (5 + k * 2) * s * u
                d.polygon([(x * u, top - 5 * s * u), (x * u - half, top + 6 * s * u), (x * u + half, top + 6 * s * u)], fill=shade((62, 134, 108)))
        dots(34, .95, (255, 255, 255, 235), (.4, 1.0))
    return im

ICONS = {'makan': (240, 100, 80), 'main': (44, 176, 112), 'mandi': (44, 146, 222), 'tidur': (112, 96, 228),
         'bangun': (244, 160, 44), 'kiri': (44, 176, 112), 'kanan': (44, 146, 222),
         'tangkap': (232, 112, 60), 'lompat': (44, 146, 222), 'misi': (232, 158, 36), 'lemari': (226, 92, 150), 'kembali': (100, 100, 128),
         'kue': (222, 92, 150), 'susu': (90, 140, 224), 'atur': (100, 100, 128),
         'ingat': (150, 96, 214), 'toko': (232, 128, 60), 'piala': (214, 150, 40)}

def icon(name, size):
    n = 256
    base = ICONS[name]
    color = base + (255,)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 251, 251], fill=mix(base, (0, 0, 0), .34) + (255,))
    d.ellipse([4, 4, 251, 235], fill=mix(base, (255, 255, 255), .2) + (255,))
    d.ellipse([10, 16, 245, 236], fill=color)
    if name == 'makan':
        d.ellipse([60, 84, 142, 188], fill=WHITE); d.ellipse([114, 84, 196, 188], fill=WHITE)
        d.ellipse([86, 110, 170, 198], fill=WHITE)
        d.line([(128, 98), (134, 62)], fill=WHITE, width=14)
        d.ellipse([140, 50, 186, 78], fill=WHITE)
    elif name == 'main':
        d.ellipse([56, 54, 200, 198], fill=WHITE)
        d.arc([8, 54, 130, 198], 298, 62, fill=color, width=14)
        d.arc([126, 54, 248, 198], 118, 242, fill=color, width=14)
    elif name == 'mandi':
        d.polygon([(128, 44), (73, 126), (183, 126)], fill=WHITE)
        d.ellipse([64, 90, 192, 208], fill=WHITE)
        d.arc([88, 108, 164, 184], 100, 180, fill=color, width=14)
    elif name == 'tidur':
        m = Image.new('L', (n, n), 0)
        md = ImageDraw.Draw(m)
        md.ellipse([54, 50, 198, 194], fill=255)
        md.ellipse([102, 26, 236, 160], fill=0)
        im.paste(WHITE, (0, 0), m)
        sparkle(d, 176, 82, 30, WHITE)
    elif name == 'bangun':
        d.ellipse([84, 80, 172, 168], fill=WHITE)
        for k in range(8):
            t = k * math.pi / 4
            d.line([(128 + 62 * math.cos(t), 124 + 62 * math.sin(t)), (128 + 86 * math.cos(t), 124 + 86 * math.sin(t))], fill=WHITE, width=17)
    elif name == 'tangkap':  # keranjang dan bintang
        d.chord([52, 40, 204, 196], 0, 180, fill=WHITE)
        d.rounded_rectangle([44, 108, 212, 134], radius=13, fill=WHITE)
        sparkle(d, 128, 66, 40, WHITE)
        for x in (96, 128, 160):
            d.line([(x, 144), (x, 180)], fill=color, width=11)
    elif name == 'lompat':
        d.polygon([(128, 40), (60, 116), (100, 116), (100, 170), (156, 170), (156, 116), (196, 116)], fill=WHITE)
        d.rounded_rectangle([70, 190, 186, 212], radius=11, fill=WHITE)
    elif name == 'kue':
        d.polygon([(70, 138), (186, 138), (166, 206), (90, 206)], fill=WHITE)
        for x, y, r in [(92, 124, 32), (128, 104, 44), (164, 124, 32)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
        d.ellipse([112, 36, 144, 68], fill=WHITE)
    elif name == 'susu':
        d.rounded_rectangle([102, 42, 154, 74], radius=10, fill=WHITE)
        d.rounded_rectangle([76, 66, 180, 212], radius=34, fill=WHITE)
        d.rectangle([84, 122, 172, 164], fill=color)
    elif name == 'atur':  # roda gigi
        for k in range(8):
            t = k * math.pi / 4
            d.line([(128, 124), (128 + 82 * math.cos(t), 124 + 82 * math.sin(t))], fill=WHITE, width=34)
        d.ellipse([68, 64, 188, 184], fill=WHITE)
        d.ellipse([102, 98, 154, 150], fill=color)
    elif name == 'ingat':  # mata
        d.chord([44, 62, 212, 198], 180, 360, fill=WHITE)
        d.chord([44, 58, 212, 194], 0, 180, fill=WHITE)
        d.ellipse([96, 96, 160, 160], fill=color)
        d.ellipse([110, 106, 130, 126], fill=WHITE)
    elif name == 'toko':  # tas belanja
        d.arc([92, 44, 164, 140], 180, 360, fill=WHITE, width=16)
        d.polygon([(70, 92), (186, 92), (200, 204), (56, 204)], fill=WHITE)
    elif name == 'piala':
        d.chord([74, 18, 182, 160], 0, 180, fill=WHITE)
        d.rectangle([74, 62, 182, 90], fill=WHITE)
        d.arc([44, 68, 100, 134], 90, 270, fill=WHITE, width=14)
        d.arc([156, 68, 212, 134], 270, 90, fill=WHITE, width=14)
        d.rectangle([116, 154, 140, 190], fill=WHITE)
        d.rounded_rectangle([82, 186, 174, 212], radius=8, fill=WHITE)
    elif name == 'misi':
        pts = []
        for k in range(10):
            t = -math.pi / 2 + k * math.pi / 5
            r = 90 if k % 2 == 0 else 42
            pts.append((128 + r * math.cos(t), 130 + r * math.sin(t)))
        d.polygon(pts, fill=WHITE)
        d.line(pts + pts[:2], fill=WHITE, width=14, joint='curve')
    elif name == 'lemari':  # kaus
        d.polygon([(92, 58), (48, 88), (68, 128), (86, 118), (86, 196), (170, 196), (170, 118), (188, 128), (208, 88), (164, 58)], fill=WHITE)
        d.chord([100, 30, 156, 86], 0, 180, fill=color)
    else:
        s = -1 if name in ('kiri', 'kembali') else 1
        d.line([(128 - s * 26, 68), (128 + s * 34, 124), (128 - s * 26, 180)], fill=WHITE, width=30, joint='curve')
    return im.resize((size, size), Image.LANCZOS)

FX = ['apel', 'kue', 'susu', 'bintang', 'hati', 'gelembung', 'awan', 'batu']

def effect(name, size):
    # benda kecil yang bergerak di layar
    im = layer()
    d = ImageDraw.Draw(im)
    rgb = (96, 52, 74)
    line = rgb + (255,)
    if name == 'apel':
        apple(im, d, 512, 600, 340, rgb)
        d = ImageDraw.Draw(im)
        d.arc([172, 260, 852, 940], 0, 360, fill=line, width=44)
    elif name == 'kue':
        d.polygon([(230, 560), (794, 560), (700, 930), (324, 930)], fill=(226, 168, 96, 255))
        d.line([(230, 560), (324, 930), (700, 930), (794, 560)], fill=line, width=48, joint='curve')
        for x in (400, 512, 624):
            d.line([(x, 620), (x, 870)], fill=(190, 130, 70, 255), width=36)
        puffs = [(320, 500, 150), (512, 420, 200), (704, 500, 150)]
        for grow, color in [(40, line), (0, (255, 160, 196, 255))]:
            for x, y, r in puffs:
                d.ellipse([x - r - grow, y - r - grow, x + r + grow, y + r + grow], fill=color)
        d.ellipse([440, 100, 584, 244], fill=(238, 82, 76, 255), outline=line, width=36)
    elif name == 'susu':
        d.rounded_rectangle([392, 100, 632, 250], radius=40, fill=(104, 160, 232, 255), outline=line, width=44)
        d.rounded_rectangle([272, 220, 752, 940], radius=150, fill=WHITE, outline=line, width=48)
        d.rectangle([296, 500, 728, 720], fill=(255, 214, 90, 255))
        for x in (440, 584):
            d.ellipse([x - 36, 560, x + 36, 650], fill=INK)
    elif name == 'bintang':
        pts = []
        for k in range(10):
            t = -math.pi / 2 + k * math.pi / 5
            r = 470 if k % 2 == 0 else 220
            pts.append((512 + r * math.cos(t), 540 + r * math.sin(t)))
        d.polygon(pts, fill=(255, 208, 64, 255))
        d.line(pts + pts[:2], fill=line, width=56, joint='curve')
        for x in (420, 604):
            d.ellipse([x - 40, 500, x + 40, 600], fill=INK)
    elif name == 'hati':
        heart(d, 512, 480, 470)
    elif name == 'gelembung':
        bubbles(d, [(420, 580, 330), (760, 300, 190), (180, 220, 130)])
    elif name == 'awan':  # awan hujan yang cemberut: jangan ditangkap
        puffs = [(300, 420, 220), (520, 320, 270), (740, 430, 210), (520, 470, 230)]
        for grow, color in [(34, line), (0, (132, 140, 178, 255))]:
            for x, y, r in puffs:
                d.ellipse([x - r - grow, y - r - grow, x + r + grow, y + r + grow], fill=color)
        d.line([(330, 340), (460, 410)], fill=INK, width=48)
        d.line([(710, 340), (580, 410)], fill=INK, width=48)
        for x in (410, 630):
            d.ellipse([x - 46, 430, x + 46, 530], fill=INK)
        for x in (320, 520, 720):
            drop(d, x, 900, 62)
    else:  # batu
        pts = [(90, 880), (150, 560), (360, 340), (640, 300), (860, 500), (950, 880)]
        d.polygon(pts, fill=(156, 146, 160, 255))
        d.polygon([(360, 340), (640, 300), (700, 520), (430, 560)], fill=(188, 180, 192, 255))
        d.line(pts + pts[:2], fill=line, width=56, joint='curve')
        for x in (420, 620):
            d.ellipse([x - 38, 640, x + 38, 730], fill=INK)
    return im.resize((size, size), Image.LANCZOS)

_cache = {}

def master(key):
    if key not in _cache:
        kind = key[0]
        if kind == 'pet':
            _cache[key] = draw(*key[1:])
        elif kind == 'acc':
            _cache[key] = accessory(*key[1:])
        else:
            _cache[key] = egg(key[1])
    return _cache[key]

def save(im, size, path, colors=96):
    im.resize((size, size), Image.LANCZOS).quantize(colors, method=Image.FASTOCTREE).save(path, optimize=True)

def export(folder, pet, stage_size, button, small, item):
    os.makedirs(folder, exist_ok=True)
    for st in STAGES:
        for col in COLORS:
            for face in FACES:
                save(master(('pet', st, col, face)), pet, f'{folder}/p_{st}_{col}_{face}.png')
        for acc in ACCS:
            save(master(('acc', st, acc)), pet, f'{folder}/a_{st}_{acc}.png')
    for k in range(3):
        save(master(('egg', k)), pet, f'{folder}/telur{k}.png')
    for kind in ('siang', 'sore', 'malam', 'hemat'):
        scene(*stage_size, kind).save(f'{folder}/{kind}.png', optimize=True)
    for kind in ('siang', 'sore', 'malam'):
        for tema in ('pantai', 'salju'):
            scene(*stage_size, kind, tema).save(f'{folder}/{tema}_{kind}.png', optimize=True)
    scene(*stage_size, 'malam', 'angkasa').save(f'{folder}/angkasa.png', optimize=True)
    for arah in ('kiri', 'kanan'):  # penunjuk arah di game Ingat
        icon(arah, item).save(f'{folder}/fx_{arah}.png', optimize=True)
    for name in FX:
        effect(name, item).save(f'{folder}/fx_{name}.png', optimize=True)
    for name in ICONS:
        icon(name, button).save(f'{folder}/btn_{name}.png', optimize=True)
        icon(name, small).save(f'{folder}/kecil_{name}.png', optimize=True)
    bg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bg).ellipse([0, 0, S - 1, S - 1], fill=(112, 184, 244, 255))
    bg.alpha_composite(master(('pet', 'anak', 'putih', 'senang')).resize((900, 900), Image.LANCZOS), (62, 66))
    bg.resize((192, 192), Image.LANCZOS).save(f'{folder}/icon.png')
