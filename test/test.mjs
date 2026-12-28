import assert from 'node:assert/strict'
import * as P from '../tools/pet.js'
const H = 3600000, T = new Date(2026, 0, 10, 8).getTime()
const hatched = () => { const p = P.newPet(T); for (let i = 0; i < 3; i++) P.crack(p, T); return p }

// telur
let p = P.newPet(T)
assert.ok(P.isEgg(p)); P.tick(p, T + 100 * H); assert.equal(p.kenyang, 80)
assert.equal(P.feed(p, p.update).pesan, 'Belum menetas')
P.crack(p, p.update); P.crack(p, p.update); const lahir = P.crack(p, T + 101 * H)
assert.ok(lahir.menetas); assert.equal(P.isEgg(p), false); assert.equal(p.lahir, T + 101 * H)

// waktu
p = hatched(); P.tick(p, T + 5 * H)
assert.deepEqual([p.kenyang, p.senang, p.energi, p.bersih], [50, 60, 55, 60])
P.tick(p, T + 500 * H); assert.equal(P.mood(p), 'lapar'); assert.equal(P.canPlay(p, p.update).pesan, 'Terlalu capek')
assert.ok(P.feed(p, p.update).ok); assert.ok(P.toggleSleep(p, p.update).ok); assert.equal(P.mood(p), 'tidur')
P.tick(p, p.update + 7 * H); assert.equal(p.tidur, false); assert.equal(p.energi, 90)
p = hatched(); P.tick(p, T - H); assert.equal(p.kenyang, 80)

// mandi, elus
p = hatched(); p.bersih = 10; assert.equal(P.mood(p), 'kotor'); assert.ok(P.bath(p, T).ok); assert.equal(P.bath(p, T).ok, false)
assert.ok(P.pat(p, T + 40000).ok); assert.equal(P.pat(p, T + 41000).ok, false)

// game: makin banyak benar, makin besar hadiah
const a = hatched(), b = hatched(); a.senang = b.senang = 40
assert.equal(P.play(a, T, 3).pesan, 'Hebat!'); P.play(b, T, 0); assert.equal(a.senang, 63); assert.equal(b.senang, 45); assert.equal(a.xp, 7); assert.equal(b.xp, 1)

// level dan tahap
p = hatched(); assert.equal(P.stage(p).id, 'bayi')
p.xp = 59; p.kenyang = 10; assert.equal(P.feed(p, T).pesan, 'Tumbuh jadi Anak!')
p.xp = 140; assert.equal(P.stage(p).id, 'dewasa')

// lemari
p = hatched(); assert.equal(P.equip(p, 'aksesori', 'mahkota'), false); assert.equal(P.equip(p, 'warna', 'sakura'), false)
p.xp = 200; assert.ok(P.equip(p, 'aksesori', 'mahkota')); assert.ok(P.equip(p, 'warna', 'matcha')); assert.equal(P.equip(p, 'warna', 'x'), false)

// misi harian: sekali per hari
p = hatched(); p.kenyang = 10; p.bersih = 10
P.feed(p, T); P.feed(p, T); P.bath(p, T); const xp = p.xp
assert.equal(P.play(p, T, 0).pesan, 'Misi selesai! +10 XP'); assert.equal(p.xp, xp + 1 + 10)
P.play(p, T, 0); assert.equal(p.xp, xp + 1 + 10 + 1)
P.resetMission(p, T + 24 * H); assert.equal(p.misiMakan, 0); assert.equal(p.misiKlaim, false)

// simpan dan data lama
assert.deepEqual(P.parse(JSON.stringify(p)), p)
for (const bad of ['', 'x', '{}', 'null', '{"kenyang":"1"}']) assert.equal(P.parse(bad), null)
const lama = { kenyang: 50, senang: 50, energi: 50, tidur: false, lahir: T, update: T, elus: 0, xp: 130, bersih: 40 }
const m = P.parse(JSON.stringify(lama))
assert.equal(P.isEgg(m), false); assert.equal(m.aksesori, 'pita'); assert.equal(m.warna, 'putih'); assert.equal(m.xp, 130)
// jenis makanan
p = hatched(); p.kenyang = 40; p.senang = 40; p.energi = 40
assert.ok(P.feed(p, T, 'kue').ok); assert.deepEqual([p.kenyang, p.senang, p.energi], [55, 52, 40])
assert.ok(P.feed(p, T, 'susu').ok); assert.deepEqual([p.kenyang, p.energi], [65, 55])
assert.ok(P.feed(p, T, 'apel').ok); assert.equal(p.kenyang, 90); assert.equal(p.misiMakan, 3)
p.kenyang = 95; assert.equal(P.canFeed(p, T).pesan, 'Sudah kenyang'); assert.equal(P.feed(p, T, 'kue').ok, false)

// bonus harian: sekali sehari, bertambah kalau beruntun, kembali ke 1 kalau bolong
assert.equal(P.visit(P.newPet(T), T), null)
p = hatched(); assert.equal(p.beruntun, 1); assert.equal(P.visit(p, T + H), null)
assert.equal(P.visit(p, T + 24 * H).pesan, 'Hari ke-2! +2 XP'); assert.equal(P.visit(p, T + 25 * H), null)
for (let h = 2; h <= 6; h++) P.visit(p, T + h * 24 * H)
assert.equal(p.beruntun, 7); assert.equal(p.xp, 2 + 3 + 4 + 5 + 5 + 5)
assert.equal(P.visit(p, T + 9 * 24 * H).pesan, 'Hari ke-1! +1 XP'); assert.equal(p.beruntun, 1)

// rekor
p = hatched(); assert.ok(P.rekor(p, 'Tangkap', 5)); assert.equal(P.rekor(p, 'Tangkap', 5), false)
assert.ok(P.rekor(p, 'Lompat', 1)); assert.deepEqual([p.rekorTangkap, p.rekorLompat], [5, 1])

// data versi 2.1 dilengkapi dengan bawaan
const v21 = hatched(); for (const k of ['beruntun', 'kunjung', 'rekorTangkap', 'rekorLompat', 'hemat', 'getar']) delete v21[k]
const v22 = P.parse(JSON.stringify(v21))
assert.deepEqual([v22.beruntun, v22.kunjung, v22.rekorTangkap, v22.hemat, v22.getar], [0, '', 0, false, true])
// koin dan toko latar
p = hatched(); assert.equal(p.koin, 0); assert.equal(P.play(p, T, 3).koin, 15); assert.equal(p.koin, 15)
assert.equal(P.beli(p, 'pantai').pesan, 'Koin kurang'); assert.equal(p.tema, 'taman')
p.koin = 70; assert.equal(P.beli(p, 'pantai').pesan, 'Terbeli!'); assert.deepEqual([p.koin, p.tema], [10, 'pantai'])
assert.equal(P.beli(p, 'taman').pesan, 'Dipakai'); assert.equal(P.beli(p, 'pantai').pesan, 'Dipakai'); assert.equal(p.koin, 10)
assert.equal(P.beli(p, 'x').ok, false); assert.ok(P.punya(p, 'pantai')); assert.equal(P.punya(p, 'salju'), false)
assert.equal(P.parse(JSON.stringify({ ...p, tema: 'salju' })).tema, 'taman') // belum dibeli

// misi memberi koin
p = hatched(); p.kenyang = 10; p.bersih = 10; P.feed(p, T); P.feed(p, T); P.bath(p, T); P.play(p, T, 0)
assert.deepEqual([p.koin, p.misiSelesai], [20, 1])

// prestasi: hadiah hanya sekali
p = hatched(); assert.equal(P.cekPrestasi(p), 0)
p.xp = 60; p.rekorTangkap = 8; assert.equal(P.cekPrestasi(p), 30); assert.equal(P.cekPrestasi(p), 0); assert.equal(p.koin, 30)
assert.ok(P.tercapai(p, 'anak')); assert.equal(P.tercapai(p, 'dewasa'), false)
p.punya = 'taman,pantai,salju,angkasa'; assert.equal(P.cekPrestasi(p), 50)
console.log('semua tes logika lulus')
