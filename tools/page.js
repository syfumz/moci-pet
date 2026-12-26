import storage from '@system.storage'
import vibrator from '@system.vibrator'
import app from '@system.app'
import {
  SAVE_KEY, RONDE, HADIAH_MISI, TARGET_MISI, AKSESORI, WARNA, newPet, isEgg, tick, crack, feed, bath,
  canPlay, play, toggleSleep, pat, mood, ageDays, level, xpProgress, stage, unlocked, equip, resetMission, parse
} from '../../common/pet.js'

const BAR_WIDTH = __BARW__
const XP_WIDTH = __XPW__
const KATA = {
  biasa: 'Halo!', senang: 'Aku senang!', lapar: 'Aku lapar...',
  ngantuk: 'Ngantuk...', sedih: 'Ajak aku main', tidur: 'Zzz...', kotor: 'Mandiin aku'
}
const BUTUH = { lapar: 'hopMakan', kotor: 'hopMandi', ngantuk: 'hopTidur', sedih: 'hopMain' }

function langit(pet, now) {
  const jam = new Date(now).getHours()
  if (pet.tidur || jam >= 19 || jam < 6) return 'malam'
  return jam >= 16 ? 'sore' : 'siang'
}

export default {
  private: {
    rumah: true, diMisi: false, diLemari: false,
    adaMenu: false, adaTombol: false, adaGame: false,
    judul: 'Moci', xpW: 0, latar: '/common/siang.png',
    badan: '/common/telur0.png', aksesori: '/common/a_bayi_polos.png', goyang: '', pesan: 'Memuat...',
    ikonTidur: '/common/btn_tidur.png', labelTidur: 'Tidur',
    kenyangW: 0, kenyangC: '#3ccf7a', senangW: 0, senangC: '#3ccf7a',
    energiW: 0, energiC: '#3ccf7a', bersihW: 0, bersihC: '#3ccf7a',
    hopMakan: '', hopMain: '', hopMandi: '', hopTidur: '',
    misiMakan: '', misiMain: '', misiMandi: '', misiHadiah: '',
    infoKenyang: '', infoSenang: '', infoBersih: '', infoEnergi: '', infoUmur: '',
    cobaBadan: '/common/telur0.png', cobaAksesori: '/common/a_bayi_polos.png',
    namaAksesori: '', namaWarna: '', kunci: ''
  },

  onShow() {
    this.frame = 0
    this.tahan = 0
    this.aksi = ''
    this.game = false
    this.layar = 'rumah'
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
    this.timer = setInterval(() => this.animate(), 500)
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
    if (!this.pet) return
    this.rumah = this.layar === 'rumah'
    this.diMisi = this.layar === 'misi'
    this.diLemari = this.layar === 'lemari'
    if (this.layar === 'misi') this.renderMisi()
    else if (this.layar === 'lemari') this.renderLemari()
    else this.renderRumah()
  },

  wajah(m) {
    const f = this.frame
    if (this.aksi === 'makan' || this.aksi === 'mandi') return this.aksi + (f % 2 ? '2' : '1')
    if (this.aksi) return this.aksi
    if (m === 'biasa') return f % 9 === 4 ? 'kedip' : (f % 14 >= 11 ? 'lirik' : 'biasa')
    if (m === 'senang') return f % 16 >= 12 ? 'senang' : (f % 9 === 4 ? 'kedip' : 'biasa')
    return m
  },

  renderRumah() {
    const pet = this.pet
    const now = Date.now()
    tick(pet, now)
    this.latar = '/common/' + langit(pet, now) + '.png'
    if (isEgg(pet)) {
      this.adaMenu = false
      this.adaTombol = false
      this.adaGame = false
      this.judul = 'Telur Moci'
      this.xpW = 0
      this.badan = '/common/telur' + pet.ketuk + '.png'
      this.aksesori = '/common/a_bayi_polos.png'
      this.goyang = this.frame % 6 === 1 ? 'kiri' : (this.frame % 6 === 3 ? 'kanan' : '')
      if (!this.tahan) this.pesan = 'Ketuk telurnya!'
      return
    }
    const m = mood(pet)
    const tahap = stage(pet)
    this.adaMenu = !this.game
    this.adaTombol = !this.game
    this.adaGame = this.game
    this.judul = 'Lv ' + level(pet) + ' ' + tahap.nama
    this.xpW = Math.round(XP_WIDTH * xpProgress(pet))
    this.badan = '/common/p_' + tahap.id + '_' + pet.warna + '_' + this.wajah(this.game ? 'biasa' : m) + '.png'
    this.aksesori = '/common/a_' + tahap.id + '_' + pet.aksesori + '.png'
    this.goyang = m !== 'tidur' && this.frame % 2 === 1 ? 'turun' : ''
    if (this.game) this.pesan = this.hasilRonde + 'Ronde ' + this.ronde + '/' + RONDE
    else if (!this.tahan) this.pesan = KATA[m]
    this.ikonTidur = pet.tidur ? '/common/btn_bangun.png' : '/common/btn_tidur.png'
    this.labelTidur = pet.tidur ? 'Bangun' : 'Tidur'
    const keys = ['kenyang', 'senang', 'energi', 'bersih']
    for (let i = 0; i < keys.length; i++) {
      const v = pet[keys[i]]
      this[keys[i] + 'W'] = Math.round(BAR_WIDTH * v / 100)
      this[keys[i] + 'C'] = v < 30 ? '#ff5a5f' : v < 60 ? '#ffc43d' : '#3ccf7a'
    }
    // tombol yang dibutuhkan ikut melompat
    this.hopMakan = ''
    this.hopMain = ''
    this.hopMandi = ''
    this.hopTidur = ''
    if (BUTUH[m] && this.frame % 2 === 0) this[BUTUH[m]] = 'loncat'
  },

  renderMisi() {
    const pet = this.pet
    const now = Date.now()
    tick(pet, now)
    resetMission(pet, now)
    const teks = (nama, n, t) => nama + '  ' + Math.min(n, t) + '/' + t
    this.misiMakan = teks('Makan', pet.misiMakan, TARGET_MISI.makan)
    this.misiMain = teks('Main', pet.misiMain, TARGET_MISI.main)
    this.misiMandi = teks('Mandi', pet.misiMandi, TARGET_MISI.mandi)
    this.misiHadiah = pet.misiKlaim ? 'Selesai! Sampai besok' : 'Hadiah +' + HADIAH_MISI + ' XP'
    this.infoKenyang = 'Kenyang ' + Math.round(pet.kenyang) + '%'
    this.infoSenang = 'Senang ' + Math.round(pet.senang) + '%'
    this.infoBersih = 'Bersih ' + Math.round(pet.bersih) + '%'
    this.infoEnergi = 'Energi ' + Math.round(pet.energi) + '%'
    this.infoUmur = 'Umur ' + ageDays(pet, now) + ' hari'
  },

  renderLemari() {
    const pet = this.pet
    const tahap = stage(pet).id
    const aks = AKSESORI[this.iAks]
    const warna = WARNA[this.iWarna]
    // yang masih terkunci tetap bisa diintip
    this.cobaBadan = '/common/p_' + tahap + '_' + warna.id + '_' + (this.frame % 9 === 4 ? 'kedip' : 'biasa') + '.png'
    this.cobaAksesori = '/common/a_' + tahap + '_' + aks.id + '.png'
    this.namaAksesori = aks.nama
    this.namaWarna = warna.nama
    if (!unlocked(pet, aks)) this.kunci = aks.nama + ' terbuka di Lv ' + aks.lv
    else if (!unlocked(pet, warna)) this.kunci = warna.nama + ' terbuka di Lv ' + warna.lv
    else this.kunci = 'Dipakai'
  },

  act(fn, wajah) {
    if (!this.pet) return
    const hasil = fn(this.pet, Date.now())
    this.pesan = hasil.pesan
    this.tahan = 6
    this.aksi = hasil.ok && wajah ? wajah : ''
    if (hasil.ok) vibrator.vibrate({ mode: hasil.istimewa || hasil.menetas ? 'long' : 'short' })
    this.render()
    this.save()
  },

  onFeed() { this.act(feed, 'makan') },
  onBath() { this.act(bath, 'mandi') },
  onSleep() { this.act(toggleSleep) },

  onPat() {
    if (!this.pet || this.game) return
    if (isEgg(this.pet)) this.act(crack)
    else this.act(pat, this.pet.tidur ? '' : 'senang')
  },

  onPlay() {
    if (!this.pet) return
    const boleh = canPlay(this.pet, Date.now())
    if (!boleh.ok) {
      this.act(() => boleh)
      return
    }
    this.aksi = ''
    this.game = true
    this.ronde = 1
    this.benar = 0
    this.hasilRonde = 'Pilih! '
    this.render()
  },

  tebak(pilihan) {
    if (!this.game) return
    const daun = Math.random() < 0.5 ? 'kiri' : 'kanan'
    const kena = pilihan === daun
    if (kena) this.benar += 1
    vibrator.vibrate({ mode: 'short' })
    if (this.ronde < RONDE) {
      this.ronde += 1
      this.hasilRonde = kena ? 'Benar! ' : 'Salah. '
      this.render()
      return
    }
    this.game = false
    const benar = this.benar
    this.act((pet, now) => play(pet, now, benar), benar >= 2 ? 'senang' : 'biasa')
  },

  onKiri() { this.tebak('kiri') },
  onKanan() { this.tebak('kanan') },

  buka(layar) {
    if (!this.pet || isEgg(this.pet) || this.game) return
    this.layar = layar
    this.render()
  },

  onMisi() { this.buka('misi') },

  onLemari() {
    if (!this.pet) return
    this.iAks = AKSESORI.map((x) => x.id).indexOf(this.pet.aksesori)
    this.iWarna = WARNA.map((x) => x.id).indexOf(this.pet.warna)
    this.buka('lemari')
  },

  onBack() {
    this.layar = 'rumah'
    this.tahan = 0
    this.aksi = ''
    this.render()
    this.save()
  },

  geser(jenis, arah) {
    const daftar = jenis === 'warna' ? WARNA : AKSESORI
    const kunci = jenis === 'warna' ? 'iWarna' : 'iAks'
    this[kunci] = (this[kunci] + arah + daftar.length) % daftar.length
    if (equip(this.pet, jenis, daftar[this[kunci]].id)) this.save()
    this.render()
  },

  onAksKiri() { this.geser('aksesori', -1) },
  onAksKanan() { this.geser('aksesori', 1) },
  onWarnaKiri() { this.geser('warna', -1) },
  onWarnaKanan() { this.geser('warna', 1) },

  onSwipe(e) {
    if (e.direction !== 'right') return
    if (this.layar !== 'rumah') {
      this.onBack()
    } else if (this.game) {
      this.game = false
      this.tahan = 0
      this.render()
    } else {
      this.save()
      app.terminate()
    }
  }
}
