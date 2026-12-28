// Aturan permainan. Murni JavaScript: waktu selalu dikirim dari luar, supaya bisa dites.
export const SAVE_KEY = 'moci_v1'

const HOUR = 3600000
const AWAKE = { kenyang: -6, senang: -4, energi: -5, bersih: -4 } // perubahan per jam
const SLEEP = { kenyang: -3, senang: -1, energi: 20, bersih: -1 }
const PAT_COOLDOWN = 30000
const XP_PER_LEVEL = 20

export const KETUK_MENETAS = 3
export const BINTANG_MAKS = 3
const NILAI = ['Coba lagi ya', 'Lumayan!', 'Bagus!', 'Hebat!']
export const HADIAH_MISI = 10
export const TARGET_MISI = { makan: 2, main: 1, mandi: 1 }

export const AKSESORI = [
  { id: 'polos', nama: 'Tanpa', lv: 1 },
  { id: 'bunga', nama: 'Bunga', lv: 2 },
  { id: 'pita', nama: 'Pita', lv: 3 },
  { id: 'topi', nama: 'Topi', lv: 5 },
  { id: 'kacamata', nama: 'Kacamata', lv: 7 },
  { id: 'mahkota', nama: 'Mahkota', lv: 10 }
]
export const WARNA = [
  { id: 'putih', nama: 'Susu', lv: 1 },
  { id: 'sakura', nama: 'Sakura', lv: 4 },
  { id: 'matcha', nama: 'Matcha', lv: 6 }
]
export const TAHAP = [
  { id: 'bayi', nama: 'Bayi', lv: 1 },
  { id: 'anak', nama: 'Anak', lv: 4 },
  { id: 'dewasa', nama: 'Dewasa', lv: 8 }
]

export const MAKANAN = {
  apel: { kenyang: 25, senang: 0, energi: 0, bersih: -5, pesan: 'Nyam nyam!' },
  kue: { kenyang: 15, senang: 12, energi: 0, bersih: -8, pesan: 'Manis!' },
  susu: { kenyang: 10, senang: 0, energi: 15, bersih: 0, pesan: 'Segar bertenaga!' }
}
export const BONUS_HARIAN_MAKS = 5
export const KOIN_PER_BINTANG = 5
export const KOIN_MISI = 20
export const TEMA = [
  { id: 'taman', nama: 'Taman', harga: 0 },
  { id: 'pantai', nama: 'Pantai', harga: 60 },
  { id: 'salju', nama: 'Salju', harga: 100 },
  { id: 'angkasa', nama: 'Angkasa', harga: 150 }
]
// kunci: data peliharaan yang dihitung ('level' dan 'latar' dihitung khusus)
export const PRESTASI = [
  { id: 'anak', nama: 'Jadi Anak', kunci: 'level', target: 4, hadiah: 10 },
  { id: 'dewasa', nama: 'Jadi Dewasa', kunci: 'level', target: 8, hadiah: 40 },
  { id: 'rajin', nama: 'Beruntun', kunci: 'beruntun', target: 7, hadiah: 50 },
  { id: 'tangkap', nama: 'Tangkap', kunci: 'rekorTangkap', target: 8, hadiah: 20 },
  { id: 'lompat', nama: 'Lompat', kunci: 'rekorLompat', target: 6, hadiah: 30 },
  { id: 'ingat', nama: 'Ingat', kunci: 'rekorIngat', target: 5, hadiah: 30 },
  { id: 'misi', nama: 'Misi', kunci: 'misiSelesai', target: 5, hadiah: 30 },
  { id: 'latar', nama: 'Latar', kunci: 'latar', target: 4, hadiah: 50 }
]

const clamp = (v) => Math.max(0, Math.min(100, v))

export function newPet(now) {
  return {
    kenyang: 80, senang: 80, energi: 80, bersih: 80, xp: 0, tidur: false,
    lahir: now, update: now, elus: 0, ketuk: 0, warna: 'putih', aksesori: 'polos',
    hari: '', misiMakan: 0, misiMain: 0, misiMandi: 0, misiKlaim: false,
    beruntun: 0, kunjung: '', rekorTangkap: 0, rekorLompat: 0, rekorIngat: 0, hemat: false, getar: true,
    koin: 0, tema: 'taman', punya: 'taman', capai: '', misiSelesai: 0
  }
}

export function isEgg(pet) {
  return pet.ketuk < KETUK_MENETAS
}

function apply(pet, rate, hours) {
  pet.kenyang = clamp(pet.kenyang + rate.kenyang * hours)
  pet.senang = clamp(pet.senang + rate.senang * hours)
  pet.energi = clamp(pet.energi + rate.energi * hours)
  pet.bersih = clamp(pet.bersih + rate.bersih * hours)
}

// Hitung waktu yang lewat, termasuk saat app ditutup. Telur tidak berubah.
export function tick(pet, now) {
  let hours = Math.max(0, now - pet.update) / HOUR
  pet.update = now
  if (isEgg(pet)) return pet
  if (pet.tidur) {
    const sampaiPenuh = (100 - pet.energi) / SLEEP.energi
    if (hours < sampaiPenuh) {
      apply(pet, SLEEP, hours)
      return pet
    }
    apply(pet, SLEEP, sampaiPenuh)
    pet.tidur = false
    hours -= sampaiPenuh
  }
  apply(pet, AWAKE, hours)
  return pet
}

export function crack(pet, now) {
  if (!isEgg(pet)) return { ok: false, pesan: '' }
  pet.ketuk += 1
  pet.update = now
  if (isEgg(pet)) return { ok: true, pesan: pet.ketuk === 1 ? 'Krek...' : 'Sedikit lagi!' }
  pet.lahir = now
  pet.beruntun = 1
  pet.kunjung = dayKey(now)
  return { ok: true, pesan: 'Halo! Aku Moci', menetas: true }
}

export function level(pet) {
  return Math.floor(pet.xp / XP_PER_LEVEL) + 1
}

export function xpProgress(pet) {
  return (pet.xp % XP_PER_LEVEL) / XP_PER_LEVEL
}

export function stage(pet) {
  const lv = level(pet)
  return lv >= TAHAP[2].lv ? TAHAP[2] : lv >= TAHAP[1].lv ? TAHAP[1] : TAHAP[0]
}

export function unlocked(pet, item) {
  return level(pet) >= item.lv
}

// Pakai warna atau aksesori. kind: 'warna' atau 'aksesori'
export function equip(pet, kind, id) {
  const daftar = kind === 'warna' ? WARNA : AKSESORI
  const item = daftar.filter((x) => x.id === id)[0]
  if (!item || !unlocked(pet, item)) return false
  pet[kind] = id
  return true
}

export function dayKey(now) {
  const d = new Date(now)
  return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate()
}

export function resetMission(pet, now) {
  const hari = dayKey(now)
  if (pet.hari === hari) return
  pet.hari = hari
  pet.misiMakan = 0
  pet.misiMain = 0
  pet.misiMandi = 0
  pet.misiKlaim = false
}

// Tambah XP dan hitung misi harian
function reward(pet, now, xp, pesan, misi) {
  const lvLama = level(pet)
  const tahapLama = stage(pet).id
  const hasil = { ok: true, pesan }
  pet.xp += xp
  resetMission(pet, now)
  if (misi) {
    pet[misi] += 1
    const selesai = pet.misiMakan >= TARGET_MISI.makan && pet.misiMain >= TARGET_MISI.main && pet.misiMandi >= TARGET_MISI.mandi
    if (selesai && !pet.misiKlaim) {
      pet.misiKlaim = true
      pet.xp += HADIAH_MISI
      pet.koin += KOIN_MISI
      pet.misiSelesai += 1
      hasil.pesan = 'Misi selesai! +' + HADIAH_MISI + ' XP'
      hasil.istimewa = true
    }
  }
  if (stage(pet).id !== tahapLama) {
    hasil.pesan = 'Tumbuh jadi ' + stage(pet).nama + '!'
    hasil.istimewa = true
  } else if (level(pet) > lvLama) {
    hasil.pesan = 'Naik level ' + level(pet) + '!'
    hasil.istimewa = true
  }
  return hasil
}

function busy(pet, now) {
  tick(pet, now)
  if (isEgg(pet)) return { ok: false, pesan: 'Belum menetas' }
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  return null
}

export function canFeed(pet, now) {
  const tolak = busy(pet, now)
  if (tolak) return tolak
  if (pet.kenyang >= 95) return { ok: false, pesan: 'Sudah kenyang' }
  return { ok: true, pesan: '' }
}

export function feed(pet, now, jenis) {
  const boleh = canFeed(pet, now)
  if (!boleh.ok) return boleh
  const makanan = MAKANAN[jenis] || MAKANAN.apel
  const keys = ['kenyang', 'senang', 'energi', 'bersih']
  keys.forEach((k) => { pet[k] = clamp(pet[k] + makanan[k]) })
  return reward(pet, now, 2, makanan.pesan, 'misiMakan')
}

// Dipanggil saat app dibuka. Bonus XP sekali sehari, makin besar kalau rutin.
export function visit(pet, now) {
  const hari = dayKey(now)
  if (isEgg(pet) || pet.kunjung === hari) return null
  const d = new Date(now)
  const kemarin = dayKey(new Date(d.getFullYear(), d.getMonth(), d.getDate() - 1).getTime())
  pet.beruntun = pet.kunjung === kemarin ? pet.beruntun + 1 : 1
  pet.kunjung = hari
  tick(pet, now)
  const xp = Math.min(pet.beruntun, BONUS_HARIAN_MAKS)
  pet.koin += xp * 2
  return reward(pet, now, xp, 'Hari ke-' + pet.beruntun + '! +' + xp + ' XP')
}

// jenis: 'Tangkap' atau 'Lompat'. true kalau memecahkan rekor
export function rekor(pet, jenis, skor) {
  const key = 'rekor' + jenis
  if (skor <= pet[key]) return false
  pet[key] = skor
  return true
}

export function bath(pet, now) {
  const tolak = busy(pet, now)
  if (tolak) return tolak
  if (pet.bersih >= 95) return { ok: false, pesan: 'Masih bersih' }
  pet.bersih = 100
  return reward(pet, now, 2, 'Segar!', 'misiMandi')
}

export function canPlay(pet, now) {
  const tolak = busy(pet, now)
  if (tolak) return tolak
  if (pet.energi < 15) return { ok: false, pesan: 'Terlalu capek' }
  if (pet.kenyang < 10) return { ok: false, pesan: 'Makan dulu ya' }
  return { ok: true, pesan: '' }
}

// bintang: hasil permainan, 0 sampai BINTANG_MAKS
export function play(pet, now, bintang) {
  const boleh = canPlay(pet, now)
  if (!boleh.ok) return boleh
  pet.senang = clamp(pet.senang + 5 + bintang * 6)
  pet.energi = clamp(pet.energi - 10)
  pet.kenyang = clamp(pet.kenyang - 5)
  const koin = bintang * KOIN_PER_BINTANG
  pet.koin += koin
  const hasil = reward(pet, now, 1 + bintang * 2, NILAI[bintang], 'misiMain')
  hasil.koin = koin
  return hasil
}

export function toggleSleep(pet, now) {
  tick(pet, now)
  if (isEgg(pet)) return { ok: false, pesan: 'Belum menetas' }
  if (pet.tidur) {
    pet.tidur = false
    return { ok: true, pesan: 'Sudah bangun' }
  }
  if (pet.energi >= 95) return { ok: false, pesan: 'Belum ngantuk' }
  pet.tidur = true
  return { ok: true, pesan: 'Selamat tidur' }
}

export function pat(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Zzz...' }
  if (now - pet.elus < PAT_COOLDOWN) return { ok: false, pesan: 'Hehe, geli' }
  pet.elus = now
  pet.senang = clamp(pet.senang + 3)
  return { ok: true, pesan: 'Senang dielus' }
}

export function mood(pet) {
  if (pet.tidur) return 'tidur'
  if (pet.kenyang < 30) return 'lapar'
  if (pet.energi < 25) return 'ngantuk'
  if (pet.bersih < 30) return 'kotor'
  if (pet.senang < 30) return 'sedih'
  if (pet.senang >= 70 && pet.kenyang >= 50) return 'senang'
  return 'biasa'
}

export function ageDays(pet, now) {
  return Math.floor(Math.max(0, now - pet.lahir) / (24 * HOUR))
}

export function punya(pet, id) {
  return pet.punya.split(',').indexOf(id) >= 0
}

// Beli latar lalu pakai. Yang sudah punya cukup dipakai.
export function beli(pet, id) {
  const tema = TEMA.filter((x) => x.id === id)[0]
  if (!tema) return { ok: false, pesan: '' }
  if (!punya(pet, id)) {
    if (pet.koin < tema.harga) return { ok: false, pesan: 'Koin kurang' }
    pet.koin -= tema.harga
    pet.punya += ',' + id
    pet.tema = id
    return { ok: true, pesan: 'Terbeli!' }
  }
  pet.tema = id
  return { ok: true, pesan: 'Dipakai' }
}

export function kemajuan(pet, p) {
  if (p.kunci === 'level') return level(pet)
  if (p.kunci === 'latar') return TEMA.filter((t) => punya(pet, t.id)).length
  return pet[p.kunci]
}

export function tercapai(pet, id) {
  return pet.capai.split(',').indexOf(id) >= 0
}

// Catat prestasi baru dan beri koinnya. Hasil: jumlah koin yang didapat.
export function cekPrestasi(pet) {
  let koin = 0
  PRESTASI.forEach((p) => {
    if (tercapai(pet, p.id) || kemajuan(pet, p) < p.target) return
    pet.capai += (pet.capai ? ',' : '') + p.id
    koin += p.hadiah
  })
  pet.koin += koin
  return koin
}

// Data rusak atau kosong -> null. Data versi 1.x dilengkapi.
export function parse(text) {
  if (!text) return null
  try {
    const p = JSON.parse(text)
    if (!p) return null
    const wajib = ['kenyang', 'senang', 'energi', 'lahir', 'update', 'elus']
    if (!wajib.every((k) => typeof p[k] === 'number' && isFinite(p[k]))) return null
    if (p.bersih === undefined) p.bersih = 80
    if (p.xp === undefined) p.xp = 0
    const baku = newPet(p.lahir)
    if (p.ketuk === undefined) {
      p.ketuk = KETUK_MENETAS // peliharaan lama tidak kembali jadi telur
      const lv = level(p)
      p.aksesori = lv >= 10 ? 'mahkota' : lv >= 6 ? 'pita' : lv >= 3 ? 'bunga' : 'polos'
    }
    Object.keys(baku).forEach((k) => {
      if (typeof p[k] !== typeof baku[k]) p[k] = baku[k]
    })
    if (!WARNA.some((x) => x.id === p.warna)) p.warna = 'putih'
    if (!AKSESORI.some((x) => x.id === p.aksesori)) p.aksesori = 'polos'
    if (!TEMA.some((x) => x.id === p.tema) || !punya(p, p.tema)) p.tema = 'taman'
    return p
  } catch (e) {
    return null
  }
}
