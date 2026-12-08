"""
==========================================================
  SENJA DI PELABUHAN - Animasi 2D Python
  UTS Grafika Komputer (CS20-3505) - Ilmu Komputer UNU Blitar
==========================================================
File utama. Jalankan file ini di Thonny (tekan F5 / tombol Run).

Library : tkinter (bawaan Python, tidak perlu install apa pun)
          math, random, time, os (bawaan Python)

KONTROL KEYBOARD
  Panah Atas / Bawah    : menambah / mengurangi FPS (5 - 60)
  Panah Kanan / Kiri    : mempercepat / memperlambat animasi (0.25x - 4x)
  Spasi                 : jeda / lanjut
  1 / 2 / 3 / 4         : lompat ke Siang / Senja / Malam / Fajar
  G                     : tampilkan / sembunyikan grid sistem koordinat
  Z                     : tukar Z-order matahari <-> awan
  R                     : ulang dari awal
  Esc                   : keluar
"""

import os
import time
import tkinter as tk

from grafika import Kanvas
from adegan import Adegan, LEBAR, TINGGI, HORIZON, DURASI_SIKLUS

SKALA = 4                 # 1 piksel logis = 4x4 piksel layar (960 x 600)
FPS_AWAL = 30
FOLDER = os.path.dirname(os.path.abspath(__file__))
FOLDER_ASET = os.path.join(FOLDER, "assets")
WARNA_TRANSPARAN = "#ff00ff"   # warna kunci (magenta) = transparan pada PNG


def muat_sprite(nama_file, master):
    """
    Mengimpor aset PNG lalu mengubahnya menjadi array piksel (sprite).
    Piksel berwarna magenta (#ff00ff) dianggap transparan (color key).
    """
    img = tk.PhotoImage(file=os.path.join(FOLDER_ASET, nama_file), master=master)
    sprite = []
    for y in range(img.height()):
        baris = []
        for x in range(img.width()):
            p = img.get(x, y)
            if isinstance(p, str):                  # versi Tk lama: "r g b"
                p = tuple(int(v) for v in p.split())
            warna = "#%02x%02x%02x" % tuple(p[:3])
            baris.append(None if warna == WARNA_TRANSPARAN else warna)
        sprite.append(baris)
    return sprite


class Aplikasi:
    def __init__(self, root):
        self.root = root
        root.title("Senja di Pelabuhan - Animasi 2D | UTS Grafika Komputer")
        root.resizable(False, False)

        self.layar = tk.Canvas(root, width=LEBAR * SKALA, height=TINGGI * SKALA,
                               bg="black", highlightthickness=0)
        self.layar.pack()

        # framebuffer -> PhotoImage (ukuran asli) -> diperbesar SKALA kali
        self.foto = tk.PhotoImage(width=LEBAR, height=TINGGI)
        self.foto_besar = self.foto.zoom(SKALA)
        self.id_gambar = self.layar.create_image(0, 0, anchor="nw",
                                                 image=self.foto_besar)

        # HUD (teks di atas gambar -> layer paling depan di tkinter)
        self.hud_bayang = self.layar.create_text(11, 11, anchor="nw",
                                                 fill="black", font=("Consolas", 11, "bold"))
        self.hud = self.layar.create_text(10, 10, anchor="nw",
                                          fill="white", font=("Consolas", 11, "bold"))
        bantuan = ("[Atas/Bawah] FPS  [Kiri/Kanan] Kecepatan  [Spasi] Jeda  "
                   "[1-4] Fase  [G] Grid  [Z] Z-order  [R] Ulang")
        self.layar.create_text(11, TINGGI * SKALA - 11, anchor="sw", text=bantuan,
                               fill="black", font=("Consolas", 9))
        self.layar.create_text(10, TINGGI * SKALA - 12, anchor="sw", text=bantuan,
                               fill="#ffffcc", font=("Consolas", 9))

        # label sistem koordinat (muncul saat grid aktif)
        self.label_grid = []
        for x in range(0, LEBAR, 40):
            self._label((x * SKALA + 3, TINGGI * SKALA - 26), str(x))
        for y in range(40, TINGGI, 40):
            self._label((4, (TINGGI - 1 - y) * SKALA - 14), str(y))
        self._label((8, TINGGI * SKALA - 42), "(0,0)")
        self._label((LEBAR * SKALA - 120, (TINGGI - 1 - HORIZON) * SKALA - 16),
                    "horizon y=%d" % HORIZON)

        # imported assets
        sprite_awan = muat_sprite("awan.png", root)
        sprite_ikan = muat_sprite("ikan.png", root)

        self.kanvas = Kanvas(LEBAR, TINGGI)
        self.adegan = Adegan(sprite_awan, sprite_ikan)

        # pengaturan animasi
        self.fps_target = FPS_AWAL
        self.kecepatan = 1.0
        self.T = 0.0              # waktu animasi (detik)
        self.frame = 0
        self.jeda = False
        self.fps_aktual = 0.0
        self._hitung_frame = 0
        self._waktu_ukur = time.perf_counter()

        for tombol, aksi in {
            "<Up>": lambda e: self.ubah_fps(5),
            "<Down>": lambda e: self.ubah_fps(-5),
            "<Right>": lambda e: self.ubah_kecepatan(2),
            "<Left>": lambda e: self.ubah_kecepatan(0.5),
            "<space>": lambda e: self.toggle_jeda(),
            "<Key-g>": lambda e: self.toggle_grid(),
            "<Key-z>": lambda e: self.adegan.tukar_z_matahari_awan(),
            "<Key-r>": lambda e: self.ulang(),
            "<Key-1>": lambda e: self.lompat(0),
            "<Key-2>": lambda e: self.lompat(14),
            "<Key-3>": lambda e: self.lompat(26),
            "<Key-4>": lambda e: self.lompat(35),
            "<Escape>": lambda e: root.destroy(),
        }.items():
            root.bind(tombol, aksi)

        self.loop()

    def _label(self, pos, teks):
        i = self.layar.create_text(*pos, anchor="nw", text=teks, fill="#ffff66",
                                   font=("Consolas", 9, "bold"), state="hidden")
        self.label_grid.append(i)

    # ---------------- kontrol ----------------
    def ubah_fps(self, d):
        self.fps_target = max(5, min(60, self.fps_target + d))

    def ubah_kecepatan(self, faktor):
        self.kecepatan = max(0.25, min(4.0, self.kecepatan * faktor))

    def toggle_jeda(self):
        self.jeda = not self.jeda

    def toggle_grid(self):
        self.adegan.grid.aktif = not self.adegan.grid.aktif
        state = "normal" if self.adegan.grid.aktif else "hidden"
        for i in self.label_grid:
            self.layar.itemconfig(i, state=state)

    def ulang(self):
        self.T = 0.0
        self.frame = 0

    def lompat(self, detik_siklus):
        siklus_ke = int(self.T // DURASI_SIKLUS)
        self.T = siklus_ke * DURASI_SIKLUS + detik_siklus

    # ---------------- LOOP ANIMASI (frame demi frame) ----------------
    def loop(self):
        mulai = time.perf_counter()

        # 1. perbarui waktu: tiap frame bertambah 1/FPS detik (x kecepatan)
        if not self.jeda:
            self.T += (1.0 / self.fps_target) * self.kecepatan
            self.frame += 1

        # 2. gambar seluruh adegan ke framebuffer
        s = self.adegan.render(self.kanvas, self.T)

        # 3. kirim framebuffer ke layar
        self.foto.put(self.kanvas.ke_string_tk())
        self.foto_besar = self.foto.zoom(SKALA)
        self.layar.itemconfig(self.id_gambar, image=self.foto_besar)

        # 4. hitung FPS aktual & tampilkan HUD
        self._hitung_frame += 1
        sekarang = time.perf_counter()
        if sekarang - self._waktu_ukur >= 0.5:
            self.fps_aktual = self._hitung_frame / (sekarang - self._waktu_ukur)
            self._hitung_frame = 0
            self._waktu_ukur = sekarang
        teks = ("FPS target: %d | FPS aktual: %.1f | Kecepatan: %.2fx\n"
                "Frame: %d | Waktu: %.1f s | Fase: %s%s"
                % (self.fps_target, self.fps_aktual, self.kecepatan,
                   self.frame, s["t"], s["fase"], "  [JEDA]" if self.jeda else ""))
        self.layar.itemconfig(self.hud, text=teks)
        self.layar.itemconfig(self.hud_bayang, text=teks)

        # 5. jadwalkan frame berikutnya sesuai interval = 1000 / FPS milidetik
        durasi_ms = (time.perf_counter() - mulai) * 1000
        interval = max(1, int(1000 / self.fps_target - durasi_ms))
        self.root.after(interval, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    Aplikasi(root)
    root.mainloop()
