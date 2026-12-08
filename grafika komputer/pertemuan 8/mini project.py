
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image
import math
import random

# ============================================================
# MINI PROJECT GRAFIKA KOMPUTER
# MEJA BELAJAR MAHASISWA 3D
# Material, Lighting, dan Texture Mapping
# ============================================================

pygame.init()

WIDTH = 1100
HEIGHT = 750

pygame.display.set_mode(
    (WIDTH, HEIGHT),
    DOUBLEBUF | OPENGL
)

pygame.display.set_caption(
    "Mini Project - Meja Belajar Mahasiswa 3D"
)

# ============================================================
# 1. PENGATURAN OPENGL
# ============================================================

glViewport(0, 0, WIDTH, HEIGHT)

glMatrixMode(GL_PROJECTION)
glLoadIdentity()

gluPerspective(42, WIDTH / HEIGHT, 0.1, 100)

glMatrixMode(GL_MODELVIEW)

glEnable(GL_DEPTH_TEST)
glEnable(GL_NORMALIZE)
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)

glShadeModel(GL_SMOOTH)

glClearColor(0.075, 0.09, 0.12, 1)

glLightModelfv(
    GL_LIGHT_MODEL_AMBIENT,
    (0.40, 0.40, 0.40, 1)
)


# ============================================================
# 2. TEKSTUR KAYU
# ============================================================

def create_wood_texture():

    size = 512
    random.seed(15)

    image = Image.new("RGB", (size, size))
    pixels = []

    knots = [
        (130, 150),
        (370, 330),
        (270, 80)
    ]

    for y in range(size):
        for x in range(size):

            wave = math.sin(
                y * 0.12 +
                math.sin(x * 0.018) * 2.5 +
                math.sin(y * 0.025) * 3
            )

            grain = math.sin(
                y * 0.75 +
                math.sin(x * 0.04)
            ) * 4

            noise = random.uniform(-3, 3)

            knot_effect = 0

            for kx, ky in knots:

                distance = math.sqrt(
                    ((x - kx) * 0.7) ** 2 +
                    (y - ky) ** 2
                )

                knot_effect += (
                    math.sin(distance * 0.22) *
                    math.exp(-distance / 65) *
                    15
                )

            value = wave * 9 + grain + noise + knot_effect

            r = int(max(0, min(255, 153 + value)))
            g = int(max(0, min(255, 101 + value * 0.72)))
            b = int(max(0, min(255, 58 + value * 0.42)))

            pixels.append((r, g, b))

    image.putdata(pixels)

    return image


# ============================================================
# 3. TEKSTUR KAIN
# ============================================================

def create_fabric_texture():

    size = 256
    random.seed(22)

    image = Image.new("RGB", (size, size))
    pixels = []

    for y in range(size):
        for x in range(size):

            weave = (
                math.sin(x * 1.8) +
                math.sin(y * 1.8)
            ) * 3

            noise = random.randint(-4, 4)

            value = weave + noise

            r = int(max(0, min(255, 37 + value)))
            g = int(max(0, min(255, 65 + value)))
            b = int(max(0, min(255, 105 + value)))

            pixels.append((r, g, b))

    image.putdata(pixels)

    return image


# ============================================================
# 4. TEKSTUR KERTAS
# ============================================================

def create_paper_texture():

    size = 256
    random.seed(30)

    image = Image.new("RGB", (size, size))
    pixels = []

    for y in range(size):
        for x in range(size):

            noise = random.randint(-3, 3)

            r = 239 + noise
            g = 231 + noise
            b = 208 + noise

            pixels.append((r, g, b))

    image.putdata(pixels)

    return image


# ============================================================
# 5. MEMUAT TEKSTUR KE OPENGL
# ============================================================

def load_texture(image):

    texture = glGenTextures(1)

    glBindTexture(GL_TEXTURE_2D, texture)

    image = image.transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )

    data = image.convert("RGB").tobytes()

    glTexImage2D(
        GL_TEXTURE_2D,
        0,
        GL_RGB,
        image.width,
        image.height,
        0,
        GL_RGB,
        GL_UNSIGNED_BYTE,
        data
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MIN_FILTER,
        GL_LINEAR_MIPMAP_LINEAR
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MAG_FILTER,
        GL_LINEAR
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_WRAP_S,
        GL_REPEAT
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_WRAP_T,
        GL_REPEAT
    )

    glGenerateMipmap(GL_TEXTURE_2D)

    return texture


wood_tex = load_texture(create_wood_texture())
fabric_tex = load_texture(create_fabric_texture())
paper_tex = load_texture(create_paper_texture())


# ============================================================
# 6. FUNGSI MATERIAL
# ============================================================

def material(color, diffuse=0.85, specular=0.2, shine=25):

    glDisable(GL_TEXTURE_2D)

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_AMBIENT,
        (
            color[0] * 0.35,
            color[1] * 0.35,
            color[2] * 0.35,
            1
        )
    )

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_DIFFUSE,
        (
            color[0] * diffuse,
            color[1] * diffuse,
            color[2] * diffuse,
            1
        )
    )

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_SPECULAR,
        (specular, specular, specular, 1)
    )

    glMaterialf(
        GL_FRONT_AND_BACK,
        GL_SHININESS,
        shine
    )


# ============================================================
# 7. FUNGSI KUBUS DAN TEXTURE MAPPING
# ============================================================

def draw_cube(sx, sy, sz, texture=None):

    x = sx / 2
    y = sy / 2
    z = sz / 2

    faces = [
        ((0, 0, 1), [
            (-x, -y, z),
            (x, -y, z),
            (x, y, z),
            (-x, y, z)
        ]),

        ((0, 0, -1), [
            (x, -y, -z),
            (-x, -y, -z),
            (-x, y, -z),
            (x, y, -z)
        ]),

        ((1, 0, 0), [
            (x, -y, z),
            (x, -y, -z),
            (x, y, -z),
            (x, y, z)
        ]),

        ((-1, 0, 0), [
            (-x, -y, -z),
            (-x, -y, z),
            (-x, y, z),
            (-x, y, -z)
        ]),

        ((0, 1, 0), [
            (-x, y, z),
            (x, y, z),
            (x, y, -z),
            (-x, y, -z)
        ]),

        ((0, -1, 0), [
            (-x, -y, -z),
            (x, -y, -z),
            (x, -y, z),
            (-x, -y, z)
        ])
    ]

    if texture is not None:

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)

        glTexEnvi(
            GL_TEXTURE_ENV,
            GL_TEXTURE_ENV_MODE,
            GL_MODULATE
        )

    else:
        glDisable(GL_TEXTURE_2D)

    uv = [
        (0, 0),
        (1, 0),
        (1, 1),
        (0, 1)
    ]

    glBegin(GL_QUADS)

    for normal, vertices in faces:

        glNormal3fv(normal)

        for i in range(4):

            glTexCoord2fv(uv[i])
            glVertex3fv(vertices[i])

    glEnd()

    glDisable(GL_TEXTURE_2D)


# ============================================================
# 8. FUNGSI BOLA
# ============================================================

def draw_sphere(radius):

    quad = gluNewQuadric()

    gluQuadricNormals(quad, GLU_SMOOTH)

    gluSphere(
        quad,
        radius,
        48,
        48
    )

    gluDeleteQuadric(quad)


# ============================================================
# 9. FUNGSI SILINDER VERTIKAL
# ============================================================

def draw_cylinder(radius, height):

    quad = gluNewQuadric()

    gluQuadricNormals(quad, GLU_SMOOTH)

    glPushMatrix()

    # Sumbu silinder diubah menjadi vertikal
    glRotatef(-90, 1, 0, 0)

    gluCylinder(
        quad,
        radius,
        radius,
        height,
        48,
        12
    )

    # Menutup bagian bawah
    glPushMatrix()

    glRotatef(180, 1, 0, 0)

    gluDisk(
        quad,
        0,
        radius,
        48,
        1
    )

    glPopMatrix()

    glPopMatrix()

    gluDeleteQuadric(quad)


# ============================================================
# 10. FUNGSI MEJA BELAJAR
# ============================================================

def draw_table():

    # Permukaan meja dengan tekstur kayu
    glPushMatrix()

    glTranslatef(0, 0, 0)

    material(
        (1, 1, 1),
        1.0,
        0.15,
        20
    )

    draw_cube(
        4.5,
        0.18,
        2.7,
        wood_tex
    )

    glPopMatrix()

    # Kaki meja
    material(
        (0.35, 0.19, 0.09),
        0.9,
        0.15,
        15
    )

    positions = [
        (-2.0, -0.62, -1.1),
        (2.0, -0.62, -1.1),
        (-2.0, -0.62, 1.1),
        (2.0, -0.62, 1.1)
    ]

    for pos in positions:

        glPushMatrix()

        glTranslatef(*pos)

        draw_cube(
            0.18,
            1.25,
            0.18
        )

        glPopMatrix()


# ============================================================
# 11. ALAS MEJA BERBAHAN KAIN
# ============================================================

def draw_desk_mat():

    glPushMatrix()

    glTranslatef(
        0.15,
        0.101,
        -0.25
    )

    material(
        (1, 1, 1),
        1,
        0.1,
        10
    )

    draw_cube(
        2.65,
        0.025,
        1.55,
        fabric_tex
    )

    glPopMatrix()


# ============================================================
# 12. BUKU CATATAN
# ============================================================

def draw_notebook():

    glPushMatrix()

    glTranslatef(
        0.65,
        0.15,
        -0.30
    )

    # Sampul bawah
    material(
        (0.12, 0.20, 0.34),
        0.9,
        0.2,
        20
    )

    draw_cube(
        0.90,
        0.07,
        1.12
    )

    # Halaman kertas
    glPushMatrix()

    glTranslatef(0, 0.045, 0)

    material(
        (1, 1, 1),
        1,
        0.1,
        5
    )

    draw_cube(
        0.84,
        0.025,
        1.04,
        paper_tex
    )

    glPopMatrix()

    # Sampul atas
    glPushMatrix()

    glTranslatef(0, 0.075, 0)

    material(
        (0.12, 0.20, 0.34),
        0.9,
        0.3,
        25
    )

    draw_cube(
        0.90,
        0.015,
        1.12
    )

    glPopMatrix()

    glPopMatrix()


# ============================================================
# 13. LAMPU BELAJAR
# ============================================================


def draw_lamp():

    # MATERIAL LOGAM HITAM
    material(
        (0.055, 0.065, 0.08),
        0.9,
        0.8,
        75
    )

    # 1. DUDUKAN LAMPU
    glPushMatrix()

    glTranslatef(
        -1.65,
        0.13,
        -0.60
    )

    draw_cylinder(
        0.28,
        0.10
    )

    glPopMatrix()

    # 2. TIANG LAMPU LURUS
    glPushMatrix()

    glTranslatef(
        -1.65,
        0.23,
        -0.60
    )

    draw_cylinder(
        0.045,
        0.68
    )

    glPopMatrix()

    # 3. KAP LAMPU BERBENTUK KERUCUT
    glPushMatrix()

    glTranslatef(
        -1.65,
        0.91,
        -0.60
    )

    # Kerucut menghadap ke bawah
    glRotatef(-90, 1, 0, 0)

    quad = gluNewQuadric()

    gluQuadricNormals(
        quad,
        GLU_SMOOTH
    )

    gluCylinder(
        quad,
        0.28,
        0.12,
        0.28,
        48,
        12
    )

    # Menutup bagian atas kap
    gluDisk(
        quad,
        0,
        0.12,
        48,
        1
    )

    gluDeleteQuadric(quad)

    glPopMatrix()

    # 4. BOLA KECIL SEBAGAI SAMBUNGAN
    glPushMatrix()

    glTranslatef(
        -1.65,
        0.88,
        -0.60
    )

    material(
        (0.35, 0.37, 0.40),
        0.9,
        0.8,
        80
    )

    draw_sphere(0.07)

    glPopMatrix()



# ============================================================
# 14. GELAS KOPI KERAMIK
# ============================================================

def draw_mug():

    glPushMatrix()

    glTranslatef(
        1.35,
        0.10,
        -0.70
    )

    material(
        (0.72, 0.17, 0.10),
        0.8,
        0.85,
        85
    )

    # Dinding gelas
    quad = gluNewQuadric()

    gluQuadricNormals(quad, GLU_SMOOTH)

    glPushMatrix()

    glRotatef(-90, 1, 0, 0)

    gluCylinder(
        quad,
        0.24,
        0.19,
        0.50,
        48,
        12
    )

    gluDisk(
        quad,
        0,
        0.19,
        48,
        1
    )

    glPopMatrix()

    gluDeleteQuadric(quad)

    # Permukaan kopi di dalam gelas
    glPushMatrix()

    glTranslatef(0, 0.46, 0)

    material(
        (0.12, 0.045, 0.018),
        0.9,
        0.35,
        45
    )

    quad = gluNewQuadric()

    glRotatef(-90, 1, 0, 0)

    gluDisk(
        quad,
        0,
        0.185,
        48,
        1
    )

    gluDeleteQuadric(quad)

    glPopMatrix()

    # Gagang gelas
    glPushMatrix()

    glTranslatef(0.22, 0.30, 0)

    material(
        (0.72, 0.17, 0.10),
        0.8,
        0.85,
        85
    )

    glScalef(1.0, 1.3, 0.65)

    for i in range(32):

        angle = 2 * math.pi * i / 32

        x = 0.17 * math.cos(angle)
        y = 0.17 * math.sin(angle)

        glPushMatrix()

        glTranslatef(x, y, 0)

        draw_sphere(0.038)

        glPopMatrix()

    glPopMatrix()

    glPopMatrix()


# ============================================================
# 15. TEMPAT PENSIL KACA
# ============================================================

def draw_pen_holder():

    glPushMatrix()

    glTranslatef(
        -0.85,
        0.11,
        -0.55
    )

    glEnable(GL_BLEND)

    glBlendFunc(
        GL_SRC_ALPHA,
        GL_ONE_MINUS_SRC_ALPHA
    )

    glDepthMask(GL_FALSE)

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_AMBIENT,
        (0.35, 0.48, 0.60, 0.15)
    )

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_DIFFUSE,
        (0.55, 0.72, 0.85, 0.23)
    )

    glMaterialfv(
        GL_FRONT_AND_BACK,
        GL_SPECULAR,
        (1, 1, 1, 0.9)
    )

    glMaterialf(
        GL_FRONT_AND_BACK,
        GL_SHININESS,
        110
    )

    quad = gluNewQuadric()

    gluQuadricNormals(quad, GLU_SMOOTH)

    glPushMatrix()

    glRotatef(-90, 1, 0, 0)

    gluCylinder(
        quad,
        0.25,
        0.25,
        0.60,
        48,
        12
    )

    glPopMatrix()

    gluDeleteQuadric(quad)

    glDepthMask(GL_TRUE)

    glDisable(GL_BLEND)

    glPopMatrix()


# ============================================================
# 16. PENSIL
# ============================================================

def draw_pencil():

    colors = [
        (0.9, 0.7, 0.1),
        (0.8, 0.15, 0.12),
        (0.15, 0.25, 0.75)
    ]

    for i, color in enumerate(colors):

        glPushMatrix()

        glTranslatef(
            -0.85 + (i - 1) * 0.10,
            0.13,
            -0.55
        )

        glRotatef(
            -8 + i * 8,
            0,
            0,
            1
        )

        glTranslatef(0, 0.15, 0)

        material(
            color,
            0.9,
            0.35,
            35
        )

        draw_cylinder(
            0.025,
            0.75
        )

        glPopMatrix()


# ============================================================
# 17. POT TANAMAN HIAS
# ============================================================

def draw_plant():

    glPushMatrix()

    glTranslatef(
        1.65,
        0.10,
        0.75
    )

    # Pot keramik
    material(
        (0.77, 0.68, 0.53),
        0.9,
        0.55,
        65
    )

    quad = gluNewQuadric()

    gluQuadricNormals(quad, GLU_SMOOTH)

    glPushMatrix()

    glRotatef(-90, 1, 0, 0)

    gluCylinder(
        quad,
        0.22,
        0.17,
        0.34,
        48,
        12
    )

    gluDisk(
        quad,
        0,
        0.17,
        48,
        1
    )

    glPopMatrix()

    gluDeleteQuadric(quad)

    # Tanah
    glPushMatrix()

    glTranslatef(0, 0.30, 0)

    material(
        (0.18, 0.11, 0.065),
        0.9,
        0.05,
        5
    )

    draw_sphere(0.17)

    glPopMatrix()

    # Daun tanaman
    leaf_positions = [
        (-0.12, 0.60, 0),
        (0.12, 0.63, 0.04),
        (0, 0.73, -0.10),
        (0.08, 0.55, 0.12),
        (-0.10, 0.56, -0.12)
    ]

    for i, pos in enumerate(leaf_positions):

        glPushMatrix()

        glTranslatef(*pos)

        glRotatef(i * 45, 0, 1, 0)

        glScalef(
            0.65,
            1.25,
            0.35
        )

        material(
            (0.10, 0.38, 0.12),
            0.9,
            0.25,
            35
        )

        draw_sphere(0.13)

        glPopMatrix()

    glPopMatrix()


# ============================================================
# 18. LANTAI
# ============================================================

def draw_floor():

    material(
        (0.17, 0.19, 0.22),
        0.9,
        0.1,
        10
    )

    glBegin(GL_QUADS)

    glNormal3f(0, 1, 0)

    glVertex3f(-10, -1.30, -10)
    glVertex3f(10, -1.30, -10)
    glVertex3f(10, -1.30, 10)
    glVertex3f(-10, -1.30, 10)

    glEnd()


# ============================================================
# 19. PENCAHAYAAN
# ============================================================

def setup_lighting():

    glLightfv(
        GL_LIGHT0,
        GL_POSITION,
        (2, 7, 5, 1)
    )

    glLightfv(
        GL_LIGHT0,
        GL_AMBIENT,
        (0.45, 0.45, 0.45, 1)
    )

    glLightfv(
        GL_LIGHT0,
        GL_DIFFUSE,
        (1.0, 0.94, 0.84, 1)
    )

    glLightfv(
        GL_LIGHT0,
        GL_SPECULAR,
        (1, 1, 1, 1)
    )

    glLightf(
        GL_LIGHT0,
        GL_CONSTANT_ATTENUATION,
        1.0
    )


# ============================================================
# 20. PENGATURAN KAMERA
# ============================================================

camera_angle = 35
camera_height = 2.8
camera_distance = 7.8


# ============================================================
# 21. MENAMPILKAN SCENE
# ============================================================

def display_scene():

    glClear(
        GL_COLOR_BUFFER_BIT |
        GL_DEPTH_BUFFER_BIT
    )

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    cam_x = math.sin(
        math.radians(camera_angle)
    ) * camera_distance

    cam_z = math.cos(
        math.radians(camera_angle)
    ) * camera_distance

    gluLookAt(
        cam_x,
        camera_height,
        cam_z,

        0,
        0.15,
        0,

        0,
        1,
        0
    )

    setup_lighting()

    # Lantai
    draw_floor()

    # Meja belajar
    draw_table()

    # Alas kain
    draw_desk_mat()

    # Buku
    draw_notebook()

    # Lampu belajar
    draw_lamp()

    # Gelas kopi
    draw_mug()

    # Tempat pensil
    draw_pen_holder()

    # Pensil
    draw_pencil()

    # Tanaman hias
    draw_plant()

    pygame.display.flip()


# ============================================================
# 22. PROGRAM UTAMA DAN KONTROL
# ============================================================

clock = pygame.time.Clock()

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # Memutar kamera
            if event.key == pygame.K_LEFT:
                camera_angle -= 5

            if event.key == pygame.K_RIGHT:
                camera_angle += 5

            # Mengatur tinggi kamera
            if event.key == pygame.K_UP:
                camera_height += 0.2

            if event.key == pygame.K_DOWN:
                camera_height -= 0.2

            # Zoom
            if event.key in (
                pygame.K_PLUS,
                pygame.K_EQUALS
            ):
                camera_distance -= 0.4

            if event.key == pygame.K_MINUS:
                camera_distance += 0.4

    camera_height = max(
        1.2,
        min(6.0, camera_height)
    )

    camera_distance = max(
        4.5,
        min(14.0, camera_distance)
    )

    display_scene()

    clock.tick(60)


# ============================================================
# 23. MEMBERSIHKAN PROGRAM
# ============================================================

glDeleteTextures([
    wood_tex,
    fabric_tex,
    paper_tex
])

pygame.quit()
