# Moci: Peliharaan Virtual di Pergelangan Tangan

[![Build RPK](https://github.com/syfumz/moci-pet/actions/workflows/build.yml/badge.svg)](https://github.com/syfumz/moci-pet/actions/workflows/build.yml)

**Moci** adalah game peliharaan virtual untuk **Redmi Watch 6** dan **Xiaomi Band 11**. Kamu merawat mochi kecil berdaun dua: memberinya makan, memandikannya, mengajaknya bermain, dan menidurkannya. Makin rajin dirawat, levelnya naik dan dia mendapat bunga, pita, sampai mahkota.

- Berjalan sepenuhnya di perangkat: tanpa internet, tanpa akun, tanpa pengumpulan data
- Cukup dijenguk 2 sampai 3 kali sehari
- Berupa *quick app* Xiaomi Vela (`.rpk`), **bukan APK Android**

**Daftar isi:** [Fitur](#fitur) · [Perangkat](#perangkat-yang-didukung) · [Install](#cara-install) · [Cara bermain](#cara-bermain) · [Tanya jawab](#tanya-jawab) · [Riwayat versi](#riwayat-versi) · [Developer](#untuk-developer)

![Pratinjau tampilan Moci](docs/preview.png)

> Baris atas Redmi Watch 6, baris bawah Band 11. Gambar ini dirender di browser dari kode aplikasi, bukan foto perangkat atau emulator.

## Status

Versi **1.2.0**

- Logika permainan punya tes otomatis.
- File `.rpk` berhasil di-build otomatis lewat GitHub Actions.
- **Belum dicoba di jam atau band asli.** Kalau kamu mencobanya, laporkan hasilnya lewat *issue*.

## Fitur

| Fitur | Penjelasan |
|---|---|
| Beri makan | Menambah rasa kenyang, dengan animasi makan |
| Mandi | Membersihkan Moci, dengan animasi gelembung |
| Mini game | Tebak daun ada di **Kiri** atau **Kanan** |
| Tidur / bangun | Memulihkan energi |
| Elus | Ketuk badan Moci |
| Level | Naik setiap 20 XP |
| Aksesori | Bunga (Lv 3), pita (Lv 6), mahkota (Lv 10) |
| Ekspresi | Senang, lapar, mengantuk, sedih, kotor, tidur, dan kedip |
| Status di tombol | Bar di bawah tombol: hijau (aman), kuning (di bawah 60), merah (di bawah 30) |
| Pemandangan | Taman saat siang, langit berbintang saat Moci tidur |
| Waktu nyata | Kondisi tetap berubah saat aplikasi ditutup |
| Simpan otomatis | Progres tersimpan di perangkat |
| Getar | Getaran pendek saat aksi berhasil |

Moci **tidak bisa mati**. Kalau diabaikan, dia hanya lapar, kotor, atau sedih.

## Membaca status

| Tombol | Bar di bawahnya menunjukkan |
|---|---|
| Makan | Kenyang |
| Main | Senang |
| Mandi | Bersih |
| Tidur | Energi |

Bar tipis di bawah tulisan level adalah XP menuju level berikutnya.

## Perangkat yang didukung

| Perangkat | Folder | Layar | Status |
|---|---|---|---|
| Redmi Watch 6 | `redmi-watch6/` | 432 x 514 (kotak) | Ditargetkan, belum diuji |
| Xiaomi Band 11 | `xiaomi-band11/` | 212 x 520 (kapsul) | Ditargetkan, belum diuji |
| Huawei Band 11 | tidak ada | - | **Tidak didukung** (bukan Xiaomi Vela) |
| Perangkat Vela lain | - | - | Belum disesuaikan; ukuran layarnya bisa berbeda |

Firmware **versi global** mungkin menolak pemasangan aplikasi pihak ketiga. Cek ini sebelum berharap banyak.

## Cara install

### Cara mudah: unduh hasil build

1. Masuk ke akun GitHub, lalu buka tab [**Actions > Build RPK**](https://github.com/syfumz/moci-pet/actions/workflows/build.yml).
2. Klik proses paling atas yang bertanda centang hijau.
3. Di bagian **Artifacts**, unduh `moci-redmi-watch6` atau `moci-xiaomi-band11`.
4. Ekstrak ZIP-nya untuk mendapatkan file `.rpk`, lalu lanjut ke [Pasang ke perangkat](#pasang-ke-perangkat).

Artifact GitHub kedaluwarsa setelah beberapa waktu (standarnya 90 hari). Kalau sudah hilang, build sendiri.

### Build sendiri

Perlu [Node.js](https://nodejs.org) versi 20 atau lebih baru dan internet.

```bash
git clone https://github.com/syfumz/moci-pet.git
cd moci-pet/redmi-watch6      # atau moci-pet/xiaomi-band11
npm install
npm run build
```

Hasilnya file `.rpk` di folder `dist/`.

### Pasang ke perangkat

Siapkan HP Android yang sudah terhubung ke jam/band lewat **Mi Fitness**. Kirim file `.rpk` ke HP, lalu pakai salah satu:

- **AstroBox**: hubungkan perangkat, buka kartu *quick app* di halaman perangkat, ketuk **+**, pilih file `.rpk`.
- **Notify for Xiaomi**: buka menu *Third party app (.rpk)*, pilih file.

Setelah terpasang, hubungkan lagi perangkat ke Mi Fitness. Moci muncul di daftar aplikasi, biasanya di urutan paling bawah.

> **Perhatian:** AstroBox dan Notify bukan aplikasi resmi Xiaomi. Keduanya perlu kunci pairing perangkat, dan AstroBox bisa meminta username dan password akun Xiaomi. Gunakan hanya kalau kamu nyaman dengan risikonya.

### Kalau build gagal

1. Buat proyek kosong dengan `npm create aiot` (pilih `ux`).
2. Ganti folder `src/` di proyek itu dengan `src/` dari folder perangkatmu.
3. Jalankan `npm install` dan `npm run build` lagi.
4. Masih gagal? Buat *issue* di repo ini dan sertakan pesan errornya.

## Cara bermain

| Aksi | Efek | XP | Ditolak jika |
|---|---|---|---|
| **Makan** | Kenyang +25, Bersih -5 | 2 | Kenyang 95 ke atas, atau sedang tidur |
| **Mandi** | Bersih jadi 100 | 2 | Bersih 95 ke atas, atau sedang tidur |
| **Main**, tebakan benar | Senang +20, Energi -10, Kenyang -5 | 5 | Energi di bawah 15, Kenyang di bawah 10, atau sedang tidur |
| **Main**, tebakan salah | Senang +8, Energi -10, Kenyang -5 | 2 | sama seperti di atas |
| **Tidur** | Energi pulih 20 per jam | - | Energi 95 ke atas |
| **Elus** | Senang +3, sekali per 30 detik | - | Sedang tidur |
| Geser ke kanan | Keluar dari aplikasi | - | - |

Perubahan seiring waktu (nilai 0 sampai 100):

| Kondisi | Kenyang | Senang | Energi | Bersih |
|---|---|---|---|---|
| Bangun | -6 per jam | -4 per jam | -5 per jam | -4 per jam |
| Tidur | -3 per jam | -1 per jam | +20 per jam | -1 per jam |

Moci bangun sendiri saat energinya penuh. Peliharaan baru mulai dari angka 80, jadi cukup dijenguk 2 sampai 3 kali sehari.

## Tanya jawab

**Apakah Moci bisa mati?**
Tidak. Kalau lama ditinggal, dia hanya lapar, kotor, atau sedih, dan bisa dirawat lagi.

**Apakah Moci tetap lapar saat aplikasi ditutup?**
Ya. Saat dibuka lagi, aplikasi menghitung waktu yang sudah lewat.

**Apakah ada notifikasi?**
Tidak. Moci tidak memanggil saat aplikasi ditutup.

**Bisa dipasang di iPhone?**
Panduan di atas hanya untuk Android.

**Bisa untuk Huawei Band?**
Tidak. Huawei tidak memakai Xiaomi Vela.

**Progres bisa hilang?**
Menghapus aplikasi kemungkinan ikut menghapus progres. Perhitungan waktu juga mengikuti jam perangkat.

## Riwayat versi

| Versi | Perubahan |
|---|---|
| **1.2.0** | Karakter digambar ulang, latar taman dan malam, status digabung ke tombol berikon |
| **1.1.0** | Mandi, mini game tebak daun, level dan aksesori, animasi makan dan mandi |
| **1.0.0** | Versi pertama: makan, main, tidur, elus |

## Struktur proyek

```
moci-pet/
├── redmi-watch6/     proyek untuk Redmi Watch 6
├── xiaomi-band11/    proyek untuk Band 11
├── tools/            sumber bersama: logika, gambar, pembuat proyek
├── test/             tes logika permainan
├── docs/             gambar pratinjau
└── .github/          build otomatis
```

## Untuk developer

Folder `src/` di kedua proyek **dibuat otomatis**. Ubah sumbernya di `tools/`, lalu jalankan:

```bash
python3 tools/build_projects.py   # perlu Python 3 dan Pillow
node test/test.mjs                # tes logika
python3 tools/preview.py          # opsional, perlu Playwright
```

- `tools/pet.js`: aturan permainan
- `tools/art.py`: gambar Moci, latar, dan ikon tombol
- `tools/build_projects.py`: tampilan dan konfigurasi tiap perangkat
