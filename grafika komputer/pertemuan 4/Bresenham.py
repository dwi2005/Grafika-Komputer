
import matplotlib.pyplot as plt

# Fungsi untuk menghitung garis Bresenham
def bresenham_line(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    p = 2 * dy - dx

    x = x1
    y = y1
    pixels = []

    for i in range(dx + 1):
        pixels.append((x, y))

        if i < dx:
            if p < 0:
                # Pilih E: bergerak ke kanan
                p = p + 2 * dy
                x = x + 1
            else:
                # Pilih NE: bergerak ke kanan dan naik
                p = p + 2 * dy - 2 * dx
                x = x + 1
                y = y + 1

    return pixels

# Koordinat sesuai soal manual
x1, y1 = 2, 1
x2, y2 = 9, 5

# Menghitung koordinat piksel
pixels = bresenham_line(x1, y1, x2, y2)

print("Hasil koordinat piksel Bresenham:")
for i, titik in enumerate(pixels):
    print(i, titik)

# Memisahkan koordinat x dan y
x_vals, y_vals = zip(*pixels)

# Visualisasi garis
plt.figure(figsize=(7, 5))
plt.plot([x1, x2], [y1, y2],
         label="Garis ideal", color="blue")
plt.scatter(x_vals, y_vals, c="red",
            marker="s", label="Piksel Bresenham")

plt.xticks(range(0, 11))
plt.yticks(range(0, 8))
plt.grid(True, linestyle="--")
plt.xlabel("X")
plt.ylabel("Y")
plt.title("Implementasi Algoritma Bresenham")
plt.legend()
plt.show()
