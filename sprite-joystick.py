import pygame
import serial
import serial.tools.list_ports

pygame.init()

# Window setup
win_width, win_height = 800, 600
win = pygame.display.set_mode((win_width, win_height))
pygame.display.set_caption("Bluetooth Joystick Game")

# Character setup
character_size = 50
character_color = (0, 255, 0)
character_x, character_y = win_width // 2, win_height // 2
character_speed = 5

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

# Try to connect to Bluetooth (change COM3 to your actual port)
bluetooth_port = "COM3"
baud = 9600

try:
    ser = serial.Serial(bluetooth_port, baud, timeout=1)
    print(f"✅ Connected to Bluetooth on {bluetooth_port}")
    use_bluetooth = True
except serial.SerialException as e:
    print(f"Could not open {bluetooth_port}: {e}")
    print("Available ports listed above - update bluetooth_port variable")
    print("⚠️ Running in keyboard mode - use arrow keys to move")
    use_bluetooth = False

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Read Input Data ---
    if use_bluetooth:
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

                    # Map joystick values to movement
                    # Center joystick is around 512, map to -1 to 1 range
                    x_normalized = (x_value - 512) / 512.0
                    y_normalized = (y_value - 512) / 512.0
                    
                    # Apply deadzone to prevent drift
                    deadzone = 0.1
                    if abs(x_normalized) < deadzone:
                        x_normalized = 0
                    if abs(y_normalized) < deadzone:
                        y_normalized = 0

                    # Move character based on joystick input
                    character_x += int(x_normalized * character_speed)
                    character_y += int(y_normalized * character_speed)

                    # Change color when button is pressed
                    if button_state == 1:
                        character_color = (255, 0, 0)  # Red when button pressed
                    else:
                        character_color = (0, 255, 0)  # Green normally
        except serial.SerialException as e:
            print(f"Serial error: {e}")
            use_bluetooth = False
            print("⚠️ Switched to keyboard mode - use arrow keys to move")
    else:
        # Keyboard fallback mode
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            character_x -= character_speed
        if keys[pygame.K_RIGHT]:
            character_x += character_speed
        if keys[pygame.K_UP]:
            character_y -= character_speed
        if keys[pygame.K_DOWN]:
            character_y += character_speed
        if keys[pygame.K_SPACE]:
            character_color = (255, 0, 0)  # Red when space pressed
        else:
            character_color = (0, 255, 0)  # Green normally

    # Clamp to window
    character_x = max(character_size // 2, min(win_width - character_size // 2, character_x))
    character_y = max(character_size // 2, min(win_height - character_size // 2, character_y))

    # --- Draw ---
    win.fill((255, 255, 255))
    pygame.draw.circle(win, character_color, (character_x, character_y), character_size // 2)
    pygame.display.flip()

if use_bluetooth and 'ser' in locals():
    ser.close()
pygame.quit()
