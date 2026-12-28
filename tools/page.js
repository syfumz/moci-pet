import storage from '@system.storage'
import vibrator from '@system.vibrator'
import app from '@system.app'
import {
  SAVE_KEY, BINTANG_MAKS, HADIAH_MISI, TARGET_MISI, AKSESORI, WARNA, newPet, isEgg, tick, crack, canFeed, feed, bath,
  canPlay, play, toggleSleep, pat, mood, ageDays, level, xpProgress, stage, unlocked, equip, resetMission, parse,
  visit, rekor, TEMA, PRESTASI, beli, punya, kemajuan, tercapai, cekPrestasi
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
const DETIK = 150 // lama satu frame saat ada gerakan, milidetik
const JEDA_SANTAI = 3000 // saat diam, satu gerakan kecil tiap sekian
const ISTIRAHAT = 20000 // tanpa sentuhan selama ini: animasi berhenti
const ISTIRAHAT_HEMAT = 8000
const CEK_ISTIRAHAT = 60000 // saat istirahat, kondisi dicek semenit sekali
const PESAN = 3000 // lama pesan tampil
const NAPAS = [0, 1, 2, 3, 3, 2, 1, 0, -1, -1, -1, 0]
const LOMPATAN = [0.35, 0.62, 0.8, 0.86, 0.8, 0.62, 0.35]
const JUMLAH_TANGKAP = 8
const JUMLAH_LOMPAT = 6
const JUMLAH_INGAT = 5 // ronde
const LANGKAH_INGAT = 6 // frame per arah yang diperlihatkan
const BATAS_JAWAB = 20000 // tidak dijawab selama ini: permainan selesai
const KATA = {
  biasa: 'Halo!', senang: 'Aku senang!', lapar: 'Aku lapar...',
  ngantuk: 'Ngantuk...', sedih: 'Ajak aku main', tidur: 'Zzz...', kotor: 'Mandiin aku'
}
const BUTUH = { lapar: 'hopMakan', kotor: 'hopMandi', ngantuk: 'hopTidur', sedih: 'hopMain' }
// gerakan kecil saat diam, bergantian. Angka = jumlah frame
const GAYA = ['kedip', 'lirik', 'kedip', 'jalan', 'kedip', 'loncat']
const LAMA_GAYA = { kedip: 1, lirik: 6, jalan: 8, loncat: 7, goyang: 4 }
const LAMA_AKSI = { makan: 20, mandi: 20, elus: 12, pesta: 18, menang: 16, kalah: 12, bangun: 8, goyang: 6 }

function langit(pet, now) {
  const jam = new Date(now).getHours()
  if (pet.tidur || jam >= 19 || jam < 6) return 'malam'
  return jam >= 16 ? 'sore' : 'siang'
}

function namaLatar(tema, waktu) {
  if (tema === 'angkasa') return tema
  return tema === 'taman' ? waktu : tema + '_' + waktu
}

function acak(n) {
  return Math.floor(Math.random() * n)
}

export default {
  private: {
    rumah: true, diMisi: false, diLemari: false, diAtur: false, diToko: false, diPrestasi: false,
    adaMenu: false, adaTombol: false, adaPilihan: false, adaArah: false, adaLompat: false, adaMakanan: false,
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
    infoAtas: '', infoBawah: '', infoBeruntun: '', infoTangkap: '', infoLompat: '', infoUmur: '',
    teksHemat: '', teksGetar: '', infoKoin: '',
    tokoJudul: '', tokoLatar: '/common/siang.png', tokoNama: '', tokoInfo: '', tokoTombol: '',
    p0: '', p1: '', p2: '', p3: '', p4: '', p5: '', p6: '', p7: '',
    c0: '', c1: '', c2: '', c3: '', c4: '', c5: '', c6: '', c7: '', prestasiJudul: '',
    cobaBadan: '/common/telur0.png', cobaAksesori: '/common/a_bayi_polos.png',
    namaAksesori: '', namaWarna: '', kunci: ''
  },

  onShow() {
    this.frame = 0
    this.tahan = 0 // sisa waktu tampil pesan, milidetik
    this.diam = 0 // lama tidak disentuh, milidetik
    this.layar = 'rumah'
    this.x = 0
    this.hentikanAksi()
    this.gaya = ''
    this.langkah = 0
    this.urut = 0
    this.pilih = ''
    this.santapan = 'apel'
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
    const bonus = visit(this.pet, Date.now())
    const koin = isEgg(this.pet) ? 0 : cekPrestasi(this.pet)
    if (bonus || koin) {
      this.pesan = koin ? 'Prestasi! +' + koin + ' koin' : bonus.pesan
      this.tahan = PESAN
      if (bonus && bonus.istimewa) this.mulaiAksi('pesta')
      this.save()
    }
    this.render()
    this.jadwalkan()
  },

  stop() {
    if (this.timer) clearTimeout(this.timer)
    this.timer = null
  },

  // ---------- jadwal: cepat hanya saat ada yang bergerak ----------

  istirahat() {
    return this.diam >= (this.pet.hemat ? ISTIRAHAT_HEMAT : ISTIRAHAT)
  },

  jeda() {
    if (this.menungguJawaban()) return 1000 // tidak ada yang bergerak
    if (this.g || this.aksi || this.gaya) return DETIK
    let lama = CEK_ISTIRAHAT
    if (!this.istirahat()) {
      const batas = this.pet.hemat ? ISTIRAHAT_HEMAT : ISTIRAHAT
      lama = this.pet.hemat ? batas - this.diam : JEDA_SANTAI
    }
    return this.tahan > 0 ? Math.min(lama, this.tahan) : lama
  },

  jadwalkan() {
    if (!this.visible || !this.pet) return
    const jeda = this.jeda()
    // jangan menunda frame yang sedang menunggu, supaya ketukan cepat tidak menghentikan game
    if (this.timer && jeda === DETIK && this.jedaAktif === DETIK) return
    this.stop()
    this.jedaAktif = jeda
    this.timer = setTimeout(() => this.animate(jeda), jeda)
  },

  // dipanggil setiap ada sentuhan
  segarkan() {
    this.diam = 0
    this.gaya = ''
    this.render()
    this.jadwalkan()
  },

  hentikanAksi() {
    this.aksi = ''
    this.umurAksi = 0
  },

  mulaiAksi(nama) {
    this.aksi = nama
    this.umurAksi = 0
  },

  animate(lewat) {
    this.timer = null
    this.tahan = Math.max(0, this.tahan - lewat)
    if (this.g) {
      this.frame += 1
      this.diam = 0
      this.jalankanGame(lewat)
    } else if (this.aksi) {
      this.frame += 1
      this.umurAksi += 1
      if (this.umurAksi >= LAMA_AKSI[this.aksi]) this.hentikanAksi()
    } else if (this.gaya) {
      this.frame += 1
      this.diam += lewat
      this.langkah += 1
      if (this.langkah >= LAMA_GAYA[this.gaya]) this.gaya = ''
    } else {
      this.diam += lewat
      if (lewat >= JEDA_SANTAI && !this.istirahat() && !this.pet.hemat) this.mulaiGaya()
    }
    this.render()
    this.jadwalkan()
  },

  mulaiGaya() {
    this.langkah = 0
    if (this.layar === 'lemari' || this.layar === 'toko') {
      this.gaya = 'kedip'
    } else if (this.layar !== 'rumah') {
      this.gaya = ''
    } else if (isEgg(this.pet)) {
      this.gaya = 'goyang'
    } else if (!this.pilih && !this.pet.tidur) {
      this.gaya = GAYA[this.urut % GAYA.length]
      this.urut += 1
    }
  },

  render() {
    if (!this.pet) return
    this.rumah = this.layar === 'rumah'
    this.diMisi = this.layar === 'misi'
    this.diLemari = this.layar === 'lemari'
    this.diAtur = this.layar === 'atur'
    this.diToko = this.layar === 'toko'
    this.diPrestasi = this.layar === 'prestasi'
    if (this.layar === 'misi') this.renderMisi()
    else if (this.layar === 'lemari') this.renderLemari()
    else if (this.layar === 'atur') this.renderAtur()
    else if (this.layar === 'toko') this.renderToko()
    else if (this.layar === 'prestasi') this.renderPrestasi()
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
    const s = BESAR / 100
    const t = this.umurAksi
    let lebih = 0
    let naik = 0
    let geser = 0
    let wajah = m === 'senang' ? 'biasa' : m
    let makanan = 0 // 1: jatuh, 2: dikunyah
    this.benda('a', '')
    this.benda('b', '')

    if (this.aksi === 'makan') {
      if (t < 6) {
        wajah = 'semangat'
        makanan = 1
      } else {
        wajah = t % 4 < 2 ? 'makan1' : 'makan2'
        lebih = (t % 4 < 2 ? 5 : -2) * s
        makanan = 2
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
      lebih = (t < 3 ? 12 : t < 6 ? -6 : 0) * s
      this.benda('a', 'hati', LEBAR * 0.76, TINGGI * 0.55 - t * 7 * s)
      if (t > 3) this.benda('b', 'hati', LEBAR * 0.1, TINGGI * 0.55 - (t - 3) * 7 * s)
    } else if (this.aksi === 'pesta' || this.aksi === 'menang') {
      const k = t % 9
      wajah = k < 7 ? 'semangat' : 'senang'
      naik = (LOMPATAN[k] || 0) * BESAR * 0.18
      lebih = (k >= 7 ? 9 : -3) * s
      this.benda('a', 'bintang', LEBAR * 0.08, TINGGI * 0.45 - k * 6 * s)
      this.benda('b', 'bintang', LEBAR * 0.78, TINGGI * 0.2 + k * 4 * s)
    } else if (this.aksi === 'kalah') {
      wajah = 'pusing'
      geser = (t % 4 < 2 ? -3 : 3) * s
    } else if (this.aksi === 'bangun') {
      wajah = t < 5 ? 'ngantuk' : 'semangat'
      lebih = (t < 5 ? -12 : 4) * s
    } else if (this.gaya === 'kedip') {
      if (m === 'biasa' || m === 'senang') wajah = 'kedip'
    } else if (this.gaya === 'lirik') {
      if (m === 'biasa' || m === 'senang') wajah = this.langkah < 3 ? 'lirik' : 'kanan'
    } else if (this.gaya === 'jalan') {
      if (m === 'biasa' || m === 'senang') {
        const batas = Math.min((LEBAR - BESAR) / 2, BESAR * 0.3)
        const arah = this.x > 0 ? -1 : 1
        if (this.langkah === 0) this.tujuan = arah * batas
        const jarak = this.tujuan - this.x
        this.x += Math.sign(jarak) * Math.min(Math.abs(jarak), batas / 4)
        wajah = jarak < 0 ? 'lirik' : 'kanan'
        naik = (this.langkah % 2) * 6 * s
      }
    } else if (this.gaya === 'loncat') {
      if (m === 'senang') {
        wajah = 'senang'
        naik = (LOMPATAN[this.langkah] || 0) * BESAR * 0.1
      }
    }
    this.taruh(BESAR, Math.round(lebih), naik, geser)
    if (makanan) { // jatuh dari atas, lalu dipegang di depan mulut
      const pegang = this.py + this.ph * 0.86 - BENDA / 2
      this.benda('a', this.santapan, this.px + (this.pw - BENDA) / 2, makanan === 1 ? pegang * t / 5 : pegang)
    }
    return wajah
  },

  // ---------- mini game ----------

  jalur() {
    return Math.floor((LEBAR - KECIL) / 2)
  },

  siapkanGame() {
    this.pilih = ''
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
    this.segarkan()
  },

  mulaiLompat() {
    this.siapkanGame()
    this.g = { jenis: 'lompat', ke: 0, skor: 0, t: -4, lompat: -1, kena: false, reaksi: '', sisaReaksi: 0 }
    this.x = -Math.round(this.jalur() * 0.55)
    this.segarkan()
  },

  mulaiIngat() {
    this.siapkanGame()
    this.g = {
      jenis: 'ingat', skor: 0, urutan: [this.arahAcak(), this.arahAcak(), this.arahAcak()],
      fase: 'lihat', t: -5, i: 0, tekan: 0, menunggu: 0, reaksi: '', sisaReaksi: 0
    }
    this.segarkan()
  },

  arahAcak() {
    return acak(2) ? 1 : -1
  },

  menungguJawaban() {
    const g = this.g
    return !!g && g.jenis === 'ingat' && g.fase === 'jawab' && !g.sisaReaksi
  },

  jalankanIngat(lewat) {
    const g = this.g
    if (g.fase === 'lihat') {
      if (g.t >= g.urutan.length * LANGKAH_INGAT) {
        g.fase = 'jawab'
        g.i = 0
        g.menunggu = 0
      }
    } else if (g.fase === 'jawab') {
      g.menunggu += lewat
      if (g.menunggu >= BATAS_JAWAB) this.selesai(Math.floor(3 * g.skor / JUMLAH_INGAT))
    } else if (g.t >= 6) {
      this.selesai(Math.floor(3 * g.skor / JUMLAH_INGAT))
    }
  },

  jawab(arah) {
    const g = this.g
    if (g.fase !== 'jawab') return
    g.tekan = arah
    g.menunggu = 0
    if (arah !== g.urutan[g.i]) {
      this.reaksi('pusing')
      g.fase = 'usai'
      g.t = 0
    } else {
      g.i += 1
      if (g.i < g.urutan.length) {
        this.reaksi('senang')
      } else {
        g.skor += 1
        this.reaksi('cinta')
        if (g.skor >= JUMLAH_INGAT) {
          g.fase = 'usai'
          g.t = 0
        } else {
          g.urutan.push(this.arahAcak())
          g.fase = 'lihat'
          g.t = -7
        }
      }
    }
    this.segarkan()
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
    this.bergetar(wajah === 'pusing' ? 'long' : 'short')
  },

  jalankanGame(lewat) {
    const g = this.g
    g.t += 1
    if (g.sisaReaksi > 0) g.sisaReaksi -= 1
    if (g.jenis === 'tangkap') this.jalankanTangkap()
    else if (g.jenis === 'lompat') this.jalankanLompat()
    else this.jalankanIngat(lewat)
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
    const jenis = { tangkap: 'Tangkap', lompat: 'Lompat', ingat: 'Ingat' }[this.g.jenis]
    const skor = this.g.skor
    this.g = null
    this.x = 0
    const n = Math.max(0, Math.min(BINTANG_MAKS, bintang))
    const baru = rekor(this.pet, jenis, skor)
    const hasil = this.act((pet, now) => play(pet, now, n), n >= 2 ? 'menang' : n === 1 ? '' : 'kalah')
    if (hasil.ok && !hasil.istimewa && !hasil.prestasi) {
      this.pesan = (baru ? 'Rekor ' + skor + '!' : hasil.pesan) + (hasil.koin ? ' +' + hasil.koin + ' koin' : '')
      this.render()
    }
  },

  gerakGame() {
    const g = this.g
    const f = this.frame
    const s = BESAR / 100
    let wajah = g.sisaReaksi ? g.reaksi : ''
    let naik = 0
    this.benda('b', '')
    if (g.jenis === 'ingat') {
      let arah = 0
      if (g.fase === 'lihat') {
        this.benda('a', '')
        if (g.t >= 0 && g.t % LANGKAH_INGAT < 4) {
          arah = g.urutan[Math.floor(g.t / LANGKAH_INGAT)] || 0
          if (arah) this.benda('a', arah < 0 ? 'kiri' : 'kanan', (LEBAR - BENDA) / 2, TINGGI * 0.12)
        }
        if (!wajah || arah) wajah = arah < 0 ? 'lirik' : arah > 0 ? 'kanan' : 'biasa'
      } else {
        this.benda('a', '')
        if (g.sisaReaksi) arah = g.tekan
        if (!wajah) wajah = 'semangat'
      }
      this.x = arah * this.jalur() * 0.8
      naik = arah ? 10 * s : 0
    } else if (g.jenis === 'tangkap') {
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
    const napas = g.jenis === 'ingat' ? 0 : NAPAS[f % NAPAS.length] * s * 0.6
    this.taruh(KECIL, Math.round(napas), naik, 0)
    return wajah
  },

  pesanGame() {
    const g = this.g
    if (g.jenis === 'ingat') {
      if (g.fase === 'lihat') return 'Perhatikan!'
      if (g.fase === 'jawab') return 'Ulangi ' + g.i + '/' + g.urutan.length
      return g.skor >= JUMLAH_INGAT ? 'Ingatan hebat!' : 'Ups, salah!'
    }
    if (g.jenis === 'tangkap') return 'Skor ' + g.skor + ', sisa ' + (JUMLAH_TANGKAP - g.ke)
    return 'Lolos ' + g.skor + ', sisa ' + (JUMLAH_LOMPAT - g.ke)
  },

  // ---------- layar ----------

  renderRumah() {
    const pet = this.pet
    const now = Date.now()
    tick(pet, now)
    this.latar = '/common/' + (pet.hemat ? 'hemat' : namaLatar(pet.tema, langit(pet, now))) + '.png'
    if (isEgg(pet)) {
      this.adaMenu = false
      this.adaTombol = false
      this.adaPilihan = false
      this.adaArah = false
      this.adaLompat = false
      this.adaMakanan = false
      this.judul = 'Telur Moci'
      this.xpW = 0
      this.badan = '/common/telur' + pet.ketuk + '.png'
      this.aksesori = '/common/a_bayi_polos.png'
      // telur bergoyang, makin kencang saat diketuk
      const s = BESAR / 100
      const goyang = this.aksi ? (this.umurAksi % 2 ? -9 : 9) : this.gaya === 'goyang' ? (this.langkah % 2 ? -4 : 4) : 0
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
    this.adaPilihan = this.pilih === 'main'
    this.adaMakanan = this.pilih === 'makan'
    this.adaArah = !!this.g && this.g.jenis !== 'lompat'
    this.adaLompat = !!this.g && this.g.jenis === 'lompat'
    this.judul = 'Lv ' + level(pet) + ' ' + tahap.nama
    this.xpW = Math.round(XP_WIDTH * xpProgress(pet))
    const wajah = this.g ? this.gerakGame() : this.gerakRumah(m)
    this.badan = '/common/p_' + tahap.id + '_' + pet.warna + '_' + wajah + '.png'
    this.aksesori = '/common/a_' + tahap.id + '_' + pet.aksesori + '.png'
    if (this.g) this.pesan = this.pesanGame()
    else if (this.pilih) this.pesan = this.pilih === 'main' ? 'Main apa?' : 'Makan apa?'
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
    if (BUTUH[m] && this.gaya && this.langkah % 4 < 2) this[BUTUH[m]] = 'loncat'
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
    const n = (v) => Math.round(v)
    this.infoAtas = 'Kenyang ' + n(pet.kenyang) + '  Senang ' + n(pet.senang)
    this.infoBawah = 'Energi ' + n(pet.energi) + '  Bersih ' + n(pet.bersih)
    this.infoBeruntun = 'Beruntun ' + pet.beruntun + ' hari'
    this.infoKoin = 'Koin ' + pet.koin
    this.infoUmur = 'Umur ' + ageDays(pet, now) + ' hari'
  },

  renderAtur() {
    this.teksHemat = 'Hemat: ' + (this.pet.hemat ? 'Aktif' : 'Mati')
    this.teksGetar = 'Getar: ' + (this.pet.getar ? 'Aktif' : 'Mati')
  },

  renderToko() {
    const pet = this.pet
    const tema = TEMA[this.iTema]
    const milik = punya(pet, tema.id)
    this.tokoJudul = 'Toko: ' + pet.koin + ' koin'
    this.tokoLatar = '/common/' + namaLatar(tema.id, langit(pet, Date.now())) + '.png'
    this.tokoNama = tema.nama
    this.tokoInfo = this.tahan ? this.pesan : milik ? 'Sudah punya' : 'Harga ' + tema.harga + ' koin'
    this.tokoTombol = pet.tema === tema.id ? 'Dipakai' : milik ? 'Pakai' : 'Beli'
    const tahap = stage(pet).id
    this.cobaBadan = '/common/p_' + tahap + '_' + pet.warna + '_' + (this.gaya === 'kedip' ? 'kedip' : 'biasa') + '.png'
    this.cobaAksesori = '/common/a_' + tahap + '_' + pet.aksesori + '.png'
  },

  renderPrestasi() {
    const pet = this.pet
    let jumlah = 0
    for (let i = 0; i < PRESTASI.length; i++) {
      const p = PRESTASI[i]
      const dapat = tercapai(pet, p.id)
      if (dapat) jumlah += 1
      this['p' + i] = dapat ? p.nama + ' selesai' : p.nama + ' ' + Math.min(kemajuan(pet, p), p.target) + '/' + p.target + '  +' + p.hadiah
      this['c' + i] = dapat ? 'emas' : 'redup'
    }
    this.prestasiJudul = 'Prestasi ' + jumlah + '/' + PRESTASI.length
  },

  renderLemari() {
    const pet = this.pet
    const tahap = stage(pet).id
    const aks = AKSESORI[this.iAks]
    const warna = WARNA[this.iWarna]
    const wajah = this.gaya === 'kedip' ? 'kedip' : 'biasa'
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

  bergetar(mode) {
    if (this.pet.getar) vibrator.vibrate({ mode })
  },

  act(fn, gerak) {
    if (!this.pet) return
    const hasil = fn(this.pet, Date.now())
    if (hasil.ok) {
      const koin = isEgg(this.pet) ? 0 : cekPrestasi(this.pet)
      if (koin && !hasil.istimewa && !hasil.menetas) {
        hasil.pesan = 'Prestasi! +' + koin + ' koin'
        hasil.prestasi = true
      }
    }
    this.pesan = hasil.pesan
    this.tahan = PESAN
    if (hasil.ok) {
      const besar = hasil.istimewa || hasil.menetas || hasil.prestasi
      this.bergetar(besar ? 'long' : 'short')
      if (besar) this.mulaiAksi('pesta')
      else if (gerak) this.mulaiAksi(gerak)
      else this.hentikanAksi()
    }
    this.segarkan()
    this.save()
    return hasil
  },

  pilihan(jenis, boleh) {
    if (!boleh.ok) {
      this.act(() => boleh)
      return
    }
    this.hentikanAksi()
    this.pilih = jenis
    this.tahan = 0
    this.x = 0
    this.segarkan()
  },

  onFeed() {
    if (this.pet) this.pilihan('makan', canFeed(this.pet, Date.now()))
  },

  santap(jenis) {
    this.pilih = ''
    this.santapan = jenis
    this.act((pet, now) => feed(pet, now, jenis), 'makan')
  },

  onApel() { this.santap('apel') },
  onKue() { this.santap('kue') },
  onSusu() { this.santap('susu') },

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
      this.pilih = ''
      this.act(pat, 'elus')
    }
  },

  onPlay() {
    if (this.pet) this.pilihan('main', canPlay(this.pet, Date.now()))
  },

  onCatch() { this.mulaiTangkap() },
  onHop() { this.mulaiLompat() },
  onRecall() { this.mulaiIngat() },

  geserLajur(arah) {
    if (this.g && this.g.jenis === 'ingat') {
      this.jawab(arah)
      return
    }
    if (!this.g || this.g.jenis !== 'tangkap') return
    this.g.lajur = Math.max(0, Math.min(2, this.g.lajur + arah))
    this.segarkan()
  },

  onKiri() { this.geserLajur(-1) },
  onKanan() { this.geserLajur(1) },

  onJump() {
    if (!this.g || this.g.jenis !== 'lompat' || this.g.lompat >= 0) return
    this.g.lompat = 0
    this.segarkan()
  },

  buka(layar) {
    if (!this.pet || isEgg(this.pet) || this.g) return
    this.layar = layar
    this.segarkan()
  },

  onMisi() { this.buka('misi') },
  onAtur() { this.buka('atur') },
  onPrestasi() { this.buka('prestasi') },

  onToko() {
    if (!this.pet) return
    this.iTema = TEMA.map((x) => x.id).indexOf(this.pet.tema)
    this.tahan = 0
    this.buka('toko')
  },

  geserTema(arah) {
    this.iTema = (this.iTema + arah + TEMA.length) % TEMA.length
    this.tahan = 0
    this.segarkan()
  },

  onTemaKiri() { this.geserTema(-1) },
  onTemaKanan() { this.geserTema(1) },

  onBeli() {
    const id = TEMA[this.iTema].id
    if (this.pet.tema === id) return
    this.act((pet) => beli(pet, id))
  },

  onLemari() {
    if (!this.pet) return
    this.iAks = AKSESORI.map((x) => x.id).indexOf(this.pet.aksesori)
    this.iWarna = WARNA.map((x) => x.id).indexOf(this.pet.warna)
    this.buka('lemari')
  },

  onBack() {
    const asal = { atur: 'misi', prestasi: 'misi', toko: 'lemari' }
    this.layar = asal[this.layar] || 'rumah'
    this.tahan = 0
    this.hentikanAksi()
    this.segarkan()
    this.save()
  },

  ubah(kunci) {
    this.pet[kunci] = !this.pet[kunci]
    this.bergetar('short')
    this.segarkan()
    this.save()
  },

  onHemat() { this.ubah('hemat') },
  onGetar() { this.ubah('getar') },

  geser(jenis, arah) {
    const daftar = jenis === 'warna' ? WARNA : AKSESORI
    const kunci = jenis === 'warna' ? 'iWarna' : 'iAks'
    this[kunci] = (this[kunci] + arah + daftar.length) % daftar.length
    if (equip(this.pet, jenis, daftar[this[kunci]].id)) this.save()
    this.segarkan()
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
      this.pilih = ''
      this.x = 0
      this.tahan = 0
      this.segarkan()
    } else {
      this.save()
      app.terminate()
    }
  }
}
