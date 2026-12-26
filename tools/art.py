# Gambar Moci (karakter orisinal: mochi putih dengan daun di kepala)
from PIL import Image, ImageDraw
import sys, os
S = 800
INK = (52, 40, 48, 255)

def draw(mood, blink=False):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = {'lapar': (246, 232, 214), 'sedih': (214, 226, 246), 'tidur': (228, 226, 246)}.get(mood, (255, 244, 238))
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
    elif mood == 'senang':
        for x in (280, 520): arc([x - 45, 425, x + 45, 510], 200, 340)
        d.chord([335, 470, 465, 600], 0, 180, fill=INK)
        d.ellipse([368, 562, 432, 596], fill=(240, 110, 130, 255))
    else:
        if blink or mood == 'ngantuk':
            for x in (280, 520): d.line([(x - 38, 455), (x + 38, 455)], fill=INK, width=lw)
        else:
            eye_dot(280); eye_dot(520)
        if mood == 'sedih':
            arc([350, 540, 450, 620], 200, 340)
            d.ellipse([222, 500, 256, 548], fill=(90, 160, 240, 255))
        elif mood == 'lapar':
            d.ellipse([362, 525, 438, 601], fill=INK)
            d.ellipse([432, 585, 462, 640], fill=(120, 190, 250, 255))
        elif mood == 'ngantuk':
            d.ellipse([375, 530, 425, 590], fill=INK)
        else:
            arc([350, 490, 450, 575], 30, 150)
    return im

MOODS = ['biasa', 'senang', 'lapar', 'ngantuk', 'sedih', 'tidur']

def export(folder, size, icon=False):
    os.makedirs(folder, exist_ok=True)
    for m in MOODS:
        draw(m).resize((size, size), Image.LANCZOS).save(f'{folder}/{m}.png')
    draw('biasa', blink=True).resize((size, size), Image.LANCZOS).save(f'{folder}/kedip.png')
    bg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bg).ellipse([0, 0, S - 1, S - 1], fill=(70, 62, 140, 255))
    small = draw('senang').resize((640, 640), Image.LANCZOS)
    bg.alpha_composite(small, (80, 80))
    bg.resize((192, 192), Image.LANCZOS).save(f'{folder}/icon.png')
