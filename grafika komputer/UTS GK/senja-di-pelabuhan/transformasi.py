"""
transformasi.py
===============
Transformasi Geometri 2D menggunakan MATRIKS HOMOGEN 3x3.

Setiap titik (x, y) ditulis sebagai vektor kolom [x, y, 1].
Titik baru didapat dari perkalian:  P' = M . P

Transformasi yang tersedia:
  - Translasi  (pergeseran)
  - Rotasi     (perputaran terhadap titik pusat)
  - Scaling    (perbesaran / pengecilan)
  - Refleksi   (pencerminan terhadap sumbu / garis)

Beberapa transformasi bisa digabung (komposisi) dengan fungsi kali().
Urutan dibaca dari KANAN ke KIRI, contoh:
    M = kali(translasi(50, 40), rotasi(30), skala(2))
artinya: objek di-skala dulu, lalu dirotasi, lalu ditranslasi.
"""

import math


def identitas():
    return [[1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]]


def translasi(tx, ty):
    """Menggeser titik sejauh tx (horizontal) dan ty (vertikal)."""
    return [[1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]]


def rotasi(sudut_derajat):
    """Memutar titik terhadap titik asal (0,0), berlawanan arah jarum jam."""
    r = math.radians(sudut_derajat)
    c, s = math.cos(r), math.sin(r)
    return [[c, -s, 0],
            [s,  c, 0],
            [0,  0, 1]]


def skala(sx, sy=None):
    """Memperbesar/memperkecil terhadap titik asal. Jika sy kosong, sy = sx."""
    if sy is None:
        sy = sx
    return [[sx, 0, 0],
            [0, sy, 0],
            [0,  0, 1]]


def refleksi_sumbu_x():
    """Pencerminan terhadap sumbu-x: (x, y) -> (x, -y)."""
    return [[1,  0, 0],
            [0, -1, 0],
            [0,  0, 1]]


def refleksi_sumbu_y():
    """Pencerminan terhadap sumbu-y: (x, y) -> (-x, y)."""
    return [[-1, 0, 0],
            [0,  1, 0],
            [0,  0, 1]]


# ----------------------------------------------------------------------
# Komposisi transformasi
# ----------------------------------------------------------------------
def _kali_dua(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def kali(*daftar_matriks):
    """Mengalikan beberapa matriks secara berurutan: M1 . M2 . M3 ..."""
    hasil = daftar_matriks[0]
    for m in daftar_matriks[1:]:
        hasil = _kali_dua(hasil, m)
    return hasil


def rotasi_terhadap(sudut_derajat, cx, cy):
    """Rotasi terhadap titik pusat (cx, cy): T(c) . R . T(-c)"""
    return kali(translasi(cx, cy), rotasi(sudut_derajat), translasi(-cx, -cy))


def skala_terhadap(sx, sy, cx, cy):
    """Scaling terhadap titik pusat (cx, cy): T(c) . S . T(-c)"""
    return kali(translasi(cx, cy), skala(sx, sy), translasi(-cx, -cy))


def refleksi_garis_horizontal(y0):
    """Pencerminan terhadap garis y = y0 (dipakai untuk bayangan di air)."""
    return kali(translasi(0, y0), refleksi_sumbu_x(), translasi(0, -y0))


def refleksi_garis_vertikal(x0):
    """Pencerminan terhadap garis x = x0 (membalik objek kiri-kanan)."""
    return kali(translasi(x0, 0), refleksi_sumbu_y(), translasi(-x0, 0))


# ----------------------------------------------------------------------
# Menerapkan matriks ke titik
# ----------------------------------------------------------------------
def terapkan_titik(M, x, y):
    """P' = M . [x, y, 1]"""
    return (M[0][0] * x + M[0][1] * y + M[0][2],
            M[1][0] * x + M[1][1] * y + M[1][2])


def terapkan(M, daftar_titik):
    """Menerapkan matriks M ke semua titik sebuah objek (poligon/kurva)."""
    return [terapkan_titik(M, x, y) for (x, y) in daftar_titik]


def invers(M):
    """Invers matriks affine 3x3 (dipakai untuk memetakan balik piksel sprite)."""
    a, b, c = M[0]
    d, e, f = M[1]
    det = a * e - b * d
    if abs(det) < 1e-12:
        det = 1e-12
    ia, ib = e / det, -b / det
    id_, ie = -d / det, a / det
    return [[ia, ib, -(ia * c + ib * f)],
            [id_, ie, -(id_ * c + ie * f)],
            [0, 0, 1]]
