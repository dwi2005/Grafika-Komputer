# 🌅 Senja di Pelabuhan — Animasi 2D Python

**UTS Grafika Komputer (CS20-3505) — Program Studi Ilmu Komputer, Universitas Nahdlatul Ulama Blitar**
Dosen Pengampu: Abd. Charis Fauzan, M.Kom.

| Nama | NIM | Kelas |
|------|-----|-------|
| *(isi nama)* | *(isi NIM)* | *(isi kelas)* |

![Siang](screenshot/siang.png)
![Senja](screenshot/senja.png)
![Malam](screenshot/malam.png)

---

## 1. Judul Proyek
**Senja di Pelabuhan**: animasi 2D bergaya *pixel art* tentang suasana pelabuhan dalam satu siklus hari: siang → senja → malam → fajar.

## 2. Deskripsi dan Tujuan Animasi
**Deskripsi.** Sebuah perahu layar berlayar melintasi laut di depan pegunungan dan mercusuar. Seiring waktu, matahari terbenam, langit berubah warna, lalu bulan, bintang, dan sorot lampu mercusuar muncul. Ada juga awan yang berarak, burung yang mengepakkan sayap, dan ikan yang melompat dari air.

**Alur (timeline, satu siklus 40 detik, berulang):**

| Detik | Fase | Kejadian |
|-------|------|----------|
| 0–12 | Siang | Langit biru, matahari tinggi, awan & burung bergerak, perahu berlayar |
| 12–22 | Senja | Matahari turun, membesar dan memerah, lalu tenggelam di balik gunung/laut |
| 22–34 | Malam | Bintang berkelip, bulan sabit terbit, lampu mercusuar menyala dan sorotnya berputar |
| 34–40 | Fajar | Langit kembali terang, matahari terbit lagi |

**Tujuan.** Menerapkan konsep dasar grafika komputer (sistem koordinat, piksel, algoritma garis, lingkaran, poligon, transformasi geometri, animasi, dan layering) secara langsung dengan **menggambar piksel satu per satu memakai algoritma yang ditulis sendiri**, tanpa fungsi gambar bawaan library.

## 3. Konsep Grafika Komputer yang Digunakan
Proyek ini memakai **ketujuh** materi (minimal yang diminta 4):

| Materi | Penerapan | Lokasi kode |
|--------|-----------|-------------|
| **a. Sistem Koordinat & Representasi Objek 2D** | Framebuffer 240×150 piksel. Koordinat dunia kartesius (0,0) di kiri-bawah, y ke atas, dikonversi ke koordinat layar (y ke bawah). Tombol **G** menampilkan grid koordinat. | `grafika.py` → `Kanvas.set_piksel()`, `ke_layar()` · `adegan.py` → `GridKoordinat` |
| **b. Algoritma Garis (DDA & Bresenham)** | **DDA**: tiang layar perahu dan grid koordinat (putus-putus). **Bresenham**: ombak, outline poligon, sumbu koordinat, garis cakrawala. | `grafika.py` → `garis_dda()`, `garis_bresenham()` |
| **c. Midpoint Circle & Poligon** | **Midpoint Circle**: matahari, bulan sabit, lampu mercusuar, cipratan air. **Poligon** (outline + *scanline fill*): gunung, salju, pulau, menara, perahu, layar, sorot lampu. | `grafika.py` → `lingkaran_midpoint()`, `garis_poligon()`, `isi_poligon()` |
| **d. Transformasi Geometri 2D** | Translasi, rotasi, scaling, dan refleksi dengan **matriks homogen 3×3** (lihat bagian 4). | `transformasi.py` |
| **e. Animasi 2D** | *Frame loop*, pengaturan FPS, kecepatan, timeline dengan keyframe warna langit, dan pergerakan objek. | `main.py` → `loop()` · `adegan.py` → `KEYFRAME`, `suasana()` |
| **f. Pemodelan & Komposisi Objek 2D** | *Geometric primitives* (titik, garis, lingkaran, poligon), **kurva Bezier kubik** (sayap burung), dan ***imported assets*** PNG (`assets/awan.png`, `assets/ikan.png`). | `grafika.py` → `kurva_bezier()`, `blit_sprite()` · `main.py` → `muat_sprite()` |
| **g. Layering, Scene Composition & Z-order** | Setiap objek punya nilai `z`. Objek diurutkan lalu digambar dari belakang ke depan (*painter's algorithm*). Sorot mercusuar punya **Z-order dinamis**. Tombol **Z** menukar lapisan matahari dan awan. | `adegan.py` → `Adegan.render()`, `SorotMercusuar.perbarui()` |

**Urutan lapisan (Z-order):**
```
z=0    Langit (gradasi)          ← paling belakang
z=0.5  Bintang
z=1    Matahari, Bulan
z=2    Awan (PNG)
z=3    Pegunungan
z=4    Laut, ombak, pantulan cahaya
z=4.6  Sorot mercusuar (saat mengarah ke belakang)
z=5    Pulau & Mercusuar
z=5.5  Sorot mercusuar (saat mengarah ke depan)
z=6    Bayangan perahu di air
z=6.5  Ikan melompat (PNG)
z=7    Perahu layar
z=8    Burung
z=10   Grid koordinat (opsional)  ← paling depan
```

## 4. Transformasi dan Teknik Animasi yang Diterapkan

### Transformasi geometri (4 jenis, translasi sebagai gerakan utama)
Semua transformasi memakai matriks homogen 3×3: `P' = M · P`, dan bisa digabung (komposisi) dengan `kali()`.

| Transformasi | Objek | Keterangan |
|--------------|-------|------------|
| **Translasi** *(gerakan utama)* | Perahu, awan, burung, ombak, ikan, matahari, bulan | Perahu bergerak kiri → kanan, awan & burung melintas, ombak bergeser, matahari/bulan bergerak naik-turun |
| **Rotasi** | Perahu, ikan | Perahu oleng kiri-kanan karena ombak; ikan berputar mengikuti arah lintasan parabola lompatannya |
| **Scaling** | Matahari, awan, burung, bendera, sorot mercusuar, bayangan perahu | Matahari membesar saat terbenam; awan & burung beda ukuran (efek kedalaman); bendera berkibar; sorot lampu tampak berputar 3D (`skala(cos θ, 1)`) |
| **Refleksi** | Bayangan perahu, awan, sayap burung | Bayangan perahu = refleksi terhadap garis air `y = y_air`; salah satu awan dicerminkan; sayap kanan burung = refleksi sayap kiri terhadap sumbu-y |

Contoh komposisi pada perahu:
```python
M  = kali(translasi(x, y), rotasi(sudut))                  # perahu
Mr = kali(refleksi_garis_horizontal(y_air),
          skala_terhadap(1, 0.8, 0, y_air), M)             # bayangannya di air
```

### Teknik animasi
- **Frame loop**: setiap frame waktu bertambah `1/FPS × kecepatan`, seluruh adegan digambar ulang ke framebuffer, lalu ditampilkan.
- **Pengaturan FPS / interval**: interval antar-frame `= 1000 / FPS` milidetik (dikurangi waktu render). FPS bisa diubah 5–60 saat program berjalan.
- **Pengaturan kecepatan**: 0.25× sampai 4×.
- **Timeline & keyframe**: warna langit, tingkat gelap, dan posisi matahari/bulan diinterpolasi linear antar keyframe.
- **Gerak periodik**: fungsi `sin`/`cos` untuk ombak, oleng perahu, kepak sayap, kelip bintang, dan putaran sorot lampu.
- **Lintasan parabola**: lompatan ikan `y = 4h·u(1−u)` dengan sudut rotasi dari turunannya.
- **Dithering**: pola papan catur untuk efek transparan (pendar matahari, bayangan, sorot lampu).
- **HUD**: menampilkan FPS target, FPS aktual, kecepatan, nomor frame, waktu, dan fase.

## 5. Library yang Digunakan
| Library | Kegunaan |
|---------|----------|
| `tkinter` | Membuat jendela, menampilkan framebuffer (`PhotoImage`), membaca keyboard, dan mengatur jadwal frame (`after`). |
| `math` | sin, cos, radians, atan2 untuk transformasi dan gerak periodik |
| `random` | posisi bintang |
| `time` | mengukur durasi render dan FPS aktual |
| `os` | lokasi folder aset |
| `functools` | `lru_cache` untuk mempercepat perhitungan warna |

> Semua library **bawaan Python**, jadi **tidak perlu install apa pun**. Fungsi gambar bawaan tkinter (seperti `create_line` atau `create_oval`) **tidak dipakai** untuk menggambar objek. Semua objek digambar per piksel oleh algoritma di `grafika.py`.

## 6. Cara Menjalankan Program

### Dengan Thonny
1. Download/clone repository ini, lalu **extract** jika berbentuk ZIP.
2. Buka **Thonny** → `File` → `Open...` → pilih **`main.py`**.
3. Tekan **F5** atau tombol **Run ▶**.
4. Jendela animasi akan terbuka.

### Lewat terminal
```bash
git clone https://github.com/<username>/senja-di-pelabuhan.git
cd senja-di-pelabuhan
python main.py
```
Membutuhkan Python 3.8 atau lebih baru.

### Kontrol keyboard
| Tombol | Fungsi |
|--------|--------|
| ↑ / ↓ | Tambah / kurangi FPS (5–60) |
| → / ← | Percepat / perlambat animasi (0.25×–4×) |
| Spasi | Jeda / lanjut |
| 1 / 2 / 3 / 4 | Lompat ke Siang / Senja / Malam / Fajar |
| G | Tampilkan / sembunyikan grid sistem koordinat |
| Z | Tukar Z-order matahari ↔ awan |
| R | Ulang dari awal |
| Esc | Keluar |

---

## Struktur Folder
```
senja-di-pelabuhan/
├── main.py            # program utama: jendela, loop animasi, FPS, kontrol keyboard
├── grafika.py         # framebuffer + algoritma DDA, Bresenham, Midpoint Circle, poligon, Bezier, sprite
├── transformasi.py    # matriks translasi, rotasi, scaling, refleksi + komposisi
├── adegan.py          # pemodelan objek, timeline, layering & Z-order
├── assets/
│   ├── awan.png       # imported asset (magenta #FF00FF = transparan)
│   └── ikan.png       # imported asset
├── screenshot/        # tangkapan layar untuk README
└── README.md
```
