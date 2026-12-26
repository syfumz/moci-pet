# Semua gambar Moci (karakter orisinal): badan, latar, dan ikon tombol.
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 1024
AA = 2  # supersampling
LINE = (86, 52, 74, 255)
INK = (58, 34, 52, 255)
WHITE = (255, 255, 255, 255)

MOODS = ['biasa', 'senang', 'lapar', 'ngantuk', 'sedih', 'tidur', 'kotor', 'makan', 'mandi']
ACCS = ['polos', 'bunga', 'pita', 'mahkota']

SKIN = {  # (warna badan, warna bayangan)
    'biasa': ((255, 245, 238), (246, 198, 196)),
    'senang': ((255, 245, 238), (246, 198, 196)),
    'makan': ((255, 245, 238), (246, 198, 196)),
    'lapar': ((252, 238, 214), (232, 190, 150)),
    'ngantuk': ((246, 238, 246), (208, 184, 218)),
    'sedih': ((228, 238, 255), (168, 188, 236)),
    'tidur': ((234, 230, 255), (176, 164, 232)),
    'kotor': ((230, 218, 198), (188, 160, 134)),
    'mandi': ((238, 249, 255), (164, 208, 240)),
}

def layer():
    return Image.new('RGBA', (S, S), (0, 0, 0, 0))

def blob(cx, cy, a, top, bottom, n=200):
    """Bentuk mochi: atas membulat, bawah agak rata."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        e = 2.0 if s < 0 else 3.0
        b = top if s < 0 else bottom
        x = cx + a * math.copysign(abs(c) ** (2 / (2.15 if s < 0 else e)), c)
        y = cy + b * math.copysign(abs(s) ** (2 / e), s)
        pts.append((x, y))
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

def outlined(d, box, fill, width=18):
    d.ellipse(box, fill=fill, outline=LINE, width=width)

def leaf(im, center, length, angle):
    w, h = length, int(length * 0.55)
    l = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(l)
    top = [(20 + w * i / 30, 20 + h / 2 - math.sin(math.pi * i / 30) * h / 2) for i in range(31)]
    bot = [(20 + w * i / 30, 20 + h / 2 + math.sin(math.pi * i / 30) * h / 2) for i in range(31)]
    shape = top + bot[::-1]
    d.polygon(shape, fill=(118, 204, 104, 255))
    d.polygon(top + [(20 + w, 20 + h / 2), (20, 20 + h / 2)], fill=(150, 222, 122, 255))
    d.line(shape + [shape[0]], fill=LINE, width=14, joint='curve')
    d.line([(34, 20 + h / 2), (w - 20, 20 + h / 2)], fill=(72, 148, 76, 255), width=9)
    l = l.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(l, (int(center[0] - l.width / 2), int(center[1] - l.height / 2)))

def sparkle(d, x, y, r, color=(255, 232, 130, 255)):
    k = r * 0.28
    d.polygon([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r),
               (x - k, y + k), (x - r, y), (x - k, y - k)], fill=color)

def zed(d, x, y, s):
    d.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], fill=(196, 188, 255, 255), width=max(14, s // 5), joint='curve')

def drop(d, x, y, r, fill=(110, 190, 255, 255)):
    d.polygon([(x, y - r * 2), (x - r * .92, y - r * .4), (x + r * .92, y - r * .4)], fill=fill)
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    d.ellipse([x - r * .5, y - r * .2, x - r * .1, y + r * .3], fill=WHITE)

def draw(mood, blink=False, acc='polos'):
    im = layer()
    d = ImageDraw.Draw(im)
    skin, shade = SKIN[mood]
    skin_a = skin + (255,)
    # bayangan di tanah
    soft(im, [190, 880, 834, 970], (30, 20, 60, 110), 18)
    # daun
    d.line([(512, 260), (516, 190), (530, 150)], fill=LINE, width=36, joint='curve')
    d.line([(512, 260), (516, 190), (530, 150)], fill=(96, 170, 92, 255), width=16, joint='curve')
    droop = mood in ('sedih', 'lapar', 'ngantuk', 'tidur')
    leaf(im, (640, 150 if droop else 130), 230, -14 if droop else 24)
    leaf(im, (440, 180 if droop else 160), 160, 200 if droop else 148)
    # kaki
    for x in (290, 590):
        outlined(d, [x, 850, x + 150, 935], shade + (255,))
    # tangan
    up = mood in ('senang', 'makan')
    for side in (-1, 1):
        x = 512 + side * 355
        y = 540 if up else 660
        arm = Image.new('RGBA', (150, 190), (0, 0, 0, 0))
        ImageDraw.Draw(arm).ellipse([12, 12, 137, 177], fill=skin_a, outline=LINE, width=18)
        arm = arm.rotate(side * (40 if up else -26), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(arm, (int(x - arm.width / 2), int(y - arm.height / 2)))
    # badan
    body = blob(512, 610, 355, 385, 290)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    fill = Image.new('RGBA', (S, S), skin_a)
    fill.putalpha(mask)
    im.alpha_composite(fill)
    shadow = ImageChops.subtract(mask, ImageChops.offset(mask, -46, -74)).filter(ImageFilter.GaussianBlur(34))
    sh = Image.new('RGBA', (S, S), shade + (255,))
    sh.putalpha(ImageChops.multiply(shadow, mask))
    im.alpha_composite(sh)
    soft(im, [250, 260, 600, 520], (255, 255, 255, 215), 45, clip=mask)
    d = ImageDraw.Draw(im)
    d.line(body + body[:3], fill=LINE, width=20, joint='curve')
    # kilap
    gloss = layer()
    ImageDraw.Draw(gloss).ellipse([262, 338, 362, 392], fill=(255, 255, 255, 235))
    im.alpha_composite(gloss.rotate(34, center=(312, 365), resample=Image.BICUBIC))
    d = ImageDraw.Draw(im)
    d.ellipse([252, 412, 280, 440], fill=(255, 255, 255, 220))
    # pipi
    for x in (222, 682):
        soft(im, [x, 660, x + 120, 728], (255, 128, 150, 205), 9)
    d = ImageDraw.Draw(im)

    ex, ey, w = (375, 649), 600, 24
    def eye(x, r=56):
        d.ellipse([x - r, ey - r * 1.18, x + r, ey + r * 1.18], fill=INK)
        d.ellipse([x - r * .12, ey - r * .82, x + r * .68, ey - r * .02], fill=WHITE)
        d.ellipse([x - r * .55, ey + r * .32, x - r * .2, ey + r * .67], fill=WHITE)
    def arc(box, a, b, width=w):
        d.arc(box, a, b, fill=INK, width=width)
    def happy_eyes():
        for x in ex:
            arc([x - 60, ey - 30, x + 60, ey + 82], 205, 335, 28)

    if mood == 'tidur':
        for x in ex: arc([x - 58, ey - 62, x + 58, ey + 30], 30, 150)
        d.ellipse([486, 690, 538, 742], fill=INK)
        d.ellipse([540, 700, 626, 786], fill=(190, 226, 255, 215), outline=(130, 186, 240, 255), width=8)
        zed(d, 800, 270, 80); zed(d, 898, 170, 54)
    elif mood == 'senang':
        happy_eyes()
        d.chord([434, 610, 590, 776], 0, 180, fill=INK)
        d.ellipse([474, 726, 550, 772], fill=(248, 118, 140, 255))
        sparkle(d, 120, 380, 58); sparkle(d, 905, 330, 46); sparkle(d, 860, 190, 28)
    elif mood == 'makan':
        happy_eyes()
        d.ellipse([462, 652, 562, 750], fill=INK)
        outlined(d, [440, 724, 584, 862], (236, 82, 74, 255), 14)
        d.ellipse([466, 744, 500, 778], fill=(255, 190, 180, 255))
        d.line([(512, 736), (530, 692)], fill=LINE, width=16)
        leaf(im, (570, 696), 80, 20)
        d = ImageDraw.Draw(im)
        for x, y in [(330, 800), (660, 770), (698, 840)]:
            d.ellipse([x, y, x + 26, y + 26], fill=(236, 82, 74, 255))
    elif mood == 'mandi':
        happy_eyes()
        arc([452, 630, 572, 728], 25, 155)
        rnd = random.Random(7)
        for x, y, r in [(250, 380, 62), (330, 300, 46), (420, 290, 30), (760, 420, 74), (700, 330, 40),
                        (190, 780, 58), (300, 850, 40), (800, 790, 66), (712, 860, 38), (890, 560, 26), (130, 540, 22)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 236, 255, 255), outline=(112, 180, 236, 255), width=10)
            d.ellipse([x - r * .55, y - r * .55, x - r * .12, y - r * .12], fill=WHITE)
    else:
        if blink:
            for x in ex: d.line([(x - 48, ey + 10), (x + 48, ey + 10)], fill=INK, width=w)
        elif mood == 'ngantuk':
            for x in ex:
                d.chord([x - 54, ey - 50, x + 54, ey + 58], 0, 180, fill=INK)
                d.ellipse([x + 4, ey + 8, x + 26, ey + 30], fill=WHITE)
                d.line([(x - 62, ey + 4), (x + 62, ey + 4)], fill=INK, width=20)
        elif mood == 'sedih':
            for side, x in zip((-1, 1), ex):
                eye(x)
                d.line([(x - 55, ey - 92 + side * -18), (x + 55, ey - 92 + side * 18)], fill=LINE, width=20)
        else:
            eye(ex[0]); eye(ex[1])
        if mood == 'sedih':
            arc([462, 706, 562, 786], 205, 335)
            drop(d, 318, 706, 26); drop(d, 708, 706, 26)
        elif mood == 'lapar':
            d.chord([454, 662, 570, 776], 0, 360, fill=INK)
            d.ellipse([478, 730, 546, 772], fill=(248, 118, 140, 255))
            drop(d, 594, 778, 24, (150, 208, 255, 255))
            drop(d, 812, 420, 34)
        elif mood == 'ngantuk':
            d.ellipse([482, 678, 542, 752], fill=INK)
        elif mood == 'kotor':
            d.line([(446, 716), (478, 696), (512, 722), (546, 696), (578, 716)], fill=INK, width=20, joint='curve')
            for x, y, r in [(262, 500, 44), (322, 462, 22), (742, 760, 48), (690, 830, 26), (264, 800, 34), (760, 470, 20)]:
                d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=(152, 112, 82, 255))
            for x in (130, 880):
                d.line([(x, 420), (x + 26, 370), (x - 6, 326), (x + 22, 276)], fill=(166, 186, 112, 255), width=18, joint='curve')
        else:
            arc([466, 640, 512, 710], 20, 165, 20); arc([512, 640, 558, 710], 15, 160, 20)

    if acc == 'bunga':
        cx, cy = 268, 330
        for k in range(5):
            t = -math.pi / 2 + k * 2 * math.pi / 5
            x, y = cx + math.cos(t) * 58, cy + math.sin(t) * 58
            outlined(d, [x - 50, y - 50, x + 50, y + 50], (255, 146, 182, 255), 12)
        outlined(d, [cx - 40, cy - 40, cx + 40, cy + 40], (255, 214, 88, 255), 12)
    elif acc == 'pita':
        red = (238, 82, 104, 255)
        for side in (-1, 1):
            pts = [(268, 326), (268 + side * 126, 252), (268 + side * 112, 402), (268, 326)]
            d.polygon(pts, fill=red)
            d.line(pts, fill=LINE, width=16, joint='curve')
        outlined(d, [228, 288, 308, 366], (206, 52, 82, 255), 14)
    elif acc == 'mahkota':
        pts = [(208, 384), (170, 214), (262, 278), (300, 176), (368, 262), (448, 196), (420, 340), (208, 384)]
        d.polygon(pts, fill=(255, 202, 62, 255))
        d.line(pts, fill=LINE, width=18, joint='curve')
        for x, y in [(170, 214), (300, 176), (448, 196)]:
            outlined(d, [x - 27, y - 27, x + 27, y + 27], (126, 198, 255, 255), 10)
        outlined(d, [280, 282, 334, 336], (238, 82, 104, 255), 10)
    return im

def scene(w, h, night):
    """Latar: langit siang atau malam dengan bukit, sudut membulat."""
    W, H = w * AA, h * AA
    top, bot = ((28, 26, 68), (70, 58, 138)) if night else ((112, 184, 244), (214, 240, 255))
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)) + (255,))
    u = W / 100
    if night:
        rnd = random.Random(3)
        for _ in range(26):
            x, y, r = rnd.uniform(4, 96) * u, rnd.uniform(.04, .58) * H, rnd.uniform(.35, .9) * u
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, 255))
        for x, y, r in [(16, .2, 3.4), (70, .42, 2.4)]:
            sparkle(d, x * u, y * H, r * u, (255, 244, 190, 255))
        moon = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(moon)
        cx, cy, r = 82 * u, .2 * H, 9 * u
        md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        md.ellipse([cx - r * 1.6, cy - r * 1.25, cx + r * .35, cy + r * .7], fill=0)
        im.paste((255, 236, 160, 255), (0, 0), moon)
        hills = [((58, 66, 120), -20, .66, 80), ((48, 92, 112), 30, .70, 130), ((40, 76, 98), -30, .79, 160)]
    else:
        for cx, cy, s in [(18, .2, 1.0), (80, .34, .75)]:
            for dx, dy, r in [(-7, 1, 5), (0, -1.5, 7), (7, 1, 5.5), (0, 2, 6)]:
                x, y, rr = (cx + dx * s) * u, cy * H + dy * s * u, r * s * u
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE)
        hills = [((168, 222, 176), -20, .66, 80), ((140, 210, 132), 30, .70, 130), ((116, 194, 112), -30, .79, 160)]
    for color, x, y, width in hills:
        d.ellipse([x * u, y * H, (x + width) * u, y * H + H], fill=color + (255,))
    for x, y in [(9, .86), (90, .83), (16, .94), (80, .93)]:
        cx, cy, r = x * u, y * H, 1.1 * u
        petal = (170, 160, 230, 255) if night else WHITE
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            d.ellipse([cx + dx * r - r, cy + dy * r - r, cx + dx * r + r, cy + dy * r + r], fill=petal)
        d.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], fill=(255, 204, 72, 255))
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=int(W * .13), fill=255)
    im.putalpha(mask)
    return im.resize((w, h), Image.LANCZOS)

ICONS = {'makan': (240, 100, 80), 'main': (44, 176, 112), 'mandi': (44, 146, 222), 'tidur': (112, 96, 228),
         'bangun': (244, 160, 44), 'kiri': (44, 176, 112), 'kanan': (44, 146, 222)}

def icon(name, size):
    n = 256
    base = ICONS[name]
    color = base + (255,)
    dark = tuple(int(c * .66) for c in base) + (255,)
    light = tuple(int(c + (255 - c) * .2) for c in base) + (255,)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 251, 251], fill=dark)
    d.ellipse([4, 4, 251, 235], fill=light)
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
    else:
        s = -1 if name == 'kiri' else 1
        d.line([(128 - s * 26, 68), (128 + s * 34, 124), (128 - s * 26, 180)], fill=WHITE, width=30, joint='curve')
    return im.resize((size, size), Image.LANCZOS)

def save_pet(im, size, path):
    im.resize((size, size), Image.LANCZOS).quantize(256, method=Image.FASTOCTREE).save(path, optimize=True)

def export(folder, pet, stage, button):
    os.makedirs(folder, exist_ok=True)
    for a in ACCS:
        for m in MOODS:
            save_pet(draw(m, acc=a), pet, f'{folder}/{m}_{a}.png')
        save_pet(draw('biasa', blink=True, acc=a), pet, f'{folder}/kedip_{a}.png')
    scene(*stage, night=False).save(f'{folder}/siang.png', optimize=True)
    scene(*stage, night=True).save(f'{folder}/malam.png', optimize=True)
    for name in ICONS:
        icon(name, button).save(f'{folder}/btn_{name}.png', optimize=True)
    bg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bg).ellipse([0, 0, S - 1, S - 1], fill=(112, 184, 244, 255))
    bg.alpha_composite(draw('senang').resize((880, 880), Image.LANCZOS), (72, 60))
    bg.resize((192, 192), Image.LANCZOS).save(f'{folder}/icon.png')
