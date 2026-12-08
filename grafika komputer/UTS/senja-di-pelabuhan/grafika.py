"""
grafika.py
==========
Modul inti grafika berbasis PIKSEL (raster).

Semua gambar dibuat dengan menyalakan piksel satu per satu pada sebuah
"framebuffer" (array 2D warna). Tidak memakai fungsi gambar bawaan library,
melainkan algoritma grafika komputer dasar:

  * Sistem koordinat & piksel  -> set_piksel(), konversi dunia -> layar
  * Algoritma garis DDA        -> garis_dda()
  * Algoritma garis Bresenham  -> garis_bresenham()
  * Midpoint Circle            -> lingkaran_midpoint()
  * Poligon (outline + scanline fill) -> garis_poligon(), isi_poligon()
  * Kurva Bezier kubik         -> kurva_bezier()
  * Imported asset (sprite PNG) dengan transformasi -> blit_sprite()

SISTEM KOORDINAT
----------------
  Koordinat DUNIA (dipakai saat mendesain objek) seperti kartesius:
      titik (0,0) di KIRI-BAWAH, sumbu-x ke kanan, sumbu-y ke ATAS.
  Koordinat LAYAR (array piksel):
      titik (0,0) di KIRI-ATAS, sumbu-y ke BAWAH.
  Konversi:  x_layar = x_dunia
             y_layar = (tinggi - 1) - y_dunia
"""

import math
from functools import lru_cache

from transformasi import terapkan_titik, invers


# ======================================================================
# Utilitas warna (format "#rrggbb")
# ======================================================================
def _klem(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def rgb(r, g, b):
    return "#%02x%02x%02x" % (_klem(int(round(r))), _klem(int(round(g))),
                              _klem(int(round(b))))


@lru_cache(maxsize=None)
def hex_ke_rgb(w):
    return int(w[1:3], 16), int(w[3:5], 16), int(w[5:7], 16)


@lru_cache(maxsize=65536)
def _campur(w1, w2, t):
    a, b = hex_ke_rgb(w1), hex_ke_rgb(w2)
    return rgb(a[0] + (b[0] - a[0]) * t,
               a[1] + (b[1] - a[1]) * t,
               a[2] + (b[2] - a[2]) * t)


def campur(w1, w2, t):
    """Interpolasi linear dua warna. t=0 -> w1, t=1 -> w2."""
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    t = round(t * 64) / 64          # dibulatkan agar cache efektif
    if t == 0:
        return w1
    if t == 1:
        return w2
    return _campur(w1, w2, t)


WARNA_MALAM = "#0a0c22"


def gelapkan(w, gelap, kekuatan=0.75):
    """Menggelapkan warna sesuai tingkat malam (0 = siang, 1 = malam)."""
    return campur(w, WARNA_MALAM, gelap * kekuatan)


# ======================================================================
# Kanvas / Framebuffer
# ======================================================================
class Kanvas:
    def __init__(self, lebar, tinggi, warna="#000000"):
        self.lebar = lebar
        self.tinggi = tinggi
        self.piksel = [[warna] * lebar for _ in range(tinggi)]

    # ---------------- sistem koordinat & piksel ----------------
    def ke_layar(self, x, y):
        """Konversi koordinat dunia (y ke atas) -> koordinat layar (y ke bawah)."""
        return int(round(x)), self.tinggi - 1 - int(round(y))

    def set_piksel(self, x, y, warna, pola=None):
        """Menyalakan SATU piksel di koordinat dunia (x, y)."""
        sx = int(round(x))
        sy = self.tinggi - 1 - int(round(y))
        if 0 <= sx < self.lebar and 0 <= sy < self.tinggi:
            if pola and (sx + sy) & 1:      # pola "dither" = papan catur
                return
            self.piksel[sy][sx] = warna

    def isi_baris_layar(self, sy, warna):
        if 0 <= sy < self.tinggi:
            self.piksel[sy] = [warna] * self.lebar

    def _span_layar(self, sy, xa, xb, warna, pola=None):
        """Mengisi deretan piksel horizontal (dipakai scanline fill)."""
        if sy < 0 or sy >= self.tinggi:
            return
        xa = max(0, xa)
        xb = min(self.lebar - 1, xb)
        if xa > xb:
            return
        baris = self.piksel[sy]
        if pola is None:
            baris[xa:xb + 1] = [warna] * (xb - xa + 1)
        else:
            mulai = xa if (xa + sy) % 2 == 0 else xa + 1
            for x in range(mulai, xb + 1, 2):
                baris[x] = warna

    def garis_horizontal(self, x0, x1, y, warna, pola=None):
        if x0 > x1:
            x0, x1 = x1, x0
        sy = self.tinggi - 1 - int(round(y))
        self._span_layar(sy, int(round(x0)), int(round(x1)), warna, pola)

    # ---------------- ALGORITMA GARIS: DDA ----------------
    def garis_dda(self, x0, y0, x1, y1, warna, putus=False):
        """
        Digital Differential Analyzer.
        Jumlah langkah = selisih terbesar (|dx| atau |dy|).
        Setiap langkah x bertambah dx/langkah dan y bertambah dy/langkah
        (bilangan pecahan), lalu dibulatkan ke piksel terdekat.
        putus=True -> garis putus-putus (dipakai untuk grid koordinat).
        """
        dx = x1 - x0
        dy = y1 - y0
        langkah = int(max(abs(dx), abs(dy)))
        if langkah == 0:
            self.set_piksel(x0, y0, warna)
            return
        x_inc = dx / langkah
        y_inc = dy / langkah
        x, y = x0, y0
        for i in range(langkah + 1):
            if not putus or (i // 2) % 2 == 0:
                self.set_piksel(x, y, warna)
            x += x_inc
            y += y_inc

    # ---------------- ALGORITMA GARIS: BRESENHAM ----------------
    def garis_bresenham(self, x0, y0, x1, y1, warna, pola=None):
        """
        Algoritma Bresenham (versi umum untuk semua oktan).
        Hanya memakai operasi bilangan BULAT (penjumlahan & perbandingan),
        sehingga lebih cepat daripada DDA. Variabel 'err' adalah parameter
        keputusan untuk memilih piksel berikutnya.
        """
        x0, y0, x1, y1 = (int(round(x0)), int(round(y0)),
                          int(round(x1)), int(round(y1)))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_piksel(x0, y0, warna, pola)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    # ---------------- ALGORITMA LINGKARAN: MIDPOINT ----------------
    def lingkaran_midpoint(self, xc, yc, r, warna, isi=False, pola=None):
        """
        Midpoint Circle Algorithm.
        Menghitung titik pada 1/8 lingkaran (oktan), lalu 7 oktan lainnya
        didapat dari SIMETRI. Parameter keputusan p:
            p awal = 1 - r
            jika p < 0  -> p += 2x + 1          (pilih piksel E)
            jika p >= 0 -> y -= 1, p += 2(x-y) + 1 (pilih piksel SE)
        isi=True -> lingkaran diisi dengan garis horizontal antar titik simetri.
        """
        xc, yc, r = int(round(xc)), int(round(yc)), int(round(r))
        if r <= 0:
            self.set_piksel(xc, yc, warna, pola)
            return
        x, y = 0, r
        p = 1 - r
        while x <= y:
            if isi:
                self.garis_horizontal(xc - x, xc + x, yc + y, warna, pola)
                self.garis_horizontal(xc - x, xc + x, yc - y, warna, pola)
                self.garis_horizontal(xc - y, xc + y, yc + x, warna, pola)
                self.garis_horizontal(xc - y, xc + y, yc - x, warna, pola)
            else:
                for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                               (x, -y), (y, -x), (-x, -y), (-y, -x)):
                    self.set_piksel(xc + px, yc + py, warna, pola)
            x += 1
            if p < 0:
                p += 2 * x + 1
            else:
                y -= 1
                p += 2 * (x - y) + 1

    # ---------------- POLIGON ----------------
    def garis_poligon(self, titik, warna):
        """Outline poligon: sambungkan setiap titik dengan garis Bresenham."""
        n = len(titik)
        for i in range(n):
            x0, y0 = titik[i]
            x1, y1 = titik[(i + 1) % n]
            self.garis_bresenham(x0, y0, x1, y1, warna)

    def isi_poligon(self, titik, warna, pola=None):
        """
        Scanline Polygon Fill.
        Untuk setiap baris y, cari titik potong dengan semua sisi poligon,
        urutkan nilai x-nya, lalu isi piksel di antara pasangan titik potong.
        """
        ys = [p[1] for p in titik]
        y_min = max(0, int(math.ceil(min(ys))))
        y_max = min(self.tinggi - 1, int(math.floor(max(ys))))
        n = len(titik)
        for y in range(y_min, y_max + 1):
            potong = []
            for i in range(n):
                x1, y1 = titik[i]
                x2, y2 = titik[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    potong.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            potong.sort()
            sy = self.tinggi - 1 - y
            for k in range(0, len(potong) - 1, 2):
                self._span_layar(sy, int(round(potong[k])),
                                 int(round(potong[k + 1])), warna, pola)

    # ---------------- KURVA BEZIER ----------------
    @staticmethod
    def titik_bezier(p0, p1, p2, p3, n=12):
        """B(t) = (1-t)^3 P0 + 3(1-t)^2 t P1 + 3(1-t) t^2 P2 + t^3 P3"""
        hasil = []
        for i in range(n + 1):
            t = i / n
            a = (1 - t) ** 3
            b = 3 * (1 - t) ** 2 * t
            c = 3 * (1 - t) * t ** 2
            d = t ** 3
            hasil.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                          a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
        return hasil

    def kurva_bezier(self, p0, p1, p2, p3, warna, n=12):
        """Kurva Bezier kubik digambar sebagai rangkaian garis Bresenham."""
        pts = self.titik_bezier(p0, p1, p2, p3, n)
        for i in range(len(pts) - 1):
            self.garis_bresenham(pts[i][0], pts[i][1],
                                 pts[i + 1][0], pts[i + 1][1], warna)

    # ---------------- IMPORTED ASSET (sprite PNG) ----------------
    def blit_sprite(self, sprite, M, ubah_warna=None, pola=None):
        """
        Menggambar sprite (hasil impor file PNG) dengan matriks transformasi M.
        Memakai INVERSE MAPPING: untuk tiap piksel tujuan, cari piksel asal
        di sprite dengan matriks invers M^-1 (nearest neighbour). Cara ini
        membuat sprite bisa ditranslasi, dirotasi, di-skala, dan direfleksi
        tanpa lubang.
        sprite: list baris (atas -> bawah), isi warna "#rrggbb" atau None
                (None = transparan).
        """
        h = len(sprite)
        w = len(sprite[0])
        sudut = [terapkan_titik(M, x, y) for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
        xs = [p[0] for p in sudut]
        ys = [p[1] for p in sudut]
        x0 = max(0, int(math.floor(min(xs))))
        x1 = min(self.lebar - 1, int(math.ceil(max(xs))))
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.tinggi - 1, int(math.ceil(max(ys))))
        Mi = invers(M)
        a, b, c = Mi[0]
        d, e, f = Mi[1]
        for wy in range(y0, y1 + 1):
            sy = self.tinggi - 1 - wy
            baris = self.piksel[sy]
            py = wy + 0.5
            for wx in range(x0, x1 + 1):
                if pola and (wx + sy) & 1:
                    continue
                px = wx + 0.5
                u = a * px + b * py + c
                v = d * px + e * py + f
                if 0 <= u < w and 0 <= v < h:
                    warna = sprite[h - 1 - int(v)][int(u)]
                    if warna is not None:
                        baris[wx] = ubah_warna(warna) if ubah_warna else warna

    # ---------------- keluaran ke tkinter ----------------
    def ke_string_tk(self):
        """Format data untuk tkinter.PhotoImage.put(): '{#.. #..} {#.. #..}'"""
        return " ".join("{" + " ".join(baris) + "}" for baris in self.piksel)
