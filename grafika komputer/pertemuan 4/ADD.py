
import matplotlib.pyplot as plt

# Fungsi untuk menghitung garis menggunakan DDA
def dda_line(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    steps = int(max(abs(dx), abs(dy)))

    x_inc = dx / steps
    y_inc = dy / steps

    x = float(x1)
    y = float(y1)
    pixels = []

    for i in range(steps + 1):
        pixels.append((round(x), round(y)))
        x += x_inc
        y += y_inc

    return pixels

# Koordinat sesuai soal manual
x1, y1 = 3, 1
x2, y2 = 8, 5

# Menghitung koordinat piksel
pixels = dda_line(x1, y1, x2, y2)

print("Hasil koordinat piksel DDA:")
for i, titik in enumerate(pixels):
    print(i, titik)

# Memisahkan koordinat x dan y
x_vals, y_vals = zip(*pixels)

# Visualisasi garis
plt.figure(figsize=(7, 5))
plt.plot([x1, x2], [y1, y2],
         label="Garis ideal", color="blue")
plt.scatter(x_vals, y_vals, c="red",
            marker="s", label="Piksel hasil DDA")

plt.xticks(range(0, 11))
plt.yticks(range(0, 8))
plt.grid(True, linestyle="--")
plt.xlabel("X")
plt.ylabel("Y")
plt.title("Implementasi Algoritma DDA")
plt.legend()
plt.show()
