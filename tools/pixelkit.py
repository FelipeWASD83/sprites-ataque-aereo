"""Tiny pixel art toolkit: every pixel stores a color ramp and a shade level.

Coordinates are measured from the sprite axis, so everything drawn is symmetric
unless a function takes the signed x (names ending in `_at`).
"""
import numpy as np
from PIL import Image

RAMPS = {
    "blue":   ["171c36", "2a3a62", "3d5f92", "5a8abb", "8dbbdb", "d2edf4"],
    "red":    ["2b0f1c", "5a1a2a", "8f2a2f", "c2453a", "e3754f", "f8bb88"],
    "yellow": ["3a1f14", "7a4217", "b8761f", "e5ac33", "f8d866", "fff3b0"],
    "olive":  ["1a2118", "2f3d24", "4b5c2f", "6d7f3c", "95a355", "c8ce8a"],
    "sand":   ["2e2018", "5a4029", "8a6840", "b59159", "d6b97e", "f2e2b4"],
    "steel":  ["17181f", "2e313c", "4a505d", "6d7682", "9aa4ab", "d8dfdc"],
    "teal":   ["12201f", "21393a", "345653", "4f766c", "78998c", "b2c9b2"],
    "glass":  ["10213a", "1d4468", "2f7ba3", "5cb6cf", "a6e5ea", "f0fdff"],
    "track":  ["131115", "232027", "38353c", "524f56", "75727a", "9a979c"],
    "white":  ["3a3f52", "6b7288", "a3abb9", "d3d9dd", "f0f3f1", "ffffff"],
}
RAMP_IDS = list(RAMPS)
LUT = np.array([[[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in RAMPS[r]] for r in RAMP_IDS], np.uint8)


def grow(mask):
    out = mask.copy()
    out[1:] |= mask[:-1]
    out[:-1] |= mask[1:]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


class Sprite:
    def __init__(self, w, h, roll=0):
        self.w, self.h, self.roll = w, h, roll
        self.ramp = np.full((h, w), -1, int)
        self.level = np.zeros((h, w), int)
        self.overlay = []
        ys, xs = np.mgrid[0:h, 0:w]
        self.sx = xs + 0.5 - w // 2
        self.y = ys + 0.5
        self.x = np.abs(self.sx)
        # Rolling foreshortens both wings, the dipping one a bit more.
        left, right = {0: (1, 1), -1: (0.74, 0.86), 1: (0.86, 0.74)}[roll]
        self.wx = np.where(self.sx < 0, self.x / left, self.x / right)
        self.wing_light = np.where(self.sx * roll > 0, -1, 0) if roll else np.zeros((h, w), int)

    def paint(self, mask, ramp, level, shadow=0):
        if shadow:
            ring = grow(mask) & ~mask & (self.ramp >= 0)
            self.level[ring] -= shadow
        self.ramp[mask] = RAMP_IDS.index(ramp)
        self.level[mask] = np.broadcast_to(level, mask.shape)[mask]

    def shade(self, mask, delta):
        self.level[mask & (self.ramp >= 0)] += delta

    def poly(self, points, axis=None):
        """Mask of a polygon given in (distance from axis, y)."""
        px = self.x if axis is None else axis
        py = self.y
        inside = np.zeros(px.shape, bool)
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if y1 == y2:
                continue
            cross = (y1 > py) != (y2 > py)
            inside ^= cross & (px < (x2 - x1) * (py - y1) / (y2 - y1) + x1)
        return inside

    def body(self, profile, ramp, at=0, top=4, shadow=1, dx=0):
        """Rounded body: `profile` is [(y, half width)], `at` mirrors it off-axis."""
        axis = np.abs(np.abs(self.sx - dx) - at)
        ys, ws = zip(*profile)
        half = np.floor(np.interp(self.y, ys, ws) + 0.5)
        mask = (axis < half) & (self.y > ys[0]) & (self.y < ys[-1])
        u = axis / np.maximum(half, 1)
        level = top - (u > 0.4).astype(int) - (u > 0.72).astype(int)
        self.paint(mask, ramp, level, shadow)
        return mask

    def surface(self, points, ramp, base=3, shadow=1):
        """Flat surface (wing, tail) lit on the leading edge."""
        mask = self.poly(points, self.wx)
        from_top = np.cumsum(mask, 0) - 1
        from_bottom = np.cumsum(mask[::-1], 0)[::-1] - 1
        level = np.full(mask.shape, base)
        level[from_top <= 1] = base + 1
        level[from_bottom <= 1] = base - 1
        self.paint(mask, ramp, level + self.wing_light, shadow)
        return mask, from_top, from_bottom

    def rect(self, x0, x1, y0, y1, ramp, level, shadow=0, axis=None):
        a = self.x if axis is None else axis
        self.paint((a > x0) & (a < x1) & (self.y > y0) & (self.y < y1), ramp, level, shadow)

    def rect_at(self, x0, x1, y0, y1, ramp, level, shadow=0):
        self.rect(x0, x1, y0, y1, ramp, level, shadow, self.sx)

    def disc(self, cx, cy, r, ramp, level, shadow=0, axis=None):
        a = self.x if axis is None else axis
        mask = (a - cx) ** 2 + (self.y - cy) ** 2 < r * r
        self.paint(mask, ramp, level, shadow)
        return mask

    def add_overlay(self, mask, rgba):
        self.overlay.append((mask, rgba))

    def image(self):
        solid = self.ramp >= 0
        level = np.clip(self.level, 0, 5)
        level[solid] = np.maximum(level[solid], 1)
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[solid, :3] = LUT[self.ramp[solid], level[solid]]
        out[solid, 3] = 255
        # Outline takes the darkest tone of whatever it touches.
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            near = np.roll(solid, (dy, dx), (0, 1)) & ~solid & (out[..., 3] == 0)
            ids = np.roll(self.ramp, (dy, dx), (0, 1))
            out[near, :3] = LUT[ids[near], 0]
            out[near, 3] = 255
        for mask, rgba in self.overlay:
            free = mask & (out[..., 3] < 255)
            out[free] = rgba
        return Image.fromarray(out, "RGBA")


def strip(frames):
    w, h = frames[0].size
    sheet = Image.new("RGBA", (w * len(frames), h))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * w, 0))
    return sheet
