
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Circle

# ==================================================
# 1. PENGATURAN ANIMASI
# ==================================================

FPS = 30
DURASI = 10
JUMLAH_FRAME = FPS * DURASI

fig, ax = plt.subplots(figsize=(12, 7))

ax.set_xlim(-4, 14)
ax.set_ylim(-1, 10)
ax.set_aspect("equal")
ax.axis("off")

fig.patch.set_facecolor("#BFE9FF")
ax.set_facecolor("#BFE9FF")

ax.set_title(
    "PERJALANAN MOBIL MELEWATI POLISI TIDUR",
    fontsize=15,
    fontweight="bold",
    color="#24445C",
    pad=15
)

# ==================================================
# 2. LATAR LANGIT DAN MATAHARI
# ==================================================

matahari = Circle(
    (11.5, 8.2), 0.7,
    color="#FFD447",
    zorder=1
)
ax.add_patch(matahari)

# Sinar matahari
sinar = []
for i in range(12):
    sudut = i * 2 * np.pi / 12
    garis, = ax.plot(
        [11.5 + 0.85*np.cos(sudut),
         11.5 + 1.05*np.cos(sudut)],
        [8.2 + 0.85*np.sin(sudut),
         8.2 + 1.05*np.sin(sudut)],
        color="#F5B942",
        linewidth=2,
        zorder=1
    )
    sinar.append(garis)

# ==================================================
# 3. MEMBUAT AWAN
# ==================================================

awan = []

def buat_awan(x, y):

    bagian = []

    posisi = [
        (x, y, 0.35),
        (x + 0.4, y + 0.2, 0.45),
        (x + 0.85, y, 0.35),
        (x + 0.45, y - 0.08, 0.35)
    ]

    for px, py, r in posisi:
        lingkaran = Circle(
            (px, py), r,
            color="white",
            zorder=2
        )
        ax.add_patch(lingkaran)
        bagian.append(lingkaran)

    awan.append((bagian, x, y))


buat_awan(-2, 8)
buat_awan(4, 7.5)
buat_awan(10, 9)

# ==================================================
# 4. MEMBUAT RUMAH SEBAGAI LATAR
# ==================================================

dinding = Polygon(
    [(7, 1), (7, 5.3), (12, 5.3), (12, 1)],
    closed=True,
    facecolor="#F4D3A2",
    edgecolor="#684C37",
    linewidth=2,
    zorder=2
)
ax.add_patch(dinding)

atap = Polygon(
    [(6.5, 5.3), (9.5, 8), (12.5, 5.3)],
    closed=True,
    facecolor="#D94A42",
    edgecolor="#713B32",
    linewidth=2,
    zorder=3
)
ax.add_patch(atap)

pintu = Rectangle(
    (9, 1), 1, 2,
    facecolor="#8B5A36",
    edgecolor="black",
    linewidth=1.5,
    zorder=4
)
ax.add_patch(pintu)

ax.add_patch(
    Circle((9.8, 2), 0.06, color="yellow", zorder=5)
)

for x in [7.5, 10.8]:
    ax.add_patch(
        Rectangle(
            (x, 3.3), 0.9, 1,
            facecolor="#8ED9F2",
            edgecolor="#684C37",
            linewidth=2,
            zorder=4
        )
    )
    ax.plot(
        [x + 0.45, x + 0.45],
        [3.3, 4.3],
        color="#684C37",
        zorder=5
    )
    ax.plot(
        [x, x + 0.9],
        [3.8, 3.8],
        color="#684C37",
        zorder=5
    )

# Cerobong
ax.add_patch(
    Rectangle(
        (10.8, 6.4), 0.6, 1.2,
        facecolor="#8B5A36",
        edgecolor="black",
        zorder=2
    )
)

# ==================================================
# 5. POHON DAN RUMPUT
# ==================================================

for x in [1.5, 12.8]:
    ax.add_patch(
        Rectangle(
            (x - 0.12, 0.3), 0.24, 1.5,
            facecolor="#89552F",
            zorder=3
        )
    )

    for dx, dy, r in [
        (0, 2, 0.65),
        (-0.4, 1.7, 0.5),
        (0.4, 1.7, 0.5)
    ]:
        ax.add_patch(
            Circle(
                (x + dx, dy), r,
                facecolor="#4CA65A",
                edgecolor="#347642",
                zorder=3
            )
        )

# Tanah
ax.add_patch(
    Rectangle(
        (-4, -1), 19, 1.2,
        facecolor="#78BC68",
        zorder=2
    )
)

# ==================================================
# 6. JALAN DAN POLISI TIDUR
# ==================================================

ax.add_patch(
    Rectangle(
        (-4, -0.15), 19, 0.65,
        facecolor="#555B62",
        zorder=3
    )
)

# Garis pembatas jalan
ax.plot(
    [-4, 15], [0.15, 0.15],
    color="white",
    linewidth=1.5,
    alpha=0.6,
    zorder=4
)

# Garis jalan yang akan bergerak
garis_jalan = []

for i in range(7):
    garis, = ax.plot(
        [i * 3, i * 3 + 1.2],
        [0.05, 0.05],
        color="white",
        linewidth=3,
        solid_capstyle="round",
        zorder=4
    )
    garis_jalan.append(garis)

# Polisi tidur
polisi_tidur = Polygon(
    [(4.7, 0.5), (5, 0.8),
     (6.2, 0.8), (6.5, 0.5)],
    closed=True,
    facecolor="#FFD447",
    edgecolor="#333333",
    linewidth=1.5,
    zorder=5
)
ax.add_patch(polisi_tidur)

# ==================================================
# 7. MEMBUAT MOBIL
# ==================================================

badan_mobil = Polygon(
    [
        (0, 0.3), (2.9, 0.3),
        (3, 0.85), (2.5, 1.05),
        (0.7, 1.05), (0.3, 0.6)
    ],
    closed=True,
    facecolor="#E53935",
    edgecolor="#8D1717",
    linewidth=2,
    zorder=8
)
ax.add_patch(badan_mobil)

atap_mobil = Polygon(
    [
        (0.65, 1.05), (1.1, 1.65),
        (2.1, 1.65), (2.55, 1.05)
    ],
    closed=True,
    facecolor="#C62828",
    edgecolor="#8D1717",
    linewidth=2,
    zorder=8
)
ax.add_patch(atap_mobil)

kaca = Polygon(
    [
        (1.18, 1.13), (1.38, 1.55),
        (2.02, 1.55), (2.35, 1.13)
    ],
    closed=True,
    facecolor="#B8E8F7",
    edgecolor="#333333",
    linewidth=1.5,
    zorder=9
)
ax.add_patch(kaca)

# Lampu
lampu_depan = Circle(
    (2.85, 0.65), 0.11,
    color="#FFF176",
    zorder=10
)
ax.add_patch(lampu_depan)

lampu_belakang = Circle(
    (0.12, 0.62), 0.1,
    color="#FF8A65",
    zorder=10
)
ax.add_patch(lampu_belakang)

# Bumper
bumper, = ax.plot(
    [2.85, 3.05], [0.4, 0.4],
    color="#333333",
    linewidth=4,
    zorder=10
)

# ==================================================
# 8. MEMBUAT RODA
# ==================================================

pusat_roda = [(0.7, 0.35), (2.3, 0.35)]
roda = []
velg = []
spokes = []

for px, py in pusat_roda:

    ban = Circle(
        (px, py), 0.36,
        facecolor="#202124",
        edgecolor="#111111",
        linewidth=2,
        zorder=11
    )
    ax.add_patch(ban)
    roda.append(ban)

    tengah = Circle(
        (px, py), 0.19,
        facecolor="#BFC7CE",
        edgecolor="white",
        linewidth=1.5,
        zorder=12
    )
    ax.add_patch(tengah)
    velg.append(tengah)

    kumpulan = []

    for i in range(6):
        garis, = ax.plot(
            [], [],
            color="#FFFFFF",
            linewidth=2,
            zorder=13
        )
        kumpulan.append(garis)

    spokes.append(kumpulan)

# ==================================================
# 9. FUNGSI POSISI MOBIL
# ==================================================

def posisi_titik(titik, x, y, sudut):

    # Titik pusat rotasi bodi
    pusat = np.array([1.5, 0.8])

    titik = np.array(titik)
    sudut = sudut

    R = np.array([
        [np.cos(sudut), -np.sin(sudut)],
        [np.sin(sudut), np.cos(sudut)]
    ])

    hasil = (titik - pusat) @ R.T + pusat

    hasil[:, 0] += x
    hasil[:, 1] += y

    return hasil


def update_mobil(x, y, sudut, putaran):

    # Badan dan atap mengalami translasi dan sedikit rotasi
    badan_mobil.set_xy(
        posisi_titik(
            [(0, 0.3), (2.9, 0.3), (3, 0.85),
             (2.5, 1.05), (0.7, 1.05), (0.3, 0.6)],
            x, y, sudut
        )
    )

    atap_mobil.set_xy(
        posisi_titik(
            [(0.65, 1.05), (1.1, 1.65),
             (2.1, 1.65), (2.55, 1.05)],
            x, y, sudut
        )
    )

    kaca.set_xy(
        posisi_titik(
            [(1.18, 1.13), (1.38, 1.55),
             (2.02, 1.55), (2.35, 1.13)],
            x, y, sudut
        )
    )

    # Posisi lampu dan bumper
    lampu_depan.center = posisi_titik(
        [(2.85, 0.65)], x, y, sudut
    )[0]

    lampu_belakang.center = posisi_titik(
        [(0.12, 0.62)], x, y, sudut
    )[0]

    bumper.set_data(
        posisi_titik(
            [(2.85, 0.4), (3.05, 0.4)],
            x, y, sudut
        ).T
    )

    # Translasi roda dan rotasi jari-jari velg
    for i, (px, py) in enumerate(pusat_roda):

        pusat = posisi_titik(
            [(px, py)], x, y, sudut
        )[0]

        roda[i].center = pusat
        velg[i].center = pusat

        for j, garis in enumerate(spokes[i]):

            theta = putaran + j * 2 * np.pi / 6

            titik_ujung = [
                px + 0.17 * np.cos(theta),
                py + 0.17 * np.sin(theta)
            ]

            ujung = posisi_titik(
                [titik_ujung], x, y, sudut
            )[0]

            garis.set_data(
                [pusat[0], ujung[0]],
                [pusat[1], ujung[1]]
            )

# ==================================================
# 10. FUNGSI GERAKAN MEMANTUL
# ==================================================

def hitung_pantulan(x):

    # Mobil mulai mendekati polisi tidur
    awal = 3.1
    akhir = 7.0

    if awal <= x <= akhir:

        t = (x - awal) / (akhir - awal)

        # Gerakan naik dan turun halus
        tinggi = 0.42 * (np.sin(np.pi * t) ** 2)

        # Kemiringan bodi ketika melewati polisi tidur
        kemiringan = 0.07 * np.sin(2 * np.pi * t)

    else:
        tinggi = 0
        kemiringan = 0

    return tinggi, kemiringan

# ==================================================
# 11. FUNGSI UPDATE ANIMASI
# ==================================================

def update(frame):

    # Gerakan mobil
    x = -3.5 + frame * 0.045

    # Menghitung pantulan
    tinggi, kemiringan = hitung_pantulan(x)

    # ROTASI RODA
    jarak = frame * 0.045
    putaran = -jarak / 0.36

    # TRANSLASI + ROTASI BODI + MEMANTUL
    update_mobil(
        x, 0.2 + tinggi,
        kemiringan, putaran
    )

    # Awan bergerak perlahan
    for bagian, awal_x, y in awan:

        pergeseran = (frame * 0.012) % 20

        posisi_x = awal_x + pergeseran

        if posisi_x > 15:
            posisi_x -= 20

        for lingkaran, (dx, dy, r) in zip(
            bagian,
            [
                (0, 0, 0.35),
                (0.4, 0.2, 0.45),
                (0.85, 0, 0.35),
                (0.45, -0.08, 0.35)
            ]
        ):
            lingkaran.center = (
                posisi_x + dx,
                y + dy
            )

    # Matahari berdenyut secara halus
    ukuran = 0.7 + 0.035 * np.sin(frame * 0.06)
    matahari.set_radius(ukuran)

    # Sinar matahari ikut berubah
    for i, garis in enumerate(sinar):

        sudut = i * 2 * np.pi / 12
        r1 = ukuran + 0.12
        r2 = ukuran + 0.32

        garis.set_data(
            [
                11.5 + r1 * np.cos(sudut),
                11.5 + r2 * np.cos(sudut)
            ],
            [
                8.2 + r1 * np.sin(sudut),
                8.2 + r2 * np.sin(sudut)
            ]
        )

    # Garis jalan bergerak
    for i, garis in enumerate(garis_jalan):

        posisi = (i * 3 - frame * 0.09) % 20 - 4

        garis.set_data(
            [posisi, posisi + 1.2],
            [0.05, 0.05]
        )

    return []

# ==================================================
# 12. MENJALANKAN ANIMASI
# ==================================================

ani = animation.FuncAnimation(
    fig,
    update,
    frames=JUMLAH_FRAME,
    interval=1000 / FPS,
    blit=False,
    repeat=True
)

plt.tight_layout()
plt.show()

# ==================================================
# 13. MENYIMPAN VIDEO
# ==================================================

# Untuk menyimpan GIF, hapus tanda # berikut:
# ani.save("mini_project.gif", writer="pillow", fps=FPS)

# Untuk menyimpan MP4, pastikan FFmpeg sudah terpasang:
# ani.save("mini_project.mp4", writer="ffmpeg", fps=FPS)
