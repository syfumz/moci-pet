// Logika peliharaan. Murni JavaScript, tanpa API jam, supaya bisa dites di komputer.
export const SAVE_KEY = 'moci_v1'

const HOUR = 3600000
const AWAKE = { kenyang: -6, senang: -4, energi: -5, bersih: -4 } // perubahan per jam
const SLEEP = { kenyang: -3, senang: -1, energi: 20, bersih: -1 }
const PAT_COOLDOWN = 30000
const XP_PER_LEVEL = 20

const clamp = (v) => Math.max(0, Math.min(100, v))

export function newPet(now) {
  return { kenyang: 80, senang: 80, energi: 80, bersih: 80, xp: 0, tidur: false, lahir: now, update: now, elus: 0 }
}

function apply(pet, rate, hours) {
  pet.kenyang = clamp(pet.kenyang + rate.kenyang * hours)
  pet.senang = clamp(pet.senang + rate.senang * hours)
  pet.energi = clamp(pet.energi + rate.energi * hours)
  pet.bersih = clamp(pet.bersih + rate.bersih * hours)
}

// Hitung waktu yang lewat, termasuk saat app ditutup.
export function tick(pet, now) {
  let hours = Math.max(0, now - pet.update) / HOUR
  pet.update = now
  if (pet.tidur) {
    const sampaiPenuh = (100 - pet.energi) / SLEEP.energi
    if (hours < sampaiPenuh) {
      apply(pet, SLEEP, hours)
      return pet
    }
    apply(pet, SLEEP, sampaiPenuh)
    pet.tidur = false // bangun sendiri kalau energi penuh
    hours -= sampaiPenuh
  }
  apply(pet, AWAKE, hours)
  return pet
}

export function level(pet) {
  return Math.floor(pet.xp / XP_PER_LEVEL) + 1
}

// Kemajuan menuju level berikutnya, 0 sampai 1
export function xpProgress(pet) {
  return (pet.xp % XP_PER_LEVEL) / XP_PER_LEVEL
}

// Aksesori yang terbuka sesuai level
export function accessory(pet) {
  const lv = level(pet)
  if (lv >= 10) return 'mahkota'
  if (lv >= 6) return 'pita'
  if (lv >= 3) return 'bunga'
  return 'polos'
}

// Tambah XP; kalau naik level, pesannya diganti
function reward(pet, xp, pesan) {
  const sebelum = level(pet)
  pet.xp += xp
  return { ok: true, pesan: level(pet) > sebelum ? 'Naik level ' + level(pet) + '!' : pesan }
}

export function feed(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  if (pet.kenyang >= 95) return { ok: false, pesan: 'Sudah kenyang' }
  pet.kenyang = clamp(pet.kenyang + 25)
  pet.bersih = clamp(pet.bersih - 5)
  return reward(pet, 2, 'Nyam nyam!')
}

export function bath(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  if (pet.bersih >= 95) return { ok: false, pesan: 'Masih bersih' }
  pet.bersih = 100
  return reward(pet, 2, 'Segar!')
}

// Mini game: tebak daun di kiri atau kanan. Cek dulu apakah boleh main.
export function canPlay(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  if (pet.energi < 15) return { ok: false, pesan: 'Terlalu capek' }
  if (pet.kenyang < 10) return { ok: false, pesan: 'Makan dulu ya' }
  return { ok: true, pesan: 'Daunnya di mana?' }
}

export function play(pet, now, menang) {
  const boleh = canPlay(pet, now)
  if (!boleh.ok) return boleh
  pet.senang = clamp(pet.senang + (menang ? 20 : 8))
  pet.energi = clamp(pet.energi - 10)
  pet.kenyang = clamp(pet.kenyang - 5)
  return reward(pet, menang ? 5 : 2, menang ? 'Benar! Hore!' : 'Yah, salah')
}

export function toggleSleep(pet, now) {
  tick(pet, now)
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

// Data rusak atau kosong -> null
export function parse(text) {
  if (!text) return null
  try {
    const p = JSON.parse(text)
    if (p && p.bersih === undefined) p.bersih = 80
    if (p && p.xp === undefined) p.xp = 0
    const angka = ['kenyang', 'senang', 'energi', 'bersih', 'xp', 'lahir', 'update', 'elus']
    if (!p || !angka.every((k) => typeof p[k] === 'number' && isFinite(p[k]))) return null
    p.tidur = p.tidur === true
    return p
  } catch (e) {
    return null
  }
}
