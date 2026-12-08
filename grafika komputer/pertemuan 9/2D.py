
import pygame
import math

# ==================================================
# 1. INISIALISASI PROGRAM
# ==================================================

# Mengaktifkan library Pygame
pygame.init()

# Menentukan ukuran jendela program
WIDTH = 800
HEIGHT = 650

# Membuat jendela aplikasi
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Memberikan judul pada jendela
pygame.display.set_caption("Pemodelan Vas Bunga 2D")

# Mengatur kecepatan program
clock = pygame.time.Clock()


# ==================================================
# 2. MENENTUKAN WARNA
# ==================================================

# Warna latar belakang
BACKGROUND = (245, 242, 235)

# Warna utama badan vas
BROWN = (166, 82, 48)

# Warna garis tepi vas
DARK = (91, 43, 29)

# Warna titik kontrol kurva
BLUE = (35, 100, 200)

# Warna garis bantu
GRAY = (190, 190, 190)


# ==================================================
# 3. MENENTUKAN TITIK KONTROL BEZIER
# ==================================================

# Setiap kelompok memiliki empat titik:
# P0 = titik awal
# P1 = titik kontrol pertama
# P2 = titik kontrol kedua
# P3 = titik akhir
#
# Nilai pertama adalah koordinat X (lebar)
# Nilai kedua adalah koordinat Y (tinggi)

segments = [

    # Kurva pertama: membentuk bagian bawah vas
    [
        (0.12, 0.05),
        (0.38, 0.05),
        (0.70, 0.18),
        (0.70, 0.48)
    ],

    # Kurva kedua: membentuk badan vas yang membulat
    [
        (0.70, 0.48),
        (0.72, 0.72),
        (0.38, 0.85),
        (0.34, 1.08)
    ],

    # Kurva ketiga: membentuk bagian leher vas
    [
        (0.34, 1.08),
        (0.30, 1.22),
        (0.32, 1.28),
        (0.43, 1.30)
    ]
]


# ==================================================
# 4. FUNGSI KURVA BEZIER
# ==================================================

# Fungsi ini menghitung posisi sebuah titik pada
# kurva Bezier berdasarkan nilai parameter t.
#
# Nilai t berada antara 0 sampai 1.
#
# t = 0 berarti titik awal.
# t = 1 berarti titik akhir.

def bezier(p0, p1, p2, p3, t):

    # Menghitung koordinat X
    x = (
        (1-t)**3 * p0[0]
        + 3*(1-t)**2*t * p1[0]
        + 3*(1-t)*t**2 * p2[0]
        + t**3 * p3[0]
    )

    # Menghitung koordinat Y
    y = (
        (1-t)**3 * p0[1]
        + 3*(1-t)**2*t * p1[1]
        + 3*(1-t)*t**2 * p2[1]
        + t**3 * p3[1]
    )

    # Mengembalikan koordinat hasil perhitungan
    return (x, y)


# ==================================================
# 5. MEMBENTUK GARIS KURVA
# ==================================================

# Fungsi ini menghasilkan banyak titik pada kurva.
# Semakin banyak titik, semakin halus garisnya.

def generate_curve(segment):

    points = []

    # Membuat 101 titik dari t = 0 sampai t = 1
    for i in range(101):

        t = i / 100

        # Menghitung posisi titik menggunakan Bezier
        point = bezier(
            segment[0],
            segment[1],
            segment[2],
            segment[3],
            t
        )

        points.append(point)

    return points


# Menggabungkan semua kurva menjadi satu profil vas
profile = []

for segment in segments:

    curve = generate_curve(segment)

    # Menghindari titik yang berulang di sambungan kurva
    if profile:
        profile.extend(curve[1:])
    else:
        profile.extend(curve)


# ==================================================
# 6. KONVERSI KOORDINAT KE LAYAR
# ==================================================

# Koordinat Bezier menggunakan nilai kecil.
# Fungsi ini mengubahnya menjadi koordinat piksel
# agar bisa ditampilkan pada jendela Pygame.

def to_screen(point):

    # Mengatur posisi X agar vas berada di tengah
    x = WIDTH // 2 + point[0] * 300

    # Mengubah arah sumbu Y karena koordinat layar
    # Pygame dimulai dari bagian atas
    y = HEIGHT - 100 - point[1] * 380

    return (int(x), int(y))


# ==================================================
# 7. MENGGAMBAR OBJEK VAS
# ==================================================

def draw_vase():

    # Mengubah semua titik profil ke koordinat layar
    right_side = [
        to_screen(point)
        for point in profile
    ]

    # Membuat sisi kiri dengan pencerminan sisi kanan
    left_side = [
        (WIDTH - x, y)
        for x, y in reversed(right_side)
    ]

    # Menggabungkan sisi kanan dan kiri
    vase_shape = right_side + left_side

    # Mengisi bagian dalam vas dengan warna cokelat
    pygame.draw.polygon(
        screen,
        BROWN,
        vase_shape
    )

    # Menggambar garis tepi sisi kanan
    pygame.draw.lines(
        screen,
        DARK,
        False,
        right_side,
        3
    )

    # Menggambar garis tepi sisi kiri
    pygame.draw.lines(
        screen,
        DARK,
        False,
        left_side,
        3
    )

    # Menggambar bibir vas berbentuk oval
    pygame.draw.ellipse(
        screen,
        DARK,
        (WIDTH//2 - 129, 47, 258, 18),
        3
    )

    # Memberikan warna pada bagian dalam bibir vas
    pygame.draw.ellipse(
        screen,
        (195, 112, 75),
        (WIDTH//2 - 120, 51, 240, 10)
    )


# ==================================================
# 8. MENAMPILKAN TITIK KONTROL BEZIER
# ==================================================

def draw_control_points():

    for segment in segments:

        # Mengubah titik kontrol ke koordinat layar
        control = [
            to_screen(point)
            for point in segment
        ]

        # Menggambar garis penghubung titik kontrol
        pygame.draw.lines(
            screen,
            GRAY,
            False,
            control,
            1
        )

        # Menggambar titik kontrol berwarna biru
        for point in control:

            pygame.draw.circle(
                screen,
                BLUE,
                point,
                5
            )


# ==================================================
# 9. PENGATURAN TEKS
# ==================================================

# Menentukan jenis dan ukuran huruf
font = pygame.font.SysFont("Arial", 22, bold=True)
small_font = pygame.font.SysFont("Arial", 16)

# Variabel untuk mengatur tampilan titik kontrol
show_control = True


# ==================================================
# 10. LOOP UTAMA PROGRAM
# ==================================================

# Loop membuat program tetap berjalan
# sampai pengguna memilih keluar.

running = True

while running:

    # Membaca setiap aktivitas pengguna
    for event in pygame.event.get():

        # Jika tombol X jendela ditekan
        if event.type == pygame.QUIT:
            running = False

        # Membaca input keyboard
        if event.type == pygame.KEYDOWN:

            # ESC digunakan untuk keluar
            if event.key == pygame.K_ESCAPE:
                running = False

            # Tombol C untuk menampilkan atau
            # menyembunyikan titik kontrol
            if event.key == pygame.K_c:
                show_control = not show_control

    # Mengisi latar belakang
    screen.fill(BACKGROUND)

    # Membuat judul program
    title = font.render(
        "PEMODELAN VAS BUNGA 2D",
        True,
        DARK
    )

    # Menempatkan judul di bagian atas
    screen.blit(
        title,
        (WIDTH//2 - title.get_width()//2, 25)
    )

    # Menggambar garis sumbu tengah
    pygame.draw.line(
        screen,
        GRAY,
        (WIDTH//2, 80),
        (WIDTH//2, 570),
        1
    )

    # Memanggil fungsi untuk menggambar vas
    draw_vase()

    # Menampilkan titik kontrol jika diaktifkan
    if show_control:
        draw_control_points()

    # Menampilkan keterangan program
    info = small_font.render(
        "Kurva Bezier | C: Titik Kontrol | ESC: Keluar",
        True,
        DARK
    )

    screen.blit(
        info,
        (WIDTH//2 - info.get_width()//2, 610)
    )

    # Memperbarui tampilan layar
    pygame.display.flip()

    # Mengatur kecepatan program menjadi 60 FPS
    clock.tick(60)


# Menutup Pygame setelah program selesai
pygame.quit()
