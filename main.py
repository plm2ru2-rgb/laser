import pygame
import sys
import random
import math
import os

# ---------- Инициализация ----------
pygame.init()
WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Лазеры в медицине — интерактивный проект")

try:
    font_big = pygame.font.SysFont("arial,dejavusans,liberationsans,helvetica,sans", 42, bold=True)
    font_med = pygame.font.SysFont("arial,dejavusans,liberationsans,helvetica,sans", 26, bold=True)
    font_small = pygame.font.SysFont("arial,dejavusans,liberationsans,helvetica,sans", 19)
except Exception:
    font_big = pygame.font.Font(None, 42)
    font_med = pygame.font.Font(None, 26)
    font_small = pygame.font.Font(None, 19)

clock = pygame.time.Clock()

# ---------- Загрузка главного фона ----------
bg_image = None
for filename in ["bg.jpg", "bg.png"]:
    if os.path.exists(filename):
        bg_image = pygame.image.load(filename).convert()
        bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))
        break

BG = (15, 20, 35) if not bg_image else None

# ---------- Цвета ----------
PANEL_BG = (25, 30, 50)
ACCENT   = (0, 230, 255)
TEXT     = (255, 255, 255)
GREEN    = (100, 255, 150)
DIM      = (200, 210, 235)

# ---------- Состояния ----------
STATE_MENU, STATE_SCHEMA, STATE_SHOOT = "menu", "schema", "shoot"
state = STATE_MENU

# ---------- Кнопки ----------
back_btn  = pygame.Rect(20, 20, 130, 42)
reset_btn = pygame.Rect(WIDTH - 180, HEIGHT - 55, 160, 40)
btn_schema = pygame.Rect(WIDTH // 2 - 220, 310, 440, 64)
btn_shoot  = pygame.Rect(WIDTH // 2 - 220, 410, 440, 64)

# ---------- Данные схемы с картинками ----------
# Пытаемся загрузить картинки для схемы. Если их нет - будет использован цвет.
def load_schema_img(filename):
    for ext in [".jpg", ".png"]:
        path = filename + ext
        if os.path.exists(path):
            return pygame.image.load(path).convert()
    return None

schema_areas = [
    {"rect": pygame.Rect(70, 230, 160, 140),  "name": "1. Активная среда",
     "desc": "Сердце лазера — вещество, в котором происходит усиление света. Примеры: кристалл Nd:YAG, газ CO2, полупроводник в диодном лазере.",
     "img": load_schema_img("schema1")},
    {"rect": pygame.Rect(270, 230, 160, 140), "name": "2. Система накачки",
     "desc": "Источник энергии (лампа-вспышка, другой лазер или электрический разряд), который возбуждает атомы активной среды.",
     "img": load_schema_img("schema2")},
    {"rect": pygame.Rect(470, 230, 160, 140), "name": "3. Оптический резонатор",
     "desc": "Два зеркала: одно отражает свет полностью, другое — полупрозрачное. Свет многократно проходит через среду и усиливается.",
     "img": load_schema_img("schema3")},
    {"rect": pygame.Rect(670, 230, 160, 140), "name": "4. Доставка (волокно)",
     "desc": "Гибкий оптоволоконный световод доставляет луч к пациенту — через эндоскоп, бронхоскоп или напрямую.",
     "img": load_schema_img("schema4")},
    {"rect": pygame.Rect(870, 230, 160, 140), "name": "5. Ткань-мишень",
     "desc": "Луч фокусируется на тканях: коагуляция, абляция, испарение. Минимальное повреждение окружающих тканей.",
     "img": load_schema_img("schema5")},
]

# Масштабируем картинки под размеры рамок
for area in schema_areas:
    if area["img"]:
        area["img"] = pygame.transform.scale(area["img"], (area["rect"].width, area["rect"].height))

selected_area = None

# ---------- Мишени ----------
def make_targets():
    return [
        {"rect": pygame.Rect(120, 160, 130, 110), "name": "Опухоль",
         "laser": "Nd:YAG / диодный лазер", "desc": "коагуляция и разрушение опухоли.", "hit": False},
        {"rect": pygame.Rect(420, 160, 130, 110), "name": "Камень в почке",
         "laser": "Ho:YAG-лазер", "desc": "литотрипсия — дробление камня.", "hit": False},
        {"rect": pygame.Rect(720, 160, 130, 110), "name": "Пигментация",
         "laser": "Q-switched Nd:YAG", "desc": "удаление пигментных пятен.", "hit": False},
        {"rect": pygame.Rect(270, 400, 130, 110), "name": "Сосуд",
         "laser": "Диодный лазер 980 нм", "desc": "коагуляция сосудов.", "hit": False},
        {"rect": pygame.Rect(570, 400, 130, 110), "name": "Эмаль зуба",
         "laser": "Er:YAG-лазер", "desc": "прецизионная абляция твёрдых тканей.", "hit": False},
    ]

targets = make_targets()

# ---------- Переменные лазера ----------
shot_active = False
shot_timer = 0
shot_target = (0, 0)
hit_msg = ""
hit_msg_timer = 0
particles = []
time_counter = 0

# ---------- Вспомогательные функции ----------
def draw_bg():
    if bg_image:
        screen.blit(bg_image, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 15, 25, 190))
        screen.blit(overlay, (0, 0))
    else:
        screen.fill(BG)

def draw_text(text, font, color, pos, center=False, shadow=True):
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        if center:
            shadow_rect = shadow_surf.get_rect(center=(pos[0] + 2, pos[1] + 2))
        else:
            shadow_rect = shadow_surf.get_rect(topleft=(pos[0] + 2, pos[1] + 2))
        screen.blit(shadow_surf, shadow_rect)

    text_surf = font.render(text, True, color)
    if center:
        rect = text_surf.get_rect(center=pos)
    else:
        rect = text_surf.get_rect(topleft=pos)
    screen.blit(text_surf, rect)
    return rect

def wrap_text(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w) if cur else w
        if font.size(test)[0] <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_button(surf, rect, text, hover=False, base=(40, 50, 80), border=ACCENT):
    c = (60, 80, 130) if hover else base
    btn_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(btn_surf, (*c, 220), btn_surf.get_rect(), border_radius=10)
    surf.blit(btn_surf, (rect.x, rect.y))
    
    pygame.draw.rect(surf, border, rect, 2, border_radius=10)
    draw_text(text, font_med, TEXT, rect.center, center=True)

def reset_shoot():
    global targets, particles, hit_msg, hit_msg_timer, shot_active, shot_timer
    targets = make_targets()
    particles = []
    hit_msg, hit_msg_timer = "", 0
    shot_active, shot_timer = False, 0

def draw_laser_beam(start, end, intensity=1.0):
    pygame.draw.line(screen, (90, 0, 0),     start, end, int(11 * intensity))
    pygame.draw.line(screen, (170, 20, 20),  start, end, int(7 * intensity))
    pygame.draw.line(screen, (255, 60, 60),  start, end, int(4 * intensity))
    pygame.draw.line(screen, (255, 140, 140), start, end, max(1, int(2 * intensity)))
    pygame.draw.line(screen, (255, 230, 230), start, end, 1)

# ---------- Меню ----------
def draw_menu():
    draw_bg()
    
    draw_text("ЛАЗЕРЫ В МЕДИЦИНЕ", font_big, ACCENT, (WIDTH // 2, 130), center=True)
    draw_text("Интерактивный проект: схема и лазерный тир", font_med, TEXT, (WIDTH // 2, 200), center=True)

    mx, my = pygame.mouse.get_pos()
    draw_button(screen, btn_schema, "Схема лазерной установки", btn_schema.collidepoint(mx, my))
    draw_button(screen, btn_shoot,  "Лазерный тир (стреляй!)", btn_shoot.collidepoint(mx, my))

    draw_text("Выбери режим кликом. В схеме — кликай по картинкам.", 
              font_small, DIM, (WIDTH // 2, 620), center=True)

# ---------- Схема ----------
def draw_schema():
    global selected_area, state
    draw_bg()
    
    draw_text("Схема лазерной установки", font_med, ACCENT, (WIDTH // 2, 25), center=True)

    mx, my = pygame.mouse.get_pos()
    draw_button(screen, back_btn, "← Назад", back_btn.collidepoint(mx, my), base=(80, 30, 40))

    # Линия связи между блоками (на фоне)
    pygame.draw.line(screen, (70, 80, 120), (145, 300), (945, 300), 3)

    for i, area in enumerate(schema_areas):
        r = area["rect"]
        is_sel = (area == selected_area)
        
        # Рисуем картинку, если она загружена
        if area["img"]:
            screen.blit(area["img"], (r.x, r.y))
        else:
            # Если картинки нет - рисуем цветной прямоугольник
            color = (40, 150, 90) if is_sel else (30, 45, 80)
            block_surf = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
            pygame.draw.rect(block_surf, (*color, 230), block_surf.get_rect(), border_radius=8)
            screen.blit(block_surf, (r.x, r.y))

        # Рамка вокруг картинки (подсвечивается при клике)
        border_color = ACCENT if is_sel else (105, 118, 150)
        border_width = 4 if is_sel else 2
        pygame.draw.rect(screen, border_color, r, border_width, border_radius=8)
        
        # Цифра и название под картинкой
        draw_text(str(i + 1), font_big, TEXT, r.center, center=True)
        draw_text(area["name"], font_small, TEXT, (r.centerx, r.bottom + 10), center=True)

    # Панель с описанием снизу
    panel = pygame.Rect(50, 500, WIDTH - 100, 220)
    panel_surf = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
    pygame.draw.rect(panel_surf, (*PANEL_BG, 240), panel_surf.get_rect(), border_radius=12)
    screen.blit(panel_surf, (panel.x, panel.y))
    pygame.draw.rect(screen, ACCENT, panel, 2, border_radius=12)

    if selected_area:
        draw_text(selected_area["name"], font_med, GREEN, (panel.x + 22, panel.y + 18))
        y = panel.y + 62
        for line in wrap_text(selected_area["desc"], font_small, panel.width - 44):
            draw_text(line, font_small, TEXT, (panel.x + 22, y))
            y += 27
    else:
        draw_text("Кликни на любую картинку, чтобы прочитать пояснение", font_small, DIM, (panel.x + 22, panel.y + 95))

# ---------- Тир ----------
def draw_shoot():
    global shot_active, shot_timer, hit_msg, hit_msg_timer, particles, state, time_counter

    draw_bg()

    grid_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for gx in range(0, WIDTH, 60):
        pygame.draw.line(grid_surf, (0, 200, 255, 20), (gx, 0), (gx, HEIGHT), 1)
    for gy in range(0, HEIGHT, 60):
        pygame.draw.line(grid_surf, (0, 200, 255, 20), (0, gy), (WIDTH, gy), 1)
    screen.blit(grid_surf, (0, 0))

    draw_text("Лазерный тир", font_med, ACCENT, (WIDTH // 2, 25), center=True)

    mx, my = pygame.mouse.get_pos()
    draw_button(screen, back_btn, "← Назад", back_btn.collidepoint(mx, my), base=(80, 30, 40))
    draw_button(screen, reset_btn, "↻ Сброс", reset_btn.collidepoint(mx, my), base=(80, 50, 90))

    hits = sum(1 for t in targets if t["hit"])
    draw_text(f"Попаданий: {hits} / {len(targets)}", font_small, TEXT, (WIDTH - 280, 30))

    for t in targets:
        r = t["rect"]
        color = (40, 180, 90) if t["hit"] else (200, 50, 50)
        
        target_surf = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
        pygame.draw.rect(target_surf, (*color, 220), target_surf.get_rect(), border_radius=10)
        screen.blit(target_surf, (r.x, r.y))
        
        pygame.draw.rect(screen, (240, 240, 250), r, 2, border_radius=10)
        draw_text(t["name"], font_small, TEXT, r.center, center=True)

    gun_rect = pygame.Rect(WIDTH // 2 - 40, HEIGHT - 75, 80, 55)
    gun_surf = pygame.Surface((gun_rect.width, gun_rect.height), pygame.SRCALPHA)
    pygame.draw.rect(gun_surf, (60, 70, 100, 230), gun_surf.get_rect(), border_radius=8)
    screen.blit(gun_surf, (gun_rect.x, gun_rect.y))
    
    pygame.draw.rect(screen, ACCENT, gun_rect, 2, border_radius=8)
    draw_text("ЛАЗЕР", font_small, TEXT, gun_rect.center, center=True)

    gun_tip = (WIDTH // 2, gun_rect.top)
    mouse_pos = (mx, my)
    pulse = 0.85 + 0.15 * math.sin(time_counter * 0.15)

    draw_laser_beam(gun_tip, mouse_pos, intensity=pulse)

    for radius, color in [(16, (120, 0, 0)), (10, (200, 20, 20)),
                          (6, (255, 70, 70)), (3, (255, 220, 220))]:
        pygame.draw.circle(screen, color, mouse_pos, radius)

    if shot_active and shot_timer > 0:
        pygame.draw.line(screen, (120, 0, 0),    gun_tip, shot_target, 16)
        pygame.draw.line(screen, (220, 30, 30),  gun_tip, shot_target, 10)
        pygame.draw.line(screen, (255, 90, 90),  gun_tip, shot_target, 5)
        pygame.draw.line(screen, (255, 230, 230), gun_tip, shot_target, 2)
        for r, c in [(30, (150, 20, 20)), (18, (255, 80, 80)), (10, (255, 220, 220))]:
            pygame.draw.circle(screen, c, gun_tip, r, 2)
        shot_timer -= 1
        if shot_timer <= 0:
            shot_active = False

    alive = []
    for p in particles:
        p["x"] += p["vx"]; p["y"] += p["vy"]; p["vy"] += 0.15; p["life"] -= 1
        if p["life"] > 0:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), max(1, p["life"] // 4))
            alive.append(p)
    particles = alive

    pygame.draw.circle(screen, TEXT, (mx, my), 14, 1)
    pygame.draw.line(screen, TEXT, (mx - 20, my), (mx + 20, my), 1)
    pygame.draw.line(screen, TEXT, (mx, my - 20), (mx, my + 20), 1)

    if hit_msg_timer > 0:
        strip = pygame.Surface((WIDTH, 60), pygame.SRCALPHA)
        strip.fill((20, 30, 50, 220))
        screen.blit(strip, (0, HEIGHT - 130))
        draw_text(hit_msg, font_small, GREEN, (WIDTH // 2, HEIGHT - 110), center=True)
        hit_msg_timer -= 1

    if hits == len(targets):
        draw_text("🎉 Все цели поражены! Нажми «↻ Сброс»", font_med, GREEN, (WIDTH // 2, HEIGHT - 175), center=True)

    draw_text("Красный лазер следит за мышью. Клик — выстрел!", font_small, DIM, (WIDTH // 2, HEIGHT - 40), center=True)

    time_counter += 1

# ---------- Главный цикл ----------
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == STATE_MENU:
                if btn_schema.collidepoint(event.pos):
                    state = STATE_SCHEMA
                    selected_area = None
                elif btn_shoot.collidepoint(event.pos):
                    state = STATE_SHOOT
                    reset_shoot()

            elif state == STATE_SCHEMA:
                if back_btn.collidepoint(event.pos):
                    state = STATE_MENU
                else:
                    clicked = False
                    for area in schema_areas:
                        if area["rect"].collidepoint(event.pos):
                            selected_area = area
                            clicked = True
                            break
                    if not clicked:
                        selected_area = None

            elif state == STATE_SHOOT:
                if back_btn.collidepoint(event.pos):
                    state = STATE_MENU
                elif reset_btn.collidepoint(event.pos):
                    reset_shoot()
                else:
                    shot_active = True
                    shot_timer = 10
                    shot_target = event.pos

                    for t in targets:
                        if not t["hit"] and t["rect"].collidepoint(event.pos):
                            t["hit"] = True
                            hit_msg = f"✅ {t['name']}: {t['laser']} — {t['desc']}"
                            hit_msg_timer = 200
                            for _ in range(30):
                                particles.append({
                                    "x": float(event.pos[0]),
                                    "y": float(event.pos[1]),
                                    "vx": random.uniform(-5, 5),
                                    "vy": random.uniform(-6, 2),
                                    "life": random.randint(20, 50),
                                    "color": (random.randint(200, 255),
                                              random.randint(50, 130),
                                              random.randint(50, 130)),
                                })
                            break

    if state == STATE_MENU:
        draw_menu()
    elif state == STATE_SCHEMA:
        draw_schema()
    elif state == STATE_SHOOT:
        draw_shoot()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()