import assert from 'node:assert/strict'
import * as P from '../tools/pet.js'
const H = 3600000, T = 1e12
let p = P.newPet(T)
P.tick(p, T + 5 * H); assert.equal(p.kenyang, 50); assert.equal(p.senang, 60); assert.equal(p.energi, 55)
P.tick(p, T + 500 * H); assert.equal(p.kenyang, 0); assert.equal(P.mood(p), 'lapar')
assert.equal(P.play(p, p.update, true).pesan, 'Terlalu capek')
assert.ok(P.feed(p, p.update).ok); assert.equal(p.kenyang, 25)
assert.ok(P.toggleSleep(p, p.update).ok); assert.equal(P.mood(p), 'tidur')
assert.equal(P.feed(p, p.update).ok, false)
// energi 0 -> penuh dalam 5 jam, lalu bangun; sisa 2 jam dihitung sebagai bangun
P.tick(p, p.update + 7 * H); assert.equal(p.tidur, false); assert.equal(p.energi, 90); assert.equal(p.kenyang, 0)
p = P.newPet(T); const u = p.kenyang; P.tick(p, T - H); assert.equal(p.kenyang, u) // jam mundur
p = P.newPet(T); assert.equal(P.toggleSleep(p, T).ok, true); p.tidur = false; p.energi = 100
assert.equal(P.toggleSleep(p, T).pesan, 'Belum ngantuk')
assert.ok(P.pat(p, T + 40000).ok); assert.equal(P.pat(p, T + 41000).ok, false)
assert.deepEqual(P.parse(JSON.stringify(p)), p)
for (const bad of ['', 'x', '{}', 'null', '{"kenyang":"1"}']) assert.equal(P.parse(bad), null)
assert.equal(P.ageDays(p, T + 49 * H), 2)
// mandi
p = P.newPet(T); p.bersih = 10; assert.equal(P.mood(p), 'kotor')
assert.ok(P.bath(p, T).ok); assert.equal(p.bersih, 100); assert.equal(P.bath(p, T).ok, false)
// mini game: menang lebih besar hadiahnya
const a = P.newPet(T), b = P.newPet(T)
P.play(a, T, true); P.play(b, T, false)
assert.equal(a.senang, 100); assert.equal(b.senang, 88); assert.equal(a.xp, 5); assert.equal(b.xp, 2)
// level dan aksesori
p = P.newPet(T); assert.equal(P.level(p), 1); assert.equal(P.accessory(p), 'polos')
p.xp = 19; p.kenyang = 10; assert.equal(P.feed(p, T).pesan, 'Naik level 2!')
p.xp = 40; assert.equal(P.accessory(p), 'bunga'); p.xp = 100; assert.equal(P.accessory(p), 'pita')
p.xp = 180; assert.equal(P.accessory(p), 'mahkota')
p.xp = 25; assert.equal(P.xpProgress(p), 0.25)
// data versi 1.0 tetap terbaca
const lama = P.newPet(T); delete lama.bersih; delete lama.xp
const baca = P.parse(JSON.stringify(lama)); assert.equal(baca.bersih, 80); assert.equal(baca.xp, 0)
console.log('semua tes logika lulus')
