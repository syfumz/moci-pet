# Membuat dua proyek Vela (jam dan band) dari satu sumber.
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art
OUT = os.path.join(HERE, '..')

DEVICES = {
    'redmi-watch6': dict(W=432, H=514, top=16, head=24, xpW=120, stageW=392, stageH=270, pet=228, petTop=34,
                         msg=24, cell=96, icon=72, barW=56, barH=8, label=18, dockTop=10, rowGap=0),
    'xiaomi-band11': dict(W=212, H=520, top=26, head=20, xpW=80, stageW=196, stageH=188, pet=154, petTop=28,
                          msg=20, cell=82, icon=52, barW=48, barH=6, label=16, dockTop=6, rowGap=4),
}

def button(fn, ikon, label, key=None, c=None):
    meter = (f'<div class="track"><div class="isi" style="width: {{{{{key}W}}}}px; background-color: {{{{{key}C}}}};"></div></div>'
             if key else '<div class="kosong"></div>')
    return (f'<div class="sel" onclick="{fn}">\n          <image class="ikon" src="{ikon}"></image>\n'
            f'          {meter}\n          <text class="label">{label}</text>\n        </div>')

def dock(name, c):
    feed = button('onFeed', '/common/btn_makan.png', 'Makan', 'kenyang')
    play = button('onPlay', '/common/btn_main.png', 'Main', 'senang')
    bath = button('onBath', '/common/btn_mandi.png', 'Mandi', 'bersih')
    sleep = button('onSleep', '{{ikonTidur}}', '{{labelTidur}}', 'energi')
    kiri = button('onKiri', '/common/btn_kiri.png', 'Kiri')
    kanan = button('onKanan', '/common/btn_kanan.png', 'Kanan')
    def row(items):
        return '      <div class="baris">\n' + ''.join(f'        {i}\n' for i in items) + '      </div>'
    normal = [row([feed, play, bath, sleep])] if name == 'redmi-watch6' else [row([feed, play]), row([bath, sleep])]
    def block(cond, rows):
        return f'    <div class="dock" if="{{{{{cond}}}}}">\n' + '\n'.join(rows) + '\n    </div>'
    return block('!game', normal) + '\n' + block('game', [row([kiri, kanan])])

def css(name, c):
    cell_h = c['icon'] + 4 + c['barH'] + 2 + c['label'] + 6
    rows = 1 if name == 'redmi-watch6' else 2
    return f'''.page {{ width: {c['W']}px; height: {c['H']}px; flex-direction: column; align-items: center; background-color: #000000; }}
.kepala {{ margin-top: {c['top']}px; font-size: {c['head']}px; height: {c['head']+8}px; color: #ffffff; }}
.xp {{ width: {c['xpW']}px; height: 6px; margin-top: 2px; border-radius: 3px; background-color: #2b2840; }}
.xp-isi {{ height: 6px; border-radius: 3px; background-color: #b9a6ff; }}
.panggung {{ width: {c['stageW']}px; height: {c['stageH']}px; margin-top: 8px; }}
.latar {{ width: {c['stageW']}px; height: {c['stageH']}px; }}
.pet-box {{ width: {c['stageW']}px; height: {c['stageH']}px; flex-direction: column; align-items: center; }}
.pet {{ width: {c['pet']}px; height: {c['pet']}px; margin-top: {c['petTop']}px; }}
.turun {{ margin-top: {c['petTop']+5}px; }}
.pesan {{ width: {c['W']}px; margin-top: 4px; text-align: center; font-size: {c['msg']}px; height: {c['msg']+8}px; color: #ffd76a; }}
.dock {{ width: {c['W']}px; height: {rows*cell_h + c['rowGap']}px; margin-top: {c['dockTop']}px; flex-direction: column; }}
.baris {{ width: {c['W']}px; height: {cell_h}px; margin-bottom: {c['rowGap']}px; justify-content: center; }}
.sel {{ width: {c['cell']}px; height: {cell_h}px; flex-direction: column; align-items: center; }}
.ikon {{ width: {c['icon']}px; height: {c['icon']}px; }}
.track {{ width: {c['barW']}px; height: {c['barH']}px; margin-top: 4px; border-radius: {c['barH']//2}px; background-color: #2b2b36; }}
.isi {{ height: {c['barH']}px; border-radius: {c['barH']//2}px; }}
.kosong {{ width: {c['barW']}px; height: {c['barH']}px; margin-top: 4px; }}
.label {{ width: {c['cell']}px; margin-top: 2px; text-align: center; font-size: {c['label']}px; height: {c['label']+6}px; color: #c9c9d6; }}'''

PAGE = '''<template>
  <div class="page" onswipe="onSwipe">
    <text class="kepala">Lv {{level}}, {{umur}} hari</text>
    <div class="xp"><div class="xp-isi" style="width: {{xpW}}px;"></div></div>
    <stack class="panggung">
      <image class="latar" src="{{latar}}"></image>
      <div class="pet-box" onclick="onPat">
        <image class="pet {{goyang}}" src="{{gambar}}"></image>
      </div>
    </stack>
    <text class="pesan">{{pesan}}</text>
__DOCK__
  </div>
</template>

<script>
import storage from '@system.storage'
import vibrator from '@system.vibrator'
import app from '@system.app'
import { SAVE_KEY, newPet, tick, feed, bath, canPlay, play, toggleSleep, pat, mood, ageDays, level, accessory, xpProgress, parse } from '../../common/pet.js'

const BAR_WIDTH = __BARW__
const XP_WIDTH = __XPW__
const KATA = {
  biasa: 'Halo!', senang: 'Aku senang!', lapar: 'Aku lapar...',
  ngantuk: 'Ngantuk...', sedih: 'Ajak aku main', tidur: 'Zzz...', kotor: 'Mandiin aku'
}

export default {
  private: {
    gambar: '/common/biasa_polos.png',
    game: false,
    level: 1,
    xpW: 0,
    latar: '/common/siang.png',
    ikonTidur: '/common/btn_tidur.png',
    goyang: '',
    pesan: 'Memuat...',
    umur: 0,
    labelTidur: 'Tidur',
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
    this.xpW = Math.round(XP_WIDTH * xpProgress(pet))
    this.latar = pet.tidur ? '/common/malam.png' : '/common/siang.png'
    this.ikonTidur = pet.tidur ? '/common/btn_bangun.png' : '/common/btn_tidur.png'
    this.goyang = m !== 'tidur' && this.frame % 2 === 1 ? 'turun' : ''
    if (this.game) this.pesan = 'Daunnya di mana?'
    else if (!this.tahan) this.pesan = KATA[m]
    this.umur = ageDays(pet, now)
    this.labelTidur = pet.tidur ? 'Bangun' : 'Tidur'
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
    art.export(os.path.join(src, 'common'), c['pet'], (c['stageW'], c['stageH']), c['icon'])
    shutil.copy(os.path.join(HERE, 'pet.js'), os.path.join(src, 'common', 'pet.js'))
    page = (PAGE.replace('__DOCK__', dock(name, c)).replace('__BARW__', str(c['barW']))
                .replace('__XPW__', str(c['xpW'])).replace('__CSS__', css(name, c)))
    open(os.path.join(src, 'pages', 'index', 'index.ux'), 'w').write(page)
    open(os.path.join(src, 'app.ux'), 'w').write('<script>\nexport default {}\n</script>\n')
    manifest = {
        'package': 'com.example.mocipet', 'name': 'Moci', 'icon': '/common/icon.png',
        'versionName': '1.2.0', 'versionCode': 3, 'minPlatformVersion': 1000, 'minAPILevel': 1,
        'deviceTypeList': ['watch'],
        'features': [{'name': 'system.storage'}, {'name': 'system.vibrator'}, {'name': 'system.app'}],
        'config': {'logLevel': 'log', 'designWidth': c['W']},
        'router': {'entry': 'pages/index', 'pages': {'pages/index': {'component': 'index'}}},
        'display': {'backgroundColor': '#000000'},
    }
    json.dump(manifest, open(os.path.join(src, 'manifest.json'), 'w'), indent=2)
    pkg = {'name': f'moci-{name}', 'version': '1.2.0', 'private': True,
           'scripts': {'build': 'aiot build', 'start': 'aiot start'},
           'devDependencies': {'aiot-toolkit': '^2.0.4'}}
    json.dump(pkg, open(os.path.join(root, 'package.json'), 'w'), indent=2)
