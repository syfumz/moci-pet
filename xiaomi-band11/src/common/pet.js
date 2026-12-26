// Logika peliharaan. Murni JavaScript, tanpa API jam, supaya bisa dites di komputer.
export const SAVE_KEY = 'moci_v1'

const HOUR = 3600000
const AWAKE = { kenyang: -6, senang: -4, energi: -5 } // perubahan per jam
const SLEEP = { kenyang: -3, senang: -1, energi: 20 }
const PAT_COOLDOWN = 30000

const clamp = (v) => Math.max(0, Math.min(100, v))

export function newPet(now) {
  return { kenyang: 80, senang: 80, energi: 80, tidur: false, lahir: now, update: now, elus: 0 }
}

function apply(pet, rate, hours) {
  pet.kenyang = clamp(pet.kenyang + rate.kenyang * hours)
  pet.senang = clamp(pet.senang + rate.senang * hours)
  pet.energi = clamp(pet.energi + rate.energi * hours)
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

export function feed(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  if (pet.kenyang >= 95) return { ok: false, pesan: 'Sudah kenyang' }
  pet.kenyang = clamp(pet.kenyang + 25)
  return { ok: true, pesan: 'Nyam nyam!' }
}

export function play(pet, now) {
  tick(pet, now)
  if (pet.tidur) return { ok: false, pesan: 'Sst, lagi tidur' }
  if (pet.energi < 15) return { ok: false, pesan: 'Terlalu capek' }
  if (pet.kenyang < 10) return { ok: false, pesan: 'Makan dulu ya' }
  pet.senang = clamp(pet.senang + 20)
  pet.energi = clamp(pet.energi - 10)
  pet.kenyang = clamp(pet.kenyang - 5)
  return { ok: true, pesan: 'Hore, seru!' }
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
    const angka = ['kenyang', 'senang', 'energi', 'lahir', 'update', 'elus']
    if (!p || !angka.every((k) => typeof p[k] === 'number' && isFinite(p[k]))) return null
    p.tidur = p.tidur === true
    return p
  } catch (e) {
    return null
  }
}
