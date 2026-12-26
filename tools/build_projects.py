# Membuat dua proyek Vela (jam dan band) dari satu sumber.
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art
OUT = os.path.join(HERE, '..')

DEVICES = {
    'redmi-watch6': dict(W=432, H=514, pet=188, top=14, title=32, sub=22, msg=26, barW=240, barH=14, label=22, labelW=110, row=26),
    'xiaomi-band11': dict(W=212, H=520, pet=140, top=36, title=28, sub=18, msg=22, barW=100, barH=12, label=18, labelW=78, row=26),
}

def buttons(name):
    def b(cls, fn, text):
        return f'<div class="btn {cls}" onclick="{fn}"><text class="btn-text">{text}</text></div>'
    def row(cls, items):
        inner = ''.join(f'\n        {i}' for i in items)
        return f'      <div class="{cls}">{inner}\n      </div>'
    feed, play = b('makan', 'onFeed', 'Makan'), b('main', 'onPlay', 'Main')
    bath, sleep = b('mandi', 'onBath', 'Mandi'), b('tidur', 'onSleep', '{{tombolTidur}}')
    kiri, kanan = b('main', 'onKiri', 'Kiri'), b('mandi', 'onKanan', 'Kanan')
    if name == 'redmi-watch6':
        normal = [row('baris', [feed, play, bath, sleep])]
        game = [row('baris', [kiri, kanan])]
    else:
        normal = [row('baris', [feed, play]), row('baris kedua', [bath, sleep])]
        game = [row('baris', [kiri, kanan])]
    def block(cond, rows):
        return f'    <div class="tombol" if="{{{{{cond}}}}}">\n' + '\n'.join(rows) + '\n    </div>'
    return block('!game', normal) + '\n' + block('game', game)

def bar(label, key):
    return f'''    <div class="stat">
      <text class="label">{label}</text>
      <div class="track"><div class="isi" style="width: {{{{{key}W}}}}px; background-color: {{{{{key}C}}}};"></div></div>
    </div>'''

def css(name, c):
    if name == 'redmi-watch6':
        btn = '''.tombol { width: 432px; flex-direction: column; }
.baris { width: 432px; height: 64px; margin-top: 12px; justify-content: center; }
.btn { width: 88px; height: 64px; margin-left: 4px; margin-right: 4px; border-radius: 32px; justify-content: center; align-items: center; }
.btn-text { font-size: 22px; color: #ffffff; }'''
    else:
        btn = '''.tombol { width: 212px; flex-direction: column; }
.baris { width: 212px; height: 48px; margin-top: 8px; justify-content: center; }
.kedua { margin-top: 6px; }
.btn { width: 76px; height: 48px; margin-left: 4px; margin-right: 4px; border-radius: 24px; justify-content: center; align-items: center; }
.btn-text { font-size: 20px; color: #ffffff; }'''
    return f'''.page {{ width: {c['W']}px; height: {c['H']}px; flex-direction: column; align-items: center; background-color: #000000; }}
.judul {{ margin-top: {c['top']}px; font-size: {c['title']}px; height: {c['title']+8}px; color: #ffffff; }}
.umur {{ font-size: {c['sub']}px; height: {c['sub']+8}px; color: #9a9aa8; }}
.pet-box {{ width: {c['pet']}px; height: {c['pet']+8}px; flex-direction: column; align-items: center; }}
.pet {{ width: {c['pet']}px; height: {c['pet']}px; }}
.turun {{ margin-top: 8px; }}
.pesan {{ width: {c['W']}px; text-align: center; font-size: {c['msg']}px; height: {c['msg']+10}px; color: #ffd76a; margin-bottom: 4px; }}
.stat {{ height: {c['row']}px; align-items: center; justify-content: center; }}
.label {{ width: {c['labelW']}px; font-size: {c['label']}px; color: #d6d6e0; }}
.track {{ width: {c['barW']}px; height: {c['barH']}px; border-radius: {c['barH']//2}px; background-color: #2a2a33; }}
.isi {{ height: {c['barH']}px; border-radius: {c['barH']//2}px; }}
{btn}
.makan {{ background-color: #c2571a; }}
.main {{ background-color: #1f7a4d; }}
.mandi {{ background-color: #1d6fa8; }}
.tidur {{ background-color: #4b46a8; }}'''

PAGE = '''<template>
  <div class="page" onswipe="onSwipe">
    <text class="judul">Moci</text>
    <text class="umur">Lv {{level}} - {{umur}} hari</text>
    <div class="pet-box" onclick="onPat">
      <image class="pet {{goyang}}" src="{{gambar}}"></image>
    </div>
    <text class="pesan">{{pesan}}</text>
__BARS__
__BUTTONS__
  </div>
</template>

<script>
import storage from '@system.storage'
import vibrator from '@system.vibrator'
import app from '@system.app'
import { SAVE_KEY, newPet, tick, feed, bath, canPlay, play, toggleSleep, pat, mood, ageDays, level, accessory, parse } from '../../common/pet.js'

const BAR_WIDTH = __BARW__
const KATA = {
  biasa: 'Halo!', senang: 'Aku senang!', lapar: 'Aku lapar...',
  ngantuk: 'Ngantuk...', sedih: 'Ajak aku main', tidur: 'Zzz...', kotor: 'Mandiin aku'
}

export default {
  private: {
    gambar: '/common/biasa_polos.png',
    game: false,
    level: 1,
    goyang: '',
    pesan: 'Memuat...',
    umur: 0,
    tombolTidur: 'Tidur',
    kenyangW: 0, kenyangC: '#3ccf7a',
    senangW: 0, senangC: '#3ccf7a',
    energiW: 0, energiC: '#3ccf7a',
    bersihW: 0, bersihC: '#3ccf7a'
  },

  onShow() {
    this.frame = 0
    this.tahan = 0
    this.visible = true
    if (this.pet) this.start()
    else this.load()
  },

  onHide() {
    this.visible = false
    this.stop()
    this.save()
  },

  onDestroy() {
    this.stop()
  },

  load() {
    const self = this
    storage.get({
      key: SAVE_KEY,
      success(data) {
        self.pet = parse(data) || newPet(Date.now())
        self.save()
        if (self.visible) self.start()
      },
      fail() {
        // jangan menimpa data lama kalau gagal dibaca
        self.pesan = 'Gagal memuat'
      }
    })
  },

  save() {
    if (!this.pet) return
    tick(this.pet, Date.now())
    storage.set({ key: SAVE_KEY, value: JSON.stringify(this.pet) })
  },

  start() {
    this.stop()
    this.render()
    this.timer = setInterval(() => this.animate(), 700)
  },

  stop() {
    if (this.timer) clearInterval(this.timer)
    this.timer = null
  },

  animate() {
    this.frame += 1
    if (this.tahan > 0) this.tahan -= 1
    if (!this.tahan) this.aksi = ''
    this.render()
  },

  render() {
    const pet = this.pet
    if (!pet) return
    const now = Date.now()
    tick(pet, now)
    const m = mood(pet)
    const kedip = m === 'biasa' && this.frame % 6 === 5
    const wajah = this.aksi || (kedip ? 'kedip' : m)
    this.gambar = '/common/' + wajah + '_' + accessory(pet) + '.png'
    this.level = level(pet)
    this.goyang = m !== 'tidur' && this.frame % 2 === 1 ? 'turun' : ''
    if (this.game) this.pesan = 'Daunnya di mana?'
    else if (!this.tahan) this.pesan = KATA[m]
    this.umur = ageDays(pet, now)
    this.tombolTidur = pet.tidur ? 'Bangun' : 'Tidur'
    const keys = ['kenyang', 'senang', 'energi', 'bersih']
    for (let i = 0; i < keys.length; i++) {
      const v = pet[keys[i]]
      this[keys[i] + 'W'] = Math.round(BAR_WIDTH * v / 100)
      this[keys[i] + 'C'] = v < 30 ? '#ff5a5f' : v < 60 ? '#ffc43d' : '#3ccf7a'
    }
  },

  act(fn, wajah) {
    if (!this.pet) return
    const hasil = fn(this.pet, Date.now())
    this.pesan = hasil.pesan
    this.tahan = 3
    this.aksi = hasil.ok && wajah ? wajah : ''
    if (hasil.ok) vibrator.vibrate({ mode: 'short' })
    this.render()
    this.save()
  },

  onFeed() { this.act(feed, 'makan') },
  onBath() { this.act(bath, 'mandi') },
  onSleep() { this.act(toggleSleep) },
  onPat() { if (!this.game) this.act(pat) },

  onPlay() {
    if (!this.pet) return
    const boleh = canPlay(this.pet, Date.now())
    if (!boleh.ok) {
      this.act(() => boleh)
      return
    }
    this.aksi = ''
    this.game = true
    this.render()
  },

  tebak(pilihan) {
    if (!this.game) return
    this.game = false
    const daun = Math.random() < 0.5 ? 'kiri' : 'kanan'
    const menang = pilihan === daun
    this.act((pet, now) => play(pet, now, menang), menang ? 'senang' : 'sedih')
  },

  onKiri() { this.tebak('kiri') },
  onKanan() { this.tebak('kanan') },

  onSwipe(e) {
    if (e.direction === 'right') {
      this.save()
      app.terminate()
    }
  }
}
</script>

<style>
__CSS__
</style>
'''

for name, c in DEVICES.items():
    root = os.path.join(OUT, name)
    shutil.rmtree(os.path.join(root, 'src'), ignore_errors=True)
    src = os.path.join(root, 'src')
    os.makedirs(os.path.join(src, 'pages', 'index'))
    art.export(os.path.join(src, 'common'), c['pet'])
    shutil.copy(os.path.join(HERE, 'pet.js'), os.path.join(src, 'common', 'pet.js'))
    bars = '\n'.join([bar('Kenyang', 'kenyang'), bar('Senang', 'senang'), bar('Energi', 'energi'), bar('Bersih', 'bersih')])
    page = (PAGE.replace('__BARS__', bars).replace('__BUTTONS__', buttons(name))
                .replace('__BARW__', str(c['barW'])).replace('__CSS__', css(name, c)))
    open(os.path.join(src, 'pages', 'index', 'index.ux'), 'w').write(page)
    open(os.path.join(src, 'app.ux'), 'w').write('<script>\nexport default {}\n</script>\n')
    manifest = {
        'package': 'com.example.mocipet', 'name': 'Moci', 'icon': '/common/icon.png',
        'versionName': '1.1.0', 'versionCode': 2, 'minPlatformVersion': 1000, 'minAPILevel': 1,
        'deviceTypeList': ['watch'],
        'features': [{'name': 'system.storage'}, {'name': 'system.vibrator'}, {'name': 'system.app'}],
        'config': {'logLevel': 'log', 'designWidth': c['W']},
        'router': {'entry': 'pages/index', 'pages': {'pages/index': {'component': 'index'}}},
        'display': {'backgroundColor': '#000000'},
    }
    json.dump(manifest, open(os.path.join(src, 'manifest.json'), 'w'), indent=2)
    pkg = {'name': f'moci-{name}', 'version': '1.1.0', 'private': True,
           'scripts': {'build': 'aiot build', 'start': 'aiot start'},
           'devDependencies': {'aiot-toolkit': '^2.0.4'}}
    json.dump(pkg, open(os.path.join(root, 'package.json'), 'w'), indent=2)
