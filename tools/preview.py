# Pratinjau: render template + CSS asli dari index.ux di browser (bukan emulator Vela)
import re, json, base64, pathlib
from playwright.sync_api import sync_playwright
import os, tempfile
os.chdir(pathlib.Path(__file__).resolve().parent.parent)
base = pathlib.Path('.').resolve()
def page(dev, state):
    src = base / dev / 'src'
    ux = (src/'pages/index/index.ux').read_text()
    tpl = re.search(r'<template>(.*)</template>', ux, re.S)[1]
    css = re.search(r'<style>(.*)</style>', ux, re.S)[1]
    W = json.loads((src/'manifest.json').read_text())['config']['designWidth']
    BW = int(re.search(r'BAR_WIDTH = (\d+)', ux)[1])
    mood, vals, msg, acc, game = state
    def uri(f):
        return 'data:image/png;base64,' + base64.b64encode((src/'common'/f).read_bytes()).decode()
    night = mood == 'tidur'
    XW = int(re.search(r'XP_WIDTH = (\d+)', ux)[1])
    v = {'level': {'polos': 2, 'bunga': 4, 'pita': 7, 'mahkota': 11}[acc], 'umur': 3, 'gambar': uri(f'{mood}_{acc}.png'),
         'goyang': '', 'pesan': msg, 'latar': uri('malam.png' if night else 'siang.png'), 'xpW': round(XW * .65),
         'ikonTidur': uri('btn_bangun.png' if night else 'btn_tidur.png'), 'labelTidur': 'Bangun' if night else 'Tidur'}
    for k, x in zip(['kenyang','senang','energi','bersih'], vals):
        v[k+'W'] = round(BW*x/100); v[k+'C'] = '#ff5a5f' if x<30 else '#ffc43d' if x<60 else '#3ccf7a'
    # sembunyikan blok tombol yang tidak aktif
    sembunyi = 'style="display:none"'
    tpl = tpl.replace('if="{{!game}}"', sembunyi if game else '').replace('if="{{game}}"', '' if game else sembunyi)
    for k, x in v.items(): tpl = tpl.replace('{{%s}}'%k, str(x))
    tpl = re.sub(r'/common/(btn_\w+\.png)', lambda m: uri(m[1]), tpl)
    tpl = tpl.replace('<stack ', '<div data-stack ').replace('</stack>', '</div>')
    tpl = re.sub(r'<image (.*?)></image>', r'<img \1>', tpl).replace('<text ', '<p ').replace('</text>', '</p>')
    H = 514 if dev=='redmi-watch6' else 520
    R = 100 if dev=='redmi-watch6' else 106
    return f'<div class="shell" style="width:{W}px;height:{H}px;border-radius:{R}px;overflow:hidden"><style scoped>@scope {{ {css} }}</style>{tpl}</div>'
cells = []
for dev, label in [('redmi-watch6','Redmi Watch 6'), ('xiaomi-band11','Band 11')]:
    for state in [('senang',[85,90,75,80],'Aku senang!','bunga',False), ('biasa',[70,65,60,80],'Daunnya di mana?','pita',True),
                  ('tidur',[55,60,35,70],'Zzz...','polos',False), ('kotor',[55,60,50,18],'Mandiin aku','mahkota',False)]:
        cells.append(page(dev, state))
html = '''<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#d9d9de;font-family:sans-serif}
#g{display:flex;flex-direction:column;gap:24px;padding:24px;width:max-content}.r{display:flex;gap:24px}
.shell div{display:flex;box-sizing:border-box;flex-shrink:0}:where(.shell p){margin:0;flex-shrink:0;line-height:1.2}.shell img{flex-shrink:0}
.shell [data-stack]{display:grid}.shell [data-stack]>*{grid-area:1/1}.shell{box-shadow:0 0 0 8px #444}</style><div id="g"><div class="r">''' + ''.join(cells[:4]) + '</div><div class="r">' + ''.join(cells[4:]) + '</div></div>'
tmp = pathlib.Path(tempfile.mkdtemp()) / 'preview.html'
tmp.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1900,'height':1100}); pg.goto(tmp.as_uri())
    pg.locator('#g').screenshot(path='docs/preview.png'); b.close()
