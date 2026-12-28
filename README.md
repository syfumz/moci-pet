# Moci: Peliharaan Virtual di Pergelangan Tangan

[![Build RPK](https://github.com/syfumz/moci-pet/actions/workflows/build.yml/badge.svg)](https://github.com/syfumz/moci-pet/actions/workflows/build.yml)

**Moci** adalah game peliharaan virtual untuk **Redmi Watch 6** dan **Xiaomi Band 11**. Semuanya berawal dari sebutir telur. Ketuk sampai menetas, lalu rawat Moci sampai dia tumbuh dari bayi menjadi dewasa.

- Berjalan sepenuhnya di perangkat: tanpa internet, tanpa akun, tanpa pengumpulan data
- Cukup dijenguk 2 sampai 3 kali sehari
- Berupa *quick app* Xiaomi Vela (`.rpk`), **bukan APK Android**

**Daftar isi:** [Fitur](#fitur) · [Hemat baterai](#hemat-baterai) · [Perangkat](#perangkat-yang-didukung) · [Install](#cara-install) · [Cara bermain](#cara-bermain) · [Tanya jawab](#tanya-jawab) · [Riwayat versi](#riwayat-versi) · [Developer](#untuk-developer)

![Pratinjau tampilan Moci](docs/preview.png)

> Dua baris atas Redmi Watch 6, dua baris bawah Band 11. Gambar ini dirender di browser dari kode aplikasi, bukan foto perangkat atau emulator.

## Status

Versi **2.3.0**

- Aturan permainan punya tes otomatis, dan alur layar diuji lewat simulasi di browser.
- File `.rpk` di-build otomatis lewat GitHub Actions.
- **Belum dicoba di jam atau band asli.** Kalau kamu mencobanya, laporkan hasilnya lewat *issue*.

## Fitur

| Fitur | Penjelasan |
|---|---|
| Menetas | Ketuk telur 3 kali |
| Tumbuh | Bayi, lalu Anak (Lv 4), lalu Dewasa (Lv 8). Bentuknya ikut berubah |
| Rawat | Makan (apel, kue, atau susu), Mandi, Tidur, dan elus |
| Mini game | **Tangkap**, **Lompat**, dan **Ingat**, Moci ikut bergerak dan bereaksi |
| Koin dan toko | Kumpulkan koin, beli latar Pantai, Salju, atau Angkasa |
| Prestasi | 8 target dengan hadiah koin |
| Animasi | Berkedip, jalan-jalan, apel jatuh ke mulut, gelembung naik, hati saat dielus, loncat saat naik level |
| Misi harian | Makan 2 kali, main 1 kali, mandi 1 kali. Hadiah +10 XP |
| Bonus beruntun | Buka tiap hari untuk bonus XP, makin lama makin besar (maksimal +5) |
| Rekor | Skor terbaik ketiga game tersimpan |
| Pengaturan | Mode hemat dan getar bisa dinyalakan atau dimatikan |
| Lemari | Ganti aksesori dan warna badan |
| Balon pikiran | Moci menunjukkan apa yang dia butuhkan, dan tombolnya ikut melompat |
| Ekspresi | Berkedip, melirik, senang, lapar, mengantuk, sedih, kotor, tidur, kaget, pusing, mata hati |
| Pemandangan | Siang, sore, dan malam mengikuti jam |
| Waktu nyata | Kondisi tetap berubah saat aplikasi ditutup |
| Simpan otomatis | Progres tersimpan di perangkat |

Moci **tidak bisa mati**. Kalau diabaikan, dia hanya lapar, kotor, atau sedih.

### Koleksi yang bisa dibuka

| Level | Yang terbuka |
|---|---|
| 1 | Warna Susu |
| 2 | Aksesori Bunga |
| 3 | Aksesori Pita |
| 4 | Tahap Anak, warna Sakura |
| 5 | Topi pesta |
| 6 | Warna Matcha |
| 7 | Kacamata |
| 8 | Tahap Dewasa |
| 10 | Mahkota |

Level naik setiap 20 XP.

## Tombol dan layar

| Tombol | Fungsi | Bar di bawahnya |
|---|---|---|
| Makan | Memberi makan | Kenyang |
| Main | Mini game | Senang |
| Mandi | Memandikan | Bersih |
| Tidur / Bangun | Tidur atau bangun | Energi |
| Bintang (kiri atas) | Misi harian, angka status, koin. Di bawahnya ada Prestasi (piala) dan Pengaturan (gerigi) | - |
| Kaus (kanan atas) | Lemari. Tombol tas di bawahnya membuka Toko | - |

Bar berwarna hijau (aman), kuning (di bawah 60), atau merah (di bawah 30). Bar tipis di bawah level adalah XP menuju level berikutnya.

## Hemat baterai

- Animasi cepat hanya jalan saat ada kejadian (makan, mandi, main, dielus).
- Saat diam, Moci cuma bergerak sebentar tiap 3 detik.
- Setelah 20 detik tidak disentuh, gerakan berhenti total dan kondisi dicek semenit sekali.
- **Mode hemat** (Misi > gerigi > Hemat): latar hitam, tanpa gerakan saat diam, istirahat setelah 8 detik. Di layar AMOLED, piksel hitam tidak menyala.
- Getar bisa dimatikan.

Hitungan di simulasi browser, saat aplikasi dibiarkan (per menit):

| | Timer bangun | Gambar ulang |
|---|---|---|
| Versi 2.1.0 | 400 | sekitar 320 |
| Versi 2.2.0, menit pertama | 23 | 18 |
| Versi 2.2.0, menit berikutnya | 1 | 0 |

Ini ukuran kerja aplikasi, **bukan persentase baterai**. Pemakaian baterai di perangkat asli belum diukur, dan layar yang menyala tetap jadi pemakai daya besar.

## Perangkat yang didukung

| Perangkat | Folder | Layar | Status |
|---|---|---|---|
| Redmi Watch 6 | `redmi-watch6/` | 432 x 514 (kotak) | Ditargetkan, belum diuji |
| Xiaomi Band 11 | `xiaomi-band11/` | 212 x 520 (kapsul) | Ditargetkan, belum diuji |
| Huawei Band 11 | tidak ada | - | **Tidak didukung** (bukan Xiaomi Vela) |
| Perangkat Vela lain | - | - | Belum disesuaikan; ukuran layarnya bisa berbeda |

Firmware **versi global** mungkin menolak pemasangan aplikasi pihak ketiga. Cek ini sebelum berharap banyak.

## Cara install

### Cara mudah: unduh file rilis

Unduh langsung versi terbaru, tanpa perlu masuk akun:

- [**Redmi Watch 6** (`moci-redmi-watch6.rpk`)](https://github.com/syfumz/moci-pet/releases/latest/download/moci-redmi-watch6.rpk)
- [**Xiaomi Band 11** (`moci-xiaomi-band11.rpk`)](https://github.com/syfumz/moci-pet/releases/latest/download/moci-xiaomi-band11.rpk)

Lalu lanjut ke [Pasang ke perangkat](#pasang-ke-perangkat). Versi lama ada di halaman [Releases](https://github.com/syfumz/moci-pet/releases).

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
| **Makan** | Tergantung makanan (lihat di bawah) | 2 | Kenyang 95 ke atas, atau sedang tidur |
| **Mandi** | Bersih jadi 100 | 2 | Bersih 95 ke atas, atau sedang tidur |
| **Main** | Senang +5, ditambah 6 per bintang hasil. Energi -10, Kenyang -5 | 1, ditambah 2 per bintang | Energi di bawah 15, Kenyang di bawah 10, atau sedang tidur |
| **Tidur** | Energi pulih 20 per jam | - | Energi 95 ke atas |
| **Elus** (ketuk taman) | Senang +3, sekali per 30 detik | - | Sedang tidur |
| Geser ke kanan | Kembali, atau keluar dari layar utama | - | - |

### Makanan

| Makanan | Efek | Cocok saat |
|---|---|---|
| Apel | Kenyang +25, Bersih -5 | Lapar |
| Kue | Kenyang +15, Senang +12, Bersih -8 | Sedih |
| Susu | Kenyang +10, Energi +15 | Capek |

Ketiganya ditolak kalau Kenyang sudah 95 ke atas.

### Koin, toko, dan prestasi

| Sumber koin | Jumlah |
|---|---|
| Mini game | 5 per bintang |
| Misi harian selesai | 20 |
| Bonus beruntun | 2 per hari beruntun, maksimal 10 |
| Prestasi | 10 sampai 50, sekali saja |

| Latar | Harga |
|---|---|
| Taman | Gratis |
| Pantai | 60 |
| Salju | 100 |
| Angkasa | 150 |

Prestasi: menjadi Anak, menjadi Dewasa, beruntun 7 hari, skor Tangkap 8, lolos 6 batu, menang 5 ronde Ingat, 5 misi harian, dan punya semua latar. Kalau kamu memperbarui dari versi lama, prestasi yang sudah terpenuhi langsung diberi koin.

Mode hemat selalu memakai latar hitam, apa pun latar yang dipilih.

### Mini game

Tekan **Main**, lalu pilih salah satu. Hasilnya 0 sampai 3 bintang.

| Game | Cara main | Penilaian |
|---|---|---|
| **Tangkap** | Tombol Kiri dan Kanan memindahkan Moci di 3 lajur. Tangkap apel (1 poin) dan bintang (2 poin), hindari awan hujan (-1 poin). 8 benda, makin lama makin cepat | Sesuai bagian poin yang berhasil diambil |
| **Lompat** | Tekan **Lompat!** atau ketuk taman saat batu mendekat. 6 batu, makin lama makin cepat | 1 bintang untuk tiap 2 batu yang dilewati |
| **Ingat** | Moci bergerak ke kiri atau kanan. Ulangi urutannya dengan tombol Kiri dan Kanan. 5 ronde, dari 3 gerakan sampai 7. Salah sekali, permainan selesai; tidak dijawab 20 detik juga selesai | 3 bintang untuk 5 ronde, 2 untuk 4, 1 untuk 2 atau 3 |

Geser ke kanan untuk berhenti di tengah permainan, tanpa mengurangi apa pun.

Perubahan seiring waktu (nilai 0 sampai 100):

| Kondisi | Kenyang | Senang | Energi | Bersih |
|---|---|---|---|---|
| Bangun | -6 per jam | -4 per jam | -5 per jam | -4 per jam |
| Tidur | -3 per jam | -1 per jam | +20 per jam | -1 per jam |

Moci bangun sendiri saat energinya penuh. Kalau kamu memperbarui dari versi 1.x, peliharaanmu tidak kembali jadi telur. Peliharaan baru mulai dari angka 80, jadi cukup dijenguk 2 sampai 3 kali sehari.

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
| **2.3.0** | Koin dan toko latar, game Ingat, prestasi, unduhan lewat GitHub Release |
| **2.2.0** | Jauh lebih hemat baterai, mode hemat, pilihan makanan, bonus beruntun, rekor game, pengaturan |
| **2.1.0** | Dua mini game baru (Tangkap dan Lompat), animasi jauh lebih hidup, ekspresi baru |
| **2.0.0** | Menetas dari telur, tiga tahap tumbuh, warna dan aksesori, misi harian, game 3 ronde, layar Misi dan Lemari |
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
python3 tools/sim.py              # uji alur di browser dan buat pratinjau (perlu Playwright)
python3 tools/measure.py          # hitung beban saat aplikasi dibiarkan (perlu Playwright)
```

- `tools/pet.js`: aturan permainan
- `tools/page.js`: logika layar
- `tools/art.py`: gambar Moci, latar, dan ikon tombol
- `tools/build_projects.py`: tampilan dan konfigurasi tiap perangkat
