import storage from '@system.storage'
import vibrator from '@system.vibrator'
import app from '@system.app'
import {
  SAVE_KEY, BINTANG_MAKS, HADIAH_MISI, TARGET_MISI, AKSESORI, WARNA, newPet, isEgg, tick, crack, feed, bath,
  canPlay, play, toggleSleep, pat, mood, ageDays, level, xpProgress, stage, unlocked, equip, resetMission, parse
} from '../../common/pet.js'

const BAR_WIDTH = __BARW__
const XP_WIDTH = __XPW__
const LEBAR = __STAGEW__ // ukuran panggung
const TINGGI = __STAGEH__
const BESAR = __PET__ // ukuran Moci
const ATAS = __PETTOP__
const BENDA = __ITEM__
const KECIL = Math.round(BESAR * 0.62) // Moci mengecil saat bermain
const TANAH = ATAS + Math.round(BESAR * 0.93)
const DETIK = 150 // lama satu frame, milidetik
const NAPAS = [0, 1, 2, 3, 3, 2, 1, 0, -1, -1, -1, 0]
const LOMPATAN = [0.35, 0.62, 0.8, 0.86, 0.8, 0.62, 0.35]
const JUMLAH_TANGKAP = 8
const JUMLAH_LOMPAT = 6
const KATA = {
  biasa: 'Halo!', senang: 'Aku senang!', lapar: 'Aku lapar...',
  ngantuk: 'Ngantuk...', sedih: 'Ajak aku main', tidur: 'Zzz...', kotor: 'Mandiin aku'
}
const BUTUH = { lapar: 'hopMakan', kotor: 'hopMandi', ngantuk: 'hopTidur', sedih: 'hopMain' }
const LAMA_AKSI = { makan: 20, mandi: 20, elus: 12, pesta: 18, menang: 16, kalah: 12, bangun: 8, goyang: 6 }

function langit(pet, now) {
  const jam = new Date(now).getHours()
  if (pet.tidur || jam >= 19 || jam < 6) return 'malam'
  return jam >= 16 ? 'sore' : 'siang'
}

function acak(n) {
  return Math.floor(Math.random() * n)
}

export default {
  private: {
    rumah: true, diMisi: false, diLemari: false,
    adaMenu: false, adaTombol: false, adaPilihan: false, adaTangkap: false, adaLompat: false,
    judul: 'Moci', xpW: 0, latar: '/common/siang.png',
    badan: '/common/telur0.png', aksesori: '/common/a_bayi_polos.png', pesan: 'Memuat...',
    px: 0, py: 0, pw: 1, ph: 1,
    adaA: false, aSrc: '/common/fx_apel.png', ax: 0, ay: 0,
    adaB: false, bSrc: '/common/fx_hati.png', bx: 0, by: 0,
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
    this.layar = 'rumah'
    this.x = 0
    this.tujuan = 0
    this.hentikanAksi()
    this.pilih = false
    this.g = null
    this.visible = true
    if (this.pet) this.start()
    else this.load()
  },

  onHide() {
    this.visible = false
    this.stop()
    this.g = null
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
    this.timer = setInterval(() => this.animate(), DETIK)
  },

  stop() {
    if (this.timer) clearInterval(this.timer)
    this.timer = null
  },

  hentikanAksi() {
    this.aksi = ''
    this.umurAksi = 0
  },

  mulaiAksi(nama) {
    this.aksi = nama
    this.umurAksi = 0
  },

  animate() {
    this.frame += 1
    if (this.tahan > 0) this.tahan -= 1
    if (this.aksi) {
      this.umurAksi += 1
      if (this.umurAksi >= LAMA_AKSI[this.aksi]) this.hentikanAksi()
    }
    if (this.g) this.jalankanGame()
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

  // ---------- gerak dan ekspresi ----------

  taruh(ukuran, lebih, naik, geser) {
    // lebih > 0: Moci melebar dan memendek, kakinya tetap di tanah
    const w = ukuran + lebih
    const h = ukuran - lebih
    this.pw = w
    this.ph = h
    this.px = Math.max(0, Math.min(LEBAR - w, Math.round((LEBAR - w) / 2 + this.x + geser)))
    this.py = Math.max(0, Math.round(TANAH - h * 0.93 - naik))
  },

  // benda kecil di panggung; slot 'a' atau 'b', gambar '' untuk menyembunyikan
  benda(slot, gambar, x, y) {
    this[slot === 'a' ? 'adaA' : 'adaB'] = !!gambar
    if (!gambar) return
    this[slot + 'Src'] = '/common/fx_' + gambar + '.png'
    this[slot + 'x'] = Math.max(0, Math.min(LEBAR - BENDA, Math.round(x)))
    this[slot + 'y'] = Math.max(0, Math.min(TINGGI - BENDA, Math.round(y)))
  },

  gerakRumah(m) {
    const f = this.frame
    const s = BESAR / 100
    const t = this.umurAksi
    let napas = NAPAS[(m === 'tidur' ? Math.floor(f / 2) : f) % NAPAS.length] * s * (m === 'tidur' ? 1.8 : 1)
    let naik = 0
    let geser = 0
    let wajah = m
    this.benda('a', '')
    this.benda('b', '')

    if (this.aksi === 'makan') {
      if (t < 6) { // apel jatuh ke mulut
        wajah = 'semangat'
        this.benda('a', 'apel', (LEBAR - BENDA) / 2 + this.x, t / 5 * (ATAS + BESAR * 0.55))
      } else {
        wajah = t % 4 < 2 ? 'makan1' : 'makan2'
        napas = (t % 4 < 2 ? 5 : -2) * s
      }
      if (t > 14) this.benda('b', 'hati', LEBAR * 0.74, TINGGI * 0.5 - (t - 14) * 8 * s)
    } else if (this.aksi === 'mandi') {
      wajah = t % 6 < 3 ? 'mandi1' : 'mandi2'
      geser = (t % 4 < 2 ? -5 : 5) * s
      const naikan = TINGGI - BENDA
      this.benda('a', 'gelembung', LEBAR * 0.08, naikan - (t * 9 * s) % naikan)
      this.benda('b', 'gelembung', LEBAR * 0.76, naikan - (t * 9 * s + naikan / 2) % naikan)
    } else if (this.aksi === 'elus') {
      wajah = 'cinta'
      napas = (t < 3 ? 12 : t < 6 ? -6 : 0) * s
      this.benda('a', 'hati', LEBAR * 0.76, TINGGI * 0.55 - t * 7 * s)
      if (t > 3) this.benda('b', 'hati', LEBAR * 0.1, TINGGI * 0.55 - (t - 3) * 7 * s)
    } else if (this.aksi === 'pesta' || this.aksi === 'menang') {
      const k = t % 9
      wajah = k < 7 ? 'semangat' : 'senang'
      naik = (LOMPATAN[k] || 0) * BESAR * 0.18
      napas = (k >= 7 ? 9 : -3) * s
      this.benda('a', 'bintang', LEBAR * 0.08, TINGGI * 0.45 - k * 6 * s)
      this.benda('b', 'bintang', LEBAR * 0.78, TINGGI * 0.2 + k * 4 * s)
    } else if (this.aksi === 'kalah') {
      wajah = 'pusing'
      geser = (t % 4 < 2 ? -3 : 3) * s
    } else if (this.aksi === 'bangun') {
      wajah = t < 5 ? 'ngantuk' : 'semangat'
      napas = (t < 5 ? -12 : 4) * s
    } else if (m === 'biasa' || m === 'senang') {
      // jalan-jalan, berkedip, sesekali melompat
      const batas = Math.min((LEBAR - BESAR) / 2, BESAR * 0.3)
      if (f % 45 === 0) this.tujuan = Math.round((acak(3) - 1) * batas)
      const jarak = this.tujuan - this.x
      if (Math.abs(jarak) > 1) {
        this.x += Math.sign(jarak) * Math.min(Math.abs(jarak), 6 * s)
        wajah = jarak < 0 ? 'lirik' : 'kanan'
        naik = (f % 3) * 3 * s
      } else {
        wajah = f % 24 === 11 ? 'kedip' : 'biasa'
        if (m === 'senang' && f % 40 >= 30) {
          wajah = 'senang'
          naik = (LOMPATAN[f % 40 - 30] || 0) * BESAR * 0.1
        }
      }
    } else {
      this.x = 0
      this.tujuan = 0
      if (m !== 'tidur' && m !== 'ngantuk') geser = (f % 16 < 8 ? -2 : 2) * s
    }
    this.taruh(BESAR, Math.round(napas), naik, geser)
    return wajah
  },

  // ---------- mini game ----------

  jalur() {
    return Math.floor((LEBAR - KECIL) / 2)
  },

  siapkanGame() {
    this.pilih = false
    this.tahan = 0
    this.x = 0
    this.hentikanAksi()
    this.benda('a', '')
    this.benda('b', '')
  },

  mulaiTangkap() {
    this.siapkanGame()
    this.g = { jenis: 'tangkap', ke: 0, lajur: 1, skor: 0, maks: 0, t: -4, reaksi: '', sisaReaksi: 0 }
    this.bendaBaru()
    this.render()
  },

  mulaiLompat() {
    this.siapkanGame()
    this.g = { jenis: 'lompat', ke: 0, skor: 0, t: -4, lompat: -1, kena: false, reaksi: '', sisaReaksi: 0 }
    this.x = -Math.round(this.jalur() * 0.55)
    this.render()
  },

  // pilih benda berikutnya untuk game tangkap
  bendaBaru() {
    const g = this.g
    const r = acak(10)
    g.jenisBenda = g.ke === 0 || r < 5 ? 'apel' : r < 7 ? 'bintang' : 'awan'
    g.lajurBenda = acak(3)
    g.maks += g.jenisBenda === 'apel' ? 1 : g.jenisBenda === 'bintang' ? 2 : 0
  },

  lamaJatuh() {
    return Math.max(9, 15 - Math.floor(this.g.ke / 2))
  },

  reaksi(wajah) {
    this.g.reaksi = wajah
    this.g.sisaReaksi = 5
    vibrator.vibrate({ mode: wajah === 'pusing' ? 'long' : 'short' })
  },

  jalankanGame() {
    const g = this.g
    g.t += 1
    if (g.sisaReaksi > 0) g.sisaReaksi -= 1
    if (g.jenis === 'tangkap') this.jalankanTangkap()
    else this.jalankanLompat()
  },

  jalankanTangkap() {
    const g = this.g
    if (g.t < this.lamaJatuh()) return
    if (g.lajurBenda === g.lajur) {
      if (g.jenisBenda === 'awan') {
        g.skor = Math.max(0, g.skor - 1)
        this.reaksi('pusing')
      } else {
        g.skor += g.jenisBenda === 'bintang' ? 2 : 1
        this.reaksi('cinta')
      }
    } else if (g.jenisBenda !== 'awan') {
      this.reaksi('kaget')
    }
    g.ke += 1
    if (g.ke >= JUMLAH_TANGKAP) {
      this.selesai(Math.round(BINTANG_MAKS * g.skor / Math.max(1, g.maks)))
      return
    }
    g.t = 0
    this.bendaBaru()
  },

  posisiBatu() {
    return LEBAR - BENDA - Math.max(0, this.g.t) * (LEBAR / 17) * (1 + this.g.ke * 0.07)
  },

  tinggiLompat() {
    const g = this.g
    return g.lompat < 0 ? 0 : LOMPATAN[g.lompat] * KECIL * 0.75
  },

  jalankanLompat() {
    const g = this.g
    if (g.lompat >= 0) {
      g.lompat += 1
      if (g.lompat >= LOMPATAN.length) g.lompat = -1
    }
    if (g.t < 0) return
    const batu = this.posisiBatu()
    const moci = LEBAR / 2 + this.x
    if (!g.kena && Math.abs(batu + BENDA / 2 - moci) < KECIL * 0.24 && this.tinggiLompat() < BENDA * 0.75) {
      g.kena = true
      this.reaksi('pusing')
    }
    if (batu > 0) return
    if (!g.kena) {
      g.skor += 1
      this.reaksi('senang')
    }
    g.ke += 1
    if (g.ke >= JUMLAH_LOMPAT) {
      this.selesai(Math.floor(g.skor / 2))
      return
    }
    g.kena = false
    g.t = -acak(5)
  },

  selesai(bintang) {
    this.g = null
    this.x = 0
    this.tujuan = 0
    const n = Math.max(0, Math.min(BINTANG_MAKS, bintang))
    this.act((pet, now) => play(pet, now, n), n >= 2 ? 'menang' : n === 1 ? '' : 'kalah')
  },

  gerakGame() {
    const g = this.g
    const f = this.frame
    const s = BESAR / 100
    let wajah = g.sisaReaksi ? g.reaksi : ''
    let naik = 0
    this.benda('b', '')
    if (g.jenis === 'tangkap') {
      const jarak = (g.lajur - 1) * this.jalur() - this.x
      if (Math.abs(jarak) > 1) { // berlari ke lajur tujuan
        this.x += Math.sign(jarak) * Math.min(Math.abs(jarak), this.jalur() * 0.5)
        naik = 8 * s
        if (!wajah) wajah = jarak < 0 ? 'lirik' : 'kanan'
      }
      if (!wajah) wajah = 'semangat'
      this.benda('a', g.t >= 0 ? g.jenisBenda : '',
        (LEBAR - BENDA) / 2 + (g.lajurBenda - 1) * this.jalur(), g.t / this.lamaJatuh() * (TANAH - KECIL * 0.8))
    } else {
      naik = this.tinggiLompat()
      if (!wajah) wajah = g.lompat >= 0 ? 'semangat' : 'kanan'
      if (g.lompat < 0) naik = (f % 2) * 4 * s // berlari di tempat
      this.benda('a', g.t >= 0 ? 'batu' : '', this.posisiBatu(), TANAH - BENDA * 0.9)
    }
    this.taruh(KECIL, Math.round(NAPAS[f % NAPAS.length] * s * 0.6), naik, 0)
    return wajah
  },

  pesanGame() {
    const g = this.g
    if (g.jenis === 'tangkap') return 'Skor ' + g.skor + ', sisa ' + (JUMLAH_TANGKAP - g.ke)
    return 'Lolos ' + g.skor + ', sisa ' + (JUMLAH_LOMPAT - g.ke)
  },

  // ---------- layar ----------

  renderRumah() {
    const pet = this.pet
    const now = Date.now()
    tick(pet, now)
    this.latar = '/common/' + langit(pet, now) + '.png'
    if (isEgg(pet)) {
      this.adaMenu = false
      this.adaTombol = false
      this.adaPilihan = false
      this.adaTangkap = false
      this.adaLompat = false
      this.judul = 'Telur Moci'
      this.xpW = 0
      this.badan = '/common/telur' + pet.ketuk + '.png'
      this.aksesori = '/common/a_bayi_polos.png'
      // telur bergoyang, makin kencang saat diketuk
      const s = BESAR / 100
      const goyang = this.aksi ? (this.umurAksi % 2 ? -9 : 9) : (this.frame % 20 < 4 ? (this.frame % 2 ? -4 : 4) : 0)
      this.benda('a', '')
      this.benda('b', '')
      this.taruh(BESAR, this.aksi && this.umurAksi < 2 ? Math.round(8 * s) : 0, 0, goyang * s)
      if (!this.tahan) this.pesan = 'Ketuk telurnya!'
      return
    }
    const m = mood(pet)
    const tahap = stage(pet)
    const bebas = !this.g && !this.pilih
    this.adaMenu = bebas
    this.adaTombol = bebas
    this.adaPilihan = this.pilih
    this.adaTangkap = !!this.g && this.g.jenis === 'tangkap'
    this.adaLompat = !!this.g && this.g.jenis === 'lompat'
    this.judul = 'Lv ' + level(pet) + ' ' + tahap.nama
    this.xpW = Math.round(XP_WIDTH * xpProgress(pet))
    const wajah = this.g ? this.gerakGame() : this.gerakRumah(m)
    this.badan = '/common/p_' + tahap.id + '_' + pet.warna + '_' + wajah + '.png'
    this.aksesori = '/common/a_' + tahap.id + '_' + pet.aksesori + '.png'
    if (this.g) this.pesan = this.pesanGame()
    else if (this.pilih) this.pesan = 'Main apa?'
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
    if (BUTUH[m] && this.frame % 6 < 3) this[BUTUH[m]] = 'loncat'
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
    const wajah = this.frame % 24 === 11 ? 'kedip' : this.frame % 48 >= 36 ? 'senang' : 'biasa'
    // yang masih terkunci tetap bisa diintip
    this.cobaBadan = '/common/p_' + tahap + '_' + warna.id + '_' + wajah + '.png'
    this.cobaAksesori = '/common/a_' + tahap + '_' + aks.id + '.png'
    this.namaAksesori = aks.nama
    this.namaWarna = warna.nama
    if (!unlocked(pet, aks)) this.kunci = aks.nama + ' terbuka di Lv ' + aks.lv
    else if (!unlocked(pet, warna)) this.kunci = warna.nama + ' terbuka di Lv ' + warna.lv
    else this.kunci = 'Dipakai'
  },

  // ---------- tombol ----------

  act(fn, gerak) {
    if (!this.pet) return
    const hasil = fn(this.pet, Date.now())
    this.pesan = hasil.pesan
    this.tahan = 20
    if (hasil.ok) {
      const besar = hasil.istimewa || hasil.menetas
      vibrator.vibrate({ mode: besar ? 'long' : 'short' })
      if (besar) this.mulaiAksi('pesta')
      else if (gerak) this.mulaiAksi(gerak)
      else this.hentikanAksi()
    }
    this.render()
    this.save()
  },

  onFeed() { this.act(feed, 'makan') },
  onBath() { this.act(bath, 'mandi') },
  onSleep() {
    const tidur = this.pet && this.pet.tidur
    this.act(toggleSleep, tidur ? 'bangun' : '')
  },

  // ketuk panggung: pecahkan telur, elus, atau lompat saat bermain
  onPanggung() {
    if (!this.pet) return
    if (this.g) {
      this.onJump()
    } else if (isEgg(this.pet)) {
      this.act(crack, 'goyang')
    } else {
      this.pilih = false
      this.act(pat, 'elus')
    }
  },

  onPlay() {
    if (!this.pet) return
    const boleh = canPlay(this.pet, Date.now())
    if (!boleh.ok) {
      this.act(() => boleh)
      return
    }
    this.hentikanAksi()
    this.pilih = true
    this.x = 0
    this.tujuan = 0
    this.render()
  },

  onCatch() { this.mulaiTangkap() },
  onHop() { this.mulaiLompat() },

  geserLajur(arah) {
    if (!this.g || this.g.jenis !== 'tangkap') return
    this.g.lajur = Math.max(0, Math.min(2, this.g.lajur + arah))
    this.render()
  },

  onKiri() { this.geserLajur(-1) },
  onKanan() { this.geserLajur(1) },

  onJump() {
    if (!this.g || this.g.jenis !== 'lompat' || this.g.lompat >= 0) return
    this.g.lompat = 0
    this.render()
  },

  buka(layar) {
    if (!this.pet || isEgg(this.pet) || this.g) return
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
    this.hentikanAksi()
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
    } else if (this.g || this.pilih) {
      this.g = null
      this.pilih = false
      this.x = 0
      this.tujuan = 0
      this.tahan = 0
      this.render()
    } else {
      this.save()
      app.terminate()
    }
  }
}
