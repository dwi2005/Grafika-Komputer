"""
adegan.py
=========
Pemodelan objek 2D, komposisi adegan, LAYERING & Z-ORDER, serta TIMELINE.

Setiap objek memiliki nilai z. Tiap frame semua objek diurutkan dari z kecil
ke z besar lalu digambar berurutan (PAINTER'S ALGORITHM): objek yang
digambar belakangan menimpa objek di belakangnya.

  z = 0     Langit (gradasi warna, algoritma)
  z = 0.5   Bintang + bintang jatuh (algoritma DDA)
  z = 1     Matahari & bulan (Midpoint Circle/Ellipse + cahaya)
  z = 2     Awan (imported asset PNG)
  z = 2.5   Sorot mercusuar saat mengarah ke BELAKANG   <- Z-order dinamis
  z = 3     Latar: gunung, laut, pulau, mercusuar (imported asset PNG)
  z = 3.2   Kilau laut & pantulan cahaya (Bresenham + scanline)
  z = 3.5   Lampu mercusuar + sorot saat mengarah ke DEPAN
  z = 5     Bayangan kapal di air (refleksi sprite)
  z = 5.5   Lumba-lumba melompat + cipratan (PNG + elips + lingkaran)
  z = 6     Kapal nelayan (imported asset PNG)
  z = 7     Kawanan bebek (PNG, animasi frame/spritesheet)
  z = 8     Pantai, dermaga, lentera (algoritma)
  z = 8.5   Pohon kelapa (imported asset PNG)
  z = 10    Grid sistem koordinat (tombol G)

TIMELINE: satu siklus 48 detik lalu berulang
   0-14 s Siang | 14-26 s Senja | 26-40 s Malam | 40-48 s Fajar
"""

import math
import random

import pygame
import transformasi as tf
from grafika import (Kanvas, campur, kali_warna, redupkan, klem, titik_bezier,
                     titik_dda, buat_glow, tempel_cahaya, cahaya_poligon,
                     siapkan_sprite, warnai, gambar_sprite)

LEBAR, TINGGI = 960, 540
HORIZON = 159                 # garis cakrawala pada gambar latar (koordinat dunia)
LAMPU = (904, 287)            # posisi lampu mercusuar pada gambar latar
DURASI_SIKLUS = 48.0
PUTIH = (255, 255, 255)

# (detik, langit atas, langit bawah, gelap, tint daratan, tint awan)
KEYFRAME = [
    (0,  (60, 150, 245), (170, 222, 250), 0.00, (255, 255, 255), (255, 255, 255)),
    (12, (60, 150, 245), (170, 222, 250), 0.00, (255, 255, 255), (255, 255, 255)),
    (17, (80, 95, 170),  (255, 190, 140), 0.20, (255, 220, 195), (255, 215, 190)),
    (21, (60, 45, 110),  (250, 120, 80),  0.45, (225, 150, 140), (255, 160, 140)),
    (25, (25, 22, 60),   (110, 60, 90),   0.75, (120, 100, 130), (150, 120, 150)),
    (29, (8, 12, 38),    (30, 34, 80),    0.95, (70, 80, 125),   (70, 80, 120)),
    (38, (6, 9, 30),     (24, 30, 72),    1.00, (62, 72, 118),   (60, 70, 110)),
    (42, (40, 50, 120),  (200, 130, 140), 0.60, (150, 130, 160), (190, 150, 170)),
    (45, (90, 130, 210), (255, 200, 150), 0.25, (235, 215, 200), (255, 225, 200)),
    (48, (60, 150, 245), (170, 222, 250), 0.00, (255, 255, 255), (255, 255, 255)),
]


def nama_fase(t):
    if t < 14:
        return "Siang"
    if t < 26:
        return "Senja"
    if t < 40:
        return "Malam"
    return "Fajar"


def suasana(T):
    """Keadaan adegan pada waktu T: interpolasi linear antar KEYFRAME."""
    t = T % DURASI_SIKLUS
    for i in range(len(KEYFRAME) - 1):
        k0, k1 = KEYFRAME[i], KEYFRAME[i + 1]
        if k0[0] <= t < k1[0]:
            u = (t - k0[0]) / (k1[0] - k0[0])
            break
    return {
        "T": T, "t": t, "fase": nama_fase(t),
        "atas": campur(k0[1], k1[1], u),
        "bawah": campur(k0[2], k1[2], u),
        "gelap": k0[3] + (k1[3] - k0[3]) * u,
        "tint": campur(k0[4], k1[4], u),
        "tint_awan": campur(k0[5], k1[5], u),
    }


def warna_langit(s, y):
    return campur(s["bawah"], s["atas"], klem((y - HORIZON) / (TINGGI - HORIZON)) ** 0.85)


def malam(s, mulai=0.35, rentang=0.4):
    """Faktor 0..1 untuk benda yang menyala di malam hari."""
    return klem((s["gelap"] - mulai) / rentang)


def keadaan_matahari(t):
    """TRANSLASI posisi, SCALING jari-jari, dan warna matahari terhadap waktu."""
    if t <= 25:
        u = t / 25
        x, y = 300 + 330 * u, 470 - 360 * u ** 1.6
        r = 30 + 14 * u
        w = campur((255, 248, 200), (255, 120, 50), u ** 1.5)
    elif t >= 41:
        u = (t - 41) / 7
        x, y = 170 + 130 * u, 200 + 270 * u ** 0.8
        r = 44 - 14 * u
        w = campur((255, 140, 70), (255, 248, 200), u)
    else:
        return None
    return (x, y, r, w) if y + r > HORIZON else None


def keadaan_bulan(t):
    if not 27 <= t <= 44:
        return None
    s = (t - 27) / 17
    return 820 - 520 * s, 200 + 260 * math.sin(math.pi * s), 24


# ======================================================================
class Objek:
    def __init__(self, nama, z):
        self.nama, self.z, self.aktif = nama, z, True

    def perbarui(self, s):
        pass

    def gambar(self, kv, s):
        pass


# ======================================================================
# LANGIT & BENDA LANGIT
# ======================================================================
class Langit(Objek):
    def __init__(self):
        super().__init__("Langit", 0)

    def gambar(self, kv, s):
        # gradasi vertikal: interpolasi warna bawah -> atas, baris demi baris
        for y in range(HORIZON - 20, TINGGI):
            kv.span_layar(TINGGI - 1 - y, 0, LEBAR - 1, warna_langit(s, y))


class Bintang(Objek):
    def __init__(self):
        super().__init__("Bintang", 0.5)
        acak = random.Random(11)
        self.data = [(acak.uniform(0, LEBAR), acak.uniform(230, TINGGI - 2),
                      acak.uniform(0, 6.3), acak.choice((1, 1, 1, 1, 2, 2, 3)),
                      acak.uniform(0.5, 1.0)) for _ in range(190)]

    def gambar(self, kv, s):
        alfa = klem((s["gelap"] - 0.45) / 0.45)
        if alfa <= 0:
            return
        T = s["T"]
        for x, y, fase, ukuran, terang in self.data:
            langit = warna_langit(s, y)
            k = alfa * terang * (0.55 + 0.45 * math.sin(T * 2.5 + fase))
            w = campur(langit, (255, 252, 235), k)
            kv.set_piksel(x, y, w)
            if ukuran >= 2:                       # bintang berpendar (pola +)
                w2 = campur(langit, w, 0.55)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    kv.set_piksel(x + dx, y + dy, w2)
            if ukuran == 3:
                w3 = campur(langit, w, 0.25)
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                    kv.set_piksel(x + dx, y + dy, w3)

        # BINTANG JATUH: ekor digambar dari titik-titik algoritma DDA
        if 28 <= s["t"] <= 39:
            ke = int(T // 4)
            acak = random.Random(ke * 7919)
            if acak.random() < 0.7:
                p = (T % 4) / 0.9
                if p < 1.3:
                    x0, y0 = acak.uniform(300, 940), acak.uniform(400, 520)
                    sudut = math.radians(acak.uniform(200, 230))
                    dx, dy = math.cos(sudut), math.sin(sudut)
                    kepala = min(p, 1) * 170
                    ekor = max(0.0, kepala - 70 - 40 * min(p, 1))
                    pts = titik_dda(x0 + dx * ekor, y0 + dy * ekor,
                                    x0 + dx * kepala, y0 + dy * kepala)
                    pudar = 1 if p < 1 else (1.3 - p) / 0.3
                    for i, (px, py) in enumerate(pts):
                        f = (i / max(1, len(pts) - 1)) ** 2 * pudar * alfa
                        kv.set_piksel(px, py, campur(warna_langit(s, py), PUTIH, f))


class Matahari(Objek):
    def __init__(self):
        super().__init__("Matahari", 1)

    def gambar(self, kv, s):
        m = keadaan_matahari(s["t"])
        if not m:
            return
        x, y, r, w = m
        # cahaya pendar (additive): lingkaran-lingkaran midpoint bertumpuk
        tempel_cahaya(kv, buat_glow(int(r * 4.2), w, 0.55), x, y)
        # badan matahari: lingkaran midpoint konsentris -> gradasi tepi ke inti
        for i in range(6):
            rr = r * (1 - i * 0.09)
            kv.lingkaran_midpoint(x, y, rr, campur(w, (255, 255, 235), i / 5), isi=True)


class Bulan(Objek):
    KAWAH = [(-8, 6, 6, 4), (7, -5, 5, 4), (-2, -10, 4, 3), (10, 8, 3, 2), (-11, -3, 3, 2)]

    def __init__(self):
        super().__init__("Bulan", 1)

    def gambar(self, kv, s):
        b = keadaan_bulan(s["t"])
        if not b:
            return
        x, y, r = b
        tempel_cahaya(kv, buat_glow(r * 4, (120, 130, 170), 0.45), x, y)
        kv.lingkaran_midpoint(x, y, r, (236, 234, 214), isi=True)
        kv.lingkaran_midpoint(x + 3, y - 3, r - 4, (222, 220, 200), isi=True)
        for dx, dy, rx, ry in self.KAWAH:                  # kawah = elips midpoint
            kv.elips_midpoint(x + dx, y + dy, rx, ry, (196, 194, 178), isi=True)
            kv.elips_midpoint(x + dx, y + dy, rx, ry, (180, 178, 162))
        kv.lingkaran_midpoint(x, y, r, (205, 203, 185))     # tepi bulan


class Awan(Objek):
    """Imported asset PNG: TRANSLASI (melayang), SCALING, dan REFLEKSI."""

    def __init__(self, sprites):
        super().__init__("Awan", 2)
        # (indeks sprite, y, kecepatan, skala, dicerminkan?, offset)
        data = [(0, 452, 9, 0.80, False, 0), (1, 392, 14, 0.55, False, 420),
                (2, 500, 6, 0.65, True, 760), (0, 345, 18, 0.42, True, 220)]
        self.awan = [(siapkan_sprite(sprites[i], sk, cermin_x=c), y, v, off)
                     for i, y, v, sk, c, off in data]

    def gambar(self, kv, s):
        for img, y, v, off in self.awan:
            w = img.get_width()
            x = (s["T"] * v + off) % (LEBAR + w) - w / 2
            gambar_sprite(kv, img, x, y, tint=s["tint_awan"])


# ======================================================================
# MERCUSUAR
# ======================================================================
class SorotMercusuar(Objek):
    """
    Sorot lampu yang berputar. Efek putaran 3D = SCALING sumbu-x sebesar
    cos(sudut). Z-ORDER DINAMIS: saat sorot mengarah ke belakang (sin < 0)
    z = 2.5 sehingga tertutup gunung & menara; saat ke depan z = 3.5.
    Sorot dibagi 28 segmen dengan intensitas menurun -> gradasi memudar halus.
    """

    def __init__(self):
        super().__init__("Sorot Mercusuar", 3.5)

    def perbarui(self, s):
        self.sudut = s["T"] * 1.3
        self.z = 3.5 if math.sin(self.sudut) > 0 else 2.5

    def gambar(self, kv, s):
        n = malam(s)
        c = math.cos(self.sudut)
        if n <= 0 or abs(c) < 0.04:
            return
        M = tf.kali(tf.translasi(*LAMPU), tf.skala(c, 1))
        lebar = lambda l: 2.5 + l * 0.085
        daftar = []
        segmen = 28
        for i in range(segmen):
            l0, l1 = i * 20, (i + 1) * 20
            f = n * (1 - i / segmen) ** 1.6 * (0.6 + 0.4 * abs(c))
            luar = [(l0, -lebar(l0)), (l1, -lebar(l1)), (l1, lebar(l1)), (l0, lebar(l0))]
            dalam = [(l0, -lebar(l0) * .4), (l1, -lebar(l1) * .4),
                     (l1, lebar(l1) * .4), (l0, lebar(l0) * .4)]
            daftar.append((tf.terapkan(M, luar), redupkan((60, 55, 32), f)))
            daftar.append((tf.terapkan(M, dalam), redupkan((110, 102, 62), f)))
        cahaya_poligon(kv, daftar)


class LampuMercusuar(Objek):
    def __init__(self):
        super().__init__("Lampu Mercusuar", 3.5)

    def gambar(self, kv, s):
        n = malam(s, 0.3, 0.35)
        if n <= 0:
            return
        hadap = max(0.0, math.sin(s["T"] * 1.3))          # lebih terang saat menghadap kita
        tempel_cahaya(kv, buat_glow(70, (255, 215, 140), n * (0.45 + 0.4 * hadap)), *LAMPU)
        kv.lingkaran_midpoint(*LAMPU, 3, campur((200, 190, 150), (255, 250, 225), n), isi=True)


# ======================================================================
# LATAR (imported asset) & LAUT
# ======================================================================
class Latar(Objek):
    def __init__(self, sprite):
        super().__init__("Latar", 3)
        self.img = sprite

    def gambar(self, kv, s):
        kv.surface.blit(warnai(self.img, s["tint"]), (0, 0))


class KilauLaut(Objek):
    """
    Ombak berkilau (garis Bresenham yang DITRANSLASI terus) dengan perspektif:
    makin dekat ke penonton, jarak, panjang & kecepatan ombak makin besar.
    Ditambah pantulan matahari/bulan/lampu mercusuar. Digambar ke surface
    terpisah lalu digabung dengan blending ADDITIVE.
    """

    def __init__(self):
        super().__init__("Kilau Laut", 3.2)
        self.surf = pygame.Surface((LEBAR, HORIZON + 1))
        self.kv = Kanvas(self.surf)

    def gambar(self, kv, s):
        self.surf.fill((0, 0, 0))
        k_ = self.kv
        T, g = s["T"], s["gelap"]
        dasar = campur((235, 245, 255), s["bawah"], 0.45)
        terang_hari = 1 - 0.7 * g
        for k in range(18):
            d = k / 17
            y = HORIZON - 2 - (k ** 1.45) * 2.5
            jarak = 30 + 70 * d
            panjang = 4 + 18 * d
            geser = T * (4 + 16 * d) + k * 53
            w = redupkan(dasar, (0.06 + 0.12 * d) * terang_hari)
            j = 0
            x = -jarak
            while x < LEBAR + jarak:
                x = j * jarak + ((j * 37) % 23) * d * 3
                xx = (x + geser) % (LEBAR + jarak) - jarak
                yy = y + math.sin(T * 1.3 + j + k) * 0.8
                k_.garis_bresenham(xx, yy, xx + panjang, yy, w)
                if d > 0.55:
                    k_.garis_bresenham(xx + 2, yy - 1, xx + panjang - 2, yy - 1, redupkan(w, 0.6))
                j += 1

        def pantulan(xc, lebar0, lebar1, warna, intens):
            for y in range(HORIZON - 1, 0, -2):
                d = (HORIZON - y) / HORIZON
                half = (lebar0 + lebar1 * d) * (0.8 + 0.2 * math.sin(T * 2.3 + y * 0.7))
                c = redupkan(warna, intens * (1 - 0.55 * d))
                for m in range(3):
                    pusat = xc + math.sin(T * 1.7 + y * 0.35 + m * 2.1) * half * 0.8
                    pj = half * (0.35 + 0.25 * math.sin(T * 3 + y + m))
                    k_.garis_horizontal(pusat - pj, pusat + pj, y, c)

        m = keadaan_matahari(s["t"])
        if m and m[1] > 200:
            pantulan(m[0], m[2] * 0.5, m[2] * 2.2, m[3], 0.55 * klem((m[1] - 200) / 80))
        b = keadaan_bulan(s["t"])
        if b and b[1] > 230:
            pantulan(b[0], 4, 34, (150, 150, 130), 0.6 * klem((b[1] - 230) / 60))
        n = malam(s)
        if n > 0:                                  # pantulan lampu mercusuar
            for y in range(138, 60, -2):
                half = 2 + (138 - y) * 0.09
                x = LAMPU[0] + math.sin(T * 2 + y * 0.5) * 2.5
                k_.garis_horizontal(x - half, x + half, y,
                                    redupkan((150, 125, 60), n * (y - 50) / 90))
        kv.surface.blit(self.surf, (0, TINGGI - 1 - HORIZON),
                        special_flags=pygame.BLEND_RGB_ADD)


# ======================================================================
# KAPAL NELAYAN (imported asset) + BAYANGAN
# ======================================================================
SKALA_KAPAL = 0.78
JENDELA = [(178, 77, 194, 89), (197, 77, 211, 89), (214, 77, 226, 89)]  # piksel sprite


def keadaan_kapal(T):
    """TRANSLASI (gerak utama ke kanan), naik-turun ombak, ROTASI oleng."""
    x = (T * 24) % (LEBAR + 420) - 210
    y_air = 104 + 2.0 * math.sin(T * 1.9)
    sudut = 2.0 * math.sin(T * 1.4)
    pusat_y = y_air + 52 * SKALA_KAPAL          # garis air ada 52 px di bawah pusat sprite
    M = tf.kali(tf.translasi(x, pusat_y), tf.rotasi(sudut), tf.skala(SKALA_KAPAL))
    return x, y_air, pusat_y, sudut, M


def lokal_kapal(px, py):
    """Piksel sprite (y ke bawah) -> koordinat lokal model (pusat sprite, y ke atas)."""
    return px - 160, 80 - py


def matriks_bayangan(y_air, M):
    """
    Matriks bayangan kapal di air:
        Mr = Refleksi(garis y = y_air) . Skala_terhadap(1, 0.6, garis air) . M
    Titik kapal (M) dicerminkan terhadap garis air, lalu dipipihkan 0.6x.
    """
    return tf.kali(tf.refleksi_garis_horizontal(y_air),
                   tf.skala_terhadap(1, 0.6, 0, y_air), M)


class BayanganKapal(Objek):
    def __init__(self, sprite):
        super().__init__("Bayangan Kapal", 5)
        # gambar sprite dibalik atas-bawah (REFLEKSI) dan dipipihkan 0.6x (SCALING)
        self.img = siapkan_sprite(sprite, SKALA_KAPAL, cermin_y=True, sy=SKALA_KAPAL * 0.6)

    def gambar(self, kv, s):
        T = s["T"]
        x, y_air, _, _, M = keadaan_kapal(T)
        Mr = matriks_bayangan(y_air, M)
        # pusat bayangan = pusat kapal (titik lokal 0,0) yang ditransformasi Mr
        bx, by = tf.terapkan_titik(Mr, 0, 0)
        img = warnai(self.img, kali_warna((110, 140, 175), s["tint"]), 120)
        w, h = img.get_size()
        sx, sy = kv.ke_layar(bx, by)
        _, sy_air = kv.ke_layar(x, y_air)
        atas = sy - h // 2
        kv.surface.set_clip((0, sy_air, LEBAR, TINGGI - sy_air))
        for baris in range(0, h, 3):              # riak air: tiap strip digeser sinus
            dx = math.sin(T * 3 + baris * 0.25) * 2.5 * (baris / h + 0.3)
            kv.surface.blit(img, (int(sx - w // 2 + dx), atas + baris), (0, baris, w, 3))
        kv.surface.set_clip(None)
        n = malam(s)
        if n > 0:                                  # pantulan jendela menyala
            daftar = []
            for x0, y0, x1, y1 in JENDELA:
                # posisi jendela pada bayangan dihitung dengan matriks Mr
                cx, cy = tf.terapkan_titik(Mr, *lokal_kapal((x0 + x1) / 2, (y0 + y1) / 2))
                for k in range(8):
                    yy = cy + 4 - k * 5
                    half = 4 + k * 0.6 + math.sin(T * 3 + k) * 1.5
                    daftar.append(([(cx - half, yy), (cx + half, yy),
                                    (cx + half, yy - 2), (cx - half, yy - 2)],
                                   redupkan((140, 100, 40), n * (1 - k / 8))))
            cahaya_poligon(kv, daftar)


class Kapal(Objek):
    def __init__(self, sprite):
        super().__init__("Kapal", 6)
        self.img = siapkan_sprite(sprite, SKALA_KAPAL)

    def gambar(self, kv, s):
        T, tint = s["T"], s["tint"]
        x, y_air, pusat_y, sudut, M = keadaan_kapal(T)
        _, sy_air = kv.ke_layar(x, y_air)
        kv.surface.set_clip((0, 0, LEBAR, sy_air + 2))       # lunas tenggelam di air
        gambar_sprite(kv, self.img, x, pusat_y, sudut, tint=tint)
        n = malam(s)
        if n > 0:
            warna = campur((90, 90, 80), (255, 214, 130), n)
            for x0, y0, x1, y1 in JENDELA:                   # jendela menyala
                kotak = [lokal_kapal(x0, y0), lokal_kapal(x1, y0),
                         lokal_kapal(x1, y1), lokal_kapal(x0, y1)]
                kv.isi_poligon(tf.terapkan(M, kotak), warna)
            for px, py, r in ((157, 83, 6),):
                cx, cy = tf.terapkan_titik(M, *lokal_kapal(px, py))
                kv.lingkaran_midpoint(cx, cy, r * SKALA_KAPAL, warna, isi=True)
            cx, cy = tf.terapkan_titik(M, *lokal_kapal(200, 83))
            tempel_cahaya(kv, buat_glow(40, (255, 190, 100), 0.5 * n), cx, cy)
            kedip = 1 if int(T * 1.5) % 2 == 0 else 0.35     # lampu tiang berkedip
            cx, cy = tf.terapkan_titik(M, *lokal_kapal(172, 20))
            tempel_cahaya(kv, buat_glow(14, (255, 60, 50), n * kedip), cx, cy)
        kv.surface.set_clip(None)

        # buih di garis air & jejak ombak di belakang kapal
        buih = kali_warna((235, 242, 250), tint)
        for i in range(14):
            xx = x - 118 + i * 17 + (T * 30 % 17)
            yy = y_air + math.sin(T * 4 + i) * 1.2
            kv.garis_bresenham(xx, yy, xx + 8, yy, buih)
        daftar = []
        for k in range(10):
            jarak = 125 + k * 22
            f = (1 - k / 10) * 0.55
            for arah in (-1, 1):
                yy = y_air + arah * (2 + k * 1.6) - (3 if arah > 0 else 0)
                xx = x - jarak + math.sin(T * 2 + k) * 3
                daftar.append(([(xx, yy), (xx + 14, yy), (xx + 14, yy + 1.5), (xx, yy + 1.5)],
                               redupkan(buih, f)))
        cahaya_poligon(kv, daftar)


# ======================================================================
# LUMBA-LUMBA (imported asset) + CIPRATAN (algoritma)
# ======================================================================
class LumbaLumba(Objek):
    """TRANSLASI sepanjang lintasan parabola + ROTASI mengikuti arah gerak."""
    PERIODE, DURASI, X0, X1, Y_AIR, TINGGI_LOMPAT = 11.0, 2.2, 400, 590, 128, 90

    def __init__(self, sprite):
        super().__init__("Lumba-lumba", 5.5)
        self.img = siapkan_sprite(sprite, 0.62)
        acak = random.Random(5)
        self.tetes = [(acak.uniform(-70, 70), acak.uniform(70, 170), acak.uniform(1.5, 3))
                      for _ in range(18)]

    def cipratan(self, kv, s, xc, k, waktu):
        tint = s["tint"]
        # riak = elips midpoint (outline) yang membesar, digambar sebagai cahaya
        surf = pygame.Surface((260, 40))
        surf.fill((0, 0, 0))
        lokal = Kanvas(surf)
        for skala, f in ((1.0, 1.0), (0.62, 0.7)):
            rx = (12 + 105 * k) * skala
            c = redupkan(kali_warna((150, 165, 180), tint), f * (1 - k))
            lokal.elips_midpoint(130, 20, rx, rx * 0.17, c)
            lokal.elips_midpoint(130, 20, rx - 1, rx * 0.17 - 0.5, c)
        sx, sy = kv.ke_layar(xc, self.Y_AIR)
        kv.surface.blit(surf, (sx - 130, sy - 20), special_flags=pygame.BLEND_RGB_ADD)
        # tetesan air: gerak parabola (gravitasi), lingkaran midpoint terisi
        warna = kali_warna((225, 238, 250), tint)
        for vx, vy, r in self.tetes:
            px = xc + vx * waktu
            py = self.Y_AIR + vy * waktu - 0.5 * 420 * waktu * waktu
            if py > self.Y_AIR:
                kv.lingkaran_midpoint(px, py, r * (1 - 0.4 * k), warna, isi=True)

    def gambar(self, kv, s):
        p = s["T"] % self.PERIODE
        u = p / self.DURASI
        if u > 1.45:
            return
        if u <= 1:
            x = self.X0 + (self.X1 - self.X0) * u
            y = self.Y_AIR + self.TINGGI_LOMPAT * 4 * u * (1 - u)
            dy = self.TINGGI_LOMPAT * 4 * (1 - 2 * u)
            sudut = max(-58, min(58, math.degrees(math.atan2(dy, self.X1 - self.X0))))
            _, sy_air = kv.ke_layar(0, self.Y_AIR)
            kv.surface.set_clip((0, 0, LEBAR, sy_air))
            gambar_sprite(kv, self.img, x, y, sudut, tint=s["tint"])
            kv.surface.set_clip(None)
        if u < 0.4:
            self.cipratan(kv, s, self.X0, u / 0.4, p)
        if u > 0.85:
            self.cipratan(kv, s, self.X1, (u - 0.85) / 0.6, p - 0.85 * self.DURASI)


# ======================================================================
# KAWANAN BEBEK (imported asset, animasi spritesheet 5 frame)
# ======================================================================
class Bebek(Objek):
    URUTAN = [0, 4, 1, 2, 3, 2, 1, 4]       # urutan frame kepakan sayap (bolak-balik)

    def __init__(self, frames):
        super().__init__("Bebek", 7)
        self.frames = frames
        # (skala, y, offset, fase, terbang ke kanan? -> REFLEKSI)
        self.kawanan = [(0.50, 405, 0, 0.0, False), (0.42, 432, 70, 1.3, False),
                        (0.46, 378, 125, 2.1, False), (0.30, 470, 520, 0.7, True)]

    def gambar(self, kv, s):
        alfa = klem((0.75 - s["gelap"]) / 0.25)
        if alfa <= 0:
            return
        T = s["T"]
        for sk, y0, off, fase, kanan in self.kawanan:
            if kanan:
                x = -100 + (T * 40 + off) % (LEBAR + 250)
            else:
                x = LEBAR + 100 - (T * 55 + off) % (LEBAR + 250)
            y = y0 + 6 * math.sin(T * 1.1 + fase)
            f = self.URUTAN[int(T * 12 + fase * 3) % len(self.URUTAN)]
            img = siapkan_sprite(self.frames[f], sk, cermin_x=kanan)
            gambar_sprite(kv, img, x, y, tint=s["tint_awan"],
                          alpha=None if alfa >= 1 else 255 * alfa)


# ======================================================================
# PANTAI, DERMAGA, LENTERA, POHON KELAPA (semua algoritma)
# ======================================================================
FG_W, FG_H = 620, 420


def y_dermaga(x):
    return 92 + (x - 140) * 0.045


def tebal_dermaga(x):
    return 9 - (x - 140) * 0.006


LENTERA_X = 575
TEPI_PASIR = titik_bezier((0, 168), (80, 172), (190, 100), (330, 0), 46)


def normal_kurva(pts, i):
    a = pts[max(0, i - 1)]
    b = pts[min(len(pts) - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    p = math.hypot(dx, dy) or 1
    return dy / p, -dx / p          # mengarah ke luar (laut)


def dalam_poligon(x, y, poli):
    dalam = False
    j = len(poli) - 1
    for i in range(len(poli)):
        xi, yi = poli[i]
        xj, yj = poli[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dalam = not dalam
        j = i
    return dalam


class Pantai(Objek):
    def __init__(self):
        super().__init__("Pantai & Dermaga", 8)
        self.surf = pygame.Surface((FG_W, FG_H), pygame.SRCALPHA)
        self.surf.fill((0, 0, 0, 0))
        self.bangun(Kanvas(self.surf))

    def bangun(self, kv):
        """Lapisan statis digambar SEKALI (lalu hanya diwarnai ulang tiap frame)."""
        acak = random.Random(3)
        # --- pasir: poligon scanline + gradasi pasir basah di tepi
        poli = [(0, 0)] + TEPI_PASIR
        kv.isi_poligon(poli, (226, 200, 150, 255))
        for o in range(14, -1, -1):
            pts = []
            for i, (x, y) in enumerate(TEPI_PASIR):
                nx, ny = normal_kurva(TEPI_PASIR, i)
                pts.append((x - nx * o, y - ny * o))
            c = campur((160, 128, 90), (226, 200, 150), o / 14)
            for i in range(len(pts) - 1):
                kv.garis_bresenham(*pts[i], *pts[i + 1], c + (255,))
        for _ in range(1600):                                 # tekstur butir pasir
            x, y = acak.uniform(0, 330), acak.uniform(0, 168)
            if dalam_poligon(x, y, poli):
                d = acak.randint(-18, 14)
                kv.set_piksel(x, y, (226 + d, 200 + d, 150 + d, 255))
        # batu-batu: elips midpoint + sorotan
        for x, y, rx, ry in ((42, 70, 26, 13), (75, 52, 14, 8), (214, 24, 19, 9)):
            kv.elips_midpoint(x, y, rx, ry, (96, 92, 88, 255), isi=True)
            kv.elips_midpoint(x - rx * 0.2, y + ry * 0.25, rx * 0.65, ry * 0.5,
                              (132, 128, 120, 255), isi=True)
            kv.elips_midpoint(x, y, rx, ry, (62, 58, 55, 255))

        # --- dermaga (perspektif: makin ke kanan makin jauh & kecil)
        kayu_atas, kayu_depan = (150, 110, 70, 255), (96, 66, 40, 255)
        for x in (160, 230, 300, 370, 440, 510, 585):          # tiang penyangga
            lb = 9 - (x - 140) * 0.008
            atas, bawah = y_dermaga(x) - 6, 28 + (x - 140) * 0.05
            kv.isi_poligon([(x - lb / 2, bawah), (x + lb / 2, bawah),
                            (x + lb / 2, atas), (x - lb / 2, atas)], (78, 54, 34, 255))
            kv.isi_poligon([(x - lb / 2, bawah), (x - lb / 6, bawah),
                            (x - lb / 6, atas), (x - lb / 2, atas)], (110, 80, 52, 255))
            kv.isi_poligon([(x - lb / 2, bawah - 22), (x + lb / 2, bawah - 22),
                            (x + lb / 2, bawah), (x - lb / 2, bawah)],
                           (40, 60, 80, 150), pola="garis")         # bayangan tiang
            kv.elips_midpoint(x, bawah, lb * 1.2, 2, (200, 220, 235, 200))   # riak
        x0, x1 = 140, 610
        kv.isi_poligon([(x0, y_dermaga(x0) - 7), (x1, y_dermaga(x1) - 5),
                        (x1, y_dermaga(x1)), (x0, y_dermaga(x0))], kayu_depan)
        kv.isi_poligon([(x0, y_dermaga(x0)), (x1, y_dermaga(x1)),
                        (x1, y_dermaga(x1) + tebal_dermaga(x1)),
                        (x0, y_dermaga(x0) + tebal_dermaga(x0))], kayu_atas)
        for x in range(146, x1, 11):                           # papan: garis Bresenham
            kv.garis_bresenham(x, y_dermaga(x), x + 2, y_dermaga(x) + tebal_dermaga(x),
                               (112, 80, 50, 255))
        kv.garis_bresenham(x0, y_dermaga(x0), x1, y_dermaga(x1), (184, 142, 96, 255))
        kv.garis_bresenham(x0, y_dermaga(x0) - 7, x1, y_dermaga(x1) - 5, (60, 40, 24, 255))
        # pagar tali: tiang kecil + tali kurva Bezier yang melengkung
        tiang = list(range(150, 560, 82))
        for x in tiang:
            kv.garis_tebal(x, y_dermaga(x), x, y_dermaga(x) + 22, 3, (88, 62, 40, 255))
        for a, b in zip(tiang, tiang[1:]):
            pa, pb = (a, y_dermaga(a) + 20), (b, y_dermaga(b) + 20)
            for dy in (0, -1):
                kv.kurva_bezier((pa[0], pa[1] + dy), (a + 25, pa[1] - 9 + dy),
                                (b - 25, pb[1] - 9 + dy), (pb[0], pb[1] + dy),
                                (205, 185, 145, 255))
        # tiang lentera
        yl = y_dermaga(LENTERA_X)
        kv.garis_tebal(LENTERA_X, yl, LENTERA_X, yl + 72, 4, (45, 45, 52, 255))
        kv.isi_poligon([(LENTERA_X - 9, yl + 70), (LENTERA_X + 9, yl + 70),
                        (LENTERA_X, yl + 81)], (40, 40, 46, 255))
        kv.isi_poligon([(LENTERA_X - 7, yl + 54), (LENTERA_X + 7, yl + 54),
                        (LENTERA_X + 7, yl + 56), (LENTERA_X - 7, yl + 56)], (40, 40, 46, 255))


    def gambar(self, kv, s):
        T, tint = s["T"], s["tint"]
        # buih ombak di tepi pantai (garis putus-putus bergerak & mengembang)
        buih = kali_warna((238, 244, 250), tint)
        for lapis, (jarak, terang) in enumerate(((4, 1.0), (11 + 4 * math.sin(T * 1.4), 0.55))):
            geser = int(T * (6 + lapis * 3))
            c = campur(kali_warna((40, 110, 160), tint), buih, terang)
            for i in range(len(TEPI_PASIR) - 1):
                if (i + geser) % 4 >= 2:
                    continue
                (xa, ya), (xb, yb) = TEPI_PASIR[i], TEPI_PASIR[i + 1]
                na, nb = normal_kurva(TEPI_PASIR, i), normal_kurva(TEPI_PASIR, i + 1)
                kv.garis_bresenham(xa + na[0] * jarak, ya + na[1] * jarak,
                                   xb + nb[0] * jarak, yb + nb[1] * jarak, c)
        kv.surface.blit(warnai(self.surf, tint), (0, TINGGI - FG_H))
        # kaca lentera & cahayanya
        n = malam(s, 0.3, 0.35)
        yl = y_dermaga(LENTERA_X)
        kaca = campur(kali_warna((200, 215, 210), tint), (255, 236, 170), n)
        kv.isi_poligon([(LENTERA_X - 6, yl + 57), (LENTERA_X + 6, yl + 57),
                        (LENTERA_X + 6, yl + 69), (LENTERA_X - 6, yl + 69)], kaca)
        if n > 0:
            tempel_cahaya(kv, buat_glow(55, (255, 200, 110), 0.75 * n), LENTERA_X, yl + 63)
            daftar = []
            for k in range(9):                                 # pantulan lentera di air
                yy = 40 - k * 4
                half = 3 + k * 0.7 + math.sin(T * 3 + k) * 1.5
                daftar.append(([(LENTERA_X - half, yy), (LENTERA_X + half, yy),
                                (LENTERA_X + half, yy - 2), (LENTERA_X - half, yy - 2)],
                               redupkan((150, 110, 50), n * (1 - k / 9))))
            cahaya_poligon(kv, daftar)


class PohonKelapa(Objek):
    """
    Imported asset PNG (assets/pohon_kelapa.png), diam di pantai.
    Diletakkan dengan TRANSLASI: pangkal batang ditempatkan di titik PANGKAL_DUNIA.
    """
    PANGKAL_SPRITE = (193, 377)     # piksel pangkal batang pada gambar
    PANGKAL_DUNIA = (165, 48)       # letak pangkal batang di pantai

    def __init__(self, sprite):
        super().__init__("Pohon Kelapa", 8.5)
        self.img = sprite
        w, h = sprite.get_size()
        px, py = self.PANGKAL_SPRITE
        bx, by = self.PANGKAL_DUNIA
        self.pusat = (bx + w / 2 - px, by + py - h / 2)   # pusat gambar di koordinat dunia

    def gambar(self, kv, s):
        gambar_sprite(kv, self.img, *self.pusat, tint=s["tint"])


# ======================================================================
class GridKoordinat(Objek):
    def __init__(self):
        super().__init__("Grid", 10)
        self.aktif = False

    def gambar(self, kv, s):
        for x in range(60, LEBAR, 60):
            kv.garis_dda(x, 0, x, TINGGI - 1, (255, 255, 255), putus=4)
        for y in range(60, TINGGI, 60):
            kv.garis_dda(0, y, LEBAR - 1, y, (255, 255, 255), putus=4)
        kv.garis_dda(0, HORIZON, LEBAR - 1, HORIZON, (255, 220, 60), putus=8)
        for d in (0, 1):
            kv.garis_bresenham(0, d, LEBAR - 1, d, (255, 70, 70))     # sumbu-x
            kv.garis_bresenham(d, 0, d, TINGGI - 1, (70, 255, 70))    # sumbu-y


# ======================================================================
class Adegan:
    def __init__(self, aset):
        self.matahari = Matahari()
        self.awan = Awan(aset["awan"])
        self.grid = GridKoordinat()
        self.objek = [
            Langit(), Bintang(), self.matahari, Bulan(), self.awan,
            SorotMercusuar(), Latar(aset["latar"]), KilauLaut(), LampuMercusuar(),
            BayanganKapal(aset["kapal"]), LumbaLumba(aset["lumba"]),
            Kapal(aset["kapal"]), Bebek(aset["bebek"]), Pantai(), PohonKelapa(aset["pohon"]),
            self.grid,
        ]

    def tukar_z_matahari_awan(self):
        """Demo Z-order: menukar lapisan matahari dan awan."""
        self.matahari.z, self.awan.z = self.awan.z, self.matahari.z

    def render(self, kv, T):
        s = suasana(T)
        for o in self.objek:
            o.perbarui(s)
        for o in sorted(self.objek, key=lambda o: o.z):     # painter's algorithm
            if o.aktif:
                o.gambar(kv, s)
        return s
