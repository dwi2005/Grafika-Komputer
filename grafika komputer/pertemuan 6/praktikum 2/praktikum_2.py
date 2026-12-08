
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Circle
from matplotlib.transforms import Affine2D

# ==========================================
# 1. MEMBUAT BIDANG KOORDINAT
# ==========================================

fig, ax = plt.subplots(figsize=(10, 7))

ax.set_xlim(-2, 14)
ax.set_ylim(-2, 12)
ax.set_aspect("equal")

ax.set_xticks(range(-2, 15))
ax.set_yticks(range(-2, 13))

ax.grid(True, color="lightgray", linewidth=0.8)
ax.set_axisbelow(True)

ax.set_title("Animasi Transformasi Geometri Gabungan")
ax.set_xlabel("Sumbu X")
ax.set_ylabel("Sumbu Y")

# Menampung semua objek rumah
objek = []

# ==========================================
# 2. MEMBUAT DINDING RUMAH
# ==========================================

dinding = Polygon(
    [(3, 1), (3, 5.3), (9, 5.3), (9, 1)],
    closed=True,
    facecolor="wheat",
    edgecolor="black",
    linewidth=2
)

ax.add_patch(dinding)
objek.append(dinding)

# ==========================================
# 3. MEMBUAT ATAP RUMAH
# ==========================================

atap = Polygon(
    [(3, 5.3), (6, 8), (9, 5.3)],
    closed=True,
    facecolor="red",
    edgecolor="black",
    linewidth=2
)

ax.add_patch(atap)
objek.append(atap)

# ==========================================
# 4. MEMBUAT CEROBONG ASAP
# ==========================================

cerobong = Rectangle(
    (7.7, 6.2), 0.8, 1.8,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
)

ax.add_patch(cerobong)
objek.append(cerobong)

bagian_atas = Rectangle(
    (7.6, 7.8), 1, 0.25,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
)

ax.add_patch(bagian_atas)
objek.append(bagian_atas)

# ==========================================
# 5. MEMBUAT PINTU DAN GAGANG
# ==========================================

pintu = Rectangle(
    (5.4, 1), 1.2, 2,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
)

ax.add_patch(pintu)
objek.append(pintu)

gagang = Circle((6.35, 2), 0.07, color="black")

ax.add_patch(gagang)
objek.append(gagang)

# ==========================================
# 6. MEMBUAT JENDELA
# ==========================================

def gambar_jendela(x, y):

    jendela = Rectangle(
        (x, y), 1, 1.2,
        facecolor="skyblue",
        edgecolor="black",
        linewidth=2
    )

    ax.add_patch(jendela)
    objek.append(jendela)

    garis1, = ax.plot(
        [x + 0.5, x + 0.5],
        [y, y + 1.2],
        color="black",
        linewidth=2
    )

    objek.append(garis1)

    garis2, = ax.plot(
        [x, x + 1],
        [y + 0.6, y + 0.6],
        color="black",
        linewidth=2
    )

    objek.append(garis2)


gambar_jendela(3.7, 3)
gambar_jendela(7.2, 3)

# ==========================================
# 7. MEMBUAT TANAMAN
# ==========================================

def gambar_tanaman(x, y):

    daun1 = Circle(
        (x, y), 0.35,
        facecolor="green",
        edgecolor="black"
    )

    ax.add_patch(daun1)
    objek.append(daun1)

    daun2 = Circle(
        (x + 0.35, y + 0.2), 0.35,
        facecolor="green",
        edgecolor="black"
    )

    ax.add_patch(daun2)
    objek.append(daun2)

    daun3 = Circle(
        (x + 0.7, y), 0.35,
        facecolor="green",
        edgecolor="black"
    )

    ax.add_patch(daun3)
    objek.append(daun3)

    tanah, = ax.plot(
        [x - 0.4, x + 1.1],
        [y - 0.35, y - 0.35],
        color="black",
        linewidth=2
    )

    objek.append(tanah)


gambar_tanaman(1.5, 1.4)
gambar_tanaman(9.2, 1.4)

# ==========================================
# 8. MENAMBAHKAN TITIK KOORDINAT
# ==========================================

titik_x = [3, 3, 6, 9, 9, 5.4, 6.6]
titik_y = [1, 5.3, 8, 5.3, 1, 1, 1]

titik, = ax.plot(
    titik_x,
    titik_y,
    "ko",
    markersize=5
)

objek.append(titik)

# ==========================================
# 9. FUNGSI TRANSFORMASI GEOMETRI
# ==========================================

def transformasi(skala, sudut, dx, dy):

    # Titik pusat transformasi
    pusat_x = 6
    pusat_y = 4.5

    # Menggabungkan matriks transformasi
    matriks = (
        Affine2D()
        .translate(-pusat_x, -pusat_y)
        .scale(skala)
        .rotate(sudut)
        .translate(pusat_x + dx, pusat_y + dy)
    )

    # Menerapkan transformasi pada seluruh objek
    for gambar in objek:
        gambar.set_transform(matriks + ax.transData)


# ==========================================
# 10. MEMBUAT ANIMASI
# ==========================================

def update(frame):

    # TAHAP 1: SCALING
    if frame <= 20:

        skala = 1 - (0.2 * frame / 20)
        sudut = 0
        dx = 0
        dy = 0

    # TAHAP 2: ROTASI
    elif frame <= 40:

        skala = 0.8

        sudut = np.deg2rad(
            20 * (frame - 20) / 20
        )

        dx = 0
        dy = 0

    # TAHAP 3: TRANSLASI
    else:

        skala = 0.8
        sudut = np.deg2rad(20)

        dx = 1.5 * (frame - 40) / 20
        dy = 0.5 * (frame - 40) / 20

    transformasi(skala, sudut, dx, dy)

    return objek


# ==========================================
# 11. MENJALANKAN ANIMASI
# ==========================================

ani = animation.FuncAnimation(
    fig,
    update,
    frames=61,
    interval=100,
    blit=False,
    repeat=False
)

plt.tight_layout()
plt.show()
