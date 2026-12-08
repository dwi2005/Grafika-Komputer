
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Circle

# ==================================================
# 1. MEMBUAT BIDANG KOORDINAT
# ==================================================

fig, ax = plt.subplots(figsize=(12, 7))

ax.set_xlim(-4, 14)
ax.set_ylim(-1, 10)
ax.set_aspect("equal")

ax.set_xticks(range(-4, 15))
ax.set_yticks(range(-1, 11))

ax.grid(True, color="lightgray", alpha=0.5)
ax.set_axisbelow(True)

ax.set_title(
    "Mini Project: Animasi Mobil Melewati Polisi Tidur",
    fontsize=14
)

ax.set_xlabel("Sumbu X")
ax.set_ylabel("Sumbu Y")


# ==================================================
# 2. MEMBUAT LATAR RUMAH
#    Menggunakan desain rumah sebelumnya
# ==================================================

# Dinding rumah
dinding = Polygon(
    [(3, 1), (3, 5.3), (9, 5.3), (9, 1)],
    closed=True,
    facecolor="wheat",
    edgecolor="black",
    linewidth=2,
    zorder=1
)
ax.add_patch(dinding)

# Atap
atap = Polygon(
    [(3, 5.3), (6, 8), (9, 5.3)],
    closed=True,
    facecolor="red",
    edgecolor="black",
    linewidth=2,
    zorder=2
)
ax.add_patch(atap)

# Cerobong
cerobong = Rectangle(
    (7.7, 6.2), 0.8, 1.8,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2,
    zorder=2
)
ax.add_patch(cerobong)

bagian_atas = Rectangle(
    (7.6, 7.8), 1, 0.25,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2,
    zorder=2
)
ax.add_patch(bagian_atas)

# Pintu
pintu = Rectangle(
    (5.4, 1), 1.2, 2,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2,
    zorder=3
)
ax.add_patch(pintu)

# Gagang pintu
ax.add_patch(
    Circle((6.35, 2), 0.07, color="black", zorder=4)
)

# Fungsi membuat jendela
def gambar_jendela(x, y):

    ax.add_patch(
        Rectangle(
            (x, y), 1, 1.2,
            facecolor="skyblue",
            edgecolor="black",
            linewidth=2,
            zorder=3
        )
    )

    ax.plot(
        [x + 0.5, x + 0.5],
        [y, y + 1.2],
        color="black",
        linewidth=2,
        zorder=4
    )

    ax.plot(
        [x, x + 1],
        [y + 0.6, y + 0.6],
        color="black",
        linewidth=2,
        zorder=4
    )


gambar_jendela(3.7, 3)
gambar_jendela(7.2, 3)


# Fungsi membuat tanaman
def gambar_tanaman(x, y):

    ax.add_patch(
        Circle((x, y), 0.35, color="green",
               ec="black", zorder=2)
    )

    ax.add_patch(
        Circle((x + 0.35, y + 0.2), 0.35,
               color="green", ec="black", zorder=2)
    )

    ax.add_patch(
        Circle((x + 0.7, y), 0.35,
               color="green", ec="black", zorder=2)
    )

    ax.plot(
        [x - 0.4, x + 1.1],
        [y - 0.35, y - 0.35],
        color="black",
        linewidth=2,
        zorder=2
    )


gambar_tanaman(1.5, 1.4)
gambar_tanaman(9.2, 1.4)


# ==================================================
# 3. MEMBUAT JALAN DAN POLISI TIDUR
# ==================================================

# Jalan
jalan = Rectangle(
    (-4, -0.3), 19, 0.6,
    facecolor="gray",
    edgecolor="black",
    zorder=3
)
ax.add_patch(jalan)

# Garis jalan
ax.plot(
    [-4, 14],
    [0, 0],
    color="white",
    linestyle="--",
    linewidth=2,
    zorder=4
)

# Polisi tidur
polisi_tidur = Polygon(
    [(5.8, 0.3), (6.1, 0.55),
     (6.8, 0.55), (7.1, 0.3)],
    closed=True,
    facecolor="yellow",
    edgecolor="black",
    linewidth=1.5,
    zorder=5
)
ax.add_patch(polisi_tidur)


# ==================================================
# 4. MEMBUAT MOBIL
# ==================================================

# Bagian badan mobil
badan_mobil = Polygon(
    [
        (0, 0),
        (2.8, 0),
        (2.8, 0.65),
        (2.4, 0.85),
        (0.7, 0.85),
        (0.3, 0.5)
    ],
    closed=True,
    facecolor="red",
    edgecolor="black",
    linewidth=2,
    zorder=8
)
ax.add_patch(badan_mobil)

# Atap mobil
atap_mobil = Polygon(
    [
        (0.65, 0.85),
        (1.05, 1.45),
        (2.05, 1.45),
        (2.45, 0.85)
    ],
    closed=True,
    facecolor="darkred",
    edgecolor="black",
    linewidth=2,
    zorder=8
)
ax.add_patch(atap_mobil)

# Kaca mobil
kaca = Polygon(
    [
        (1.12, 0.92),
        (1.25, 1.35),
        (1.95, 1.35),
        (2.25, 0.92)
    ],
    closed=True,
    facecolor="skyblue",
    edgecolor="black",
    linewidth=1.5,
    zorder=9
)
ax.add_patch(kaca)

# Lampu depan
lampu = Circle(
    (2.68, 0.42),
    0.09,
    facecolor="yellow",
    edgecolor="black",
    zorder=10
)
ax.add_patch(lampu)

# Lampu belakang
lampu_belakang = Circle(
    (0.16, 0.42),
    0.09,
    facecolor="orange",
    edgecolor="black",
    zorder=10
)
ax.add_patch(lampu_belakang)


# ==================================================
# 5. MEMBUAT RODA DAN JARI-JARI
# ==================================================

pusat_roda = [
    (0.65, 0.25),
    (2.2, 0.25)
]

roda = []
jari_jari = []

for x, y in pusat_roda:

    # Lingkaran roda
    lingkaran = Circle(
        (x, y),
        0.35,
        facecolor="black",
        edgecolor="black",
        linewidth=2,
        zorder=10
    )

    ax.add_patch(lingkaran)
    roda.append(lingkaran)

    # Velg
    velg = Circle(
        (x, y),
        0.19,
        facecolor="silver",
        edgecolor="white",
        linewidth=1,
        zorder=11
    )

    ax.add_patch(velg)
    roda.append(velg)

    # Jari-jari roda
    kumpulan_garis = []

    for i in range(4):

        garis, = ax.plot(
            [],
            [],
            color="white",
            linewidth=2,
            zorder=12
        )

        kumpulan_garis.append(garis)

    jari_jari.append(kumpulan_garis)


# ==================================================
# 6. FUNGSI TRANSFORMASI TRANSLASI
# ==================================================

def translasi_mobil(x, pantulan):

    # Menggeser badan mobil
    badan_mobil.set_xy(
        np.array([
            (0, 0),
            (2.8, 0),
            (2.8, 0.65),
            (2.4, 0.85),
            (0.7, 0.85),
            (0.3, 0.5)
        ]) + [x, pantulan]
    )

    # Menggeser atap mobil
    atap_mobil.set_xy(
        np.array([
            (0.65, 0.85),
            (1.05, 1.45),
            (2.05, 1.45),
            (2.45, 0.85)
        ]) + [x, pantulan]
    )

    # Menggeser kaca
    kaca.set_xy(
        np.array([
            (1.12, 0.92),
            (1.25, 1.35),
            (1.95, 1.35),
            (2.25, 0.92)
        ]) + [x, pantulan]
    )

    # Menggeser lampu
    lampu.center = (x + 2.68, 0.42 + pantulan)
    lampu_belakang.center = (x + 0.16, 0.42 + pantulan)

    # Menggeser roda dan velg
    for i, (px, py) in enumerate(pusat_roda):

        roda[i * 2].center = (x + px, py + pantulan)
        roda[i * 2 + 1].center = (x + px, py + pantulan)


# ==================================================
# 7. FUNGSI ROTASI RODA
# ==================================================

def rotasi_roda(sudut):

    for i, (px, py) in enumerate(pusat_roda):

        for j, garis in enumerate(jari_jari[i]):

            theta = sudut + j * (np.pi / 2)

            x1 = px
            y1 = py

            x2 = px + 0.19 * np.cos(theta)
            y2 = py + 0.19 * np.sin(theta)

            # Posisi garis mengikuti mobil
            posisi_x = badan_mobil.get_xy()[0][0]

            garis.set_data(
                [posisi_x + x1, posisi_x + x2],
                [y1 + tinggi_mobil, y2 + tinggi_mobil]
            )


# ==================================================
# 8. FUNGSI GERAKAN MEMANTUL
# ==================================================

tinggi_mobil = 0

def gerakan_memantul(x):

    # Posisi pusat mobil
    pusat_mobil = x + 1.4

    # Area sebelum dan sesudah polisi tidur
    awal = 5.2
    akhir = 7.6

    if awal <= pusat_mobil <= akhir:

        # Menghitung posisi pantulan
        t = (pusat_mobil - awal) / (akhir - awal)

        # Gerakan naik dan turun secara halus
        tinggi = 0.55 * np.sin(np.pi * t)

    else:
        tinggi = 0

    return tinggi


# ==================================================
# 9. FUNGSI UPDATE ANIMASI
# ==================================================

def update(frame):

    global tinggi_mobil

    # Posisi mobil bergerak ke kanan
    x = -3 + frame * 0.045

    # Menghitung tinggi pantulan
    pantulan = gerakan_memantul(x)

    tinggi_mobil = pantulan

    # TRANSLASI
    translasi_mobil(x, pantulan)

    # ROTASI
    # Roda berputar mengikuti jarak tempuh mobil
    jarak = frame * 0.045
    sudut = -jarak / 0.35

    rotasi_roda(sudut)

    return (
        [badan_mobil, atap_mobil, kaca,
         lampu, lampu_belakang]
        + roda
        + [garis for kumpulan in jari_jari
           for garis in kumpulan]
    )


# ==================================================
# 10. MENJALANKAN ANIMASI
# ==================================================

jumlah_frame = 300
fps = 30

ani = animation.FuncAnimation(
    fig,
    update,
    frames=jumlah_frame,
    interval=1000 / fps,
    blit=False,
    repeat=False
)

plt.tight_layout()
plt.show()

# ==================================================
# 11. MENYIMPAN ANIMASI MENJADI GIF
# ==================================================

# Hapus tanda pagar jika ingin menyimpan GIF:
# ani.save(
#     "mini_project.gif",
#     writer="pillow",
#     fps=30
# )
