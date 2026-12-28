# Simulasi: menjalankan template, CSS, dan script asli dari index.ux di browser,
# mengeklik setiap alur, lalu membuat docs/preview.png. Bukan emulator Vela.
import json, pathlib, re, tempfile, datetime
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
RADIUS = {'redmi-watch6': 100, 'xiaomi-band11': 106}

RUNTIME = r'''
window.NOW = %(now)d; Date.now = () => window.NOW
const STORE = {}, LOG = { vibrate: [], exit: 0 }
const storage = { get(o) { o.success(STORE[o.key] || '') }, set(o) { STORE[o.key] = o.value } }
const vibrator = { vibrate(o) { LOG.vibrate.push(o.mode) } }
const app = { terminate() { LOG.exit++ } }
// jam tiruan, supaya timer bisa dimajukan tanpa menunggu
const Q = new Map(); let QID = 0, VT = 0
window.WAKE = 0; window.ONWAKE = null
window.setTimeout = (fn, d) => { Q.set(++QID, { at: VT + d, fn, every: 0 }); return QID }
window.setInterval = (fn, d) => { Q.set(++QID, { at: VT + d, fn, every: d }); return QID }
window.clearTimeout = window.clearInterval = (id) => { Q.delete(id) }
window.run_ = (ms) => {
  const end = VT + ms
  for (;;) {
    let next = null
    for (const [id, t] of Q) if (t.at <= end && (!next || t.at < next[1].at)) next = [id, t]
    if (!next) break
    const [id, t] = next
    VT = t.at
    if (t.every) t.at += t.every; else Q.delete(id)
    t.fn(); WAKE++
    if (ONWAKE) ONWAKE()
  }
  VT = end
}
%(logic)s
%(script)s
const vm = Object.assign({}, PAGE.private, PAGE)
const TPL = %(template)s
const SRC = %(src)s
function fill(t) { return t.replace(/\{\{(\w+)\}\}/g, (_, k) => { if (!(k in vm)) throw new Error('data tidak ada: ' + k); return vm[k] }) }
function node(n) {
  if (n.nodeType === 3) return document.createTextNode(fill(n.nodeValue.trim()))
  if (n.nodeType !== 1) return null
  const tag = n.nodeName.toLowerCase()
  if (n.hasAttribute('if') && fill(n.getAttribute('if')) !== 'true') return null
  const el = document.createElement(tag === 'image' ? 'img' : 'div')
  el.dataset.tag = tag
  for (const a of n.attributes) {
    if (a.name === 'if') continue
    const v = fill(a.value)
    if (a.name === 'src') el.src = SRC + v
    else if (a.name === 'onclick') { if (typeof vm[v] !== 'function') throw new Error('fungsi tidak ada: ' + v); el.dataset.click = v; el.onclick = (e) => { e.stopPropagation(); vm[v](); paint() } }
    else if (a.name === 'show') el.dataset.show = v
    else if (a.name !== 'onswipe') el.setAttribute(a.name, v)
  }
  if (el.dataset.show === 'false') el.style.display = 'none'
  for (const c of n.childNodes) { const x = node(c); if (x) el.appendChild(x) }
  return el
}
function paint() {
  const doc = new DOMParser().parseFromString(TPL, 'text/xml')
  if (doc.querySelector('parsererror')) throw new Error(doc.querySelector('parsererror').textContent)
  document.getElementById('shell').replaceChildren(node(doc.documentElement))
}
window.frames_ = (n) => { run_(n * 150); paint() }
vm.onShow(); paint()
'''

CSS = '''body{margin:0;background:#000;font-family:sans-serif}
#shell{overflow:hidden}
#shell div{display:flex;box-sizing:border-box;flex-shrink:0;line-height:1.2}
#shell [data-tag=text]{display:block}
#shell [data-tag=stack]{display:grid}#shell [data-tag=stack]>*{grid-area:1/1}
#shell img{flex-shrink:0;display:block}'''

def document(dev, now):
    src = ROOT / dev / 'src'
    ux = (src / 'pages/index/index.ux').read_text(encoding='utf-8')
    tpl = re.search(r'<template>(.*)</template>', ux, re.S)[1].strip()
    script = re.search(r'<script>(.*)</script>', ux, re.S)[1]
    style = re.search(r'<style>(.*)</style>', ux, re.S)[1]
    script = re.sub(r'import .*?from [^\n]+\n', '', script, flags=re.S).replace('export default', 'const PAGE =', 1).strip()
    logic = re.sub(r'^export ', '', (src / 'common/pet.js').read_text(encoding='utf-8'), flags=re.M)
    js = RUNTIME % dict(now=now, logic=logic, script=script, template=json.dumps(tpl), src=json.dumps(src.as_uri()))
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}\n{style}</style><div id="shell"></div><script>{js}</script>'

def shot(page, dev):
    w, h = page.evaluate('[...document.querySelector(".page").getClientRects()].map(r=>[r.width,r.height])[0]')
    page.evaluate('Promise.all([...document.images].map(i=>i.decode().catch(()=>{throw new Error("gambar hilang: "+i.src)})))')
    # tidak boleh ada bagian layar yang melewati tinggi perangkat
    bawah = page.evaluate('Math.max(...[...document.querySelectorAll(".layar > *")].map(e=>e.getBoundingClientRect().bottom))')
    assert bawah <= h, f'{dev}: isi layar setinggi {bawah}, layar hanya {h}'
    # semua tombol (lingkaran) harus utuh di dalam bentuk layar, dan judul satu baris
    potong = page.evaluate('''([W, H, R]) => [...document.querySelectorAll("img.kecil, img.ikon, div.tombol")].filter(e => e.offsetParent).filter(e => {
        const b = e.getBoundingClientRect(), x = b.x + b.width / 2, y = b.y + b.height / 2, r = b.width / 2
        const cx = Math.min(Math.max(x, R), W - R), cy = Math.min(Math.max(y, R), H - R)
        return Math.hypot(x - cx, y - cy) + r > R + 1 && (x !== cx || y !== cy)
    }).map(e => e.src.split("/").pop())''', [w, h, RADIUS[dev]])
    assert not potong, f'{dev}: tombol terpotong: {potong}'
    bungkus = page.evaluate('[...document.querySelectorAll(".judul, .pesan, .nama, .info, .label, .tteks, .hadiah")].filter(e => e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)')
    assert not bungkus, f'{dev}: teks tidak muat: {bungkus}'
    png = page.screenshot(clip={'x': 0, 'y': 0, 'width': w, 'height': h})
    import base64
    return (f'<img style="width:{int(w)}px;height:{int(h)}px;border-radius:{RADIUS[dev]}px;box-shadow:0 0 0 8px #444" '
            f'src="data:image/png;base64,{base64.b64encode(png).decode()}">')

def flow(browser, dev):
    now = int(datetime.datetime(2026, 1, 10, 10).timestamp() * 1000)
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'sim.html'
    tmp.write_text(document(dev, now), encoding='utf-8')
    page = browser.new_page(viewport={'width': 600, 'height': 600})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(tmp.as_uri())
    ev = page.evaluate
    click = lambda fn: page.click(f'[data-click={fn}]')
    saved = lambda: json.loads(ev('STORE.moci_v1'))
    shots = {}

    # telur menetas setelah 3 ketukan
    shots['telur'] = shot(page, dev)
    assert ev('!document.querySelector("[data-click=onFeed]")')
    for _ in range(3):
        click('onPanggung')
    assert saved()['ketuk'] == 3 and ev('LOG.vibrate.at(-1)') == 'long'
    ev('frames_(26)')

    # rawat
    ev('vm.pet.kenyang = 40; vm.pet.bersih = 50; paint()')
    click('onFeed')
    assert saved()['kenyang'] == 40 or ev('vm.pet.kenyang') == 40
    shots['makanan'] = shot(page, dev)
    click('onApel')
    ev('frames_(3)')
    assert saved()['kenyang'] == 65 and ev('vm.adaA') and 'apel' in ev('vm.aSrc')
    shots['apel'] = shot(page, dev)
    ev('frames_(6)')
    assert '_makan' in ev('vm.badan')
    shots['makan'] = shot(page, dev)
    ev('frames_(26)')
    click('onBath')
    ev('frames_(5)')
    assert saved()['bersih'] == 100 and '_mandi' in ev('vm.badan')
    shots['mandi'] = shot(page, dev)
    ev('frames_(26)')

    # makanan lain
    ev('frames_(26); vm.pet.kenyang = 40; vm.pet.senang = 40; paint()')
    click('onFeed'); click('onKue')
    assert saved()['senang'] == 52 and saved()['kenyang'] == 55 and 'kue' in ev('vm.aSrc')
    ev('frames_(26)')

    # game tangkap: pemain yang menghindari awan dapat hasil penuh
    click('onPlay')
    assert ev('!document.querySelector("[data-click=onFeed]")')
    shots['pilih'] = shot(page, dev)
    click('onCatch')
    for _ in range(400):
        if ev('!vm.g'):
            break
        ev('(() => { const g = vm.g; const mau = g.jenisBenda === "awan" ? (g.lajurBenda + 1) % 3 : g.lajurBenda; if (mau < g.lajur) vm.onKiri(); else if (mau > g.lajur) vm.onKanan(); frames_(1) })()')
        if 'game' not in shots and ev('!!vm.g && vm.g.t === 7 && vm.g.ke > 0'):
            shots['game'] = shot(page, dev)
    assert ev('!vm.g')
    pesan = ev('vm.pesan')
    assert pesan == 'Hebat!' or 'level' in pesan or 'XP' in pesan, pesan
    assert saved()['misiMain'] == 1 and ev('vm.aksi') in ('menang', 'pesta')
    assert saved()['rekorTangkap'] >= 1, saved()['rekorTangkap']
    ev('frames_(26)')

    # game lompat: lompat saat batu mendekat = lolos, diam saja = kena semua
    for pintar in (True, False):
        ev('vm.pet.energi = 90; vm.pet.kenyang = 70')
        click('onPlay'); click('onHop')
        terbanyak = 0
        for _ in range(600):
            if ev('!vm.g'):
                break
            terbanyak = max(terbanyak, ev('vm.g.skor'))
            if pintar:
                ev('(() => { const g = vm.g; const d = vm.posisiBatu() + BENDA / 2 - (LEBAR / 2 + vm.x); if (g.t >= 0 && d > 0 && d < KECIL * 0.24 + LEBAR / 9) vm.onJump() })()')
                if 'lompat' not in shots and ev('vm.g.lompat === 2'):
                    shots['lompat'] = shot(page, dev)
            ev('frames_(1)')
        assert terbanyak >= 5 if pintar else terbanyak == 0, (dev, pintar, terbanyak)
        assert saved()['rekorLompat'] >= 5
        ev('frames_(26)')

    # game ingat: jawab benar = 5 ronde, salah atau didiamkan = selesai
    for cara in ('benar', 'salah', 'diam'):
        ev('vm.pet.energi = 90; vm.pet.kenyang = 70')
        click('onPlay'); click('onRecall')
        for _ in range(900):
            if ev('!vm.g'):
                break
            if 'ingat' not in shots and ev('vm.g.fase === "lihat" && vm.g.t === 1'):
                shots['ingat'] = shot(page, dev)
            if cara == 'benar':
                ev('if (vm.menungguJawaban()) vm.g.urutan[vm.g.i] < 0 ? vm.onKiri() : vm.onKanan()')
            elif cara == 'salah':
                ev('if (vm.menungguJawaban()) vm.g.urutan[vm.g.i] < 0 ? vm.onKanan() : vm.onKiri()')
            ev('frames_(1)')
        assert ev('!vm.g'), (dev, cara)
        assert saved()['rekorIngat'] == 5, (dev, cara, saved()['rekorIngat'])
        ev('frames_(26)')

    # misi
    click('onMisi')
    assert 'Makan  2/2' == ev('vm.misiMakan') and saved()['koin'] > 0
    shots['misi'] = shot(page, dev)

    # pengaturan: mode hemat dan getar
    click('onAtur')
    click('onHemat'); click('onGetar')
    assert saved()['hemat'] and not saved()['getar']
    shots['atur'] = shot(page, dev)
    getar = ev('LOG.vibrate.length')
    click('onBack'); click('onBack')
    assert ev('vm.layar') == 'rumah' and 'hemat' in ev('vm.latar')
    click('onPanggung')
    assert ev('LOG.vibrate.length') == getar
    ev('frames_(26)')
    shots['hemat'] = shot(page, dev)
    ev('vm.pet.hemat = false; vm.pet.getar = true; paint()')

    # prestasi
    click('onMisi'); click('onPrestasi')
    assert 'selesai' in ev('vm.p5') and ev('vm.c5') == 'emas' and ev('vm.c1') == 'redup'
    shots['prestasi'] = shot(page, dev)
    click('onBack'); click('onBack')
    assert ev('vm.layar') == 'rumah'

    # toko: koin kurang, beli, pakai
    ev('vm.pet.koin = 10')
    click('onLemari'); click('onToko')
    click('onTemaKanan'); click('onBeli')
    assert saved()['tema'] == 'taman' and ev('vm.tokoInfo') == 'Koin kurang'
    ev('vm.pet.koin = 400')
    for tema in ('pantai', 'salju', 'angkasa'):
        click('onBeli')
        assert saved()['tema'] == tema and ev('vm.tokoTombol') == 'Dipakai', (tema, saved()['tema'])
        ev('frames_(30)')
        if tema == 'pantai':
            shots['toko'] = shot(page, dev)
        click('onBack'); click('onBack')
        assert tema in ev('vm.latar')
        ev('frames_(30)')
        shots[tema] = shot(page, dev)
        click('onLemari'); click('onToko')
        if tema != 'angkasa':
            click('onTemaKanan')
    assert saved()['koin'] == 400 - 60 - 100 - 150 + 50 and 'latar' in saved()['capai']
    click('onBack'); click('onBack')
    ev('vm.pet.tema = "taman"; paint()')

    # lemari: yang terkunci hanya bisa diintip
    ev('vm.pet.xp = 40; paint()')
    click('onLemari')
    for _ in range(3):
        click('onAksKanan')
    assert saved()['aksesori'] == 'pita' and 'terbuka di Lv 5' in ev('vm.kunci')
    ev('vm.pet.xp = 200')
    click('onAksKanan'); click('onAksKanan')
    click('onWarnaKanan')
    assert saved()['aksesori'] == 'mahkota' and saved()['warna'] == 'sakura'
    shots['lemari'] = shot(page, dev)
    ev('vm.onSwipe({direction: "right"}); paint()')
    assert ev('vm.layar') == 'rumah' and ev('LOG.exit') == 0

    # tidur, lalu butuh mandi
    ev('frames_(26); vm.pet.energi = 30; paint()')
    click('onSleep')
    ev('frames_(26)')
    assert '_tidur' in ev('vm.badan') and 'malam' in ev('vm.latar')
    shots['tidur'] = shot(page, dev)
    click('onSleep')
    ev('vm.pet.bersih = 10; vm.pet.energi = 80; vm.pet.xp = 70; vm.pet.warna = "putih"; vm.pet.aksesori = "topi"; window.NOW += 8 * 3600000; vm.pet.update = window.NOW; frames_(26)')
    assert '_kotor' in ev('vm.badan')
    shots['butuh'] = shot(page, dev)
    # dibiarkan: animasi berhenti, lalu hidup lagi saat disentuh
    ev('run_(30000)')
    assert ev('!vm.gaya && !vm.aksi && vm.jedaAktif === 60000'), ev('[vm.gaya, vm.aksi, vm.jedaAktif]')
    ev('WAKE = 0; run_(180000)')
    assert ev('WAKE') == 3, ev('WAKE')
    click('onPanggung')
    assert ev('vm.jedaAktif') == 150

    # dibuka lagi besoknya: bonus hari beruntun
    ev('vm.onHide(); window.NOW += 24 * 3600000; vm.onShow(); paint()')
    assert saved()['beruntun'] == 2 and 'Hari ke-2' in ev('vm.pesan'), ev('vm.pesan')
    ev('vm.onHide(); window.NOW += 24 * 3600000; vm.onShow(); paint()')
    assert saved()['beruntun'] == 3

    ev('vm.onSwipe({direction: "right"})')
    assert ev('LOG.exit') == 1
    assert not errors, errors
    page.close()
    print(f'{dev}: semua alur lulus')
    return shots

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        rows = []
        for dev in RADIUS:
            s = flow(b, dev)
            rows.append('<div>' + ''.join(s[k] for k in ['telur', 'makanan', 'apel', 'makan', 'mandi', 'pilih', 'game']) + '</div>')
            rows.append('<div>' + ''.join(s[k] for k in ['lompat', 'misi', 'atur', 'hemat', 'lemari', 'tidur', 'butuh']) + '</div>')
            rows.append('<div>' + ''.join(s[k] for k in ['ingat', 'prestasi', 'toko', 'pantai', 'salju', 'angkasa']) + '</div>')
        tmp = pathlib.Path(tempfile.mkdtemp()) / 'grid.html'
        tmp.write_text('<style>body{margin:0;background:#d9d9de}#g{display:flex;flex-direction:column;gap:24px;padding:24px;width:max-content}'
                       '#g div{display:flex;gap:24px}</style><div id="g">' + ''.join(rows) + '</div>')
        pg = b.new_page(viewport={'width': 3300, 'height': 2300})
        pg.goto(tmp.as_uri())
        pg.locator('#g').screenshot(path=str(ROOT / 'docs/preview.png'))
        b.close()
