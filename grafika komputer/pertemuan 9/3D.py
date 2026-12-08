
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# ==================================================
# 1. INISIALISASI PROGRAM
# ==================================================

# Mengaktifkan Pygame
pygame.init()

# Menentukan ukuran jendela
WIDTH = 900
HEIGHT = 700

# Membuat jendela dengan dukungan OpenGL
pygame.display.set_mode(
    (WIDTH, HEIGHT),
    DOUBLEBUF | OPENGL
)

pygame.display.set_caption(
    "Pemodelan Vas Bunga 3D"
)


# ==================================================
# 2. MENENTUKAN KURVA BEZIER
# ==================================================

# Empat titik digunakan untuk membentuk
# setiap bagian kurva Bezier.
#
# r = jarak dari sumbu putar (radius)
# z = ketinggian vas
#
# Pada program 3D, koordinat ini nantinya
# akan dikembangkan menjadi X, Y, dan Z.

segments = [

    # Bagian bawah vas
    [
        (0.12, 0.00),
        (0.38, 0.02),
        (0.72, 0.18),
        (0.70, 0.48)
    ],

    # Bagian badan dan leher vas
    [
        (0.70, 0.48),
        (0.72, 0.72),
        (0.38, 0.88),
        (0.34, 1.08)
    ],

    # Bagian atas atau bibir vas
    [
        (0.34, 1.08),
        (0.30, 1.20),
        (0.34, 1.28),
        (0.42, 1.30)
    ]
]


# ==================================================
# 3. FUNGSI PERHITUNGAN BEZIER
# ==================================================

# Fungsi menghitung titik pada kurva Bezier.
# Rumus yang digunakan sama dengan project 2D.

def bezier(p0, p1, p2, p3, t):

    # Menghitung radius atau jarak dari sumbu putar
    r = (
        (1-t)**3 * p0[0]
        + 3*(1-t)**2*t * p1[0]
        + 3*(1-t)*t**2 * p2[0]
        + t**3 * p3[0]
    )

    # Menghitung tinggi vas
    z = (
        (1-t)**3 * p0[1]
        + 3*(1-t)**2*t * p1[1]
        + 3*(1-t)*t**2 * p2[1]
        + t**3 * p3[1]
    )

    return (r, z)


# ==================================================
# 4. MEMBENTUK PROFIL VAS
# ==================================================

# Menghitung titik-titik pada seluruh kurva.
# Titik-titik ini menjadi profil dasar vas 3D.

profile = []

for segment in segments:

    for i in range(101):

        # Nilai parameter dari 0 sampai 1
        t = i / 100

        # Menghitung titik menggunakan Bezier
        point = bezier(
            segment[0],
            segment[1],
            segment[2],
            segment[3],
            t
        )

        # Menghindari titik sambungan yang berulang
        if i == 0 and profile:
            continue

        profile.append(point)


# ==================================================
# 5. MEMBENTUK PERMUKAAN VAS 3D
# ==================================================

def draw_vase():

    # Banyaknya pembagian sudut putaran.
    # Semakin banyak pembagian, semakin halus vas.

    angle_steps = 80

    # Mengambil dua titik profil secara berurutan
    for i in range(len(profile) - 1):

        r1, z1 = profile[i]
        r2, z2 = profile[i + 1]

        # Menghitung perubahan radius dan tinggi
        dr = r2 - r1
        dz = z2 - z1

        length = math.sqrt(dr**2 + dz**2)

        if length == 0:
            continue

        # Menghitung arah normal permukaan
        nr = dz / length
        nz = -dr / length

        # GL_QUAD_STRIP membentuk kumpulan bidang
        # segi empat yang menyusun permukaan vas.

        glBegin(GL_QUAD_STRIP)

        # Memutar profil dari 0 sampai 360 derajat
        for j in range(angle_steps + 1):

            angle = 2 * math.pi * j / angle_steps

            # Menghitung posisi berdasarkan sudut
            c = math.cos(angle)
            s = math.sin(angle)

            # Menentukan arah normal permukaan
            glNormal3f(
                nr * c,
                nr * s,
                nz
            )

            # Titik pertama pada permukaan
            glVertex3f(
                r1 * c,
                r1 * s,
                z1
            )

            # Titik kedua pada permukaan
            glNormal3f(
                nr * c,
                nr * s,
                nz
            )

            glVertex3f(
                r2 * c,
                r2 * s,
                z2
            )

        # Menyelesaikan bidang permukaan
        glEnd()


    # ==============================================
    # 6. MEMBUAT DASAR VAS
    # ==============================================

    # Membuat lingkaran untuk menutup bagian bawah
    glBegin(GL_TRIANGLE_FAN)

    glNormal3f(0, 0, -1)

    # Titik pusat lingkaran
    glVertex3f(0, 0, 0)

    # Membuat titik-titik lingkaran
    for j in range(angle_steps + 1):

        angle = 2 * math.pi * j / angle_steps

        glVertex3f(
            0.12 * math.cos(angle),
            0.12 * math.sin(angle),
            0
        )

    glEnd()


    # ==============================================
    # 7. MEMBUAT BIBIR VAS
    # ==============================================

    # Membuat bentuk cincin pada bagian atas vas
    glBegin(GL_QUAD_STRIP)

    for j in range(angle_steps + 1):

        angle = 2 * math.pi * j / angle_steps

        c = math.cos(angle)
        s = math.sin(angle)

        glNormal3f(c, s, 0)

        # Bagian luar bibir vas
        glVertex3f(
            0.42 * c,
            0.42 * s,
            1.30
        )

        # Bagian dalam bibir vas
        glVertex3f(
            0.34 * c,
            0.34 * s,
            1.30
        )

    glEnd()


# ==================================================
# 8. PENGATURAN OPENGL
# ==================================================

# Mengaktifkan pengujian kedalaman.
# Objek yang berada di belakang tidak akan
# menutupi objek yang berada di depan.

glEnable(GL_DEPTH_TEST)

# Mengaktifkan sistem pencahayaan
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)

# Membuat normal permukaan dinormalisasi
glEnable(GL_NORMALIZE)

# Menentukan posisi cahaya
glLightfv(
    GL_LIGHT0,
    GL_POSITION,
    (3, -4, 5, 1)
)

# Menentukan warna cahaya
glLightfv(
    GL_LIGHT0,
    GL_DIFFUSE,
    (1, 1, 1, 1)
)

# Memberikan pencahayaan dasar
glLightfv(
    GL_LIGHT0,
    GL_AMBIENT,
    (0.3, 0.3, 0.3, 1)
)


# ==================================================
# 9. MATERIAL VAS
# ==================================================

# Menentukan warna utama keramik
glMaterialfv(
    GL_FRONT_AND_BACK,
    GL_AMBIENT_AND_DIFFUSE,
    (0.72, 0.30, 0.17, 1)
)

# Mengatur pantulan cahaya pada vas
glMaterialfv(
    GL_FRONT_AND_BACK,
    GL_SPECULAR,
    (0.6, 0.6, 0.6, 1)
)

# Mengatur tingkat kilau permukaan
glMaterialf(
    GL_FRONT_AND_BACK,
    GL_SHININESS,
    60
)


# ==================================================
# 10. MENGATUR KAMERA
# ==================================================

# Mengatur perspektif agar objek terlihat 3D
glMatrixMode(GL_PROJECTION)
glLoadIdentity()

gluPerspective(
    45,
    WIDTH / HEIGHT,
    0.1,
    100
)

glMatrixMode(GL_MODELVIEW)


# ==================================================
# 11. VARIABEL ROTASI DAN ZOOM
# ==================================================

# Sudut rotasi objek pada sumbu X dan Y
rotation_x = 15
rotation_y = 0

# Jarak kamera terhadap objek
zoom = 4.0

# Status apakah mouse sedang ditekan
dragging = False

# Menyimpan posisi mouse sebelumnya
last_mouse = (0, 0)

# Mengaktifkan atau menonaktifkan wireframe
wireframe = False

clock = pygame.time.Clock()

running = True


# ==================================================
# 12. LOOP UTAMA PROGRAM
# ==================================================

while running:

    # Membaca setiap aktivitas pengguna
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Membaca keyboard
        elif event.type == KEYDOWN:

            # ESC untuk keluar
            if event.key == K_ESCAPE:
                running = False

            # W untuk mengaktifkan wireframe
            elif event.key == K_w:
                wireframe = not wireframe

            # R untuk mengembalikan posisi awal
            elif event.key == K_r:

                rotation_x = 15
                rotation_y = 0
                zoom = 4.0

        # Membaca klik mouse
        elif event.type == MOUSEBUTTONDOWN:

            # Klik kiri untuk mulai memutar
            if event.button == 1:

                dragging = True
                last_mouse = event.pos

            # Scroll ke atas untuk memperbesar
            elif event.button == 4:

                zoom = max(2.0, zoom - 0.3)

            # Scroll ke bawah untuk memperkecil
            elif event.button == 5:

                zoom = min(8.0, zoom + 0.3)

        # Ketika mouse dilepaskan
        elif event.type == MOUSEBUTTONUP:

            if event.button == 1:
                dragging = False

        # Menggerakkan objek berdasarkan gerakan mouse
        elif event.type == MOUSEMOTION:

            if dragging:

                x, y = event.pos

                # Menghitung perubahan posisi mouse
                dx = x - last_mouse[0]
                dy = y - last_mouse[1]

                # Mengubah sudut rotasi objek
                rotation_y += dx * 0.7
                rotation_x += dy * 0.7

                last_mouse = event.pos


    # ==================================================
    # 13. MEMBERSIHKAN LAYAR
    # ==================================================

    glClearColor(
        0.91, 0.93, 0.96, 1
    )

    glClear(
        GL_COLOR_BUFFER_BIT |
        GL_DEPTH_BUFFER_BIT
    )


    # ==================================================
    # 14. MENGATUR POSISI KAMERA
    # ==================================================

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    gluLookAt(
        0, -zoom, 1.0,
        0, 0, 0.65,
        0, 0, 1
    )

    # Memperbarui posisi cahaya
    glLightfv(
        GL_LIGHT0,
        GL_POSITION,
        (3, -4, 5, 1)
    )


    # ==================================================
    # 15. MENGATUR ROTASI OBJEK
    # ==================================================

    glPushMatrix()

    # Mengatur posisi vas agar berada di tengah
    glTranslatef(0, 0, -0.65)

    # Rotasi berdasarkan sumbu X
    glRotatef(
        rotation_x, 1, 0, 0
    )

    # Rotasi berdasarkan sumbu Z
    glRotatef(
        rotation_y, 0, 0, 1
    )


    # ==================================================
    # 16. MENAMPILKAN VAS
    # ==================================================

    if wireframe:

        # Menonaktifkan pencahayaan
        glDisable(GL_LIGHTING)

        # Mengubah permukaan menjadi garis kerangka
        glPolygonMode(
            GL_FRONT_AND_BACK,
            GL_LINE
        )

        glColor3f(0.15, 0.15, 0.18)

        draw_vase()

        # Mengembalikan mode permukaan normal
        glPolygonMode(
            GL_FRONT_AND_BACK,
            GL_FILL
        )

        glEnable(GL_LIGHTING)

    else:

        # Menampilkan permukaan vas secara utuh
        glEnable(GL_LIGHTING)

        glColor3f(1, 1, 1)

        draw_vase()

    # Mengakhiri transformasi objek
    glPopMatrix()


    # ==================================================
    # 17. MEMPERBARUI TAMPILAN
    # ==================================================

    # Menampilkan hasil gambar ke layar
    pygame.display.flip()

    # Membatasi kecepatan menjadi 60 FPS
    clock.tick(60)


# Menutup program
pygame.quit()
