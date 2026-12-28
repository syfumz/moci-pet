# Membuat dua proyek Vela (jam dan band) dari satu sumber.
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art
OUT = os.path.join(HERE, '..')
VERSI, KODE = '2.3.0', 7

DEVICES = {
    'redmi-watch6': dict(W=432, H=514, top=10, small=46, titleW=200, title=24, xpW=120, stageW=392, stageH=266,
                         pet=236, petTop=24, msg=22, cell=96, icon=70, barW=56, barH=8, label=18,
                         item=56, tombolW=300, tokoW=300, tokoH=204, tokoPet=180, lTop=20, preview=208, arrowRow=58, nameW=170, font=22, info=30),
    'xiaomi-band11': dict(W=212, H=520, top=40, small=32, titleW=112, title=16, xpW=72, stageW=196, stageH=186,
                          pet=168, petTop=16, msg=18, cell=82, icon=50, barW=48, barH=6, label=16,
                          item=34, tombolW=188, tokoW=160, tokoH=152, tokoPet=128, lTop=32, preview=140, arrowRow=46, nameW=112, font=18, info=24),
}

def image(cls, src, fn=None, extra=''):
    klik = f' onclick="{fn}"' if fn else ''
    return f'<image class="{cls}" src="{src}"{klik}{extra}></image>'

def button(fn, ikon, label, hop='', key=None):
    meter = (f'<div class="track"><div class="isi" style="width: {{{{{key}W}}}}px; background-color: {{{{{key}C}}}};"></div></div>'
             if key else '<div class="kosong"></div>')
    kelas = f'ikon {{{{{hop}}}}}' if hop else 'ikon'
    return (f'<div class="sel" onclick="{fn}">\n            {image(kelas, ikon)}\n'
            f'            {meter}\n            <text class="label">{label}</text>\n          </div>')

def row(items):
    return '        <div class="baris">\n' + ''.join(f'          {i}\n' for i in items) + '        </div>'

def dock(name):
    feed = button('onFeed', '/common/btn_makan.png', 'Makan', 'hopMakan', 'kenyang')
    play = button('onPlay', '/common/btn_main.png', 'Main', 'hopMain', 'senang')
    bath = button('onBath', '/common/btn_mandi.png', 'Mandi', 'hopMandi', 'bersih')
    sleep = button('onSleep', '{{ikonTidur}}', '{{labelTidur}}', 'hopTidur', 'energi')
    kiri = button('onKiri', '/common/btn_kiri.png', 'Kiri')
    kanan = button('onKanan', '/common/btn_kanan.png', 'Kanan')
    normal = [row([feed, play, bath, sleep])] if name == 'redmi-watch6' else [row([feed, play]), row([bath, sleep])]
    def block(cond, rows):
        return f'      <div class="dock" if="{{{{{cond}}}}}">\n' + '\n'.join(rows) + '\n      </div>'
    tangkap = button('onCatch', '/common/btn_tangkap.png', 'Tangkap')
    lompat = button('onHop', '/common/btn_lompat.png', 'Lompat')
    loncat = button('onJump', '/common/btn_lompat.png', 'Lompat!')
    ingat = button('onRecall', '/common/btn_ingat.png', 'Ingat')
    permainan = [row([tangkap, lompat, ingat])] if name == 'redmi-watch6' else [row([tangkap, lompat]), row([ingat])]
    apel = button('onApel', '/common/btn_makan.png', 'Apel')
    kue = button('onKue', '/common/btn_kue.png', 'Kue')
    susu = button('onSusu', '/common/btn_susu.png', 'Susu')
    makanan = [row([apel, kue, susu])] if name == 'redmi-watch6' else [row([apel, kue]), row([susu])]
    return '\n'.join([block('adaTombol', normal), block('adaMakanan', makanan),
                      block('adaPilihan', permainan),
                      block('adaArah', [row([kiri, kanan])]), block('adaLompat', [row([loncat])])])

def selector(kiri, kanan, teks):
    return f'''      <div class="pilih">
        {image('kecil', '/common/kecil_kiri.png', kiri)}
        <text class="nama">{teks}</text>
        {image('kecil', '/common/kecil_kanan.png', kanan)}
      </div>'''

def template(name):
    misi = '\n'.join(f'      <text class="info">{{{{{k}}}}}</text>' for k in ('misiMakan', 'misiMain', 'misiMandi'))
    keys = ('infoAtas', 'infoBawah', 'infoBeruntun', 'infoKoin', 'infoUmur')
    info = '\n'.join(f'      <text class="info redup">{{{{{k}}}}}</text>' for k in keys)
    prestasi = '\n'.join(f'      <text class="info {{{{c{i}}}}}">{{{{p{i}}}}}</text>' for i in range(8))
    return f'''<template>
  <div class="page" onswipe="onSwipe">
    <div class="layar" if="{{{{rumah}}}}">
      <div class="atas">
        {image('kecil', '/common/kecil_misi.png', 'onMisi', ' show="{{adaMenu}}"')}
        <div class="judul-box">
          <text class="judul">{{{{judul}}}}</text>
          <div class="xp"><div class="xp-isi" style="width: {{{{xpW}}}}px;"></div></div>
        </div>
        {image('kecil', '/common/kecil_lemari.png', 'onLemari', ' show="{{adaMenu}}"')}
      </div>
      <stack class="panggung" onclick="onPanggung">
        {image('latar', '{{latar}}')}
        <div class="lapis">
          <stack class="sosok" style="margin-left: {{{{px}}}}px; margin-top: {{{{py}}}}px; width: {{{{pw}}}}px; height: {{{{ph}}}}px;">
            {image('pet', '{{badan}}', extra=' style="width: {{pw}}px; height: {{ph}}px;"')}
            {image('pet', '{{aksesori}}', extra=' style="width: {{pw}}px; height: {{ph}}px;"')}
          </stack>
        </div>
        <div class="lapis">
          {image('benda', '{{aSrc}}', extra=' show="{{adaA}}" style="margin-left: {{ax}}px; margin-top: {{ay}}px;"')}
        </div>
        <div class="lapis">
          {image('benda', '{{bSrc}}', extra=' show="{{adaB}}" style="margin-left: {{bx}}px; margin-top: {{by}}px;"')}
        </div>
      </stack>
      <text class="pesan">{{{{pesan}}}}</text>
{dock(name)}
    </div>
    <div class="layar" if="{{{{diMisi}}}}">
      <text class="kepala">Misi hari ini</text>
{misi}
      <text class="hadiah">{{{{misiHadiah}}}}</text>
{info}
      <div class="bawah">
        {image('kecil', '/common/kecil_kembali.png', 'onBack')}
        {image('kecil jarak', '/common/kecil_piala.png', 'onPrestasi')}
        {image('kecil jarak', '/common/kecil_atur.png', 'onAtur')}
      </div>
    </div>
    <div class="layar" if="{{{{diAtur}}}}">
      <text class="kepala">Pengaturan</text>
      <div class="tombol" onclick="onHemat"><text class="tteks">{{{{teksHemat}}}}</text></div>
      <text class="info redup kecil-teks">Latar gelap, Moci diam</text>
      <div class="tombol" onclick="onGetar"><text class="tteks">{{{{teksGetar}}}}</text></div>
      {image('kecil kembali', '/common/kecil_kembali.png', 'onBack')}
    </div>
    <div class="layar" if="{{{{diLemari}}}}">
      <text class="kepala lemari">Lemari</text>
      <stack class="coba">
        {image('coba-img', '{{cobaBadan}}')}
        {image('coba-img', '{{cobaAksesori}}')}
      </stack>
      <text class="hadiah">{{{{kunci}}}}</text>
{selector('onAksKiri', 'onAksKanan', '{{namaAksesori}}')}
{selector('onWarnaKiri', 'onWarnaKanan', '{{namaWarna}}')}
      <div class="bawah">
        {image('kecil', '/common/kecil_kembali.png', 'onBack')}
        {image('kecil jarak', '/common/kecil_toko.png', 'onToko')}
      </div>
    </div>
    <div class="layar" if="{{{{diToko}}}}">
      <text class="kepala lemari">{{{{tokoJudul}}}}</text>
      <stack class="etalase">
        {image('etalase-latar', '{{tokoLatar}}')}
        <div class="etalase-isi">
          <stack class="etalase-moci">
            {image('etalase-img', '{{cobaBadan}}')}
            {image('etalase-img', '{{cobaAksesori}}')}
          </stack>
        </div>
      </stack>
{selector('onTemaKiri', 'onTemaKanan', '{{tokoNama}}')}
      <text class="hadiah">{{{{tokoInfo}}}}</text>
      <div class="tombol beli" onclick="onBeli"><text class="tteks">{{{{tokoTombol}}}}</text></div>
      {image('kecil kembali', '/common/kecil_kembali.png', 'onBack')}
    </div>
    <div class="layar" if="{{{{diPrestasi}}}}">
      <text class="kepala">{{{{prestasiJudul}}}}</text>
{prestasi}
      {image('kecil kembali', '/common/kecil_kembali.png', 'onBack')}
    </div>
  </div>
</template>'''

def css(name, c):
    cell_h = 6 + c['icon'] + 4 + c['barH'] + 2 + c['label'] + 6
    rows = 1 if name == 'redmi-watch6' else 2
    return f'''.page {{ width: {c['W']}px; height: {c['H']}px; background-color: #000000; }}
.layar {{ width: {c['W']}px; height: {c['H']}px; flex-direction: column; align-items: center; }}
.atas {{ width: {c['W']}px; height: {c['small']}px; margin-top: {c['top']}px; justify-content: center; align-items: center; }}
.kecil {{ width: {c['small']}px; height: {c['small']}px; }}
.judul-box {{ width: {c['titleW']}px; flex-direction: column; align-items: center; }}
.judul {{ width: {c['titleW']}px; text-align: center; font-size: {c['title']}px; height: {c['title']+8}px; color: #ffffff; }}
.xp {{ width: {c['xpW']}px; height: 6px; border-radius: 3px; background-color: #2b2840; }}
.xp-isi {{ height: 6px; border-radius: 3px; background-color: #b9a6ff; }}
.panggung {{ width: {c['stageW']}px; height: {c['stageH']}px; margin-top: 6px; }}
.latar {{ width: {c['stageW']}px; height: {c['stageH']}px; }}
.lapis {{ width: {c['stageW']}px; height: {c['stageH']}px; align-items: flex-start; }}
.sosok {{ width: {c['pet']}px; height: {c['pet']}px; }}
.pet {{ width: {c['pet']}px; height: {c['pet']}px; object-fit: fill; }}
.benda {{ width: {c['item']}px; height: {c['item']}px; }}
.pesan {{ width: {c['W']}px; margin-top: 4px; text-align: center; font-size: {c['msg']}px; height: {c['msg']+8}px; color: #ffd76a; }}
.dock {{ width: {c['W']}px; height: {rows*cell_h + 2}px; flex-direction: column; }}
.baris {{ width: {c['W']}px; height: {cell_h}px; justify-content: center; }}
.sel {{ width: {c['cell']}px; height: {cell_h}px; flex-direction: column; align-items: center; }}
.ikon {{ width: {c['icon']}px; height: {c['icon']}px; margin-top: 6px; }}
.loncat {{ margin-top: 0px; }}
.track {{ width: {c['barW']}px; height: {c['barH']}px; margin-top: 4px; border-radius: {c['barH']//2}px; background-color: #2b2b36; }}
.isi {{ height: {c['barH']}px; border-radius: {c['barH']//2}px; }}
.kosong {{ width: {c['barW']}px; height: {c['barH']}px; margin-top: 4px; }}
.label {{ width: {c['cell']}px; margin-top: 2px; text-align: center; font-size: {c['label']}px; height: {c['label']+6}px; color: #c9c9d6; }}
.kepala {{ width: {c['W']}px; margin-top: {c['lTop']+14}px; text-align: center; font-size: {c['font']+2}px; height: {c['font']+12}px; color: #ffffff; }}
.lemari {{ margin-top: {c['lTop']}px; }}
.info {{ width: {c['W']}px; text-align: center; font-size: {c['font']}px; height: {c['info']}px; color: #ffffff; }}
.redup {{ color: #9a9ab0; }}
.hadiah {{ width: {c['W']}px; text-align: center; font-size: {c['label']}px; height: {c['info']}px; color: #ffd76a; }}
.coba {{ width: {c['preview']}px; height: {c['preview']}px; }}
.coba-img {{ width: {c['preview']}px; height: {c['preview']}px; }}
.pilih {{ width: {c['W']}px; height: {c['arrowRow']}px; justify-content: center; align-items: center; }}
.nama {{ width: {c['nameW']}px; text-align: center; font-size: {c['font']}px; color: #ffffff; }}
.kembali {{ margin-top: 8px; }}
.bawah {{ width: {c['W']}px; height: {c['small']}px; margin-top: 4px; justify-content: center; }}
.jarak {{ margin-left: 24px; }}
.tombol {{ width: {c['tombolW']}px; height: {c['font']+30}px; margin-top: 16px; border-radius: {(c['font']+30)//2}px; background-color: #24223a; justify-content: center; align-items: center; }}
.tteks {{ width: {c['tombolW']}px; text-align: center; font-size: {c['font']}px; color: #ffffff; }}
.kecil-teks {{ margin-top: 4px; font-size: {c['label']}px; }}
.emas {{ color: #ffd76a; }}
.etalase {{ width: {c['tokoW']}px; height: {c['tokoH']}px; }}
.etalase-latar {{ width: {c['tokoW']}px; height: {c['tokoH']}px; object-fit: fill; }}
.etalase-isi {{ width: {c['tokoW']}px; height: {c['tokoH']}px; justify-content: center; align-items: flex-end; }}
.etalase-moci {{ width: {c['tokoPet']}px; height: {c['tokoPet']}px; }}
.etalase-img {{ width: {c['tokoPet']}px; height: {c['tokoPet']}px; object-fit: fill; }}
.beli {{ margin-top: 4px; }}'''

def build():
    script = open(os.path.join(HERE, 'page.js'), encoding='utf-8').read()
    for name, c in DEVICES.items():
        root = os.path.join(OUT, name)
        src = os.path.join(root, 'src')
        shutil.rmtree(src, ignore_errors=True)
        os.makedirs(os.path.join(src, 'pages', 'index'))
        art.export(os.path.join(src, 'common'), c['pet'], (c['stageW'], c['stageH']), c['icon'], c['small'], c['item'])
        shutil.copy(os.path.join(HERE, 'pet.js'), os.path.join(src, 'common', 'pet.js'))
        js = script
        for key, value in dict(BARW=c['barW'], XPW=c['xpW'], STAGEW=c['stageW'], STAGEH=c['stageH'],
                               PET=c['pet'], PETTOP=c['petTop'], ITEM=c['item']).items():
            js = js.replace(f'__{key}__', str(value))
        page = f'{template(name)}\n\n<script>\n{js}</script>\n\n<style>\n{css(name, c)}\n</style>\n'
        open(os.path.join(src, 'pages', 'index', 'index.ux'), 'w', encoding='utf-8').write(page)
        open(os.path.join(src, 'app.ux'), 'w').write('<script>\nexport default {}\n</script>\n')
        manifest = {
            'package': 'com.example.mocipet', 'name': 'Moci', 'icon': '/common/icon.png',
            'versionName': VERSI, 'versionCode': KODE, 'minPlatformVersion': 1000, 'minAPILevel': 1,
            'deviceTypeList': ['watch'],
            'features': [{'name': 'system.storage'}, {'name': 'system.vibrator'}, {'name': 'system.app'}],
            'config': {'logLevel': 'log', 'designWidth': c['W']},
            'router': {'entry': 'pages/index', 'pages': {'pages/index': {'component': 'index'}}},
            'display': {'backgroundColor': '#000000'},
        }
        json.dump(manifest, open(os.path.join(src, 'manifest.json'), 'w'), indent=2)
        pkg = {'name': f'moci-{name}', 'version': VERSI, 'private': True,
               'scripts': {'build': 'aiot build', 'start': 'aiot start'},
               'devDependencies': {'aiot-toolkit': '^2.0.4'}}
        json.dump(pkg, open(os.path.join(root, 'package.json'), 'w'), indent=2)

if __name__ == '__main__':
    build()
