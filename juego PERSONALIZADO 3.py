import pygame
import serial
import random
import os
import time

# --- 1. CONFIGURACIÓN INICIAL Y CONSTANTES ---
SCREEN_WIDTH = 1260
SCREEN_HEIGHT = 720
FPS = 90
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (40, 180, 99)
YELLOW = (255, 255, 0)

# Configuración del puerto serial para el joystick
SERIAL_CONNECTED = False
joy_x_val = 0.5
joy_y_val = 0.5
button_pressed = False

try:
    # Ajusta el puerto COM según tu configuración (COM3, COM4, /dev/ttyUSB0, etc.)
    ser = serial.Serial('COM8', 9600, timeout=0.1)
    time.sleep(3)  # Esperar a que se establezca la conexión
    SERIAL_CONNECTED = True
    print("Joystick conectado por Serial")
except Exception as e:
    SERIAL_CONNECTED = False
    print(f"No se pudo conectar con el joystick serial: {e}")
    print("El juego se ejecutará en modo de control con teclado (flechas).")

# --- 2. INICIALIZACIÓN DE PYGAME ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Kong's Catch")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 80)
small_font = pygame.font.Font(None, 40)

# ===================================================================
# --- 3. CARGA Y ESCALADO DE RECURSOS (ASSETS) --- (SECCIÓN MODIFICADA)
# ===================================================================

# ¡¡¡IMPORTANTE!!!
# Cambia esta ruta a la carpeta donde tienes guardadas TODAS tus imágenes.
# Usa la barra inclinada '/' en lugar de '\'.
IMAGE_FOLDER = "C:/Users/P C/Pictures/Juego Propio/"

try:
    # --- BLOQUE DE CARGA DE IMÁGENES ---
    # Carga las imágenes usando la ruta completa
    background_img = pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Fondo.PNG")).convert()
    game_over_img = pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Game Over.png")).convert_alpha()
    player_img_orig = pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/KingKong.PNG")).convert_alpha()
    
    # Carga de imágenes de objetos
    object_images_orig = {
        'naranja': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Naranja.png")).convert_alpha(),
        'cereza': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Cereza.png")).convert_alpha(),
        'banana': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/banana.png")).convert_alpha(),
        'roca': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Roca.png")).convert_alpha(),
        'bomba': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Bomba.png")).convert_alpha(),
        'hoja': pygame.image.load(os.path.join(IMAGE_FOLDER, "C:/Users/P C/Pictures/Juego Propio/Hoja Arbol.png")).convert_alpha()
    }

# Escalado de imágenes para 1260x720
    fondo = pygame.transform.scale(background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    game_over_splash = pygame.transform.scale(game_over_img, (500, 500))  # Más grande para la nueva resolución
    player_img = pygame.transform.scale(player_img_orig, (120, 120))  # Jugador más grande

    # Objetos más grandes para la nueva resolución
    object_images = {
        'naranja': pygame.transform.scale(object_images_orig['naranja'], (70, 70)),
        'cereza': pygame.transform.scale(object_images_orig['cereza'], (70, 70)),
        'banana': pygame.transform.scale(object_images_orig['banana'], (70, 70)),
        'roca': pygame.transform.scale(object_images_orig['roca'], (70, 70)),
        'bomba': pygame.transform.scale(object_images_orig['bomba'], (70, 70)),
        'hoja': pygame.transform.scale(object_images_orig['hoja'], (70, 70))
    }

except Exception as e:
    print(f"Error al cargar imágenes: {e}")
    print("Creando imágenes por defecto...")
    
    # Crear imágenes por defecto para 1260x720
    fondo = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    fondo.fill((0, 0, 50))
    for _ in range(200):  # Más estrellas para pantalla más grande
        pos = (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))
        pygame.draw.circle(fondo, (255, 255, 255), pos, 2)
    
    # Imagen de game over por defecto
    game_over_splash = pygame.Surface((500, 300))
    game_over_splash.fill((50, 0, 0))
    text = font.render("GAME OVER", True, (255, 0, 0))
    game_over_splash.blit(text, (500//2 - text.get_width()//2, 300//2 - text.get_height()//2))
    
    # Jugador por defecto (círculo verde más grande)
    player_img = pygame.Surface((120, 120), pygame.SRCALPHA)
    pygame.draw.circle(player_img, GREEN, (80, 80), 80)
    
    # Objetos por defecto más grandes
    object_images = {
        'naranja': pygame.Surface((70, 70), pygame.SRCALPHA),
        'cereza': pygame.Surface((70, 70), pygame.SRCALPHA),
        'banana': pygame.Surface((70, 70), pygame.SRCALPHA),
        'roca': pygame.Surface((70, 70), pygame.SRCALPHA),
        'bomba': pygame.Surface((70, 70), pygame.SRCALPHA),
        'hoja': pygame.Surface((70, 70), pygame.SRCALPHA)
    }
    
    # Dibujar formas para los objetos (más grandes)
    pygame.draw.circle(object_images['naranja'], (255, 165, 0), (35, 35), 35)
    pygame.draw.circle(object_images['cereza'], (255, 0, 0), (35, 35), 35)
    pygame.draw.ellipse(object_images['banana'], (255, 255, 0), (10, 15, 50, 40))
    pygame.draw.circle(object_images['roca'], (100, 100, 100), (35, 35), 35)
    pygame.draw.circle(object_images['bomba'], (0, 0, 0), (35, 35), 35)
    pygame.draw.ellipse(object_images['hoja'], (0, 150, 0), (15, 10, 40, 50))

except pygame.error as e:
    print(f"Error al cargar imágenes desde la ruta: '{IMAGE_FOLDER}'")
    print(f"Error específico: {e}")
    print("Asegúrate de que la variable IMAGE_FOLDER sea correcta y todas las imágenes estén ahí.")
    pygame.quit()
    exit()

# --- 4. CLASES DE OBJETOS DEL JUEGO ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
        self.lives = 2
        self.score = 0
        self.stunned_until = 0
        self.joystick_disabled_until = 0
        self.powerup_until = 0
        self.last_flash = 0

    def update(self, joy_x, joy_y):
        current_time = pygame.time.get_ticks()
        
        # Efecto de aturdimiento
        if current_time < self.stunned_until:
            if current_time > self.last_flash + 100:
                self.image.set_alpha(0 if self.image.get_alpha() == 255 else 255)
                self.last_flash = current_time
            return
        else:
            self.image.set_alpha(270)
            
        # Control con joystick o teclado
        joystick_active = current_time > self.joystick_disabled_until
        
        if joystick_active:
            if SERIAL_CONNECTED:
                # Usar valores del joystick serial
                self.rect.x = int(1 + joy_x * (SCREEN_WIDTH - self.rect.width))
                self.rect.y = int((1 - joy_y) * (SCREEN_HEIGHT - self.rect.height))
            else:
                # Control con teclado
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT]: self.rect.x -= 8
                if keys[pygame.K_RIGHT]: self.rect.x += 8
                if keys[pygame.K_UP]: self.rect.y -= 8
                if keys[pygame.K_DOWN]: self.rect.y += 8
        
        # Mantener al jugador dentro de la pantalla
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(SCREEN_WIDTH, self.rect.right)
        self.rect.top = max(0, self.rect.top)
        self.rect.bottom = min(SCREEN_HEIGHT, self.rect.bottom)

    def apply_effect(self, effect_type):
        current_time = pygame.time.get_ticks()
        if effect_type == 'bomba':
            self.lives -= 1
        elif effect_type == 'roca':
            self.stunned_until = current_time + 2000
        elif effect_type == 'hoja':
            self.joystick_disabled_until = current_time + 4000
        elif effect_type == 'banana':
            self.powerup_until = current_time + 8000  # 5 segundos de poder
        else:
            points = 110 if current_time < self.powerup_until else 100
            self.score += points

class FallingObject(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.type = random.choices(list(object_images.keys()), weights=[20, 20, 5, 15, 10, 10], k=1)[0]
        self.image = object_images[self.type]
        self.rect = self.image.get_rect(center=(random.randint(25, SCREEN_WIDTH - 25), -25))
        self.speed = random.randint(3, 8)
    
    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# --- 5. LÓGICA PRINCIPAL DEL JUEGO ---
player = Player()
falling_objects = pygame.sprite.Group()
all_sprites = pygame.sprite.Group()
all_sprites.add(player)
ADD_OBJECT = pygame.USEREVENT + 1
pygame.time.set_timer(ADD_OBJECT, 800)
game_over = False
running = True

# --- BUCLE PRINCIPAL ---
while running:
    clock.tick(FPS)
    
    # Lectura del Joystick Serial
    if SERIAL_CONNECTED:
        try:
            # Leer datos del puerto serial
            data = ser.readline().decode().strip()
            if data:
                # Esperamos datos en formato "X,Y,BUTTON"
                values = data.split(',')
                if len(values) >= 2:
                    # Convertir valores a números
                    try:
                        joy_x_val = float(values[0])
                        joy_y_val = float(values[1])
                        
                        # Normalizar valores si es necesario
                        joy_x_val = max(0.0, min(1.0, joy_x_val))
                        joy_y_val = max(0.0, min(1.0, joy_y_val))
                        
                        # Leer estado del botón si está disponible
                        if len(values) >= 3:
                            button_pressed = values[2] == '1'
                    except ValueError:
                        pass  # Mantener los valores anteriores si hay error de conversión
        except:
            # Error de lectura serial, continuar con los últimos valores válidos
            pass

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == ADD_OBJECT and not game_over:
            new_object = FallingObject()
            falling_objects.add(new_object)
            all_sprites.add(new_object)

    if game_over:
        screen.blit(fondo, (0, 0))
        splash_rect = game_over_splash.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50))
        screen.blit(game_over_splash, splash_rect)
        
        score_text = small_font.render(f"Puntuación Final: {player.score}", True, WHITE)
        quit_text = small_font.render("Presiona ESC para salir", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH / 2 - score_text.get_width() / 2, SCREEN_HEIGHT / 2 + 120))
        screen.blit(quit_text, (SCREEN_WIDTH / 2 - quit_text.get_width() / 2, SCREEN_HEIGHT / 2 + 150))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        continue

    player.update(joy_x_val, joy_y_val)
    falling_objects.update()

    # Detección de Colisiones
    collided_objects = pygame.sprite.spritecollide(player, falling_objects, True)
    for obj in collided_objects:
        player.apply_effect(obj.type)
    
    if player.lives <= 0:
        game_over = True

    # Renderizado
    screen.blit(fondo, (0, 0))
    all_sprites.draw(screen)

    # UI
    score_text = small_font.render(f"Puntuación: {player.score}", True, WHITE)
    lives_text = small_font.render(f"Vidas: {player.lives}", True, WHITE)
    screen.blit(score_text, (10, 10))
    screen.blit(lives_text, (SCREEN_WIDTH - lives_text.get_width() - 10, 10))
    
    current_time = pygame.time.get_ticks()
    if current_time < player.stunned_until:
        stun_text = small_font.render("¡Aturdido!", True, "red")
        screen.blit(stun_text, (player.rect.x, player.rect.y - 30))
    if current_time < player.joystick_disabled_until:
        joy_text = small_font.render("¡Control Bloqueado!", True, "orange")
        screen.blit(joy_text, (player.rect.x - 20, player.rect.y + player.rect.height))
    if current_time < player.powerup_until:
        power_text = small_font.render("¡Puntos x2!", True, YELLOW)
        screen.blit(power_text, (SCREEN_WIDTH/2 - power_text.get_width()/2, 10))

    # Mostrar estado del control
    control_text = small_font.render(f"Control: {'Serial' if SERIAL_CONNECTED else 'Teclado'}", True, WHITE)
    screen.blit(control_text, (SCREEN_WIDTH//2 - control_text.get_width()//2, SCREEN_HEIGHT - 30))

    pygame.display.flip()

# --- 6. FINALIZACIÓN ---
if SERIAL_CONNECTED:
    ser.close()
pygame.quit()