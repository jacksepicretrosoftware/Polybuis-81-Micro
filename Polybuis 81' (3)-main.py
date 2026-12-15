from microbit import *
import math
import random
import music

# Set a comfortable, gentle speaker volume (0 to 255)
try:
    set_volume(65)
except:
    pass

# Load & save high level in micro:bit flash memory
def load_high_level():
    try:
        with open("high.txt", "r") as f:
            return int(f.read().strip())
    except:
        return 1

def save_high_level(new_high):
    try:
        with open("high.txt", "w") as f:
            f.write(str(new_high))
    except:
        pass

def play_sfx(notes_or_freq, duration=40):
    try:
        if isinstance(notes_or_freq, int):
            music.pitch(notes_or_freq, duration, wait=False)
        else:
            music.play(notes_or_freq, wait=False)
    except:
        pass

high_level = load_high_level()
play_sfx(["C5:1", "G4:1", "E5:1", "C6:2"])
display.scroll("POLYBIUS 81 HI:" + str(high_level), delay=55)

# 8 radial lanes from center (2, 2) to the outer edge
lanes = [
    [(2, 2), (2, 1), (2, 0)], # 0: Top
    [(2, 2), (3, 1), (4, 0)], # 1: Top-Right
    [(2, 2), (3, 2), (4, 2)], # 2: Right
    [(2, 2), (3, 3), (4, 4)], # 3: Bottom-Right
    [(2, 2), (2, 3), (2, 4)], # 4: Bottom
    [(2, 2), (1, 3), (0, 4)], # 5: Bottom-Left
    [(2, 2), (1, 2), (0, 2)], # 6: Left
    [(2, 2), (1, 1), (0, 0)]  # 7: Top-Left
]

# Stage 2: Concentric tunnel rings
rings = [
    [(0,0),(1,0),(2,0),(3,0),(4,0),(4,1),(4,2),(4,3),(4,4),(3,4),(2,4),(1,4),(0,4),(0,3),(0,2),(0,1)],
    [(1,1),(2,1),(3,1),(3,2),(3,3),(2,3),(1,3),(1,2)],
    [(2,2)]
]

# Stage 3: Polar grid for rotating spiral swirl
polar_grid = {}
for x in range(5):
    for y in range(5):
        dx = x - 2
        dy = y - 2
        polar_grid[(x, y)] = (math.atan2(dy, dx), math.sqrt(dx * dx + dy * dy))

# Stage 4: Hexagon Half-Pipe U-shaped ribs (inner spine -> mid rib -> outer hex U-rim)
half_pipe = [
    [(2, 0), (2, 1), (2, 2)],                                                 # Inner spine
    [(1, 0), (1, 1), (1, 2), (2, 3), (3, 2), (3, 1), (3, 0)],                 # Mid hex rib
    [(0, 0), (0, 1), (0, 2), (1, 3), (2, 4), (3, 3), (4, 2), (4, 1), (4, 0)]  # Outer hex U-rim
]

# Steady red Ganzfeld field & embedded ghost icons
ganzfeld = Image("66666:66666:66666:66666:66666")
embedded_icons = [
    Image("66966:69696:96969:69696:66966"), # Eye / Diamond
    Image("69996:96969:99999:69696:69996"), # Mask
    Image("96669:69696:66966:69696:96669")  # Cross
]
messages = ["1981", "SYNC", "VOID", "DATA", "OBEY"]

# 5-Tier Enemy Speed Progression (Very Slow -> Slow -> Normal -> Fast -> Ultra Fast)
speed_tiers = [12, 9, 6, 4, 2]

def play_galaxy_transition():
    # Rising 80s synth warp arpeggio
    play_sfx(["C5:1", "E5:1", "G5:1", "B5:1", "C6:2"])
    for step in range(18):
        spin = step * 0.55
        for x in range(5):
            for y in range(5):
                angle, dist = polar_grid[(x, y)]
                if dist == 0:
                    display.set_pixel(x, y, 9)
                else:
                    arm = math.sin(2 * angle + dist * 2.2 - spin)
                    val = int((arm + 1) * (4.2 - dist * 0.8))
                    display.set_pixel(x, y, max(0, min(9, val)))
        sleep(55)
    display.clear()

def trigger_ganzfeld_blip():
    # Gentle, low-volume atmospheric synth hum during Ganzfeld red wash
    try:
        audio.play(Sound.MYSTERIOUS, wait=False)
    except:
        pass
    display.show(ganzfeld)
    sleep(1500)
    play_sfx(220, 120) # Soft low pulse when ghost symbol emerges
    display.show(random.choice(embedded_icons))
    sleep(220)
    display.show(ganzfeld)
    sleep(1000)
    display.scroll(random.choice(messages), delay=55)

def play_game_over_screen(final_lvl, current_high):
    # Classic descending 1980s arcade Game Over notes
    play_sfx(["G4:2", "F4:2", "E4:2", "C4:4"])
    # 1. CRT monitor collapse into a single horizontal scanline
    display.show(Image("00000:55555:99999:55555:00000"))
    sleep(110)
    display.show(Image("00000:00000:99999:00000:00000"))
    sleep(110)
    display.show(Image("00000:00000:05950:00000:00000"))
    sleep(110)
    # 2. Shrink to center phosphor dot & fade out
    for b in range(9, -1, -2):
        display.clear()
        if b > 0:
            display.set_pixel(2, 2, b)
        sleep(80)
    # 3. Retro skull emblem + Level / High Score scroll
    display.show(Image.SKULL)
    sleep(650)
    if final_lvl > current_high:
        save_high_level(final_lvl)
        play_sfx(["C5:1", "E5:1", "G5:1", "C6:3"])
        display.scroll("NEW HI:" + str(final_lvl), delay=55)
        return final_lvl
    else:
        display.scroll("GAME OVER LVL:" + str(final_lvl) + " HI:" + str(current_high), delay=55)
        return current_high

def get_tilt_lane(current_lane):
    ax = accelerometer.get_x()
    ay = accelerometer.get_y()
    if abs(ax) < 180 and abs(ay) < 180:
        return current_lane
    angle = math.degrees(math.atan2(ay, ax))
    shifted = (angle + 90 + 22.5) % 360
    return int(shifted // 45)

# Outer loop automatically restarts the game after each run
while True:
    ship_lane = 4
    enemy_lane = random.randint(0, 7)
    enemy_step = 0
    hits = 0
    level = 1
    tick = 0
    frame_delay = 90

    while True:
        # Cycle through all 4 background stages every level (0 -> 1 -> 2 -> 3 -> repeat)
        bg_stage = (level - 1) % 4

        # 1. DRAW BACKGROUND LAYER
        if bg_stage == 0:
            display.clear()

        elif bg_stage == 1:
            for x in range(5):
                for y in range(5):
                    b = display.get_pixel(x, y)
                    display.set_pixel(x, y, max(0, b - 2))
            for rx, ry in rings[(tick // 2) % 3]:
                display.set_pixel(rx, ry, 3)

        elif bg_stage == 2:
            arms = min(3, 1 + (level // 4))
            spin = tick * 0.35
            for x in range(5):
                for y in range(5):
                    angle, dist = polar_grid[(x, y)]
                    wave = math.sin(arms * angle + dist * 1.5 - spin)
                    display.set_pixel(x, y, int((wave + 1) * 1.8))

        elif bg_stage == 3:
            # Fast-surging Hexagon Half-Pipe wave
            display.clear()
            lead_rib = tick % 3
            trail_rib = (tick - 1) % 3
            for rib_index, rib_coords in enumerate(half_pipe):
                if rib_index == lead_rib:
                    brightness = 4
                elif rib_index == trail_rib:
                    brightness = 2
                else:
                    brightness = 1
                for hx, hy in rib_coords:
                    display.set_pixel(hx, hy, brightness)

        # 2. TILT ORBIT + FIRE (Button A or Button B)
        ship_lane = get_tilt_lane(ship_lane)

        if button_a.is_pressed() or button_b.is_pressed():
            play_sfx(740, 30) # Crisp retro laser chirp
            for lx, ly in lanes[ship_lane]:
                display.set_pixel(lx, ly, 6)
            if ship_lane == enemy_lane:
                play_sfx(["E5:1", "B5:1"]) # Quick target-hit blip
                hits += 1
                enemy_step = 0
                enemy_lane = random.randint(0, 7)

                # Every 4 hits = +1 Level -> Galaxy Warp Transition!
                if hits % 4 == 0:
                    level += 1
                    play_galaxy_transition()
                    # Trigger Ganzfeld wash after completing the Hexagon Half-Pipe stage
                    if (level - 1) % 4 == 0:
                        trigger_ganzfeld_blip()

        # 3. DRAW FOREGROUND RADIAL GAMEPLAY
        ex, ey = lanes[enemy_lane][enemy_step]
        display.set_pixel(ex, ey, 7)

        sx, sy = lanes[ship_lane][2]
        display.set_pixel(sx, sy, 9)

        # Automatically step through the 5 speed tiers every 2 levels
        tier_index = min(4, (level - 1) // 2)
        current_enemy_delay = speed_tiers[tier_index]

        if tick % current_enemy_delay == 0:
            enemy_step += 1
            if enemy_step > 2:
                high_level = play_game_over_screen(level, high_level)
                break

        tick += 1
        sleep(frame_delay)

    # Brief 1-second pause, then automatically launch the next game!
    display.clear()
    sleep(1000)
