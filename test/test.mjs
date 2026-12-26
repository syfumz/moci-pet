import assert from 'node:assert/strict'
import * as P from '../tools/pet.js'
const H = 3600000, T = 1e12
let p = P.newPet(T)
P.tick(p, T + 5 * H); assert.equal(p.kenyang, 50); assert.equal(p.senang, 60); assert.equal(p.energi, 55)
P.tick(p, T + 500 * H); assert.equal(p.kenyang, 0); assert.equal(P.mood(p), 'lapar')
assert.equal(P.play(p, p.update).pesan, 'Terlalu capek')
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
console.log('semua tes logika lulus')
