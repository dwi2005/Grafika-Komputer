# Mengimpor library math
# Library ini digunakan untuk operasi matematika,
# salah satunya menghitung akar dengan sqrt()
import math


# Membuat fungsi bernama hitung_jarak
# x1, y1 = koordinat titik pertama
# x2, y2 = koordinat titik kedua
def hitung_jarak(x1, y1, x2, y2):

    # Menghitung jarak menggunakan rumus:
    # √((x2-x1)² + (y2-y1)²)
    jarak = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    # Mengembalikan hasil perhitungan jarak
    return jarak


# Memanggil fungsi dengan titik pertama (0,0)
# dan titik kedua (3,4)
hasil = hitung_jarak(0, 0, 3, 4)


# Menampilkan hasil perhitungan
print("Jarak antara dua titik:", hasil)