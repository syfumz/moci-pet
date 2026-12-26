# Gambar Moci (karakter orisinal: mochi putih dengan daun di kepala)
from PIL import Image, ImageDraw
import sys, os
S = 800
INK = (52, 40, 48, 255)

def draw(mood, blink=False, acc='polos'):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = {'lapar': (246, 232, 214), 'sedih': (214, 226, 246), 'tidur': (228, 226, 246),
            'kotor': (226, 216, 200), 'mandi': (232, 246, 255)}.get(mood, (255, 244, 238))
    # daun
    d.line([(400, 190), (405, 110)], fill=(92, 160, 90, 255), width=26)
    leaf = Image.new('RGBA', (200, 110), (0, 0, 0, 0))
    ImageDraw.Draw(leaf).ellipse([5, 5, 195, 105], fill=(120, 205, 110, 255))
    leaf = leaf.rotate(25, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(leaf, (395, 35))
    # badan
    d.ellipse([70, 165, 730, 745], fill=body + (255,))
    d.rounded_rectangle([90, 500, 710, 760], radius=130, fill=body + (255,))
    for x in (170, 560):
        d.ellipse([x, 505, x + 80, 550], fill=(255, 170, 178, 255))
    lw = 24
    def eye_dot(x):
        d.ellipse([x - 34, 410, x + 34, 490], fill=INK)
        d.ellipse([x - 4, 420, x + 22, 446], fill=(255, 255, 255, 255))
    def arc(box, a, b):
        d.arc(box, a, b, fill=INK, width=lw)
    if mood == 'tidur':
        for x in (280, 520): arc([x - 45, 405, x + 45, 475], 20, 160)
        d.ellipse([378, 540, 422, 584], fill=INK)
    elif mood == 'makan':
        for x in (280, 520): arc([x - 45, 425, x + 45, 510], 200, 340)
        d.ellipse([355, 505, 445, 585], fill=INK)
        d.ellipse([345, 560, 455, 660], fill=(232, 70, 70, 255))
        d.line([(400, 565), (415, 532)], fill=(110, 80, 50, 255), width=14)
        d.ellipse([410, 530, 455, 556], fill=(120, 205, 110, 255))
    elif mood == 'mandi':
        for x in (280, 520): arc([x - 45, 425, x + 45, 510], 200, 340)
        arc([350, 490, 450, 575], 30, 150)
        for x, y, r in [(170, 300, 55), (250, 240, 40), (640, 330, 62), (590, 250, 34), (120, 620, 44), (680, 610, 50), (400, 180, 30)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 228, 255, 255), outline=(120, 190, 240, 255), width=8)
            d.ellipse([x - r // 2, y - r // 2, x - r // 6, y - r // 6], fill=(255, 255, 255, 255))
    elif mood == 'senang':
        for x in (280, 520): arc([x - 45, 425, x + 45, 510], 200, 340)
        d.chord([335, 470, 465, 600], 0, 180, fill=INK)
        d.ellipse([368, 562, 432, 596], fill=(240, 110, 130, 255))
    else:
        if blink or mood == 'ngantuk':
            for x in (280, 520): d.line([(x - 38, 455), (x + 38, 455)], fill=INK, width=lw)
        else:
            eye_dot(280); eye_dot(520)
        if mood == 'kotor':
            d.line([(360, 565), (385, 550), (415, 572), (442, 556)], fill=INK, width=18, joint='curve')
            for x, y, r in [(190, 300, 38), (245, 270, 20), (575, 610, 42), (520, 660, 22), (210, 640, 28)]:
                d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 112, 80, 255))
        elif mood == 'sedih':
            arc([350, 540, 450, 620], 200, 340)
            d.ellipse([222, 500, 256, 548], fill=(90, 160, 240, 255))
        elif mood == 'lapar':
            d.ellipse([362, 525, 438, 601], fill=INK)
            d.ellipse([432, 585, 462, 640], fill=(120, 190, 250, 255))
        elif mood == 'ngantuk':
            d.ellipse([375, 530, 425, 590], fill=INK)
        else:
            arc([350, 490, 450, 575], 30, 150)
    if acc == 'bunga':
        cx, cy = 215, 235
        for dx, dy in [(0, -48), (46, -15), (28, 40), (-28, 40), (-46, -15)]:
            d.ellipse([cx + dx - 34, cy + dy - 34, cx + dx + 34, cy + dy + 34], fill=(255, 140, 180, 255))
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=(255, 214, 90, 255))
    elif acc == 'pita':
        merah = (235, 80, 100, 255)
        d.polygon([(215, 230), (120, 170), (120, 295)], fill=merah)
        d.polygon([(215, 230), (310, 170), (310, 295)], fill=merah)
        d.ellipse([183, 198, 247, 262], fill=(190, 50, 72, 255))
    elif acc == 'mahkota':
        emas = (255, 200, 60, 255)
        d.polygon([(150, 290), (130, 140), (200, 200), (245, 110), (290, 200), (360, 140), (340, 290)], fill=emas)
        for x in (130, 245, 360):
            y = 110 if x == 245 else 140
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(120, 190, 250, 255))
    return im

MOODS = ['biasa', 'senang', 'lapar', 'ngantuk', 'sedih', 'tidur', 'kotor', 'makan', 'mandi']
ACCS = ['polos', 'bunga', 'pita', 'mahkota']

def save(im, size, path):
    im.resize((size, size), Image.LANCZOS).quantize(128, method=Image.FASTOCTREE).save(path, optimize=True)

def export(folder, size):
    os.makedirs(folder, exist_ok=True)
    for a in ACCS:
        for m in MOODS:
            save(draw(m, acc=a), size, f'{folder}/{m}_{a}.png')
        save(draw('biasa', blink=True, acc=a), size, f'{folder}/kedip_{a}.png')
    bg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bg).ellipse([0, 0, S - 1, S - 1], fill=(70, 62, 140, 255))
    small = draw('senang').resize((640, 640), Image.LANCZOS)
    bg.alpha_composite(small, (80, 80))
    bg.resize((192, 192), Image.LANCZOS).save(f'{folder}/icon.png')
