
# ============================================================
# PRAKTIKUM 1 - PENERAPAN MATERIAL DAN WARNA PADA OBJEK 3D
# Menggunakan Python, Pygame, dan OpenGL
# ============================================================

# Mengimpor pygame untuk membuat jendela dan mengatur keyboard
import pygame

# Mengimpor seluruh fungsi OpenGL untuk menggambar objek 3D
from OpenGL.GL import *

# Mengimpor GLU untuk mengatur perspektif kamera
from OpenGL.GLU import *

# Mengimpor math untuk perhitungan sudut dan koordinat objek
import math


# ============================================================
# 1. FUNGSI UNTUK MENGATUR MATERIAL OBJEK
# ============================================================

def material(warna, kilap, shininess):
    # Mengatur warna dasar permukaan objek
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, warna)

    # Mengatur tingkat pantulan cahaya pada permukaan objek
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, kilap)

    # Mengatur tingkat kilau permukaan objek
    # Nilai besar membuat objek terlihat lebih mengkilap
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


# ============================================================
# 2. FUNGSI UNTUK MENGGAMBAR BOLA
# ============================================================

def bola(radius=0.8, slices=32, stacks=24):
    # Membuat bola menggunakan perhitungan koordinat latitude
    # dan longitude agar permukaannya terlihat melengkung

    for i in range(stacks):
        # Menghitung sudut vertikal bola
        lat1 = -math.pi / 2 + math.pi * i / stacks
        lat2 = -math.pi / 2 + math.pi * (i + 1) / stacks

        # Membuat bidang permukaan bola
        glBegin(GL_QUAD_STRIP)

        for j in range(slices + 1):
            # Menghitung sudut horizontal bola
            lon = 2 * math.pi * j / slices

            # Menggambar dua titik pada lapisan bola
            for lat in (lat1, lat2):
                x = math.cos(lat) * math.cos(lon)
                y = math.sin(lat)
                z = math.cos(lat) * math.sin(lon)

                # Normal digunakan agar pencahayaan terlihat benar
                glNormal3f(x, y, z)

                # Menentukan posisi titik permukaan bola
                glVertex3f(radius * x, radius * y, radius * z)

        glEnd()


# ============================================================
# 3. FUNGSI UNTUK MENGGAMBAR KUBUS
# ============================================================

def kubus():
    # Setengah ukuran kubus
    s = 0.8

    # Setiap sisi kubus mempunyai empat titik sudut
    sisi = [
        # Sisi depan
        ((0, 0, 1), [(-s,-s,s), (s,-s,s), (s,s,s), (-s,s,s)]),

        # Sisi belakang
        ((0, 0, -1), [(s,-s,-s), (-s,-s,-s), (-s,s,-s), (s,s,-s)]),

        # Sisi kanan
        ((1, 0, 0), [(s,-s,s), (s,-s,-s), (s,s,-s), (s,s,s)]),

        # Sisi kiri
        ((-1, 0, 0), [(-s,-s,-s), (-s,-s,s), (-s,s,s), (-s,s,-s)]),

        # Sisi atas
        ((0, 1, 0), [(-s,s,s), (s,s,s), (s,s,-s), (-s,s,-s)]),

        # Sisi bawah
        ((0, -1, 0), [(-s,-s,-s), (s,-s,-s), (s,-s,s), (-s,-s,s)])
    ]

    # Menggambar seluruh sisi kubus
    glBegin(GL_QUADS)

    for normal, titik in sisi:
        # Mengatur arah normal untuk pencahayaan
        glNormal3f(*normal)

        # Menggambar empat titik pembentuk setiap sisi
        for p in titik:
            glVertex3f(*p)

    glEnd()


# ============================================================
# 4. FUNGSI UNTUK MENGGAMBAR SILINDER
# ============================================================

def silinder(radius=0.55, tinggi=1.5, jumlah=40):
    # Silinder dibuat dari kumpulan bidang segitiga
    # Bagian bawah berada pada y = 0
    # Bagian atas berada pada y = tinggi

    glBegin(GL_QUAD_STRIP)

    for i in range(jumlah + 1):
        # Menghitung sudut setiap bagian lingkaran
        sudut = 2 * math.pi * i / jumlah

        # Menghitung posisi x dan z pada lingkaran
        x = math.cos(sudut)
        z = math.sin(sudut)

        # Mengatur normal permukaan silinder
        glNormal3f(x, 0, z)

        # Menggambar bagian bawah dan atas silinder
        glVertex3f(radius * x, 0, radius * z)
        glVertex3f(radius * x, tinggi, radius * z)

    glEnd()

    # Menggambar tutup atas dan bawah silinder
    for y, normal_y in ((0, -1), (tinggi, 1)):
        glBegin(GL_TRIANGLE_FAN)

        # Titik pusat lingkaran
        glNormal3f(0, normal_y, 0)
        glVertex3f(0, y, 0)

        # Menggambar lingkaran penutup
        for i in range(jumlah + 1):
            sudut = 2 * math.pi * i / jumlah
            x = math.cos(sudut)
            z = math.sin(sudut)
            glVertex3f(radius * x, y, radius * z)

        glEnd()


# ============================================================
# 5. FUNGSI UNTUK MENGGAMBAR KERUCUT
# ============================================================

def kerucut(radius=0.7, tinggi=1.5, jumlah=40):
    # Kerucut memiliki alas berbentuk lingkaran
    # dan satu titik puncak

    glBegin(GL_TRIANGLES)

    for i in range(jumlah):
        # Menghitung sudut dua titik pada lingkaran
        sudut1 = 2 * math.pi * i / jumlah
        sudut2 = 2 * math.pi * (i + 1) / jumlah

        # Menghitung koordinat titik alas
        x1 = radius * math.cos(sudut1)
        z1 = radius * math.sin(sudut1)

        x2 = radius * math.cos(sudut2)
        z2 = radius * math.sin(sudut2)

        # Menggambar segitiga dari alas menuju puncak
        glNormal3f(math.cos(sudut1), 0.5, math.sin(sudut1))
        glVertex3f(x1, 0, z1)
        glVertex3f(x2, 0, z2)
        glVertex3f(0, tinggi, 0)

    glEnd()

    # Menggambar bagian alas kerucut
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0, -1, 0)
    glVertex3f(0, 0, 0)

    for i in range(jumlah + 1):
        sudut = 2 * math.pi * i / jumlah
        x = radius * math.cos(sudut)
        z = radius * math.sin(sudut)
        glVertex3f(x, 0, z)

    glEnd()


# ============================================================
# 6. FUNGSI UNTUK MENGGAMBAR LANTAI
# ============================================================

def lantai():
    # Lantai menjadi alas agar objek terlihat berada
    # di atas sebuah permukaan

    material(
        (0.35, 0.35, 0.35, 1),
        (0.1, 0.1, 0.1, 1),
        10
    )

    glBegin(GL_QUADS)

    # Normal mengarah ke atas
    glNormal3f(0, 1, 0)

    # Empat titik pembentuk lantai
    glVertex3f(-7, 0, -5)
    glVertex3f(7, 0, -5)
    glVertex3f(7, 0, 5)
    glVertex3f(-7, 0, 5)

    glEnd()


# ============================================================
# 7. FUNGSI UNTUK MENGGAMBAR SELURUH OBJEK
# ============================================================

def gambar_objek():

    # ------------------------------
    # OBJEK 1: BOLA PLASTIK MATTE
    # ------------------------------

    glPushMatrix()

    # Mengatur posisi bola
    glTranslatef(-4, 0.85, 0)

    # Material merah dengan pantulan cahaya rendah
    material(
        (0.9, 0.05, 0.05, 1),
        (0.08, 0.08, 0.08, 1),
        8
    )

    # Menggambar bola
    bola()

    glPopMatrix()


    # ------------------------------
    # OBJEK 2: BOLA LOGAM
    # ------------------------------

    glPushMatrix()

    # Mengatur posisi bola logam
    glTranslatef(-2, 0.85, 0)

    # Material abu-abu dengan pantulan cahaya tinggi
    material(
        (0.65, 0.68, 0.72, 1),
        (1, 1, 1, 1),
        110
    )

    # Menggambar bola
    bola()

    glPopMatrix()


    # ------------------------------
    # OBJEK 3: KUBUS KACA
    # ------------------------------

    glPushMatrix()

    # Mengatur posisi kubus
    glTranslatef(0, 0.85, 0)

    # Mengaktifkan transparansi
    glEnable(GL_BLEND)

    # Mengatur cara pencampuran warna transparan
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Mengatur material biru transparan
    material(
        (0.1, 0.5, 1, 0.35),
        (0.8, 0.8, 1, 1),
        100
    )

    # Menggambar kubus
    kubus()

    # Mematikan transparansi setelah menggambar kubus
    glDisable(GL_BLEND)

    glPopMatrix()


    # ------------------------------
    # OBJEK 4: SILINDER KAYU
    # ------------------------------

    glPushMatrix()

    # Mengatur posisi silinder
    glTranslatef(2, 0.05, 0)

    # Material cokelat dengan kilau rendah
    material(
        (0.45, 0.2, 0.05, 1),
        (0.12, 0.08, 0.04, 1),
        12
    )

    # Menggambar silinder
    silinder()

    glPopMatrix()


    # ------------------------------
    # OBJEK 5: KERUCUT PLASTIK GLOSSY
    # ------------------------------

    glPushMatrix()

    # Mengatur posisi kerucut
    glTranslatef(4, 0.05, 0)

    # Material biru dengan pantulan cahaya tinggi
    material(
        (0.05, 0.2, 0.9, 1),
        (0.95, 0.95, 1, 1),
        90
    )

    # Menggambar kerucut
    kerucut()

    glPopMatrix()


# ============================================================
# 8. FUNGSI UTAMA PROGRAM
# ============================================================

def main():

    # Menginisialisasi pygame
    pygame.init()

    # Menentukan ukuran jendela program
    lebar = 1100
    tinggi = 720

    # Membuat jendela dengan dukungan OpenGL
    pygame.display.set_mode(
        (lebar, tinggi),
        pygame.DOUBLEBUF | pygame.OPENGL
    )

    # Memberikan judul pada jendela
    pygame.display.set_caption(
        "Praktikum 1 - Material dan Warna Objek 3D"
    )

    # Mengatur sudut pandang kamera
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    # Mengatur perspektif agar objek terlihat 3D
    gluPerspective(45, lebar / tinggi, 0.1, 100)

    # Kembali ke pengaturan model objek
    glMatrixMode(GL_MODELVIEW)

    # Mengaktifkan pengujian kedalaman
    glEnable(GL_DEPTH_TEST)

    # Mengaktifkan pencahayaan
    glEnable(GL_LIGHTING)

    # Mengaktifkan sumber cahaya pertama
    glEnable(GL_LIGHT0)

    # Mengaktifkan normalisasi normal permukaan
    glEnable(GL_NORMALIZE)

    # Mengatur warna latar belakang
    glClearColor(0.08, 0.08, 0.12, 1)

    # Mengatur warna cahaya
    glLightfv(
        GL_LIGHT0,
        GL_DIFFUSE,
        (1, 1, 1, 1)
    )

    # Mengatur pantulan cahaya
    glLightfv(
        GL_LIGHT0,
        GL_SPECULAR,
        (1, 1, 1, 1)
    )

    # Variabel untuk mengatur rotasi objek
    rotasi = 0

    # Variabel untuk mengatur jalannya program
    berjalan = True

    # Mengatur kecepatan animasi
    clock = pygame.time.Clock()

    # ========================================================
    # 9. PERULANGAN UTAMA PROGRAM
    # ========================================================

    while berjalan:

        # Membaca setiap kejadian dari keyboard dan jendela
        for event in pygame.event.get():

            # Jika tombol X pada jendela ditekan
            if event.type == pygame.QUIT:
                berjalan = False

            # Jika tombol keyboard ditekan
            if event.type == pygame.KEYDOWN:

                # Tombol ESC untuk keluar dari program
                if event.key == pygame.K_ESCAPE:
                    berjalan = False

        # Membersihkan layar dan buffer kedalaman
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Mengatur ulang posisi objek
        glLoadIdentity()

        # Mengatur posisi kamera
        glTranslatef(0, -0.3, -14)

        # Mengatur posisi sumber cahaya
        glLightfv(
            GL_LIGHT0,
            GL_POSITION,
            (0, 8, 8, 1)
        )

        # Mengatur rotasi seluruh objek
        glRotatef(rotasi, 0, 1, 0)

        # Menggambar lantai
        lantai()

        # Menggambar lima objek dengan material berbeda
        gambar_objek()

        # Menampilkan hasil gambar pada jendela
        pygame.display.flip()

        # Menambah nilai rotasi secara perlahan
        rotasi += 0.3

        # Membatasi kecepatan program menjadi 60 FPS
        clock.tick(60)

    # Menutup pygame setelah program selesai
    pygame.quit()


# ============================================================
# 10. MENJALANKAN PROGRAM
# ============================================================

# Memastikan fungsi main hanya dijalankan
# ketika file ini dijalankan secara langsung
if __name__ == "__main__":
    main()
