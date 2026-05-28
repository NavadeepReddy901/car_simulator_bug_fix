import pygame
import math
 
# ------------------------------------------------------------
# Car Driving Pattern Simulator with Rolling Road
#
# Controls:
#   UP Arrow    -> Accelerate
#   DOWN Arrow  -> Brake / Slow down
#   LEFT Arrow  -> Turn left
#   RIGHT Arrow -> Turn right
#   A           -> Gear up
#   Z           -> Gear down
#   C           -> Toggle AC ON/OFF
#   ESC         -> Quit
# ------------------------------------------------------------
 
pygame.init()
 
# Screen setup
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Car Driving Simulator - Rolling Road, Gear, RPM, Speed, Oil, Temp, AC")
 
clock = pygame.time.Clock()
FPS = 60
 
# Fonts
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36, bold=True)
 
# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (90, 90, 90)
DARK_GRAY = (45, 45, 45)
GREEN = (0, 200, 80)
RED = (230, 50, 50)
YELLOW = (240, 200, 0)
BLUE = (50, 120, 255)
ORANGE = (255, 140, 0)
 
# Car properties
car_x = WIDTH // 2
car_y = HEIGHT // 2 + 120
car_angle = 0
 
speed = 0.0
max_speed = 220
acceleration = 0.18
brake_force = 0.35
natural_drag = 0.03
 
gear = 1
max_gear = 6
min_gear = 1
 
rpm = 900
temperature = 75.0
oil_level = 100.0
ac_on = False
 
distance = 0.0
 
# Rolling road variable
road_scroll = 0.0
 
# Gear speed ranges
gear_speed_limit = {
    1: 35,
    2: 60,
    3: 95,
    4: 135,
    5: 180,
    6: 220
}
 
gear_min_speed = {
    1: 0,
    2: 20,
    3: 45,
    4: 75,
    5: 110,
    6: 150
}
 
 
def draw_text(text, x, y, color=WHITE, use_big=False):
    selected_font = big_font if use_big else font
    surface = selected_font.render(text, True, color)
    screen.blit(surface, (x, y))
 
 
def draw_dashboard():
    pygame.draw.rect(screen, DARK_GRAY, (0, 0, WIDTH, 150))
 
    draw_text("CAR DRIVING PATTERN SIMULATOR - ROLLING ROAD", 20, 15, YELLOW, True)
 
    draw_text(f"GEAR : {gear}", 30, 70)
    draw_text(f"RPM : {int(rpm)}", 180, 70)
    draw_text(f"SPEED : {int(speed)} km/h", 360, 70)
    draw_text(f"TEMP : {int(temperature)} °C", 590, 70)
    draw_text(f"OIL : {int(oil_level)} %", 800, 70)
 
    ac_color = BLUE if ac_on else GRAY
    draw_text(f"AC : {'ON' if ac_on else 'OFF'}", 30, 110, ac_color)
 
    draw_text(
        "UP Accelerate | DOWN Brake | LEFT/RIGHT Turn | A Gear Up | Z Gear Down | C AC Toggle",
        180,
        110,
        WHITE
    )
 
 
def draw_road():
    global road_scroll
 
    # Grass background
    screen.fill((35, 120, 35))
 
    # Road base
    pygame.draw.rect(screen, GRAY, (150, 150, 700, 550))
 
    # Road borders
    pygame.draw.line(screen, WHITE, (150, 150), (150, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (850, 150), (850, HEIGHT), 5)
 
    # Rolling road effect
    road_scroll += speed * 0.08
 
    if road_scroll >= 80:
        road_scroll = 0
 
    lane_x = WIDTH // 2
 
    # Center lane markings that roll down
    for y in range(150, HEIGHT + 100, 80):
        moving_y = y + road_scroll
 
        pygame.draw.line(
            screen,
            WHITE,
            (lane_x, moving_y),
            (lane_x, moving_y + 40),
            4
        )
 
    # Side road markers that also roll down
    for y in range(150, HEIGHT + 120, 100):
        marker_y = y + road_scroll
 
        pygame.draw.rect(screen, YELLOW, (115, marker_y, 20, 40))
        pygame.draw.rect(screen, YELLOW, (865, marker_y, 20, 40))
 
 
def draw_car(x, y, angle):
    car_length = 75
    car_width = 42
 
    # Car body points before rotation
    points = [
        (-car_width // 2, -car_length // 2),
        (car_width // 2, -car_length // 2),
        (car_width // 2, car_length // 2),
        (-car_width // 2, car_length // 2)
    ]
 
    rotated_points = []
    angle_rad = math.radians(angle)
 
    for px, py in points:
        rx = px * math.cos(angle_rad) - py * math.sin(angle_rad)
        ry = px * math.sin(angle_rad) + py * math.cos(angle_rad)
        rotated_points.append((x + rx, y + ry))
 
    # Car body
    pygame.draw.polygon(screen, RED, rotated_points)
 
    # Car outline
    pygame.draw.polygon(screen, BLACK, rotated_points, 2)
 
    # Front windshield / direction marker
    front_x = x + math.sin(angle_rad) * 28
    front_y = y - math.cos(angle_rad) * 28
    pygame.draw.circle(screen, BLUE, (int(front_x), int(front_y)), 8)
 
    # Rear marker
    rear_x = x - math.sin(angle_rad) * 28
    rear_y = y + math.cos(angle_rad) * 28
    pygame.draw.circle(screen, ORANGE, (int(rear_x), int(rear_y)), 6)
 
 
def update_car(keys):
    global speed, car_x, car_y, car_angle, rpm
    global temperature, oil_level, distance
 
    current_gear_limit = gear_speed_limit[gear]
 
    # Acceleration
    if keys[pygame.K_UP]:
        if speed < current_gear_limit:
            speed += acceleration * gear
        else:
            # Wrong gear / gear limit reached
            speed += acceleration * 0.2
 
    # Braking
    if keys[pygame.K_DOWN]:
        speed -= brake_force
 
    # Natural slowing
    if not keys[pygame.K_UP]:
        speed -= natural_drag
 
    # Speed limits
    if speed < 0:
        speed = 0
 
    if speed > max_speed:
        speed = max_speed
 
    # Turning strength reduces at higher speed
    turn_strength = 0
 
    if speed > 1:
        turn_strength = max(1.5, 5 - speed / 60)
 
    if keys[pygame.K_LEFT]:
        car_angle -= turn_strength
 
    if keys[pygame.K_RIGHT]:
        car_angle += turn_strength
 
    # Keep angle clean
    car_angle = car_angle % 360
 
    # Sideways car movement based on steering
    angle_rad = math.radians(car_angle)
 
    car_x += math.sin(angle_rad) * speed * 0.03
 
    # Very small forward/back movement.
    # Main motion is shown using rolling road.
    car_y -= math.cos(angle_rad) * speed * 0.004
 
    # Keep car inside road area
    car_x = max(190, min(810, car_x))
    car_y = max(230, min(650, car_y))
 
    # Distance
    distance += speed / 3600
 
    # RPM calculation
    gear_factor = {
        1: 95,
        2: 75,
        3: 58,
        4: 45,
        5: 35,
        6: 28
    }
 
    rpm = 800 + speed * gear_factor[gear]
 
    # If car is too slow for the selected gear, RPM drops
    if speed < gear_min_speed[gear]:
        rpm -= 500
 
    rpm = max(600, min(7500, rpm))
 
    # Engine temperature simulation
    temperature += speed * 0.0008
 
    if rpm > 5000:
        temperature += 0.02
 
    if ac_on:
        temperature += 0.006
 
    if speed < 40:
        temperature -= 0.01
 
    temperature = max(70, min(125, temperature))
 
    # Oil level simulation
    oil_level -= speed * 0.000002
 
    if rpm > 5500:
        oil_level -= 0.0008
 
    oil_level = max(0, oil_level)
 
 
def draw_warning_messages():
    y = 160
 
    if rpm > 6000:
        draw_text("WARNING: HIGH RPM - Shift gear up!", 20, y, RED)
        y += 30
 
    if temperature > 105:
        draw_text("WARNING: ENGINE TEMPERATURE HIGH!", 20, y, ORANGE)
        y += 30
 
    if oil_level < 25:
        draw_text("WARNING: LOW OIL LEVEL!", 20, y, RED)
        y += 30
 
    if speed > gear_speed_limit[gear] - 5 and gear < max_gear:
        draw_text("Suggestion: Press A to shift up", 20, y, YELLOW)
        y += 30
 
    if gear > 1 and speed < gear_min_speed[gear]:
        draw_text("Suggestion: Press Z to shift down", 20, y, YELLOW)
 
 
def draw_speedometer():
    center_x, center_y = 870, 570
    radius = 90
 
    pygame.draw.circle(screen, BLACK, (center_x, center_y), radius + 5)
    pygame.draw.circle(screen, DARK_GRAY, (center_x, center_y), radius)
 
    draw_text("SPEED", center_x - 38, center_y - 35, WHITE)
    draw_text(f"{int(speed)}", center_x - 25, center_y, GREEN, True)
    draw_text("km/h", center_x - 28, center_y + 40, WHITE)
 
    needle_angle = -130 + (speed / max_speed) * 260
    angle_rad = math.radians(needle_angle)
 
    needle_x = center_x + math.cos(angle_rad) * 70
    needle_y = center_y + math.sin(angle_rad) * 70
 
    pygame.draw.line(screen, RED, (center_x, center_y), (needle_x, needle_y), 4)
 
 
def draw_rpm_meter():
    center_x, center_y = 130, 570
    radius = 90
 
    pygame.draw.circle(screen, BLACK, (center_x, center_y), radius + 5)
    pygame.draw.circle(screen, DARK_GRAY, (center_x, center_y), radius)
 
    draw_text("RPM", center_x - 25, center_y - 35, WHITE)
    draw_text(f"{int(rpm)}", center_x - 42, center_y, GREEN, True)
 
    needle_angle = -130 + (rpm / 7500) * 260
    angle_rad = math.radians(needle_angle)
 
    needle_x = center_x + math.cos(angle_rad) * 70
    needle_y = center_y + math.sin(angle_rad) * 70
 
    pygame.draw.line(screen, YELLOW, (center_x, center_y), (needle_x, needle_y), 4)
 
 
def draw_vehicle_state_panel():
    panel_x = 360
    panel_y = 575
 
    pygame.draw.rect(screen, BLACK, (panel_x, panel_y, 280, 90))
    pygame.draw.rect(screen, WHITE, (panel_x, panel_y, 280, 90), 2)
 
    draw_text(f"Distance : {distance:.2f} km", panel_x + 20, panel_y + 15)
    draw_text(f"Gear Limit : {gear_speed_limit[gear]} km/h", panel_x + 20, panel_y + 45)
 
 
def main():
    global gear, ac_on
 
    running = True
 
    while running:
        clock.tick(FPS)
 
        keys = pygame.key.get_pressed()
 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
 
            if event.type == pygame.KEYDOWN:
 
                if event.key == pygame.K_ESCAPE:
                    running = False
 
                # Gear up
                elif event.key == pygame.K_a:
                    if gear < max_gear:
                        gear += 1
 
                # Gear down
                elif event.key == pygame.K_z:
                    if gear > min_gear:
                        gear -= 1
 
                # AC toggle
                elif event.key == pygame.K_c:
                    ac_on = not ac_on
 
        update_car(keys)
 
        draw_road()
        draw_dashboard()
        draw_warning_messages()
        draw_car(car_x, car_y, car_angle)
        draw_speedometer()
        draw_rpm_meter()
        draw_vehicle_state_panel()
 
        pygame.display.update()
 
    pygame.quit()
 
 
if __name__ == "__main__":
    main()