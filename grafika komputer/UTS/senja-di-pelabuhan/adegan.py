"""
adegan.py
=========
Pemodelan objek 2D, komposisi adegan (scene), layering & Z-order, serta
timeline animasi.

Tiap objek punya atribut z (Z-order). Saat render, semua objek diurutkan
berdasarkan z dari kecil ke besar lalu digambar berurutan
(PAINTER'S ALGORITHM): objek dengan z lebih besar menimpa objek di belakangnya.

  z = 0    Langit (gradasi warna)            <- paling belakang
  z = 0.5  Bintang
  z = 1    Matahari & Bulan
  z = 2    Awan (imported asset PNG)
  z = 3    Pegunungan (poligon)
  z = 4    Laut + ombak + pantulan cahaya
  z = 4.6 / 5.5  Sorot mercusuar (Z-order DINAMIS: di belakang/depan menara)
  z = 5    Pulau & Mercusuar
  z = 6    Bayangan perahu di air (refleksi)
  z = 6.5  Ikan melompat (imported asset PNG)
  z = 7    Perahu layar
  z = 8    Burung (kurva Bezier)
  z = 10   Grid sistem koordinat (opsional, tombol G)  <- paling depan

TIMELINE (satu siklus 40 detik, lalu berulang):
   0 - 12 s  Siang
  12 - 22 s  Senja  (matahari terbenam)
  22 - 34 s  Malam  (bulan, bintang, sorot mercusuar)
  34 - 40 s  Fajar  (matahari terbit kembali)
"""

import math
import random

import transformasi as tf
from grafika import campur, gelapkan

LEBAR, TINGGI = 240, 150      # resolusi framebuffer (piksel logis)
HORIZON = 50                  # garis cakrawala (batas langit dan laut)
DURASI_SIKLUS = 40.0          # detik

# Keyframe timeline: (detik, warna langit atas, warna langit bawah, tingkat gelap)
KEYFRAME = [
    (0,  "#3a8ee6", "#a8d8f0", 0.00),   # siang
    (10, "#3a8ee6", "#a8d8f0", 0.00),
    (18, "#4a3a8c", "#ff9a4d", 0.35),   # senja
    (24, "#0b1030", "#3a2a5a", 0.85),   # awal malam
    (34, "#060818", "#1a1f45", 1.00),   # malam
    (37, "#5a6fb0", "#ffc48a", 0.40),   # fajar
    (40, "#3a8ee6", "#a8d8f0", 0.00),   # kembali siang
]


def nama_fase(t):
    if t < 12:
        return "Siang"
    if t < 22:
        return "Senja"
    if t < 34:
        return "Malam"
    return "Fajar"


def suasana(T):
    """Menghitung kondisi adegan pada waktu T (interpolasi antar keyframe)."""
    t = T % DURASI_SIKLUS
    for i in range(len(KEYFRAME) - 1):
        t0, a0, b0, g0 = KEYFRAME[i]
        t1, a1, b1, g1 = KEYFRAME[i + 1]
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            break
    senja = max(0.0, 1 - abs(t - 18) / 6, 1 - abs(t - 37) / 3)
    return {
        "T": T, "t": t,
        "atas": campur(a0, a1, u),
        "bawah": campur(b0, b1, u),
        "gelap": g0 + (g1 - g0) * u,
        "senja": senja,
        "fase": nama_fase(t),
    }


def warna_langit_di(s, y):
    frac = (y - HORIZON) / (TINGGI - 1 - HORIZON)
    return campur(s["bawah"], s["atas"], frac)


def keadaan_matahari(t):
    """Posisi (translasi), jari-jari (scaling), dan warna matahari."""
    kuning, merah = "#fff27a", "#ff5a1f"
    if t < 8:
        x, y, r, w = 70, 125, 9, kuning
    elif t < 24:
        u = min(1.0, (t - 8) / 14)                # terbenam
        x, y, r, w = 70 + 40 * u, 125 - 90 * u, 9 + 5 * u, campur(kuning, merah, u)
    elif t >= 34:
        u = (t - 34) / 6                          # terbit
        x, y, r, w = 40 + 30 * u, 35 + 90 * u, 14 - 5 * u, campur(merah, kuning, u)
    else:
        return None
    if y + r < HORIZON - 1:
        return None
    return x, y, r, w


def keadaan_bulan(t):
    if not (22 <= t <= 36):
        return None
    s = (t - 22) / 14
    return 120 + 70 * s, HORIZON - 8 + 85 * math.sin(math.pi * s), 7


def keadaan_perahu(T):
    """Matriks perahu: TRANSLASI (gerak utama) . ROTASI (bergoyang ombak)."""
    jalur = LEBAR + 80
    x = (T * 9) % jalur - 40                      # bergerak ke kanan, berulang
    y = 44 + 1.2 * math.sin(T * 2.2)              # naik-turun di atas ombak
    sudut = 5 * math.sin(T * 1.7)                 # oleng kiri-kanan
    M = tf.kali(tf.translasi(x, y), tf.rotasi(sudut))
    return M, y


# ======================================================================
# Kelas dasar objek
# ======================================================================
class Objek:
    def __init__(self, nama, z):
        self.nama = nama
        self.z = z
        self.aktif = True

    def perbarui(self, s):
        pass

    def gambar(self, kv, s):
        pass


# ======================================================================
# Objek-objek adegan
# ======================================================================
class Langit(Objek):
    def __init__(self):
        super().__init__("Langit", 0)

    def gambar(self, kv, s):
        for sy in range(TINGGI):
            y = TINGGI - 1 - sy
            kv.isi_baris_layar(sy, warna_langit_di(s, y))


class Bintang(Objek):
    def __init__(self):
        super().__init__("Bintang", 0.5)
        acak = random.Random(7)
        self.data = [(acak.uniform(0, LEBAR), acak.uniform(72, TINGGI - 2),
                      acak.uniform(0, 6.28), acak.random() < 0.15) for _ in range(45)]

    def gambar(self, kv, s):
        g = s["gelap"]
        if g < 0.45:
            return
        alfa = (g - 0.45) / 0.55
        for x, y, fase, besar in self.data:
            kedip = 0.5 + 0.5 * math.sin(s["T"] * 3 + fase)
            w = campur(s["atas"], "#fffbe0", alfa * (0.35 + 0.65 * kedip))
            kv.set_piksel(x, y, w)
            if besar:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    kv.set_piksel(x + dx, y + dy, campur(s["atas"], w, 0.6))


class Matahari(Objek):
    def __init__(self):
        super().__init__("Matahari", 1)

    def gambar(self, kv, s):
        k = keadaan_matahari(s["t"])
        if not k:
            return
        x, y, r, w = k
        kv.lingkaran_midpoint(x, y, r + 3, w, isi=True, pola="dither")   # cahaya pendar
        kv.lingkaran_midpoint(x, y, r, w, isi=True)                      # badan matahari
        kv.lingkaran_midpoint(x, y, r, campur(w, "#ffffff", 0.45))       # tepi (outline)


class Bulan(Objek):
    def __init__(self):
        super().__init__("Bulan", 1)

    def gambar(self, kv, s):
        k = keadaan_bulan(s["t"])
        if not k:
            return
        x, y, r = k
        kv.lingkaran_midpoint(x, y, r + 2, "#8f8fb0", isi=True, pola="dither")
        kv.lingkaran_midpoint(x, y, r, "#f4f1d0", isi=True)
        # bulan sabit: ditimpa lingkaran berwarna langit yang digeser
        kv.lingkaran_midpoint(x + 3, y + 2, r - 1, warna_langit_di(s, y + 2), isi=True)


class Awan(Objek):
    """Imported asset (assets/awan.png): translasi + scaling + refleksi."""

    def __init__(self, sprite):
        super().__init__("Awan", 2)
        self.sprite = sprite
        # (y, kecepatan, skala, dicerminkan?, offset awal)
        self.data = [(118, 4.0, 1.0, False, 0),
                     (133, 2.5, 0.7, True, 90),
                     (103, 6.0, 1.35, False, 170)]

    def gambar(self, kv, s):
        w = len(self.sprite[0])
        g, sj = s["gelap"], s["senja"]

        def ubah(c):
            return gelapkan(campur(c, "#ffa77a", sj * 0.5), g, 0.8)

        for y, v, sk, cermin, off in self.data:
            panjang = LEBAR + w * sk + 20
            x = (s["T"] * v + off) % panjang - w * sk - 10
            M = tf.kali(tf.translasi(x, y), tf.skala(sk))
            if cermin:
                M = tf.kali(M, tf.refleksi_garis_vertikal(w / 2))
            kv.blit_sprite(self.sprite, M, ubah)


class Gunung(Objek):
    BELAKANG = [(-1, 49), (-1, 70), (22, 86), (48, 76), (78, 97), (110, 75),
                (138, 85), (170, 66), (200, 74), (241, 62), (241, 49)]
    SALJU = [(70.9, 92), (78, 97), (85.3, 92), (81, 90.5), (76, 92.5)]
    DEPAN = [(-1, 49), (-1, 60), (30, 72), (62, 58), (95, 68), (130, 55), (160, 49)]

    def __init__(self):
        super().__init__("Gunung", 3)

    def gambar(self, kv, s):
        g, sj = s["gelap"], s["senja"]
        warna = lambda c: gelapkan(campur(c, "#ff9a6a", sj * 0.25), g)
        kv.isi_poligon(self.BELAKANG, warna("#6f8fb5"))
        kv.isi_poligon(self.SALJU, warna("#eef3f8"))
        kv.isi_poligon(self.DEPAN, warna("#3f6b5a"))
        kv.garis_poligon(self.DEPAN, warna("#355b4c"))


class Laut(Objek):
    def __init__(self):
        super().__init__("Laut", 4)

    def gambar(self, kv, s):
        g, T = s["gelap"], s["T"]
        atas = campur("#3d9bd6", s["bawah"], 0.45)
        warna_baris = {}
        for y in range(HORIZON):
            frac = (HORIZON - 1 - y) / (HORIZON - 1)
            c = gelapkan(campur(atas, "#0b3558", frac), g, 0.7)
            warna_baris[y] = c
            kv.isi_baris_layar(TINGGI - 1 - y, c)
        kv.garis_bresenham(0, HORIZON - 1, LEBAR - 1, HORIZON - 1,
                           campur(warna_baris[HORIZON - 1], "#ffffff", 0.3))

        # Ombak: garis-garis pendek yang DITRANSLASI terus ke kanan
        for k in range(7):
            y = HORIZON - 4 - k * 6.5
            panjang = 4 + k
            jarak = 22 + k * 4
            geser = T * (6 + k * 2)
            c = campur(warna_baris[int(y)], "#ffffff", 0.35)
            for i in range(-1, LEBAR // jarak + 2):
                x = (i * jarak + geser + k * 11) % (LEBAR + jarak) - jarak
                kv.garis_bresenham(x, y, x + panjang, y, c)

        # Pantulan cahaya matahari / bulan di permukaan air
        m = keadaan_matahari(s["t"])
        if m:
            x, y, r, w = m
            for j in range(9):
                lebar = r * 1.3 * (1 - j / 12) * (0.8 + 0.2 * math.sin(T * 3 + j))
                kv.garis_horizontal(x - lebar, x + lebar, HORIZON - 2 - j * 3,
                                    campur(w, "#ffffff", 0.2), pola="dither")
        b = keadaan_bulan(s["t"])
        if b and b[1] > HORIZON:
            x = b[0]
            for j in range(8):
                lebar = 5 * (1 - j / 10) * (0.7 + 0.3 * math.sin(T * 2.5 + j))
                kv.garis_horizontal(x - lebar, x + lebar, HORIZON - 2 - j * 3,
                                    "#c9c7a8", pola="dither")


def _badan_menara(y0, y1):
    """Trapesium badan menara antara ketinggian y0..y1 (interpolasi sisi)."""
    def tepi(y):
        u = (y - 55) / (92 - 55)
        return 203 + 2.5 * u, 217 - 2.5 * u
    a0, b0 = tepi(y0)
    a1, b1 = tepi(y1)
    return [(a0, y0), (b0, y0), (b1, y1), (a1, y1)]


class Mercusuar(Objek):
    PULAU = [(178, 44), (184, 52), (196, 55), (222, 55), (234, 50), (241, 44)]
    LAMPU = (210, 97)

    def __init__(self):
        super().__init__("Mercusuar", 5)

    def gambar(self, kv, s):
        g = s["gelap"]
        d = lambda c: gelapkan(c, g)
        kv.isi_poligon(self.PULAU, d("#6b5a4a"))
        kv.garis_poligon(self.PULAU, d("#4a3d32"))
        kv.isi_poligon(_badan_menara(55, 92), d("#f2efe8"))
        for y0 in (60, 72, 84):
            kv.isi_poligon(_badan_menara(y0, y0 + 6), d("#c8323c"))
        kv.garis_poligon(_badan_menara(55, 92), d("#6e6a64"))
        kv.isi_poligon([(208, 55), (212, 55), (212, 60), (208, 60)], d("#3b2a1a"))  # pintu
        kv.isi_poligon([(202, 92), (218, 92), (218, 94), (202, 94)], d("#33302c"))  # balkon
        menyala = g > 0.25
        kaca = "#ffe680" if menyala else d("#a9c6d6")
        kv.isi_poligon([(205, 94), (215, 94), (215, 100), (205, 100)], kaca)
        kv.garis_poligon([(205, 94), (215, 94), (215, 100), (205, 100)], d("#33302c"))
        kv.isi_poligon([(204, 100), (216, 100), (210, 106)], d("#c8323c"))          # atap
        if menyala:
            kv.lingkaran_midpoint(*self.LAMPU, 4, "#fff3b0", isi=True, pola="dither")
            kv.lingkaran_midpoint(*self.LAMPU, 2, "#ffffff", isi=True)


class SorotMercusuar(Objek):
    """
    Sorot lampu berputar. Efek putaran 3D dibuat dengan SCALING sumbu-x
    sebesar cos(sudut). Z-order-nya DINAMIS: saat sorot mengarah ke 'belakang'
    (sin < 0) z = 4.6 (di belakang menara), saat ke 'depan' z = 5.5.
    """

    def __init__(self):
        super().__init__("Sorot", 5.5)
        self.model = [(0, 0), (75, -7), (75, 7)]

    def perbarui(self, s):
        self.sudut = s["T"] * 1.6
        self.z = 5.5 if math.sin(self.sudut) > 0 else 4.6

    def gambar(self, kv, s):
        if s["gelap"] < 0.25:
            return
        c = math.cos(self.sudut)
        M = tf.kali(tf.translasi(*Mercusuar.LAMPU), tf.skala(c, 1))
        kv.isi_poligon(tf.terapkan(M, self.model), "#fff3b0", pola="dither")


# --- Model perahu (koordinat lokal, titik (0,0) = garis air di tengah) ---
LAMBUNG = [(-12, -2), (12, -2), (17, 4), (-17, 4)]
LIS = [(-15.5, 2), (15.5, 2), (16.3, 3.2), (-16.3, 3.2)]
KABIN = [(-8, 4), (-1, 4), (-1, 9), (-8, 9)]
LAYAR_BESAR = [(1, 7), (1, 25), (13, 8)]
LAYAR_KECIL = [(-1, 8), (-1, 22), (-10, 9)]
BENDERA = [(0, 26), (0, 23), (5, 24.5)]


class Perahu(Objek):
    def __init__(self):
        super().__init__("Perahu", 7)

    def gambar(self, kv, s):
        M, _ = keadaan_perahu(s["T"])
        d = lambda c: gelapkan(c, s["gelap"], 0.65)
        kv.isi_poligon(tf.terapkan(M, LAMBUNG), d("#7a3b1e"))
        kv.isi_poligon(tf.terapkan(M, LIS), d("#e8c170"))
        kv.garis_poligon(tf.terapkan(M, LAMBUNG), d("#4a2412"))
        kv.isi_poligon(tf.terapkan(M, KABIN), d("#d9d2c3"))
        jendela = tf.terapkan_titik(M, -4.5, 6.5)
        kv.set_piksel(*jendela, "#ffe680" if s["gelap"] > 0.4 else d("#5a7d9a"))
        # tiang layar: algoritma DDA
        (ax, ay), (bx, by) = tf.terapkan(M, [(0, 4), (0, 26)])
        kv.garis_dda(ax, ay, bx, by, d("#3b2a1a"))
        kv.isi_poligon(tf.terapkan(M, LAYAR_BESAR), d("#f5f1e6"))
        kv.isi_poligon(tf.terapkan(M, LAYAR_KECIL), d("#ebe4d4"))
        # bendera berkibar: SCALING sumbu-x terhadap pangkal bendera
        kibar = 0.6 + 0.4 * math.sin(s["T"] * 9)
        Mb = tf.kali(M, tf.skala_terhadap(kibar, 1, 0, 24.5))
        kv.isi_poligon(tf.terapkan(Mb, BENDERA), d("#d62828"))


class BayanganPerahu(Objek):
    """REFLEKSI perahu terhadap garis air + scaling vertikal 0.8."""

    def __init__(self):
        super().__init__("Bayangan Perahu", 6)

    def gambar(self, kv, s):
        M, y_air = keadaan_perahu(s["T"])
        Mr = tf.kali(tf.refleksi_garis_horizontal(y_air - 2),
                     tf.skala_terhadap(1, 0.8, 0, y_air - 2), M)
        air = gelapkan("#16466e", s["gelap"], 0.7)
        d = lambda c: campur(gelapkan(c, s["gelap"], 0.65), air, 0.55)
        for bentuk, warna in ((LAMBUNG, "#7a3b1e"), (LAYAR_BESAR, "#f5f1e6"),
                              (LAYAR_KECIL, "#ebe4d4")):
            kv.isi_poligon(tf.terapkan(Mr, bentuk), d(warna), pola="dither")


class Ikan(Objek):
    """Imported asset (assets/ikan.png): translasi lintasan parabola + rotasi."""

    def __init__(self, sprite):
        super().__init__("Ikan", 6.5)
        self.sprite = sprite

    def gambar(self, kv, s):
        p = s["T"] % 7.0
        x_awal, y_air = 110, 38
        if p > 1.6:
            return
        u = p / 1.4
        if u <= 1:
            x = x_awal + 28 * u
            y = y_air + 20 * 4 * u * (1 - u)
            sudut = math.degrees(math.atan2(80 * (1 - 2 * u), 28))
            if 0.06 < u < 0.94:
                w, h = len(self.sprite[0]), len(self.sprite)
                M = tf.kali(tf.translasi(x, y), tf.rotasi(sudut),
                            tf.translasi(-w / 2, -h / 2))
                kv.blit_sprite(self.sprite, M,
                               lambda c: gelapkan(c, s["gelap"], 0.6))
        # cipratan air (lingkaran midpoint outline yang membesar)
        cip = gelapkan("#e6f4ff", s["gelap"], 0.5)
        if u < 0.3:
            kv.lingkaran_midpoint(x_awal, y_air, 1 + u * 12, cip, pola="dither")
        if u > 0.85:
            kv.lingkaran_midpoint(x_awal + 28, y_air, 1 + (u - 0.85) * 25, cip,
                                  pola="dither")


class Burung(Objek):
    """Sayap = kurva Bezier; sayap kanan = REFLEKSI sayap kiri."""

    def __init__(self):
        super().__init__("Burung", 8)
        self.kawanan = [(0, 108, 1.0), (14, 113, 0.8), (26, 104, 0.9), (40, 118, 0.65)]

    def gambar(self, kv, s):
        if s["gelap"] > 0.8:
            return
        T = s["T"]
        warna = gelapkan("#2b2b2b", s["gelap"], 0.3)
        cermin = tf.refleksi_sumbu_y()
        for i, (off, y_dasar, sk) in enumerate(self.kawanan):
            x = LEBAR + 20 - ((T * 14 + off) % (LEBAR + 60))
            y = y_dasar + 2.5 * math.sin(T * 1.3 + i)
            kepak = 3.2 * math.sin(T * 9 + i * 1.3)
            kiri = [(0, 0), (-2.5, 2 + kepak * 0.6), (-5, 2.5 + kepak), (-8, kepak * 0.8)]
            kanan = tf.terapkan(cermin, kiri)
            M = tf.kali(tf.translasi(x, y), tf.skala(sk))
            kv.kurva_bezier(*tf.terapkan(M, kiri), warna, n=8)
            kv.kurva_bezier(*tf.terapkan(M, kanan), warna, n=8)
            kv.set_piksel(x, y - 1, warna)


class GridKoordinat(Objek):
    """Menampilkan sistem koordinat dunia (titik asal di kiri-bawah)."""

    def __init__(self):
        super().__init__("Grid", 10)
        self.aktif = False

    def gambar(self, kv, s):
        for x in range(20, LEBAR, 20):
            kv.garis_dda(x, 0, x, TINGGI - 1, "#ffffff", putus=True)
        for y in range(20, TINGGI, 20):
            kv.garis_dda(0, y, LEBAR - 1, y, "#ffffff", putus=True)
        kv.garis_bresenham(0, 0, LEBAR - 1, 0, "#ff4040")          # sumbu-x
        kv.garis_bresenham(0, 0, 0, TINGGI - 1, "#40ff40")         # sumbu-y
        kv.garis_bresenham(0, HORIZON, LEBAR - 1, HORIZON, "#ffd040")


# ======================================================================
# Adegan (scene composition)
# ======================================================================
class Adegan:
    def __init__(self, sprite_awan, sprite_ikan):
        self.matahari = Matahari()
        self.awan = Awan(sprite_awan)
        self.grid = GridKoordinat()
        self.objek = [
            Langit(), Bintang(), self.matahari, Bulan(), self.awan, Gunung(),
            Laut(), Mercusuar(), SorotMercusuar(), BayanganPerahu(),
            Ikan(sprite_ikan), Perahu(), Burung(), self.grid,
        ]

    def tukar_z_matahari_awan(self):
        """Demo Z-order: menukar urutan lapisan matahari dan awan."""
        self.matahari.z, self.awan.z = self.awan.z, self.matahari.z

    def render(self, kv, T):
        s = suasana(T)
        for o in self.objek:
            o.perbarui(s)
        for o in sorted(self.objek, key=lambda o: o.z):   # painter's algorithm
            if o.aktif:
                o.gambar(kv, s)
        return s
