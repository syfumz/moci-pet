# Moci: Peliharaan Virtual di Pergelangan Tangan

Moci adalah game peliharaan virtual untuk smartwatch dan smartband Xiaomi/Redmi. Bentuknya mochi putih kecil dengan sehelai daun di kepala. Tugasmu sederhana: beri makan, ajak main, dan biarkan dia tidur.

Moci berjalan sepenuhnya di perangkat, tanpa internet, tanpa akun, dan tanpa mengumpulkan data. Ini adalah *quick app* Xiaomi Vela (`.rpk`), **bukan APK Android**.

![Pratinjau tampilan Moci](docs/preview.png)

> Gambar di atas dirender di browser dari kode aplikasi, bukan foto perangkat atau emulator.

## Status

- Logika permainan sudah dites di komputer.
- **Belum pernah di-build dengan aiot-toolkit dan belum dicoba di perangkat asli.** Anggap ini versi percobaan.

## Fitur

| Fitur | Penjelasan |
|---|---|
| Beri makan | Menambah rasa kenyang |
| Ajak main | Menambah rasa senang, mengurangi energi |
| Tidur / bangun | Memulihkan energi |
| Elus | Ketuk badan Moci |
| Ekspresi | Biasa, senang, lapar, mengantuk, sedih, tidur, dan kedip |
| Animasi | Moci bergerak naik turun saat bangun |
| Indikator | Tiga bar: hijau (aman), kuning (di bawah 60), merah (di bawah 30) |
| Umur | Dihitung dalam hari sejak pertama dibuka |
| Waktu nyata | Kondisi tetap berubah saat aplikasi ditutup |
| Simpan otomatis | Progres tersimpan di perangkat |
| Getar | Getaran pendek saat aksi berhasil |

Moci **tidak bisa mati**. Kalau diabaikan, dia hanya lapar atau sedih.

## Perangkat yang didukung

| Perangkat | Folder | Layar | Status |
|---|---|---|---|
| Redmi Watch 6 | `redmi-watch6/` | 432 x 514 (kotak) | Ditargetkan, belum diuji |
| Xiaomi Band 11 | `xiaomi-band11/` | 212 x 520 (kapsul) | Ditargetkan, belum diuji |
| Huawei Band 11 | tidak ada | - | **Tidak didukung** (bukan Xiaomi Vela) |
| Perangkat Vela lain | - | - | Belum disesuaikan; ukuran layarnya bisa berbeda |

Firmware **versi global** mungkin menolak pemasangan aplikasi pihak ketiga. Cek ini sebelum berharap banyak.

## Cara install

Belum ada file siap pasang, jadi aplikasi harus di-build dulu di komputer.

### 1. Siapkan

- Komputer dengan [Node.js](https://nodejs.org) (versi LTS) dan internet
- HP Android yang sudah terhubung ke jam/band lewat **Mi Fitness**

### 2. Unduh proyek

```bash
git clone https://github.com/syfumz/moci-pet.git
cd moci-pet
```

Atau klik **Code > Download ZIP** di halaman GitHub.

### 3. Build

Untuk Redmi Watch 6:

```bash
cd redmi-watch6
npm install
npm run build
```

Untuk Xiaomi Band 11, ganti baris pertama menjadi `cd xiaomi-band11`.

Hasilnya file `.rpk` di folder `dist/`.

### 4. Pasang ke perangkat

Kirim file `.rpk` ke HP, lalu pakai salah satu:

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

| Aksi | Efek | Ditolak jika |
|---|---|---|
| **Makan** | Kenyang +25 | Kenyang 95 ke atas, atau sedang tidur |
| **Main** | Senang +20, Energi -10, Kenyang -5 | Energi di bawah 15, Kenyang di bawah 10, atau sedang tidur |
| **Tidur** | Energi pulih 20 per jam | Energi 95 ke atas |
| **Bangun** | Menghentikan tidur | - |
| **Elus** | Senang +3, sekali per 30 detik | Sedang tidur |
| Geser ke kanan | Keluar dari aplikasi | - |

Perubahan seiring waktu (nilai 0 sampai 100):

| Kondisi | Kenyang | Senang | Energi |
|---|---|---|---|
| Bangun | -6 per jam | -4 per jam | -5 per jam |
| Tidur | -3 per jam | -1 per jam | +20 per jam |

Moci bangun sendiri saat energinya penuh. Peliharaan baru mulai dari angka 80, jadi cukup dijenguk 2 sampai 3 kali sehari.

## Keterbatasan

- Tidak ada notifikasi. Moci tidak memanggil saat aplikasi ditutup.
- Perhitungan waktu mengikuti jam perangkat.
- Menghapus aplikasi kemungkinan ikut menghapus progres.

## Struktur proyek

```
moci-pet/
├── redmi-watch6/     proyek untuk Redmi Watch 6
├── xiaomi-band11/    proyek untuk Band 11
├── tools/            sumber bersama: logika, gambar, pembuat proyek
├── test/             tes logika permainan
└── docs/             gambar pratinjau
```

## Untuk developer

Folder `src/` di kedua proyek **dibuat otomatis**. Ubah sumbernya di `tools/`, lalu jalankan:

```bash
python3 tools/build_projects.py   # perlu Python 3 dan Pillow
node test/test.mjs                # tes logika
python3 tools/preview.py          # opsional, perlu Playwright
```

- `tools/pet.js`: aturan permainan
- `tools/art.py`: gambar Moci
- `tools/build_projects.py`: tampilan dan konfigurasi tiap perangkat
