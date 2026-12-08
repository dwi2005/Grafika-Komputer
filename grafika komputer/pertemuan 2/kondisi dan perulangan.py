# PRAKTIKUM 5 - LIST, TUPLE, DICTIONARY


# ===== LIST =====

# Membuat list berisi tiga titik
titik = [(0, 0), (50, 50), (100, 0)]

# Menampilkan semua titik menggunakan for
print("Daftar titik:")

for t in titik:
    print(t)


# ===== TUPLE =====

# Menyimpan satu titik pusat
pusat = (0, 0)

# Menampilkan titik pusat
print("\nTitik pusat:", pusat)


# ===== DICTIONARY =====

# Menyimpan atribut sebuah objek
objek = {
    "x": 10,
    "y": 20,
    "warna": "biru"
}

# Menampilkan atribut objek
print(f"Titik ({objek['x']},{objek['y']}) berwarna {objek['warna']}.")