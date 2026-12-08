
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle

# 1. Membuat bidang koordinat
fig, ax = plt.subplots(figsize=(10, 7))

ax.set_xlim(0, 11)
ax.set_ylim(0, 10)
ax.set_aspect("equal")

# 2. Membuat dinding rumah
dinding = Polygon(
    [(3, 1), (3, 5.3), (9, 5.3), (9, 1)],
    closed=True,
    facecolor="wheat",
    edgecolor="black",
    linewidth=2
)
ax.add_patch(dinding)

# 3. Membuat atap rumah
atap = Polygon(
    [(3, 5.3), (6, 8), (9, 5.3)],
    closed=True,
    facecolor="red",
    edgecolor="black",
    linewidth=2
)
ax.add_patch(atap)

# 4. Membuat cerobong asap
cerobong = Rectangle(
    (7.7, 6.2), 0.8, 1.8,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
)
ax.add_patch(cerobong)

# Bagian atas cerobong
ax.add_patch(Rectangle(
    (7.6, 7.8), 1, 0.25,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
))

# 5. Membuat pintu
pintu = Rectangle(
    (5.4, 1), 1.2, 2,
    facecolor="saddlebrown",
    edgecolor="black",
    linewidth=2
)
ax.add_patch(pintu)

# Gagang pintu
ax.add_patch(Circle((6.35, 2), 0.07, color="black"))

# 6. Membuat fungsi untuk menggambar jendela
def gambar_jendela(x, y):
    jendela = Rectangle(
        (x, y), 1, 1.2,
        facecolor="skyblue",
        edgecolor="black",
        linewidth=2
    )
    ax.add_patch(jendela)

    # Garis pembagi jendela
    ax.plot([x + 0.5, x + 0.5],
            [y, y + 1.2], color="black", linewidth=2)

    ax.plot([x, x + 1],
            [y + 0.6, y + 0.6], color="black", linewidth=2)

# Membuat dua jendela
gambar_jendela(3.7, 3)
gambar_jendela(7.2, 3)

# 7. Membuat fungsi untuk menggambar tanaman
def gambar_tanaman(x, y):
    # Membuat daun berbentuk lingkaran
    ax.add_patch(Circle(
        (x, y), 0.35,
        facecolor="green",
        edgecolor="black"
    ))

    ax.add_patch(Circle(
        (x + 0.35, y + 0.2), 0.35,
        facecolor="green",
        edgecolor="black"
    ))

    ax.add_patch(Circle(
        (x + 0.7, y), 0.35,
        facecolor="green",
        edgecolor="black"
    ))

    # Garis tanah
    ax.plot([x - 0.4, x + 1.1],
            [y - 0.35, y - 0.35],
            color="black", linewidth=2)

# Tanaman kiri dan kanan
gambar_tanaman(1.5, 1.4)
gambar_tanaman(9.2, 1.4)

# 8. Menandai titik koordinat rumah
titik_x = [3, 3, 6, 9, 9, 5.4, 6.6]
titik_y = [1, 5.3, 8, 5.3, 1, 1, 1]

ax.scatter(titik_x, titik_y, color="black", s=30, zorder=5)

# 9. Mengatur koordinat dan garis kisi
ax.set_xticks(range(0, 11))
ax.set_yticks(range(0, 11))

ax.grid(True, color="lightgray", linewidth=0.8)
ax.set_axisbelow(True)

# 10. Memberi judul dan nama sumbu
ax.set_title("Gambar Rumah pada Koordinat Kartesius")
ax.set_xlabel("Sumbu X")
ax.set_ylabel("Sumbu Y")

# 11. Menampilkan gambar
plt.tight_layout()
plt.show()
