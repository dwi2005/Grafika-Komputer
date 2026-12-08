
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from matplotlib.patches import Circle

# =====================================
# 1. MEMBUAT AREA ANIMASI
# =====================================

fig, ax = plt.subplots(figsize=(8, 4))

ax.set_xlim(0, 10)
ax.set_ylim(-1, 4)
ax.set_aspect('equal')
ax.axis('off')

ax.set_title(
    "Animasi Translasi dan Rotasi",
    fontsize=14
)

# =====================================
# 2. MEMBUAT OBJEK BOLA
# =====================================

bola, = ax.plot(
    0, 2,
    'o',
    color='red',
    markersize=20
)

# =====================================
# 3. MEMBUAT OBJEK RODA
# =====================================

# Posisi pusat roda
pusat_x = 7
pusat_y = 2

# Ban luar
ban = Circle(
    (pusat_x, pusat_y),
    1,
    color='#222222',
    zorder=2
)
ax.add_patch(ban)

# Velg
velg = Circle(
    (pusat_x, pusat_y),
    0.78,
    color='#BDBDBD',
    zorder=3
)
ax.add_patch(velg)

# Lingkaran bagian dalam
lingkaran_dalam = Circle(
    (pusat_x, pusat_y),
    0.65,
    fill=False,
    edgecolor='#555555',
    linewidth=2,
    zorder=4
)
ax.add_patch(lingkaran_dalam)

# Membuat lima jari-jari roda
jari_jari = []

for i in range(5):

    garis, = ax.plot(
        [],
        [],
        color='white',
        linewidth=7,
        solid_capstyle='round',
        zorder=5
    )

    jari_jari.append(garis)

# =====================================
# 4. FUNGSI ANIMASI
# =====================================

def update(frame):

    # TRANSLASI BOLA
    x = frame * 0.1

    bola.set_data([x], [2])

    # ROTASI RODA
    theta = np.deg2rad(frame * 5)

    for i, garis in enumerate(jari_jari):

        sudut_roda = theta + i * (2 * np.pi / 5)

        # Koordinat jari-jari roda
        xr = [
            pusat_x,
            pusat_x + 0.65 * np.cos(sudut_roda)
        ]

        yr = [
            pusat_y,
            pusat_y + 0.65 * np.sin(sudut_roda)
        ]

        garis.set_data(xr, yr)

    return (bola, *jari_jari)

# =====================================
# 5. MENJALANKAN ANIMASI
# =====================================

ani = animation.FuncAnimation(
    fig,
    update,
    frames=100,
    interval=30,
    blit=False
)

plt.show()
