"""
==============================================================
  SENJA DI PELABUHAN - Animasi 2D Python
  UTS Grafika Komputer (CS20-3505) - Ilmu Komputer UNU Blitar
==============================================================
File utama. Buka file ini di Thonny lalu tekan F5 (Run).

Library: pygame  (install sekali lewat Thonny: Tools > Manage packages >
         ketik "pygame" > Install)

KONTROL KEYBOARD
  Panah Atas / Bawah   : tambah / kurangi FPS (5 - 60)
  Panah Kanan / Kiri   : percepat / perlambat animasi (0.25x - 4x)
  Spasi                : jeda / lanjut
  1 / 2 / 3 / 4        : lompat ke Siang / Senja / Malam / Fajar
  G                    : tampilkan / sembunyikan grid sistem koordinat
  Z                    : tukar Z-order matahari <-> awan
  H                    : sembunyikan / tampilkan teks info (HUD)
  R                    : ulang dari awal
  Esc                  : keluar
"""

import os
import sys

import pygame

from grafika import Kanvas
from adegan import Adegan, LEBAR, TINGGI, HORIZON, DURASI_SIKLUS

FPS_AWAL = 30
FOLDER_ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def muat(nama):
    """Mengimpor aset PNG (imported asset) dengan kanal transparansi."""
    return pygame.image.load(os.path.join(FOLDER_ASET, nama)).convert_alpha()


class Aplikasi:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Senja di Pelabuhan - Animasi 2D | UTS Grafika Komputer")
        self.layar = pygame.display.set_mode((LEBAR, TINGGI))
        self.kanvas = Kanvas(self.layar)

        aset = {
            "latar": muat("latar.png"),
            "awan": [muat("awan1.png"), muat("awan2.png"), muat("awan3.png")],
            "bebek": [muat("bebek_%d.png" % i) for i in range(1, 6)],
            "kapal": muat("kapal.png"),
            "lumba": muat("lumba.png"),
            "pohon": muat("pohon_kelapa.png"),
        }
        self.adegan = Adegan(aset)

        self.font = pygame.font.SysFont("consolas", 15, bold=True)
        self.font_kecil = pygame.font.SysFont("consolas", 13)
        self.jam = pygame.time.Clock()

        # pengaturan animasi
        self.fps_target = FPS_AWAL
        self.kecepatan = 1.0
        self.T = 0.0          # waktu animasi (detik)
        self.frame = 0
        self.jeda = False
        self.hud = True

    # ---------------- kontrol keyboard ----------------
    def tombol(self, key):
        if key == pygame.K_UP:
            self.fps_target = min(60, self.fps_target + 5)
        elif key == pygame.K_DOWN:
            self.fps_target = max(5, self.fps_target - 5)
        elif key == pygame.K_RIGHT:
            self.kecepatan = min(4.0, self.kecepatan * 2)
        elif key == pygame.K_LEFT:
            self.kecepatan = max(0.25, self.kecepatan / 2)
        elif key == pygame.K_SPACE:
            self.jeda = not self.jeda
        elif key == pygame.K_g:
            self.adegan.grid.aktif = not self.adegan.grid.aktif
        elif key == pygame.K_z:
            self.adegan.tukar_z_matahari_awan()
        elif key == pygame.K_h:
            self.hud = not self.hud
        elif key == pygame.K_r:
            self.T, self.frame = 0.0, 0
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
            detik = {pygame.K_1: 2, pygame.K_2: 17, pygame.K_3: 30, pygame.K_4: 42}[key]
            self.T = (self.T // DURASI_SIKLUS) * DURASI_SIKLUS + detik

    # ---------------- teks di layar ----------------
    def tulis(self, teks, x, y, font, warna=(255, 255, 255)):
        self.layar.blit(font.render(teks, True, (0, 0, 0)), (x + 1, y + 1))
        self.layar.blit(font.render(teks, True, warna), (x, y))

    def gambar_hud(self, s):
        panel = pygame.Surface((420, 50), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 110))
        self.layar.blit(panel, (8, 8))
        self.tulis("FPS target: %d | FPS aktual: %.1f | Kecepatan: %.2fx"
                   % (self.fps_target, self.jam.get_fps(), self.kecepatan), 14, 12, self.font)
        self.tulis("Frame: %d | Waktu: %4.1f s | Fase: %s%s"
                   % (self.frame, s["t"], s["fase"], "  [JEDA]" if self.jeda else ""),
                   14, 32, self.font)
        self.tulis("[Atas/Bawah] FPS  [Kiri/Kanan] Kecepatan  [Spasi] Jeda  [1-4] Fase  "
                   "[G] Grid  [Z] Z-order  [H] Info  [R] Ulang", 10, TINGGI - 20,
                   self.font_kecil, (255, 250, 210))

    def gambar_label_grid(self):
        for x in range(0, LEBAR, 120):
            self.tulis(str(x), x + 3, TINGGI - 38, self.font_kecil, (255, 255, 120))
        for y in range(120, TINGGI, 120):
            self.tulis(str(y), 4, TINGGI - 1 - y - 15, self.font_kecil, (255, 255, 120))
        self.tulis("(0,0)", 6, TINGGI - 54, self.font_kecil, (255, 255, 120))
        self.tulis("horizon y=%d" % HORIZON, LEBAR - 130, TINGGI - 1 - HORIZON - 17,
                   self.font_kecil, (255, 220, 60))

    # ---------------- satu frame ----------------
    def render_frame(self):
        s = self.adegan.render(self.kanvas, self.T)
        if self.adegan.grid.aktif:
            self.gambar_label_grid()
        if self.hud:
            self.gambar_hud(s)
        return s

    # ---------------- LOOP ANIMASI ----------------
    def jalankan(self):
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                    pygame.quit()
                    return
                if e.type == pygame.KEYDOWN:
                    self.tombol(e.key)
            # 1. waktu animasi bertambah 1/FPS detik per frame (x kecepatan)
            if not self.jeda:
                self.T += (1.0 / self.fps_target) * self.kecepatan
                self.frame += 1
            # 2. gambar seluruh adegan, 3. tampilkan ke layar
            self.render_frame()
            pygame.display.flip()
            # 4. tunggu sesuai interval = 1000 / FPS milidetik
            self.jam.tick(self.fps_target)


if __name__ == "__main__":
    Aplikasi().jalankan()
    sys.exit()
