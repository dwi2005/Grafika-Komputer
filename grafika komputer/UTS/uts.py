
import pygame
import math
import sys

# ==========================================================
# CITY PARK - A MORNING IN THE CITY
# UTS GRAFIKA KOMPUTER
# ==========================================================

pygame.init()

# ---------------- KONFIGURASI ----------------

WIDTH = 1000
HEIGHT = 650
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CITY PARK - A Morning in the City")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 18, bold=True)
small_font = pygame.font.SysFont("Arial", 13)

# Warna
WHITE = (255, 255, 255)
BLACK = (30, 35, 45)
SKY = (125, 195, 235)
GREEN = (100, 170, 85)
DARK_GREEN = (45, 115, 65)
ROAD = (65, 70, 78)
YELLOW = (255, 210, 60)


# ==========================================================
# 1. SISTEM KOORDINAT DAN PIXEL
# ==========================================================

def pixel(x, y, color):
    x = int(round(x))
    y = int(round(y))

    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        screen.set_at((x, y), color)


# ==========================================================
# 2. ALGORITMA GARIS DDA
# ==========================================================

def dda_line(x1, y1, x2, y2, color):

    dx = x2 - x1
    dy = y2 - y1

    steps = int(max(abs(dx), abs(dy)))

    if steps == 0:
        pixel(x1, y1, color)
        return

    x_increment = dx / steps
    y_increment = dy / steps

    x = x1
    y = y1

    for i in range(steps + 1):
        pixel(x, y, color)

        x += x_increment
        y += y_increment


# ==========================================================
# 3. ALGORITMA MIDPOINT CIRCLE
# ==========================================================

def midpoint_circle(cx, cy, radius, color, filled=False):

    x = 0
    y = radius
    p = 1 - radius

    while x <= y:

        if filled:
            # Menggambar lingkaran menggunakan garis horizontal
            pygame.draw.line(
                screen, color,
                (int(cx - x), int(cy + y)),
                (int(cx + x), int(cy + y))
            )

            pygame.draw.line(
                screen, color,
                (int(cx - x), int(cy - y)),
                (int(cx + x), int(cy - y))
            )

            pygame.draw.line(
                screen, color,
                (int(cx - y), int(cy + x)),
                (int(cx + y), int(cy + x))
            )

            pygame.draw.line(
                screen, color,
                (int(cx - y), int(cy - x)),
                (int(cx + y), int(cy - x))
            )

        else:
            points = [
                (cx + x, cy + y),
                (cx - x, cy + y),
                (cx + x, cy - y),
                (cx - x, cy - y),
                (cx + y, cy + x),
                (cx - y, cy + x),
                (cx + y, cy - x),
                (cx - y, cy - x)
            ]

            for px, py in points:
                pixel(px, py, color)

        x += 1

        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1


# ==========================================================
# 4. TRANSFORMASI GEOMETRI 2D
# ==========================================================

def translate(points, tx, ty):
    return [(x + tx, y + ty) for x, y in points]


def rotate_point(point, angle, center):
    x, y = point
    cx, cy = center

    rad = math.radians(angle)

    dx = x - cx
    dy = y - cy

    new_x = dx * math.cos(rad) - dy * math.sin(rad)
    new_y = dx * math.sin(rad) + dy * math.cos(rad)

    return (cx + new_x, cy + new_y)


def scale_point(point, scale, center):
    x, y = point
    cx, cy = center

    return (
        cx + (x - cx) * scale,
        cy + (y - cy) * scale
    )


def reflect_point(point, center_x):
    x, y = point
    return (2 * center_x - x, y)


def draw_polygon(points, color, outline=None):
    pts = [(int(x), int(y)) for x, y in points]

    pygame.draw.polygon(screen, color, pts)

    if outline:
        pygame.draw.polygon(screen, outline, pts, 2)


# ==========================================================
# 5. BACKGROUND
# ==========================================================

def draw_background():

    # Langit
    screen.fill(SKY)

    # Gradasi langit sederhana
    for i in range(100):
        color = (
            125 + i // 4,
            195 + i // 5,
            235
        )

        pygame.draw.line(
            screen, color,
            (0, i), (WIDTH, i)
        )

    # Bukit belakang
    pygame.draw.ellipse(
        screen, (125, 185, 125),
        (-120, 300, 550, 190)
    )

    pygame.draw.ellipse(
        screen, (105, 170, 110),
        (400, 310, 700, 180)
    )


# ==========================================================
# 6. MATAHARI - SCALING
# ==========================================================

def draw_sun(frame):

    # Ukuran matahari berubah menggunakan scaling
    scale = 1 + 0.06 * math.sin(frame * 0.035)
    radius = int(43 * scale)

    cx, cy = 820, 115

    # Sinar matahari
    for angle in range(0, 360, 45):

        rad = math.radians(angle)

        x1 = cx + math.cos(rad) * 53
        y1 = cy + math.sin(rad) * 53

        x2 = cx + math.cos(rad) * 68
        y2 = cy + math.sin(rad) * 68

        dda_line(x1, y1, x2, y2, YELLOW)

    midpoint_circle(
        cx, cy, radius,
        (255, 207, 75), True
    )

    midpoint_circle(
        cx, cy, radius,
        (255, 165, 40), False
    )


# ==========================================================
# 7. AWAN - TRANSLASI
# ==========================================================

def draw_cloud(x, y):

    color = (248, 250, 255)

    pygame.draw.circle(screen, color, (int(x), int(y)), 23)
    pygame.draw.circle(screen, color, (int(x + 27), int(y - 12)), 30)
    pygame.draw.circle(screen, color, (int(x + 59), int(y)), 23)
    pygame.draw.rect(
        screen, color,
        (int(x - 5), int(y), 70, 20)
    )


# ==========================================================
# 8. GEDUNG DAN JENDELA
# ==========================================================

def draw_buildings():

    buildings = [
        (30, 230, 100, 170, (190, 155, 130)),
        (145, 190, 120, 210, (190, 195, 205)),
        (285, 245, 100, 155, (180, 165, 145)),
        (720, 220, 110, 180, (190, 185, 170)),
        (850, 185, 110, 215, (180, 195, 210))
    ]

    for x, y, w, h, color in buildings:

        pygame.draw.rect(
            screen, color,
            (x, y, w, h)
        )

        pygame.draw.rect(
            screen, (105, 110, 120),
            (x, y, w, h), 2
        )

        # Jendela
        for wx in range(x + 15, x + w - 10, 30):
            for wy in range(y + 18, y + h - 15, 35):

                pygame.draw.rect(
                    screen, (100, 170, 195),
                    (wx, wy, 17, 22)
                )

                pygame.draw.rect(
                    screen, WHITE,
                    (wx, wy, 17, 22), 1
                )

        # Pintu
        pygame.draw.rect(
            screen, (110, 85, 70),
            (x + w // 2 - 13, y + h - 35, 26, 35)
        )


# ==========================================================
# 9. POHON
# ==========================================================

def draw_tree(x, y, size=1):

    # Batang
    trunk = [
        (x - 10 * size, y),
        (x + 10 * size, y),
        (x + 8 * size, y + 75 * size),
        (x - 8 * size, y + 75 * size)
    ]

    draw_polygon(
        trunk, (115, 75, 45),
        (75, 50, 30)
    )

    # Daun
    pygame.draw.circle(
        screen, (45, 120, 65),
        (int(x), int(y - 5 * size)),
        int(34 * size)
    )

    pygame.draw.circle(
        screen, (65, 145, 75),
        (int(x - 22 * size), int(y + 12 * size)),
        int(25 * size)
    )

    pygame.draw.circle(
        screen, (80, 160, 80),
        (int(x + 22 * size), int(y + 12 * size)),
        int(25 * size)
    )

    pygame.draw.circle(
        screen, (90, 175, 85),
        (int(x), int(y - 28 * size)),
        int(24 * size)
    )


# ==========================================================
# 10. JALAN RAYA
# ==========================================================

def draw_road():

    # Aspal
    pygame.draw.rect(
        screen, ROAD,
        (0, 475, WIDTH, 115)
    )

    # Pinggiran jalan
    dda_line(0, 475, WIDTH, 475, WHITE)
    dda_line(0, 590, WIDTH, 590, WHITE)

    # Marka jalan
    for x in range(0, WIDTH, 130):

        pygame.draw.rect(
            screen, (245, 235, 190),
            (x, 528, 65, 5)
        )


# ==========================================================
# 11. MOBIL - TRANSLASI DAN ROTASI RODA
# ==========================================================

def draw_car(x, frame):

    # Posisi dasar mobil
    body = [
        (x, 455),
        (x + 22, 425),
        (x + 55, 405),
        (x + 125, 405),
        (x + 158, 438),
        (x + 180, 445),
        (x + 180, 465),
        (x, 465)
    ]

    draw_polygon(
        body,
        (210, 55, 55),
        (105, 35, 35)
    )

    # Kaca depan
    windows = [
        (x + 58, 410),
        (x + 120, 410),
        (x + 147, 437),
        (x + 40, 437)
    ]

    draw_polygon(
        windows,
        (145, 210, 225),
        (55, 85, 100)
    )

    # Pembatas kaca
    dda_line(
        x + 100, 410,
        x + 100, 437,
        (65, 80, 95)
    )

    # Lampu depan
    pygame.draw.circle(
        screen, (255, 240, 140),
        (int(x + 171), 447), 6
    )

    # Lampu belakang
    pygame.draw.circle(
        screen, (245, 70, 60),
        (int(x + 8), 447), 6
    )

    # Roda
    for wx in [x + 43, x + 142]:

        # Ban
        pygame.draw.circle(
            screen, (30, 32, 35),
            (int(wx), 465), 20
        )

        # Algoritma midpoint untuk lingkaran roda
        midpoint_circle(
            wx, 465, 20,
            (15, 15, 18), False
        )

        # Velg
        pygame.draw.circle(
            screen, (175, 180, 185),
            (int(wx), 465), 10
        )

        # Jari-jari velg berputar
        for angle in range(0, 360, 90):

            rotation = frame * 8 + angle
            rad = math.radians(rotation)

            ex = wx + math.cos(rad) * 8
            ey = 465 + math.sin(rad) * 8

            dda_line(
                wx, 465, ex, ey,
                (65, 70, 75)
            )


# ==========================================================
# 12. BURUNG - ROTASI DAN REFLEKSI
# ==========================================================

def draw_bird(x, y, frame):

    wing_angle = 30 * math.sin(frame * 0.16)

    # Titik pangkal sayap
    center = (x, y)

    # Sayap kanan
    right_wing = [
        (x, y),
        (x + 24, y - 13),
        (x + 43, y - 10)
    ]

    # Sayap kiri dibuat dari refleksi sayap kanan
    left_wing = [
        reflect_point(p, x)
        for p in right_wing
    ]

    # Rotasi sayap
    right_wing = [
        rotate_point(p, wing_angle, center)
        for p in right_wing
    ]

    left_wing = [
        rotate_point(p, -wing_angle, center)
        for p in left_wing
    ]

    draw_polygon(right_wing, (45, 65, 85))
    draw_polygon(left_wing, (45, 65, 85))

    # Badan burung
    pygame.draw.ellipse(
        screen, (45, 65, 85),
        (x - 10, y - 5, 23, 12)
    )

    # Paruh
    draw_polygon(
        [
            (x + 12, y - 2),
            (x + 21, y + 1),
            (x + 12, y + 4)
        ],
        YELLOW
    )


# ==========================================================
# 13. RUMPUT DAN BUNGA
# ==========================================================

def draw_grass_and_flowers(frame):

    # Rumput
    pygame.draw.rect(
        screen, (90, 165, 80),
        (0, 400, WIDTH, 75)
    )

    # Garis rumput
    for x in range(0, WIDTH, 18):

        dda_line(
            x, 430,
            x + 5, 417,
            (55, 125, 60)
        )

    # Bunga
    for x in range(35, WIDTH, 85):

        y = 450 + int(3 * math.sin(frame * 0.05 + x))

        dda_line(
            x, y + 10,
            x, y + 25,
            DARK_GREEN
        )

        for angle in range(0, 360, 90):

            rad = math.radians(angle)

            px = x + math.cos(rad) * 6
            py = y + math.sin(rad) * 6

            pygame.draw.circle(
                screen, (245, 110, 150),
                (int(px), int(py)), 4
            )

        pygame.draw.circle(
            screen, YELLOW,
            (x, y), 3
        )


# ==========================================================
# 14. FOREGROUND TAMAN
# ==========================================================

def draw_park_details():

    # Bangku taman
    pygame.draw.rect(
        screen, (130, 80, 45),
        (420, 430, 95, 9)
    )

    pygame.draw.rect(
        screen, (130, 80, 45),
        (420, 442, 95, 8)
    )

    dda_line(435, 450, 435, 473, BLACK)
    dda_line(500, 450, 500, 473, BLACK)

    # Tempat sampah
    pygame.draw.rect(
        screen, (70, 115, 135),
        (570, 425, 28, 45)
    )

    pygame.draw.rect(
        screen, (40, 80, 100),
        (566, 422, 36, 6)
    )


# ==========================================================
# 15. INFORMASI DAN HUD
# ==========================================================

def draw_hud(frame, paused, speed):

    pygame.draw.rect(
        screen, (30, 45, 60),
        (0, 0, WIDTH, 43)
    )

    title = font.render(
        "CITY PARK - A MORNING IN THE CITY",
        True, WHITE
    )

    screen.blit(title, (18, 11))

    status = small_font.render(
        "FPS: {} | FRAME: {} | SPEED: {:.1f}".format(
            int(clock.get_fps()), frame, speed
        ),
        True, (230, 235, 240)
    )

    screen.blit(status, (690, 14))

    if paused:
        pause_text = font.render(
            "PAUSED - PRESS SPACE TO CONTINUE",
            True, (255, 230, 100)
        )

        screen.blit(
            pause_text,
            (WIDTH // 2 - 190, 65)
        )

    instruction = small_font.render(
        "SPACE: PAUSE | LEFT/RIGHT: SPEED | R: RESET | ESC: EXIT",
        True, WHITE
    )

    screen.blit(
        instruction,
        (18, HEIGHT - 24)
    )


# ==========================================================
# 16. PROGRAM UTAMA DAN ANIMASI FRAME
# ==========================================================

frame = 0
paused = False

car_x = -200
car_speed = 3.0

cloud_x1 = -100
cloud_x2 = 350

running = True

while running:

    clock.tick(FPS)

    # ---------------- INPUT ----------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                paused = not paused

            elif event.key == pygame.K_RIGHT:
                car_speed += 0.5

            elif event.key == pygame.K_LEFT:
                car_speed = max(0.5, car_speed - 0.5)

            elif event.key == pygame.K_r:
                frame = 0
                car_x = -200
                cloud_x1 = -100
                cloud_x2 = 350

    # ---------------- UPDATE ANIMASI ----------------

    if not paused:

        frame += 1

        # Translasi mobil
        car_x += car_speed

        if car_x > WIDTH + 20:
            car_x = -200

        # Translasi awan
        cloud_x1 += 0.6
        cloud_x2 += 0.4

        if cloud_x1 > WIDTH + 100:
            cloud_x1 = -120

        if cloud_x2 > WIDTH + 100:
            cloud_x2 = -120

    # ==================================================
    # RENDER SCENE BERDASARKAN Z-ORDER
    # ==================================================


    # Layer 1: Background
    draw_background()

    # Layer 2: Matahari dan awan
    draw_sun(frame)

    draw_cloud(cloud_x1, 130)
    draw_cloud(cloud_x2, 205)

    # Layer 3: Gedung
    draw_buildings()

    # Layer 4: Pepohonan belakang
    draw_tree(380, 335, 1.0)
    draw_tree(640, 345, 0.9)

    # Layer 5: Rumput dan bunga
    draw_grass_and_flowers(frame)

    # Layer 6: Jalan raya
    draw_road()

    # Layer 7: Detail taman (di belakang mobil)
    draw_tree(90, 335, 1.0)
    draw_tree(910, 340, 1.0)

    draw_park_details()

    # Layer 8: Burung
    draw_bird(
        500 + 35 * math.sin(frame * 0.025),
        180, frame
    )

    draw_bird(
        590 + 25 * math.sin(frame * 0.03),
        145, frame + 30
    )

    # Layer 9: Mobil (PALING DEPAN)
    draw_car(car_x, frame)

    # Layer 10: Informasi
    draw_hud(frame, paused, car_speed)

    pygame.display.flip()



# ==========================================================
# SELESAI
# ==========================================================

pygame.quit()
sys.exit()
