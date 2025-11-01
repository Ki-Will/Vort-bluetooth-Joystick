import pygame
import random
import serial
import serial.tools.list_ports
import time

import utils.transport
import utils.session
pygame.init()
win_width, win_height = 800, 600
win = pygame.display.set_mode((win_width, win_height))
pygame.display.set_caption("Car Dodge Game - Vortex")

car_images = [
    pygame.image.load("assets/car1.png"),
    pygame.image.load("assets/car2.png"),
    pygame.image.load("assets/car3.png")
]

obstacle_img = pygame.image.load("assets/obstacle.png")

pygame.mixer.init()
crash_sound = pygame.mixer.Sound("assets/crash.mp3")
bg_music = "assets/background.mp3"
pygame.mixer.music.load(bg_music)
pygame.mixer.music.play(-1)

# --- Bluetooth Serial Setup ---
# Auto-detect available COM ports
def find_bluetooth_port():
    ports = serial.tools.list_ports.comports()
    print("Available COM ports:")
    for port in ports:
        print(f"  {port.device}: {port.description}")
    return ports

# List available ports
available_ports = find_bluetooth_port()

# Try to connect to Bluetooth (change COM4 to your actual port)
bluetooth_port = 'COM3'
use_bluetooth = True
try:
    ser = serial.Serial(bluetooth_port, 9600, timeout=1)
    print(f"✅ Connected to Bluetooth on {bluetooth_port}")
except serial.SerialException as e:
    print(f"Could not open {bluetooth_port}: {e}")
    print("Available ports listed above - update bluetooth_port variable")
    use_bluetooth = False

# Connection consistency check with heartbeat
def check_bluetooth_connection():
    if not use_bluetooth:
        return False
    try:
        ser.write(b'ping\n')   # optional heartbeat
        response = ser.readline().strip()
        print(f"Heartbeat response: {response}")
        return True
    except serial.SerialException:
        print("Bluetooth connection lost")
        return False

# Initialize heartbeat timing
last_heartbeat = time.time()

def start_menu():
    global last_heartbeat
    menu_running = True
    car_index = 0
    car_img = car_images[car_index]
    while menu_running:
        win.fill((50, 50, 50))
        font = pygame.font.SysFont("Arial", 50)
        small_font = pygame.font.SysFont("Arial", 30)
        win.blit(font.render("CAR DODGE GAME", True, (255, 255, 0)), (win_width//2 - 200, 100))
        win.blit(small_font.render("Press R to Start", True, (0, 255, 0)), (win_width//2 - 100, 300))
        win.blit(small_font.render("Press Q to Quit", True, (255, 0, 0)), (win_width//2 - 100, 350))
        win.blit(small_font.render("Press SPACE to Switch Car Color", True, (0, 200, 255)), (win_width//2 - 200, 400))
        win.blit(car_img, (win_width//2 - car_img.get_width()//2, 200))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    menu_running = False
                    game_loop()
                if event.key == pygame.K_q:
                    pygame.quit()
                    exit()
                if event.key == pygame.K_SPACE:
                    car_index = (car_index + 1) % len(car_images)
                    car_img = car_images[car_index]

        if use_bluetooth:
            # Check connection every 2 seconds
            current_time = time.time()
            if current_time - last_heartbeat >= 2:
                check_bluetooth_connection()
                last_heartbeat = current_time
            
            try:
                line = ser.readline().decode(errors='ignore').strip()
                if line:
                    data = line.split(',')
                    if len(data) == 3:
                        try:
                            x_value = int(data[0])  # Joystick X (0-1023)
                            y_value = int(data[1])  # Joystick Y (0-1023)
                            button_state = int(data[2])  # Button (0 or 1)
                        except ValueError:
                            continue
                        if button_state == 1:
                            car_index = (car_index + 1) % len(car_images)
                            car_img = car_images[car_index]
            except serial.SerialException:
                pass

def game_loop():
    global last_heartbeat
    car_index = 0
    car_img = car_images[car_index]
    car_width, car_height = car_img.get_size()
    car_x, car_y = win_width // 2, win_height - car_height - 20
    car_speed = 7

    obstacles = []
    obstacle_speed = 10
    spawn_rate = 30

    running = True
    frame_count = 0
    score = 0
    hit = False

    while running:
        pygame.time.delay(30)
        frame_count += 1

        keys = pygame.key.get_pressed()
        if not use_bluetooth:
            if keys[pygame.K_LEFT]:
                car_x -= car_speed
            if keys[pygame.K_RIGHT]:
                car_x += car_speed

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if not use_bluetooth and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    car_index = (car_index + 1) % len(car_images)
                    car_img = car_images[car_index]

        if use_bluetooth:
            # Check connection every 2 seconds
            current_time = time.time()
            if current_time - last_heartbeat >= 2:
                check_bluetooth_connection()
                last_heartbeat = current_time
            
            try:
                line = ser.readline().decode(errors='ignore').strip()
                if line:
                    data = line.split(',')
                    if len(data) == 3:
                        try:
                            x_value = int(data[0])  # Joystick X (0-1023)
                            y_value = int(data[1])  # Joystick Y (0-1023)
                            button_state = int(data[2])  # Button (0 or 1)
                        except ValueError:
                            continue
                        
                        # Map joystick X value to car movement
                        # Center joystick is around 512, map to -1 to 1 range
                        x_normalized = (x_value - 512) / 512.0
                        
                        # Apply deadzone to prevent drift
                        deadzone = 0.1
                        if abs(x_normalized) < deadzone:
                            x_normalized = 0
                        
                        # Move car based on joystick input
                        car_x += int(x_normalized * car_speed)
                        car_x = max(0, min(win_width - car_width, car_x))
                        
                        if button_state == 1:
                            car_index = (car_index + 1) % len(car_images)
                            car_img = car_images[car_index]
            except serial.SerialException:
                pass

        car_x = max(0, min(win_width - car_width, car_x))

        if frame_count % spawn_rate == 0:
            obs_x = random.randint(0, win_width - obstacle_img.get_width())
            obstacles.append([obs_x, -obstacle_img.get_height()])

        for obs in obstacles:
            obs[1] += obstacle_speed

        obstacles = [obs for obs in obstacles if obs[1] < win_height]

        car_rect = pygame.Rect(car_x, car_y, car_width, car_height)
        for obs in obstacles:
            obs_rect = pygame.Rect(obs[0], obs[1], obstacle_img.get_width(), obstacle_img.get_height())
            if car_rect.colliderect(obs_rect):
                crash_sound.play()
                hit = True
                running = False

        if not hit:
            score += 1

        win.fill((100, 150, 200))
        win.blit(car_img, (car_x, car_y))
        for obs in obstacles:
            win.blit(obstacle_img, (obs[0], obs[1]))

        font = pygame.font.SysFont("Arial", 30)
        score_text = font.render(f"Score: {score}", True, (0, 0, 0))
        win.blit(score_text, (10, 10))

        pygame.display.update()

    end_screen(score, hit)

def end_screen(score, hit):
    choosing = True
    font = pygame.font.SysFont("Arial", 50)
    small_font = pygame.font.SysFont("Arial", 35)
    while choosing:
        win.fill((0, 0, 0))
        msg = "You Crashed!" if hit else "Game Over"
        score_msg = f"Final Score: {score}"
        win.blit(font.render(msg, True, (255, 0, 0)), (win_width//2 - 150, win_height//2 - 80))
        win.blit(font.render(score_msg, True, (255, 255, 255)), (win_width//2 - 170, win_height//2 - 20))
        win.blit(small_font.render("Press R to Play Again or Q to Quit", True, (255, 255, 0)), (win_width//2 - 250, win_height//2 + 50))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                choosing = False
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    choosing = False
                    game_loop()
                    return
                if event.key == pygame.K_q:
                    choosing = False
                    pygame.quit()
                    exit()

start_menu()
