
# ============================================================
# PRAKTIKUM 2 - TEXTURE MAPPING OBJEK 3D
# Menggunakan Python, Pygame, OpenGL, dan Pillow
# ============================================================

import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random

from PIL import Image, ImageDraw


# ============================================================
# 1. FUNGSI MATERIAL
# ============================================================

def material(warna, kilap, shininess):

    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, warna)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, kilap)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


# ============================================================
# 2. MEMBUAT TEKSTUR KAYU UNTUK KUBUS
# ============================================================

def tekstur_kayu():

    random.seed(10)

    ukuran = 512
    img = Image.new("RGB", (ukuran, ukuran))
    pixel = img.load()

    # Membuat serat kayu bergelombang
    for y in range(ukuran):
        for x in range(ukuran):

            gelombang = (
                math.sin(y * 0.08 + math.sin(x * 0.025) * 3)
                + math.sin(y * 0.025) * 2
                + math.sin(y * 0.015) * 2
            )

            noise = random.randint(-7, 7)

            nilai = int(115 + gelombang * 17 + noise)

            pixel[x, y] = (
                max(0, min(255, nilai + 65)),
                max(0, min(255, nilai + 15)),
                max(0, min(255, nilai - 40))
            )

    draw = ImageDraw.Draw(img)

    # Menambahkan garis serat kayu
    for _ in range(150):

        y = random.randint(0, ukuran - 1)

        draw.line(
            (0, y, ukuran, y + random.randint(-3, 3)),
            fill=random.choice([
                (75, 35, 15),
                (95, 45, 20),
                (125, 65, 30)
            ]),
            width=random.randint(1, 3)
        )

    # Membuat pola mata kayu
    for _ in range(9):

        x = random.randint(30, ukuran - 30)
        y = random.randint(30, ukuran - 30)

        for r in range(5, 30, 5):

            draw.ellipse(
                (x-r, y-r, x+r, y+r),
                outline=(85, 40, 15),
                width=2
            )

    return img


# ============================================================
# 3. MEMBUAT TEKSTUR BATA UNTUK BOLA
# ============================================================

def tekstur_bata():

    ukuran = 512

    # Warna dasar semen
    img = Image.new("RGB", (ukuran, ukuran), (205, 195, 175))
    draw = ImageDraw.Draw(img)

    tinggi_bata = 64
    lebar_bata = 128

    # Membuat susunan bata
    for baris in range(ukuran // tinggi_bata + 1):

        offset = 0 if baris % 2 == 0 else lebar_bata // 2

        for kolom in range(-1, ukuran // lebar_bata + 2):

            x1 = kolom * lebar_bata + offset
            y1 = baris * tinggi_bata

            x2 = x1 + lebar_bata - 5
            y2 = y1 + tinggi_bata - 5

            warna = random.choice([
                (165, 58, 40),
                (185, 65, 42),
                (155, 48, 35),
                (195, 75, 48),
                (175, 55, 38)
            ])

            # Permukaan bata
            draw.rounded_rectangle(
                (x1 + 3, y1 + 3, x2, y2),
                radius=5,
                fill=warna,
                outline=(115, 45, 32),
                width=2
            )

            # Bayangan kecil pada permukaan bata
            draw.line(
                (x1 + 8, y1 + 8, x2 - 8, y1 + 8),
                fill=(210, 105, 75),
                width=3
            )

    return img


# ============================================================
# 4. MEMBUAT TEKSTUR BATU UNTUK SILINDER
# ============================================================

def tekstur_batu():

    random.seed(30)

    ukuran = 512

    # Warna dasar semen
    img = Image.new("RGB", (ukuran, ukuran), (75, 75, 70))
    draw = ImageDraw.Draw(img)

    tinggi_batu = 90
    lebar_batu = 105

    # Membuat susunan batu yang tidak beraturan
    for baris in range(ukuran // tinggi_batu + 2):

        offset = 0 if baris % 2 == 0 else lebar_batu // 2

        for kolom in range(-1, ukuran // lebar_batu + 2):

            x = kolom * lebar_batu + offset
            y = baris * tinggi_batu

            warna_dasar = random.randint(105, 155)

            warna = (
                warna_dasar,
                warna_dasar + random.randint(-8, 5),
                warna_dasar - random.randint(5, 15)
            )

            # Bentuk batu tidak beraturan
            titik = [
                (x + 5, y + 12),
                (x + 20, y + 3),
                (x + 75, y + 5),
                (x + 98, y + 20),
                (x + 92, y + 72),
                (x + 70, y + 84),
                (x + 15, y + 80),
                (x + 3, y + 55)
            ]

            draw.polygon(
                titik,
                fill=warna,
                outline=(45, 45, 42)
            )

            # Memberikan bagian terang dan gelap pada batu
            draw.line(
                (x + 15, y + 17, x + 75, y + 12),
                fill=(185, 185, 175),
                width=3
            )

            draw.line(
                (x + 10, y + 65, x + 80, y + 75),
                fill=(70, 70, 65),
                width=3
            )

            # Bintik alami pada permukaan batu
            for _ in range(15):

                px = random.randint(x + 12, x + 85)
                py = random.randint(y + 15, y + 70)

                r = random.randint(1, 3)

                draw.ellipse(
                    (px-r, py-r, px+r, py+r),
                    fill=random.choice([
                        (205, 205, 195),
                        (75, 75, 70),
                        (130, 130, 125)
                    ])
                )

    return img


# ============================================================
# 5. MEMBUAT TEKSTUR KAIN UNTUK KERUCUT
# ============================================================

def tekstur_kain():

    ukuran = 512

    img = Image.new("RGB", (ukuran, ukuran), (25, 65, 120))
    draw = ImageDraw.Draw(img)

    # Membuat pola benang kain arah horizontal
    for y in range(0, ukuran, 4):

        warna = random.choice([
            (35, 85, 150),
            (45, 100, 170),
            (20, 55, 105),
            (60, 115, 185)
        ])

        draw.line(
            (0, y, ukuran, y),
            fill=warna,
            width=2
        )

    # Membuat pola benang kain arah vertikal
    for x in range(0, ukuran, 4):

        warna = random.choice([
            (15, 45, 90),
            (40, 90, 155),
            (55, 110, 175)
        ])

        draw.line(
            (x, 0, x, ukuran),
            fill=warna,
            width=2
        )

    # Garis diagonal untuk memperkuat tekstur anyaman
    for x in range(-ukuran, ukuran * 2, 18):

        draw.line(
            (x, 0, x + ukuran, ukuran),
            fill=(75, 125, 185),
            width=1
        )

    return img


# ============================================================
# 6. MEMASUKKAN GAMBAR TEKSTUR KE OPENGL
# ============================================================

def buat_texture(img):

    # Membalik gambar agar arah tekstur sesuai koordinat OpenGL
    img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    data = img.convert("RGB").tobytes()

    texture = glGenTextures(1)

    glBindTexture(GL_TEXTURE_2D, texture)

    # Mengatur tekstur agar dapat berulang
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

    # Mengatur kualitas tekstur
    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MIN_FILTER,
        GL_LINEAR_MIPMAP_LINEAR
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MAG_FILTER,
        GL_LINEAR
    )

    # Mengirim gambar ke OpenGL
    gluBuild2DMipmaps(
        GL_TEXTURE_2D,
        GL_RGB,
        img.width,
        img.height,
        GL_RGB,
        GL_UNSIGNED_BYTE,
        data
    )

    return texture


# ============================================================
# 7. FUNGSI MENGGAMBAR BOLA DENGAN KOORDINAT UV
# ============================================================

def bola(radius=0.8, slices=48, stacks=32):

    for i in range(stacks):

        lat1 = -math.pi / 2 + math.pi * i / stacks
        lat2 = -math.pi / 2 + math.pi * (i + 1) / stacks

        glBegin(GL_QUAD_STRIP)

        for j in range(slices + 1):

            lon = 2 * math.pi * j / slices

            u = j / slices

            for lat in (lat1, lat2):

                x = math.cos(lat) * math.cos(lon)
                y = math.sin(lat)
                z = math.cos(lat) * math.sin(lon)

                # Menghitung koordinat vertikal tekstur
                v = (lat + math.pi / 2) / math.pi

                glNormal3f(x, y, z)

                # Memetakan gambar tekstur ke permukaan bola
                glTexCoord2f(u, v)

                glVertex3f(
                    radius * x,
                    radius * y,
                    radius * z
                )

        glEnd()


# ============================================================
# 8. FUNGSI MENGGAMBAR KUBUS DENGAN KOORDINAT UV
# ============================================================

def kubus():

    s = 0.8

    # Setiap sisi kubus memiliki empat titik sudut
    sisi = [

        ((0, 0, 1), [(-s,-s,s), (s,-s,s), (s,s,s), (-s,s,s)]),

        ((0, 0, -1), [(s,-s,-s), (-s,-s,-s), (-s,s,-s), (s,s,-s)]),

        ((1, 0, 0), [(s,-s,s), (s,-s,-s), (s,s,-s), (s,s,s)]),

        ((-1, 0, 0), [(-s,-s,-s), (-s,-s,s), (-s,s,s), (-s,s,-s)]),

        ((0, 1, 0), [(-s,s,s), (s,s,s), (s,s,-s), (-s,s,-s)]),

        ((0, -1, 0), [(-s,-s,-s), (s,-s,-s), (s,-s,s), (-s,-s,s)])
    ]

    # Koordinat UV untuk setiap sudut sisi kubus
    uv = [
        (0, 0),
        (1, 0),
        (1, 1),
        (0, 1)
    ]

    glBegin(GL_QUADS)

    for normal, titik in sisi:

        glNormal3f(*normal)

        for i in range(4):

            # Memetakan tekstur ke masing-masing sisi kubus
            glTexCoord2f(*uv[i])

            glVertex3f(*titik[i])

    glEnd()


# ============================================================
# 9. FUNGSI MENGGAMBAR SILINDER DENGAN KOORDINAT UV
# ============================================================

def silinder(radius=0.55, tinggi=1.5, jumlah=48):

    # Menggambar badan silinder
    glBegin(GL_QUAD_STRIP)

    for i in range(jumlah + 1):

        sudut = 2 * math.pi * i / jumlah

        x = math.cos(sudut)
        z = math.sin(sudut)

        u = i / jumlah

        glNormal3f(x, 0, z)

        # Tekstur bagian bawah
        glTexCoord2f(u, 0)
        glVertex3f(radius * x, 0, radius * z)

        # Tekstur bagian atas
        glTexCoord2f(u, 1)
        glVertex3f(radius * x, tinggi, radius * z)

    glEnd()

    # Menggambar tutup bawah dan atas silinder
    for y, normal_y in ((0, -1), (tinggi, 1)):

        glBegin(GL_TRIANGLE_FAN)

        glNormal3f(0, normal_y, 0)

        # Titik pusat lingkaran
        glTexCoord2f(0.5, 0.5)
        glVertex3f(0, y, 0)

        for i in range(jumlah + 1):

            sudut = 2 * math.pi * i / jumlah

            x = math.cos(sudut)
            z = math.sin(sudut)

            # Koordinat tekstur pada tutup silinder
            glTexCoord2f(
                0.5 + 0.5 * x,
                0.5 + 0.5 * z
            )

            glVertex3f(radius * x, y, radius * z)

        glEnd()


# ============================================================
# 10. FUNGSI MENGGAMBAR KERUCUT DENGAN KOORDINAT UV
# ============================================================

def kerucut(radius=0.7, tinggi=1.5, jumlah=48):

    glBegin(GL_TRIANGLES)

    for i in range(jumlah):

        sudut1 = 2 * math.pi * i / jumlah
        sudut2 = 2 * math.pi * (i + 1) / jumlah

        x1 = radius * math.cos(sudut1)
        z1 = radius * math.sin(sudut1)

        x2 = radius * math.cos(sudut2)
        z2 = radius * math.sin(sudut2)

        # Normal permukaan kerucut
        glNormal3f(
            math.cos((sudut1 + sudut2) / 2),
            0.5,
            math.sin((sudut1 + sudut2) / 2)
        )

        # Koordinat UV pada alas pertama
        glTexCoord2f(i / jumlah, 0)
        glVertex3f(x1, 0, z1)

        # Koordinat UV pada alas kedua
        glTexCoord2f((i + 1) / jumlah, 0)
        glVertex3f(x2, 0, z2)

        # Koordinat UV pada puncak
        glTexCoord2f((i + 0.5) / jumlah, 1)
        glVertex3f(0, tinggi, 0)

    glEnd()

    # Menggambar bagian alas kerucut
    glBegin(GL_TRIANGLE_FAN)

    glNormal3f(0, -1, 0)

    glTexCoord2f(0.5, 0.5)
    glVertex3f(0, 0, 0)

    for i in range(jumlah + 1):

        sudut = 2 * math.pi * i / jumlah

        x = math.cos(sudut)
        z = math.sin(sudut)

        glTexCoord2f(
            0.5 + 0.5 * x,
            0.5 + 0.5 * z
        )

        glVertex3f(radius * x, 0, radius * z)

    glEnd()


# ============================================================
# 11. FUNGSI MENGGAMBAR LANTAI
# ============================================================

def lantai():

    glDisable(GL_TEXTURE_2D)

    material(
        (0.35, 0.35, 0.35, 1),
        (0.1, 0.1, 0.1, 1),
        10
    )

    glBegin(GL_QUADS)

    glNormal3f(0, 1, 0)

    glVertex3f(-7, 0, -5)
    glVertex3f(7, 0, -5)
    glVertex3f(7, 0, 5)
    glVertex3f(-7, 0, 5)

    glEnd()

    glEnable(GL_TEXTURE_2D)


# ============================================================
# 12. FUNGSI MENGGAMBAR SELURUH OBJEK
# ============================================================

def gambar_objek(textures):

    # --------------------------------------------------------
    # OBJEK 1: KUBUS TEKSTUR KAYU
    # --------------------------------------------------------

    glPushMatrix()

    glTranslatef(-3, 0.8, 0)

    glBindTexture(GL_TEXTURE_2D, textures["kayu"])

    material(
        (1, 1, 1, 1),
        (0.15, 0.10, 0.05, 1),
        20
    )

    kubus()

    glPopMatrix()

    # --------------------------------------------------------
    # OBJEK 2: BOLA TEKSTUR BATA
    # --------------------------------------------------------

    glPushMatrix()

    glTranslatef(-1, 0.8, 0)

    glBindTexture(GL_TEXTURE_2D, textures["bata"])

    material(
        (1, 1, 1, 1),
        (0.2, 0.2, 0.2, 1),
        25
    )

    bola()

    glPopMatrix()

    # --------------------------------------------------------
    # OBJEK 3: SILINDER TEKSTUR BATU
    # --------------------------------------------------------

    glPushMatrix()

    glTranslatef(1, 0.05, 0)

    glBindTexture(GL_TEXTURE_2D, textures["batu"])

    material(
        (1, 1, 1, 1),
        (0.2, 0.2, 0.2, 1),
        15
    )

    silinder()

    glPopMatrix()

    # --------------------------------------------------------
    # OBJEK 4: KERUCUT TEKSTUR KAIN
    # --------------------------------------------------------

    glPushMatrix()

    glTranslatef(3, 0.05, 0)

    glBindTexture(GL_TEXTURE_2D, textures["kain"])

    material(
        (1, 1, 1, 1),
        (0.3, 0.3, 0.3, 1),
        35
    )

    kerucut()

    glPopMatrix()


# ============================================================
# 13. FUNGSI UTAMA PROGRAM
# ============================================================

def main():

    pygame.init()

    lebar = 1100
    tinggi = 720

    pygame.display.set_mode(
        (lebar, tinggi),
        pygame.DOUBLEBUF | pygame.OPENGL
    )

    pygame.display.set_caption(
        "Praktikum 2 - Texture Mapping Objek 3D"
    )

    # Mengatur perspektif kamera
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(
        45,
        lebar / tinggi,
        0.1,
        100
    )

    glMatrixMode(GL_MODELVIEW)

    # Mengaktifkan pengaturan OpenGL
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_NORMALIZE)
    glEnable(GL_TEXTURE_2D)

    # Menggabungkan tekstur dengan pencahayaan material
    glTexEnvi(
        GL_TEXTURE_ENV,
        GL_TEXTURE_ENV_MODE,
        GL_MODULATE
    )

    # Warna latar belakang
    glClearColor(0.08, 0.08, 0.12, 1)

    # Mengatur cahaya
    glLightfv(
        GL_LIGHT0,
        GL_AMBIENT,
        (0.3, 0.3, 0.3, 1)
    )

    glLightfv(
        GL_LIGHT0,
        GL_DIFFUSE,
        (1, 1, 1, 1)
    )

    glLightfv(
        GL_LIGHT0,
        GL_SPECULAR,
        (1, 1, 1, 1)
    )

    # --------------------------------------------------------
    # MEMBUAT EMPAT TEKSTUR
    # --------------------------------------------------------

    print("Membuat tekstur...")

    textures = {
        "kayu": buat_texture(tekstur_kayu()),
        "bata": buat_texture(tekstur_bata()),
        "batu": buat_texture(tekstur_batu()),
        "kain": buat_texture(tekstur_kain())
    }

    print("Semua tekstur berhasil dibuat!")
    print("Objek akan berputar otomatis.")
    print("Tekan ESC untuk keluar.")

    rotasi = 0

    berjalan = True
    clock = pygame.time.Clock()

    # --------------------------------------------------------
    # PERULANGAN UTAMA PROGRAM
    # --------------------------------------------------------

    while berjalan:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                berjalan = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    berjalan = False

        # Membersihkan layar
        glClear(
            GL_COLOR_BUFFER_BIT |
            GL_DEPTH_BUFFER_BIT
        )

        glLoadIdentity()

        # Posisi kamera seperti program Praktikum 1
        glTranslatef(0, -0.3, -14)

        # Posisi cahaya
        glLightfv(
            GL_LIGHT0,
            GL_POSITION,
            (0, 8, 8, 1)
        )

        # Memutar seluruh susunan objek
        glRotatef(rotasi, 0, 1, 0)

        # Menggambar lantai
        lantai()

        # Menggambar empat objek dengan teksturnya
        gambar_objek(textures)

        # Menampilkan hasil
        pygame.display.flip()

        # Menambah sudut rotasi
        rotasi += 0.3

        clock.tick(60)

    # Menghapus tekstur dari memori OpenGL
    for texture in textures.values():
        glDeleteTextures([texture])

    pygame.quit()


# ============================================================
# 14. MENJALANKAN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
