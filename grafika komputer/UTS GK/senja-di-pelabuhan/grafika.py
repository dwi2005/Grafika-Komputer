"""
grafika.py
==========
Modul inti grafika: semua bentuk digambar dengan ALGORITMA GRAFIKA KOMPUTER
yang ditulis sendiri. Pygame hanya dipakai untuk menyalakan piksel
(set_at) dan mengisi deretan piksel horizontal (fill selebar 1 baris).
Fungsi gambar bawaan pygame.draw TIDAK dipakai.

Isi modul:
  * Sistem koordinat dunia <-> layar     -> Kanvas.ke_layar()
  * Algoritma garis DDA                  -> Kanvas.garis_dda()
  * Algoritma garis Bresenham            -> Kanvas.garis_bresenham()
  * Midpoint Circle                      -> Kanvas.lingkaran_midpoint()
  * Midpoint Ellipse                     -> Kanvas.elips_midpoint()
  * Poligon (outline & scanline fill)    -> Kanvas.garis_poligon(), isi_poligon()
  * Kurva Bezier kubik                   -> titik_bezier(), Kanvas.kurva_bezier()
  * Gradasi warna (interpolasi linear)   -> campur(), Kanvas.gradien_vertikal()

SISTEM KOORDINAT
  Koordinat DUNIA (dipakai saat mendesain objek) seperti kartesius:
      (0,0) di KIRI-BAWAH layar, sumbu-x ke kanan, sumbu-y ke ATAS.
  Koordinat LAYAR (pygame):
      (0,0) di KIRI-ATAS layar, sumbu-y ke BAWAH.
  Konversi:  x_layar = x_dunia
             y_layar = (tinggi - 1) - y_dunia
"""

import math
import pygame


# ======================================================================
# Utilitas warna (r, g, b)
# ======================================================================
def _k(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def campur(c1, c2, t):
    """Interpolasi linear dua warna: t=0 -> c1, t=1 -> c2."""
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return (_k(c1[0] + (c2[0] - c1[0]) * t),
            _k(c1[1] + (c2[1] - c1[1]) * t),
            _k(c1[2] + (c2[2] - c1[2]) * t))


def kali_warna(c, tint):
    """Mewarnai (multiply) warna c dengan warna tint (dipakai untuk siang/malam)."""
    return (_k(c[0] * tint[0] / 255), _k(c[1] * tint[1] / 255), _k(c[2] * tint[2] / 255))


def redupkan(c, f):
    """Mengalikan kecerahan warna dengan faktor f (0..1)."""
    return (_k(c[0] * f), _k(c[1] * f), _k(c[2] * f))


def klem(v, a=0.0, b=1.0):
    return a if v < a else (b if v > b else v)


# ======================================================================
# Kurva Bezier kubik
# ======================================================================
def titik_bezier(p0, p1, p2, p3, n=20):
    """
    B(t) = (1-t)^3 P0 + 3(1-t)^2 t P1 + 3(1-t) t^2 P2 + t^3 P3 ,  0 <= t <= 1
    Mengembalikan n+1 titik di sepanjang kurva.
    """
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


def titik_dda(x0, y0, x1, y1):
    """Daftar titik garis menurut algoritma DDA (dipakai juga untuk ekor bintang jatuh)."""
    dx, dy = x1 - x0, y1 - y0
    langkah = int(max(abs(dx), abs(dy)))
    if langkah == 0:
        return [(x0, y0)]
    xi, yi = dx / langkah, dy / langkah
    return [(x0 + xi * i, y0 + yi * i) for i in range(langkah + 1)]


# ======================================================================
# Kanvas: pembungkus Surface pygame dengan sistem koordinat dunia
# ======================================================================
class Kanvas:
    def __init__(self, surface):
        self.surface = surface
        self.lebar, self.tinggi = surface.get_size()

    # ---------------- sistem koordinat & piksel ----------------
    def ke_layar(self, x, y):
        """Koordinat dunia (y ke atas) -> koordinat layar (y ke bawah)."""
        return int(round(x)), self.tinggi - 1 - int(round(y))

    def set_piksel(self, x, y, warna):
        """Menyalakan SATU piksel pada koordinat dunia (x, y)."""
        sx = int(round(x))
        sy = self.tinggi - 1 - int(round(y))
        if 0 <= sx < self.lebar and 0 <= sy < self.tinggi:
            self.surface.set_at((sx, sy), warna)

    def span_layar(self, sy, xa, xb, warna):
        """Mengisi deretan piksel horizontal xa..xb pada baris layar sy."""
        if sy < 0 or sy >= self.tinggi:
            return
        if xa < 0:
            xa = 0
        if xb > self.lebar - 1:
            xb = self.lebar - 1
        if xa <= xb:
            self.surface.fill(warna, (xa, sy, xb - xa + 1, 1))

    def garis_horizontal(self, x0, x1, y, warna):
        if x0 > x1:
            x0, x1 = x1, x0
        self.span_layar(self.tinggi - 1 - int(round(y)),
                        int(round(x0)), int(round(x1)), warna)

    # ---------------- ALGORITMA GARIS: DDA ----------------
    def garis_dda(self, x0, y0, x1, y1, warna, putus=0):
        """
        Digital Differential Analyzer.
          langkah = max(|dx|, |dy|)
          x += dx/langkah ; y += dy/langkah  (bilangan pecahan, lalu dibulatkan)
        putus > 0 -> garis putus-putus dengan panjang ruas = putus piksel.
        """
        for i, (x, y) in enumerate(titik_dda(x0, y0, x1, y1)):
            if putus and (i // putus) % 2:
                continue
            self.set_piksel(x, y, warna)

    # ---------------- ALGORITMA GARIS: BRESENHAM ----------------
    def garis_bresenham(self, x0, y0, x1, y1, warna):
        """
        Bresenham untuk semua oktan. Hanya operasi bilangan BULAT.
        'err' adalah parameter keputusan untuk memilih piksel berikutnya.
        """
        x0, y0 = int(round(x0)), int(round(y0))
        x1, y1 = int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        H = self.tinggi - 1
        W = self.lebar
        set_at = self.surface.set_at
        while True:
            if 0 <= x0 < W and 0 <= H - y0 <= H:
                set_at((x0, H - y0), warna)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def garis_tebal(self, x0, y0, x1, y1, tebal, warna):
        """Garis tebal = poligon persegi panjang di sekeliling garis (vektor normal)."""
        dx, dy = x1 - x0, y1 - y0
        p = math.hypot(dx, dy) or 1
        nx, ny = -dy / p * tebal / 2, dx / p * tebal / 2
        self.isi_poligon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], warna)

    # ---------------- ALGORITMA LINGKARAN: MIDPOINT ----------------
    def lingkaran_midpoint(self, xc, yc, r, warna, isi=False):
        """
        Midpoint Circle Algorithm.
        Hitung 1/8 lingkaran, 7 oktan lain dari SIMETRI.
          p awal = 1 - r
          p <  0 -> pilih E  : p += 2x + 1
          p >= 0 -> pilih SE : y -= 1 ; p += 2(x - y) + 1
        isi=True -> diisi garis horizontal di antara titik-titik simetri.
        """
        xc, yc, r = int(round(xc)), int(round(yc)), int(round(r))
        if r <= 0:
            self.set_piksel(xc, yc, warna)
            return
        x, y, p = 0, r, 1 - r
        H = self.tinggi - 1
        while x <= y:
            if isi:
                self.span_layar(H - (yc + y), xc - x, xc + x, warna)
                self.span_layar(H - (yc - y), xc - x, xc + x, warna)
                self.span_layar(H - (yc + x), xc - y, xc + y, warna)
                self.span_layar(H - (yc - x), xc - y, xc + y, warna)
            else:
                for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                               (x, -y), (y, -x), (-x, -y), (-y, -x)):
                    self.set_piksel(xc + px, yc + py, warna)
            x += 1
            if p < 0:
                p += 2 * x + 1
            else:
                y -= 1
                p += 2 * (x - y) + 1

    # ---------------- ALGORITMA ELIPS: MIDPOINT ----------------
    def elips_midpoint(self, xc, yc, rx, ry, warna, isi=False):
        """
        Midpoint Ellipse Algorithm (dua region).
        Region 1: kemiringan > -1 (x bertambah tiap langkah)
        Region 2: kemiringan < -1 (y berkurang tiap langkah)
        Simetri 4 kuadran.
        """
        xc, yc = int(round(xc)), int(round(yc))
        rx, ry = max(1, int(round(rx))), max(1, int(round(ry)))
        rx2, ry2 = rx * rx, ry * ry
        x, y = 0, ry
        dx, dy = 0, 2 * rx2 * y
        H = self.tinggi - 1

        def plot(x, y):
            if isi:
                self.span_layar(H - (yc + y), xc - x, xc + x, warna)
                self.span_layar(H - (yc - y), xc - x, xc + x, warna)
            else:
                for px, py in ((x, y), (-x, y), (x, -y), (-x, -y)):
                    self.set_piksel(xc + px, yc + py, warna)

        p1 = ry2 - rx2 * ry + 0.25 * rx2                 # region 1
        while dx < dy:
            plot(x, y)
            x += 1
            dx += 2 * ry2
            if p1 < 0:
                p1 += dx + ry2
            else:
                y -= 1
                dy -= 2 * rx2
                p1 += dx - dy + ry2
        p2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2   # region 2
        while y >= 0:
            plot(x, y)
            y -= 1
            dy -= 2 * rx2
            if p2 > 0:
                p2 += rx2 - dy
            else:
                x += 1
                dx += 2 * ry2
                p2 += dx - dy + rx2

    # ---------------- POLIGON ----------------
    def garis_poligon(self, titik, warna, tutup=True):
        """Outline poligon: sisi-sisinya digambar dengan Bresenham."""
        n = len(titik)
        for i in range(n if tutup else n - 1):
            x0, y0 = titik[i]
            x1, y1 = titik[(i + 1) % n]
            self.garis_bresenham(x0, y0, x1, y1, warna)

    def isi_poligon(self, titik, warna, pola=None):
        """
        SCANLINE POLYGON FILL.
        Untuk setiap baris y: cari titik potong garis y dengan semua sisi
        poligon, urutkan nilai x, lalu isi piksel di antara pasangan titik potong.
        pola="garis" -> hanya baris genap diisi (efek pantulan di air).
        """
        ys = [p[1] for p in titik]
        y_min = max(0, int(math.ceil(min(ys))))
        y_max = min(self.tinggi - 1, int(math.floor(max(ys))))
        n = len(titik)
        sisi = []
        for i in range(n):
            x1, y1 = titik[i]
            x2, y2 = titik[(i + 1) % n]
            if y1 != y2:
                sisi.append((x1, y1, x2, y2, (x2 - x1) / (y2 - y1)))
        H = self.tinggi - 1
        for y in range(y_min, y_max + 1):
            if pola == "garis" and y % 2:
                continue
            potong = []
            for x1, y1, x2, y2, m in sisi:
                if (y1 <= y < y2) or (y2 <= y < y1):
                    potong.append(x1 + (y - y1) * m)
            potong.sort()
            for k in range(0, len(potong) - 1, 2):
                self.span_layar(H - y, int(round(potong[k])),
                                int(round(potong[k + 1])), warna)

    # ---------------- KURVA ----------------
    def kurva_bezier(self, p0, p1, p2, p3, warna, n=20):
        """Kurva Bezier digambar sebagai rangkaian garis Bresenham pendek."""
        pts = titik_bezier(p0, p1, p2, p3, n)
        for i in range(len(pts) - 1):
            self.garis_bresenham(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], warna)

    # ---------------- GRADASI ----------------
    def gradien_vertikal(self, y_bawah, y_atas, warna_bawah, warna_atas, gamma=1.0):
        """Mengisi baris demi baris dengan warna hasil interpolasi linear."""
        tinggi = max(1, y_atas - y_bawah)
        for y in range(int(y_bawah), int(y_atas) + 1):
            t = ((y - y_bawah) / tinggi) ** gamma
            self.span_layar(self.tinggi - 1 - y, 0, self.lebar - 1,
                            campur(warna_bawah, warna_atas, t))


# ======================================================================
# Efek cahaya (blending ADDITIVE) yang dibangun dari algoritma di atas
# ======================================================================
_cache_glow = {}


def buat_glow(r_luar, warna, kekuatan=1.0, r_inti=0):
    """
    Membuat bola cahaya: tumpukan lingkaran Midpoint terisi dari luar ke dalam,
    intensitasnya naik mendekati pusat (falloff kuadrat). Hasilnya di-cache.
    """
    kunci = (int(r_luar), tuple(warna), round(kekuatan, 2), int(r_inti))
    if kunci in _cache_glow:
        return _cache_glow[kunci]
    ukuran = int(r_luar) * 2 + 3
    surf = pygame.Surface((ukuran, ukuran))
    surf.fill((0, 0, 0))
    kv = Kanvas(surf)
    c = ukuran // 2
    langkah = 1 if r_luar < 60 else 2
    for r in range(int(r_luar), int(r_inti) - 1, -langkah):
        t = 1 - r / r_luar
        kv.lingkaran_midpoint(c, c, r, redupkan(warna, kekuatan * t * t), isi=True)
    if len(_cache_glow) > 400:
        _cache_glow.clear()
    _cache_glow[kunci] = surf
    return surf


def tempel_cahaya(kv, glow, x, y):
    """Menempel bola cahaya (additive) berpusat di koordinat dunia (x, y)."""
    sx, sy = kv.ke_layar(x, y)
    w = glow.get_width()
    kv.surface.blit(glow, (sx - w // 2, sy - w // 2), special_flags=pygame.BLEND_RGB_ADD)


def cahaya_poligon(kv, daftar, padding=2):
    """
    Menggambar satu/lebih poligon sebagai CAHAYA (additive).
    daftar = [(titik_poligon, warna), ...]. Poligon diisi dengan scanline
    di surface kecil seukuran bounding box, lalu ditambahkan ke layar.
    """
    xs = [p[0] for pts, _ in daftar for p in pts]
    ys = [p[1] for pts, _ in daftar for p in pts]
    x0 = max(0, int(min(xs)) - padding)
    x1 = min(kv.lebar - 1, int(max(xs)) + padding)
    y0 = max(0, int(min(ys)) - padding)
    y1 = min(kv.tinggi - 1, int(max(ys)) + padding)
    if x0 >= x1 or y0 >= y1:
        return
    surf = pygame.Surface((x1 - x0 + 1, y1 - y0 + 1))
    surf.fill((0, 0, 0))
    lokal = Kanvas(surf)
    for pts, warna in daftar:
        lokal.isi_poligon([(px - x0, py - y0) for px, py in pts], warna)
    kv.surface.blit(surf, (x0, kv.tinggi - 1 - y1), special_flags=pygame.BLEND_RGB_ADD)


# ======================================================================
# Imported asset (sprite PNG) + transformasi
# ======================================================================
_cache_sprite = {}


def siapkan_sprite(sprite, skala=1.0, cermin_x=False, cermin_y=False, sy=None):
    """
    Versi sprite yang sudah di-SCALING dan di-REFLEKSI (hasil di-cache).
      cermin_x = refleksi terhadap sumbu vertikal (membalik kiri-kanan)
      cermin_y = refleksi terhadap sumbu horizontal (membalik atas-bawah)
      sy       = skala vertikal berbeda (non-uniform scaling)
    """
    kunci = (id(sprite), round(skala, 3), cermin_x, cermin_y,
             None if sy is None else round(sy, 3))
    if kunci in _cache_sprite:
        return _cache_sprite[kunci]
    img = sprite
    if cermin_x or cermin_y:
        img = pygame.transform.flip(img, cermin_x, cermin_y)
    w = max(1, int(round(img.get_width() * skala)))
    h = max(1, int(round(img.get_height() * (skala if sy is None else sy))))
    if (w, h) != img.get_size():
        img = pygame.transform.smoothscale(img, (w, h))
    _cache_sprite[kunci] = img
    return img


def warnai(img, tint=None, alpha=None):
    """Salinan sprite yang dikalikan warna tint (multiply) dan/atau alpha."""
    if (tint is None or tint == (255, 255, 255)) and alpha is None:
        return img
    img = img.copy()
    if tint is not None:
        img.fill(tint, special_flags=pygame.BLEND_RGB_MULT)
    if alpha is not None:
        img.fill((255, 255, 255, int(alpha)), special_flags=pygame.BLEND_RGBA_MULT)
    return img


def gambar_sprite(kv, img, x, y, sudut=0.0, tint=None, alpha=None):
    """
    Menggambar sprite dengan TITIK PUSAT di koordinat dunia (x, y) = TRANSLASI,
    diputar 'sudut' derajat berlawanan jarum jam = ROTASI (pygame.transform.rotozoom).
    """
    if abs(sudut) > 0.05:
        img = pygame.transform.rotozoom(img, sudut, 1.0)
    img = warnai(img, tint, alpha)
    sx, sy = kv.ke_layar(x, y)
    kv.surface.blit(img, (sx - img.get_width() // 2, sy - img.get_height() // 2))
