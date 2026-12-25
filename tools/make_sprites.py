"""Draws every plane and tank and writes PNG strips, plus the preview files.

Usage: python tools/make_sprites.py
All sprites point up and rotate around the center of their canvas.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from pixelkit import Sprite, strip

ROOT = Path(__file__).resolve().parent.parent
PROP_REACH = (1.0, 0.65, 0.15, 0.65)


def propeller(s, at, y, radius, frame):
    axis = np.abs(s.x - at) if at else s.x
    row = (s.y > y) & (s.y < y + 1)
    s.add_overlay(row & (axis < max(1, round(radius * PROP_REACH[frame]))), (226, 232, 230, 255))
    s.add_overlay(row & (axis < radius), (200, 214, 222, 110))


def player_mark(s, cx, cy):
    """Player emblem: white ring with a yellow core."""
    s.disc(cx, cy, 4.2, "blue", 1, axis=s.wx)
    s.disc(cx, cy, 3.2, "white", 4, axis=s.wx)
    s.disc(cx, cy, 1.6, "yellow", 3, axis=s.wx)


def enemy_mark(s, cx, cy, r=3):
    """Enemy emblem: black diamond with a pale core, shared by the whole faction."""
    d = np.abs(s.x - cx) + np.abs(s.y - cy)
    s.paint(d < r + 0.5, "white", 3)
    s.paint(d < r - 0.5, "steel", 0)


# ---------------------------------------------------------------- planes

def player_fighter(frame, roll=0):
    s = Sprite(64, 64, roll)
    dx = roll
    wing, _, back = s.surface([(0, 21), (9, 21), (21, 24), (25, 26), (27, 29), (26, 32), (21, 34), (9, 37), (0, 38)], "blue")
    s.shade(wing & (back == 3) & (s.wx > 9) & (s.wx < 25), -1)
    s.shade(wing & (s.wx > 9) & (s.wx < 10) & (back > 3), -1)
    s.paint(wing & (s.wx > 23.4), "yellow", s.level)
    player_mark(s, 17, 29)
    for gun in (11, 13):
        s.rect(gun, gun + 1, 18 + (gun - 11) / 2, 22, "steel", 2, axis=np.floor(s.wx) + 0.5)
    tail, _, tail_back = s.surface([(0, 47), (4, 47), (9, 49), (11, 51), (10, 54), (0, 55)], "blue")
    s.shade(tail & (tail_back == 2), -1)
    s.body([(8, 2), (10, 3), (13, 4), (30, 4), (38, 4), (46, 3), (52, 2), (57, 1)], "blue", dx=dx)
    s.rect(0, 5, 42, 44, "white", s.level + 1, axis=np.where(s.ramp >= 0, np.abs(s.sx - dx), 99))
    # Exhaust stubs along the engine cowling.
    for y in (14, 16, 18):
        s.rect(3, 4, y, y + 1, "steel", 1, axis=np.abs(s.sx - dx))
    s.rect(0, 1, 11, 21, "blue", 5, axis=np.abs(s.sx - dx))
    s.body([(6, 1), (7, 2), (10, 3)], "yellow", dx=dx, shadow=0)
    s.body([(23, 1), (24, 2), (26, 3), (32, 3), (35, 2), (37, 1)], "glass", dx=dx, top=4)
    s.rect(0, 3, 26, 27, "blue", 2, axis=np.abs(s.sx - dx))
    s.rect(0, 3, 31, 32, "blue", 2, axis=np.abs(s.sx - dx))
    s.rect_at(dx - 1, dx, 28, 30, "glass", 5)
    s.rect(0, 1, 46, 57, "blue", 5, shadow=1, axis=np.abs(s.sx - 2 * dx))
    s.rect(0, 1, 54, 57, "yellow", 3, axis=np.abs(s.sx - 2 * dx))
    propeller(s, 0, 5, 9, frame)
    return s.image()


def enemy_fighter(frame):
    s = Sprite(64, 64)
    wing, _, back = s.surface([(0, 19), (22, 21), (25, 23), (25, 32), (23, 33), (0, 34)], "red")
    s.shade(wing & (back == 3) & (s.x > 11) & (s.x < 24), -1)
    s.shade(wing & (s.x > 10) & (s.x < 11) & (back > 2), -1)
    s.rect(20, 22, 22, 33, "steel", 1)
    enemy_mark(s, 15.5, 26.5)
    s.rect(8, 9, 16, 20, "steel", 2)
    tail, _, _ = s.surface([(0, 46), (9, 47), (10, 48), (10, 52), (0, 53)], "red")
    s.body([(9, 4), (11, 5), (18, 5), (24, 4), (36, 4), (46, 2), (55, 1)], "red")
    # Radial engine: steel cowling ring with a dark intake.
    s.body([(8, 4), (9, 5), (17, 5)], "steel", shadow=0)
    s.rect(0, 4, 8, 9, "steel", 1)
    s.rect(0, 5, 16, 17, "steel", 1)
    s.rect(0, 5, 17, 18, "yellow", 3)
    s.body([(6, 1), (9, 2)], "yellow", shadow=0)
    s.body([(22, 1), (23, 2), (25, 3), (29, 3), (33, 2), (35, 1)], "glass")
    s.rect(0, 3, 25, 26, "red", 1)
    s.rect(0, 3, 29, 30, "red", 1)
    s.rect_at(-1, 0, 27, 29, "glass", 5)
    s.rect(0, 1, 44, 55, "red", 5, shadow=1)
    s.rect(0, 1, 50, 53, "steel", 1)
    propeller(s, 0, 5, 9, frame)
    return s.image()


def enemy_twin(frame):
    s = Sprite(80, 72)
    wing, _, back = s.surface([(0, 23), (13, 23), (30, 27), (34, 29), (35, 31), (33, 33), (13, 38), (0, 38)], "yellow", base=2)
    s.shade(wing & (back == 3) & (s.x > 17) & (s.x < 32), -1)
    s.shade(wing & (s.x > 22) & (s.x < 23) & (back > 3), -1)
    enemy_mark(s, 26.5, 30.5)
    tail, _, tail_back = s.surface([(0, 55), (17, 55), (18, 57), (17, 61), (0, 61)], "yellow", base=2)
    s.shade(tail & (tail_back == 2) & (s.x < 10), -1)
    s.body([(13, 2), (15, 3), (18, 4), (32, 4), (42, 3), (55, 2), (64, 1)], "yellow", at=13, top=3)
    s.body([(13, 2), (15, 3), (18, 4), (20, 4)], "steel", at=13, top=3, shadow=0)
    nacelle = np.abs(s.x - 13)
    s.rect(0, 2, 33, 37, "steel", 1, axis=nacelle)
    s.rect(0, 2, 34, 35, "steel", 3, axis=nacelle)
    s.rect(0, 1, 52, 64, "yellow", 4, shadow=1, axis=nacelle)
    s.rect(0, 1, 60, 64, "red", 3, axis=nacelle)
    s.body([(11, 1), (14, 2)], "red", at=13, shadow=0)
    s.body([(12, 1), (14, 2), (18, 4), (36, 4), (42, 2), (45, 1)], "yellow", top=3)
    s.rect(0, 1, 9, 13, "steel", 3)
    s.rect(2, 3, 11, 16, "steel", 2)
    s.body([(20, 2), (22, 3), (30, 3), (35, 1)], "glass")
    for y in (23, 27, 31):
        s.rect(0, 3, y, y + 1, "yellow", 1)
    s.rect_at(-1, 0, 24, 27, "glass", 5)
    propeller(s, 13, 10, 8, frame)
    return s.image()


def enemy_bomber(frame):
    s = Sprite(128, 104)
    wing, _, back = s.surface([(0, 29), (12, 29), (52, 39), (57, 42), (59, 45), (57, 48), (52, 49), (12, 55), (0, 56)], "teal")
    s.shade(wing & (back == 4) & (s.x > 8) & (s.x < 55), -1)
    for x in (14, 31, 44):
        s.shade(wing & (s.x > x) & (s.x < x + 1) & (back > 4), -1)
    s.shade(wing & (np.floor(s.y - s.x * 0.12) == 40) & (s.x > 7), -1)
    enemy_mark(s, 49.5, 44.5, 4)
    tail, _, tail_back = s.surface([(0, 80), (6, 80), (20, 84), (23, 86), (23, 89), (20, 91), (0, 93)], "teal")
    s.shade(tail & (tail_back == 3) & (s.x > 3), -1)
    for at, y in ((21, 21), (37, 25)):
        s.body([(y, 3), (y + 2, 5), (y + 14, 5), (y + 22, 4), (y + 27, 2), (y + 30, 1)], "teal", at=at)
        s.body([(y, 3), (y + 2, 5), (y + 8, 5)], "steel", at=at, shadow=0)
        axis = np.abs(s.x - at)
        s.rect(0, 5, y + 8, y + 9, "steel", 1, axis=axis)
        s.rect(0, 3, y, y + 1, "steel", 1, axis=axis)
        s.rect(3, 4, y + 10, y + 16, "steel", 1, axis=axis)
        s.body([(y - 2, 1), (y + 1, 2)], "yellow", at=at, shadow=0)
    s.body([(6, 3), (8, 5), (11, 6), (16, 7), (55, 7), (70, 5), (84, 3), (97, 2)], "teal")
    # Spine panel seams.
    for y in (26, 38, 52, 62, 72):
        s.shade((s.x < 7) & (s.y > y) & (s.y < y + 1), -1)
    s.body([(6, 3), (8, 4), (12, 5), (14, 5)], "glass", shadow=0)
    s.rect(0, 1, 6, 14, "teal", 2)
    s.rect(0, 5, 10, 11, "teal", 2)
    s.rect_at(-4, -2, 8, 10, "glass", 5)
    s.body([(17, 3), (18, 5), (21, 5), (24, 4)], "glass")
    s.rect(0, 1, 17, 24, "teal", 2)
    s.rect(2.9, 4, 17, 24, "teal", 2)
    s.rect(0, 5, 20, 21, "teal", 2)
    # Dorsal gun turrets, one facing each way.
    for y, front in ((32, True), (64, False)):
        s.disc(0, y, 4.3, "steel", 2, shadow=1)
        s.disc(0, y, 3.3, "glass", 3)
        s.disc(-1, y - 1, 1.3, "glass", 5, axis=s.sx)
        gun = (y - 8, y - 2) if front else (y + 2, y + 8)
        s.rect(1, 2, *gun, "steel", 1)
    s.rect(0, 1, 76, 97, "teal", 5, shadow=1)
    s.rect(0, 1, 88, 93, "red", 3)
    s.rect(0, 2, 97, 99, "glass", 3)
    s.rect(0, 1, 99, 102, "steel", 1)
    for at, y in ((21, 21), (37, 25)):
        propeller(s, at, y - 3, 8, frame)
    return s.image()


# ----------------------------------------------------------------- tanks

def tracks(s, x0, x1, y0, y1, frame):
    zone = (s.x > x0) & (s.x < x1) & (s.y > y0) & (s.y < y1)
    corner = ((s.x < x0 + 1) | (s.x > x1 - 1)) & ((s.y < y0 + 1) | (s.y > y1 - 1))
    zone &= ~corner
    link = (np.floor(s.y) + frame) % 4
    level = np.select([link == 0, link == 1], [1, 4], 3)
    level = level - ((s.x < x0 + 1) | (s.x > x1 - 1))
    guide = (s.x > (x0 + x1) / 2 - 1) & (s.x < (x0 + x1) / 2 + 1) & (link > 1)
    level = level - guide
    # The track curves down at both ends.
    level = level - ((s.y < y0 + 2) | (s.y > y1 - 2))
    s.paint(zone, "track", np.maximum(level, 1))


def plate(s, points, ramp, base=3, shadow=1):
    """Armor plate with a lit front edge, dark back edge and beveled sides."""
    mask, front, back = s.surface(points, ramp, base, shadow)
    side = mask & ~(np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    s.level[side] = base - 1
    s.level[mask & (front == 0)] = base + 1
    s.level[mask & (front == 1) & ~side] = base
    s.level[mask & (back == 1) & ~side] = base
    return mask


def barrel(s, y0, y1, half, ramp, at=0, brake=True):
    s.body([(y0, half), (y1, half)], ramp, at=at, top=4)
    if brake:
        s.body([(y0, half + 1), (y0 + 4, half + 1)], ramp, at=at, top=4, shadow=0)
        s.rect(0, half + 1, y0 + 2, y0 + 3, "steel", 1, axis=np.abs(s.x - at))
    s.rect(0, half, y0, y0 + 1, "steel", 1, axis=np.abs(s.x - at))


def light_tank_hull(frame):
    s = Sprite(64, 64)
    tracks(s, 9, 15, 15, 51, frame)
    plate(s, [(0, 17), (6, 17), (10, 20), (10, 49), (0, 49)], "sand")
    s.rect(0, 9, 22, 23, "sand", 2)
    s.rect(0, 7, 18, 19, "sand", 5)
    s.rect(6, 8, 20, 22, "yellow", 5, shadow=1)
    for y in (42, 44, 46):
        s.rect(1, 7, y, y + 1, "sand", 1)
        s.rect(1, 7, y + 1, y + 2, "sand", 4)
    s.rect(0, 9, 40, 41, "sand", 2)
    # Fender boxes and a towing cable.
    s.rect(10, 14, 36, 44, "sand", 3, shadow=1)
    s.rect(10, 14, 36, 37, "sand", 4)
    s.rect(10, 14, 40, 41, "sand", 2)
    s.disc(0, 32, 8.2, "sand", 2)
    return s.image()


def light_tank_turret():
    s = Sprite(64, 64)
    barrel(s, 9, 26, 1, "sand", brake=False)
    s.rect(0, 2, 20, 24, "sand", 3, shadow=1)
    plate(s, [(0, 23), (4, 23), (8, 28), (8, 35), (5, 40), (0, 40)], "sand", 4)
    s.disc(2, 33, 3.2, "sand", 2, axis=s.sx)
    s.disc(2, 33, 2.3, "sand", 4, axis=s.sx)
    s.rect_at(1, 3, 32, 33, "sand", 5)
    s.rect_at(-5, -3, 28, 31, "glass", 2)
    s.rect(3, 6, 37, 38, "sand", 2)
    s.rect_at(-6, -4, 35, 37, "red", 3)
    return s.image()


def medium_tank_hull(frame):
    s = Sprite(72, 72)
    tracks(s, 11, 18, 14, 60, frame)
    plate(s, [(0, 16), (9, 16), (12, 19), (12, 58), (0, 58)], "olive")
    s.rect(0, 10, 17, 18, "olive", 5)
    s.rect(0, 11, 22, 23, "olive", 2)
    s.rect(3, 8, 24, 27, "olive", 2)
    s.rect(4, 7, 24, 26, "olive", 4)
    s.disc(8.5, 20, 1.5, "yellow", 5, shadow=1)
    s.rect(0, 11, 48, 49, "olive", 2)
    for y in (50, 52, 54):
        s.rect(2, 9, y, y + 1, "olive", 1)
        s.rect(2, 9, y + 1, y + 2, "olive", 4)
    s.rect(0, 1, 49, 57, "olive", 2)
    # Side skirts in three segments over the tracks.
    for y in (25, 34, 43):
        s.rect(12, 17, y, y + 8, "olive", 3, shadow=1)
        s.rect(12, 17, y, y + 1, "olive", 4)
        s.rect(12, 17, y + 7, y + 8, "olive", 2)
        s.rect(14, 15, y + 3, y + 4, "olive", 1)
    s.disc(0, 36, 11.2, "olive", 2)
    return s.image()


def medium_tank_turret():
    s = Sprite(72, 72)
    barrel(s, 6, 27, 1.5, "olive")
    s.rect(0, 4, 21, 26, "olive", 3, shadow=1)
    s.rect(0, 4, 21, 22, "olive", 4)
    plate(s, [(0, 24), (6, 24), (11, 30), (11, 40), (9, 46), (0, 46)], "olive", 4)
    s.rect(8, 10, 32, 39, "olive", 3)
    s.disc(4, 37, 3.6, "olive", 2, axis=s.sx)
    s.disc(4, 37, 2.6, "olive", 4, axis=s.sx)
    s.rect_at(2, 6, 36, 37, "olive", 5)
    s.disc(-4, 35, 2.6, "olive", 2, axis=s.sx)
    s.disc(-4, 35, 1.5, "olive", 3, axis=s.sx)
    s.rect_at(-6, -3, 28, 30, "glass", 2)
    # Rear stowage rack.
    s.rect(0, 8, 44, 48, "olive", 2, shadow=1)
    for x in (1, 4):
        s.rect(x, x + 2, 45, 47, "sand", 3)
    s.rect(0, 1, 27, 33, "red", 3)
    return s.image()


def heavy_tank_hull(frame):
    s = Sprite(96, 96)
    tracks(s, 15, 25, 16, 80, frame)
    plate(s, [(0, 19), (12, 19), (17, 24), (17, 78), (0, 78)], "steel")
    s.rect(0, 13, 20, 21, "steel", 5)
    s.rect(0, 15, 28, 29, "steel", 2)
    # Hazard chevrons on the front armor.
    front = (s.y > 23) & (s.y < 27) & (s.x < 13)
    s.paint(front, "yellow", 3)
    s.paint(front & (np.floor(s.x + s.y) % 6 < 3), "steel", 1)
    s.disc(14, 28, 1.6, "yellow", 5, shadow=1)
    s.rect(0, 16, 63, 64, "steel", 2)
    for side_x in (8,):
        axis = s.x - side_x
        s.disc(0, 70.5, 5.4, "steel", 2, axis=axis)
        s.disc(0, 70.5, 4.3, "steel", 1, axis=axis)
        fan = (axis ** 2 + (s.y - 70.5) ** 2 < 4.3 ** 2) & ((np.abs(axis) < 1) | (np.abs(s.y - 70.5) < 1))
        s.paint(fan, "steel", 3)
    s.rect(0, 1, 65, 77, "steel", 2)
    for y in (24, 34, 44, 54, 64):
        s.rect(17, 24, y, y + 9, "steel", 3, shadow=1)
        s.rect(17, 24, y, y + 1, "steel", 4)
        s.rect(17, 24, y + 8, y + 9, "steel", 2)
        s.rect(22, 23, y + 3, y + 4, "steel", 5)
        s.rect(18, 19, y + 3, y + 4, "steel", 5)
    # Exhaust pipes.
    s.rect(4, 7, 77, 82, "track", 3)
    s.rect(4, 7, 80, 82, "red", 2)
    s.disc(0, 48, 15.2, "steel", 2)
    return s.image()


def heavy_tank_turret():
    s = Sprite(96, 96)
    barrel(s, 5, 36, 2, "steel", at=5)
    s.rect(2, 8, 24, 33, "steel", 3, shadow=1)
    s.rect(2, 8, 24, 25, "steel", 5)
    s.rect(2, 8, 28, 29, "steel", 2)
    plate(s, [(0, 31), (9, 31), (15, 38), (15, 54), (11, 62), (0, 62)], "steel", 4)
    s.rect(12, 14, 40, 53, "red", 3)
    s.rect(12, 14, 40, 41, "red", 4)
    s.rect(12, 14, 46, 47, "red", 2)
    s.disc(5, 50, 4.6, "steel", 2, axis=s.sx)
    s.disc(5, 50, 3.6, "steel", 4, axis=s.sx)
    s.rect_at(3, 7, 49, 50, "steel", 5)
    s.disc(-5, 48, 3.6, "steel", 2, axis=s.sx)
    s.disc(-5, 48, 2.6, "glass", 3, axis=s.sx)
    s.rect_at(-6, -5, 46, 48, "glass", 5)
    s.rect(7, 10, 35, 37, "glass", 2)
    s.rect(0, 9, 57, 58, "steel", 2)
    for x in (2, 5, 8):
        s.rect(x, x + 1, 59, 61, "steel", 1)
    return s.image()


# ---------------------------------------------------------------- output

def build():
    f4 = range(4)
    return {
        "planes/player_fighter": [player_fighter(f) for f in f4],
        "planes/player_fighter_left": [player_fighter(f, -1) for f in f4],
        "planes/player_fighter_right": [player_fighter(f, 1) for f in f4],
        "planes/enemy_fighter": [enemy_fighter(f) for f in f4],
        "planes/enemy_twin": [enemy_twin(f) for f in f4],
        "planes/enemy_bomber": [enemy_bomber(f) for f in f4],
        "tanks/light_tank_hull": [light_tank_hull(f) for f in f4],
        "tanks/light_tank_turret": [light_tank_turret()],
        "tanks/medium_tank_hull": [medium_tank_hull(f) for f in f4],
        "tanks/medium_tank_turret": [medium_tank_turret()],
        "tanks/heavy_tank_hull": [heavy_tank_hull(f) for f in f4],
        "tanks/heavy_tank_turret": [heavy_tank_turret()],
    }


def preview_frame(sprites, frame):
    canvas = Image.new("RGBA", (400, 250), (126, 142, 92, 255))
    get = lambda name: sprites[name][frame % len(sprites[name])]

    def place(img, cx, cy):
        canvas.alpha_composite(img, (cx - img.width // 2, cy - img.height // 2))

    for i, name in enumerate(("left", None, "right")):
        place(get("planes/player_fighter" + (f"_{name}" if name else "")), 40 + i * 62, 40)
    place(get("planes/enemy_fighter"), 40, 118)
    place(get("planes/enemy_twin"), 118, 120)
    place(get("planes/enemy_bomber"), 296, 62)
    # Tanks: assembled first, then hull and turret of the medium one apart.
    for name, x, angle in (("light", 40, 0), ("medium", 105, 0), ("heavy", 180, 0)):
        place(get(f"tanks/{name}_tank_hull"), x, 200)
        place(get(f"tanks/{name}_tank_turret"), x, 200)
    place(get("tanks/heavy_tank_hull"), 255, 180)
    place(get("tanks/heavy_tank_turret"), 320, 180)
    place(get("tanks/medium_tank_hull"), 372, 160)
    place(get("tanks/medium_tank_turret"), 372, 215)
    return canvas.convert("RGB").resize((1600, 1000), Image.NEAREST)


def main():
    sprites = build()
    for name, frames in sprites.items():
        suffix = f"_strip{len(frames)}" if len(frames) > 1 else ""
        path = ROOT / "sprites" / f"{name}{suffix}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        strip(frames).save(path)
        box = frames[0].getbbox()
        print(f"{path.relative_to(ROOT)}  canvas {frames[0].size}  content {box}")
    frames = [preview_frame(sprites, f) for f in range(4)]
    frames[0].save(ROOT / "preview.png")
    frames[0].save(ROOT / "preview.gif", save_all=True, append_images=frames[1:], duration=70, loop=0)


if __name__ == "__main__":
    main()
