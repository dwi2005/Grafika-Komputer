# 🌅 Senja di Pelabuhan — Animasi 2D Python

**UTS Grafika Komputer (CS20-3505) — Program Studi Ilmu Komputer, Universitas Nahdlatul Ulama Blitar**
Dosen Pengampu: Abd. Charis Fauzan, M.Kom.

| Nama | NIM | Kelas |
|------|-----|-------|
| *(isi nama)* | *(isi NIM)* | *(isi kelas)* |

| Siang | Senja |
|-------|-------|
| ![Siang](screenshot/siang.png) | ![Senja](screenshot/senja.png) |
| **Malam** | **Fajar** |
| ![Malam](screenshot/malam.png) | ![Fajar](screenshot/fajar.png) |

---

## 1. Judul Proyek
**Senja di Pelabuhan**: animasi 2D suasana pelabuhan dalam satu siklus hari (siang → senja → malam → fajar) dengan resolusi 960 × 540.

## 2. Deskripsi dan Tujuan Animasi
**Deskripsi.** Di depan pegunungan dan mercusuar, sebuah kapal nelayan berlayar melintasi laut. Lumba-lumba melompat dari air dan kawanan bebek terbang mengepakkan sayap. Di latar depan ada pantai berpasir, pohon kelapa, dan dermaga kayu dengan lentera. Seiring waktu, matahari terbenam di balik gunung, langit berubah warna, lalu bulan, bintang, bintang jatuh, lampu jendela kapal, lentera, dan sorot mercusuar mulai menyala.

**Alur (timeline, satu siklus 48 detik, berulang):**

| Detik | Fase | Kejadian |
|-------|------|----------|
| 0–14 | Siang | Langit biru, awan berarak, bebek terbang, kapal berlayar, lumba-lumba melompat |
| 14–26 | Senja | Matahari turun, membesar dan memerah, lalu tenggelam di balik gunung. Langit menjadi jingga-ungu. |
| 26–40 | Malam | Bintang berkelip, bintang jatuh, bulan terbit, sorot mercusuar berputar, jendela kapal dan lentera menyala |
| 40–48 | Fajar | Langit kembali terang, matahari terbit di sisi kiri |

**Tujuan.** Menerapkan konsep dasar grafika komputer (sistem koordinat, piksel, algoritma garis, lingkaran, elips, poligon, kurva, transformasi geometri, animasi, dan layering) ke dalam sebuah aplikasi animasi 2D. Bagian adegan yang bukan gambar impor **digambar sendiri piksel demi piksel dengan algoritma yang ditulis manual**. Fungsi `pygame.draw` tidak dipakai sama sekali.

## 3. Konsep Grafika Komputer yang Digunakan
Proyek ini memakai **ketujuh** materi (minimal yang diminta 4):

| Materi | Penerapan | Lokasi kode |
|--------|-----------|-------------|
| **a. Sistem Koordinat & Representasi Objek 2D** | Koordinat dunia kartesius: (0,0) di kiri-bawah, y ke atas. Dikonversi ke koordinat layar (y ke bawah) oleh `ke_layar()`. Objek direpresentasikan sebagai titik, garis, dan piksel. Tombol **G** menampilkan grid koordinat. | `grafika.py` → `Kanvas.ke_layar()`, `set_piksel()` · `adegan.py` → `GridKoordinat` |
| **b. Algoritma Garis (DDA & Bresenham)** | **DDA**: grid putus-putus, ekor bintang jatuh (warna memudar per titik). **Bresenham**: ombak berkilau, buih pantai, papan dermaga, outline, kurva, sumbu koordinat. | `grafika.py` → `garis_dda()`, `titik_dda()`, `garis_bresenham()` |
| **c. Midpoint Circle & Poligon** | **Midpoint Circle**: matahari (lingkaran konsentris bergradasi), bulan, bola cahaya (*glow*), jendela bulat kapal, tetesan air. **Midpoint Ellipse**: kawah bulan, batu pantai, riak air. **Poligon** (scanline fill): pantai, dermaga, tiang, lentera, sorot lampu, jendela kapal, jejak ombak. | `grafika.py` → `lingkaran_midpoint()`, `elips_midpoint()`, `isi_poligon()`, `garis_poligon()` |
| **d. Transformasi Geometri 2D** | Translasi, rotasi, scaling, dan refleksi dengan **matriks homogen 3×3** dan komposisinya (lihat bagian 4). | `transformasi.py` |
| **e. Animasi 2D** | *Game loop* frame demi frame, pengaturan FPS dan kecepatan, timeline dengan keyframe, animasi *spritesheet* bebek (5 frame), gerak periodik, dan lintasan parabola. | `main.py` → `jalankan()` · `adegan.py` → `KEYFRAME`, `suasana()` |
| **f. Pemodelan & Komposisi Objek 2D** | *Geometric primitives* (titik, garis, lingkaran, elips, poligon), **kurva Bezier kubik** (tepi pantai, buih ombak, tali dermaga), dan **imported assets PNG** (latar, awan, kapal, lumba-lumba, bebek, pohon kelapa). | `grafika.py` → `titik_bezier()`, `kurva_bezier()` · `main.py` → `muat()` |
| **g. Layering, Scene Composition & Z-order** | 16 lapisan objek dengan nilai `z`, digambar dari belakang ke depan (*painter's algorithm*). Sorot mercusuar punya **Z-order dinamis**. Tombol **Z** menukar lapisan matahari dan awan. | `adegan.py` → `Adegan.render()`, `SorotMercusuar.perbarui()` |

**Urutan lapisan (Z-order):**
```
z=0    Langit (gradasi)                       ← paling belakang
z=0.5  Bintang + bintang jatuh
z=1    Matahari, Bulan
z=2    Awan (PNG)
z=2.5  Sorot mercusuar saat mengarah ke BELAKANG (tertutup gunung)
z=3    Latar: gunung, laut, pulau, mercusuar (PNG)
z=3.2  Kilau ombak & pantulan cahaya di laut
z=3.5  Lampu mercusuar + sorot saat mengarah ke DEPAN
z=5    Bayangan kapal di air
z=5.5  Lumba-lumba + cipratan
z=6    Kapal nelayan (PNG)
z=7    Kawanan bebek (PNG)
z=8    Pantai, dermaga, lentera
z=8.5  Pohon kelapa (PNG)
z=10   Grid koordinat (opsional)              ← paling depan
```

## 4. Transformasi dan Teknik Animasi yang Diterapkan

### Transformasi geometri (4 jenis, translasi sebagai gerakan utama)
Semua transformasi objek algoritma memakai matriks homogen 3×3 `P' = M · P` dan bisa dikomposisi dengan `kali()`.

| Transformasi | Objek | Keterangan |
|--------------|-------|------------|
| **Translasi** *(gerakan utama)* | Kapal, awan, bebek, lumba-lumba, ombak, buih, matahari, bulan, bintang jatuh | Kapal melaju ke kanan, awan dan bebek melintas, lumba-lumba melompat, ombak bergeser, matahari terbenam dan terbit |
| **Rotasi** | Kapal, lumba-lumba | Kapal oleng karena ombak (rotasi bolak-balik ±2°). Lumba-lumba berputar mengikuti arah lintasan parabola sehingga moncongnya selalu searah gerakan (sudut dari `atan2` turunan lintasan). |
| **Scaling** | Matahari, awan, bebek, sorot mercusuar, bayangan kapal | Matahari membesar saat terbenam. Awan dan bebek beda ukuran untuk efek jarak. Sorot lampu tampak berputar 3D lewat `skala(cos θ, 1)`. Bayangan dipipihkan 0.6×. |
| **Refleksi** | Bayangan kapal, awan, bebek | Bayangan kapal di air = refleksi terhadap garis air (dibalik atas-bawah) lalu diberi efek riak. Satu awan dicerminkan kiri-kanan. Satu bebek dicerminkan agar terbang ke arah berlawanan. |

Contoh komposisi:
```python
# kapal: translasi (gerak utama) + rotasi (oleng) + scaling
M = kali(translasi(x, y), rotasi(sudut), skala(0.78))
# bayangan kapal: refleksi terhadap garis air + scaling vertikal 0.6
Mr = kali(refleksi_garis_horizontal(y_air), skala_terhadap(1, 0.6, 0, y_air), M)
```

### Teknik animasi
- **Game loop**: setiap frame waktu bertambah `1/FPS × kecepatan`, lalu seluruh adegan digambar ulang dan ditampilkan.
- **Pengaturan FPS / interval**: `Clock.tick(FPS)` menjaga interval `1000/FPS` ms. FPS bisa diubah 5–60 saat program berjalan, dan FPS aktual tampil di layar.
- **Timeline & keyframe**: warna langit, warna daratan (siang/senja/malam), dan posisi matahari/bulan diinterpolasi linear antar keyframe.
- **Animasi spritesheet**: 5 frame bebek diputar bolak-balik (`[0,4,1,2,3,2,1,4]`) untuk kepakan sayap.
- **Gerak periodik (sin/cos)**: ombak, oleng kapal, kelip bintang, riak bayangan.
- **Lintasan parabola**: lompatan lumba-lumba `y = 4h·u(1−u)` dan tetesan air dengan gravitasi.
- **Perspektif**: ombak yang makin dekat makin panjang, renggang, dan cepat. Dermaga makin kecil ke arah jauh.
- **Blending cahaya (additive)**: glow matahari, bulan, lampu, sorot, dan pantulan cahaya di air.
- **Tint siang–malam (multiply)**: semua aset diwarnai ulang sesuai waktu.
- **Clipping**: lunas kapal dan ekor lumba-lumba "tenggelam" di bawah garis air.
- **Caching**: lapisan statis (pantai, dermaga) digambar sekali, lalu hanya diwarnai ulang tiap frame.

## 5. Library yang Digunakan
| Library | Kegunaan |
|---------|----------|
| `pygame` | Jendela, menyalakan piksel (`set_at`), mengisi baris piksel (`fill`), memuat PNG, rotasi/scaling sprite, FPS (`Clock`), keyboard, teks |
| `math` | sin, cos, atan2, radians untuk transformasi dan gerak |
| `random` | posisi bintang, tekstur pasir, tetesan air |
| `os`, `sys` | lokasi folder aset |

## 6. Cara Menjalankan Program

### Dengan Thonny (disarankan)
1. Download/clone repository ini, lalu **extract** jika berbentuk ZIP.
2. **Install pygame (sekali saja):** di Thonny buka menu `Tools` → `Manage packages...`, ketik **`pygame`**, klik **Search**, lalu **Install**.
3. Buka `File` → `Open...` → pilih **`main.py`**.
4. Tekan **F5** atau tombol **Run ▶**.

### Lewat terminal
```bash
pip install pygame
git clone https://github.com/<username>/senja-di-pelabuhan.git
cd senja-di-pelabuhan
python main.py
```

### Kontrol keyboard
| Tombol | Fungsi |
|--------|--------|
| ↑ / ↓ | Tambah / kurangi FPS (5–60) |
| → / ← | Percepat / perlambat animasi (0.25×–4×) |
| Spasi | Jeda / lanjut |
| 1 / 2 / 3 / 4 | Lompat ke Siang / Senja / Malam / Fajar |
| G | Tampilkan / sembunyikan grid sistem koordinat |
| Z | Tukar Z-order matahari ↔ awan |
| H | Sembunyikan / tampilkan teks info |
| R | Ulang dari awal |
| Esc | Keluar |

---

## Struktur Folder
```
senja-di-pelabuhan/
├── main.py           # program utama: jendela, game loop, FPS, keyboard, HUD
├── grafika.py        # algoritma: DDA, Bresenham, Midpoint Circle & Ellipse, scanline poligon, Bezier, cahaya
├── transformasi.py   # matriks translasi, rotasi, scaling, refleksi + komposisi
├── adegan.py         # pemodelan objek, timeline, layering & Z-order
├── assets/
│   ├── latar.png     # latar (langit dihapus agar langit digambar algoritma)
│   ├── awan1-3.png, bebek_1-5.png, kapal.png, lumba.png, pohon_kelapa.png
│   └── asli/         # file aset asli sebelum dirapikan
├── screenshot/
└── README.md
```

**Catatan aset:** gambar latar, awan, bebek, kapal, lumba-lumba, dan pohon kelapa adalah *imported assets* (PNG). Sebelum dipakai, aset dirapikan: langit pada gambar latar dihapus agar bisa diganti langit buatan algoritma yang berubah warna, tepi awan dihaluskan, dan frame bebek diselaraskan posisinya. File aslinya ada di `assets/asli/`.
