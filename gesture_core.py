"""Hardware-independent movement and gesture transition helpers."""
import math


class AdaptiveMouse:
    """Map the entire camera area to the screen, with accumulated dead zone."""
    def __init__(self, width, height, margin=0.04, dead_zone=0.015,
                 sensitivity=0.39):
        self.width, self.height = width, height
        self.margin, self.dead_zone = margin, dead_zone
        self.sensitivity = max(0.01, min(1.0, sensitivity))
        self.sx, self.sy = width // 2, height // 2
        self.target = None
        self.filtered = None

    def update(self, ix, iy):
        m = self.margin
        point = tuple(max(0.0, min(1.0, (v - m) / (1 - 2*m)))
                      for v in (ix, iy))
        if self.target is None:
            self.target = self.filtered = point
        else:
            # Compare with the last accepted point, not the preceding frame.
            if math.dist(point, self.target) >= self.dead_zone or any(v in (0.0, 1.0) for v in point):
                self.target = point
            self.filtered = tuple(a + (b-a)*self.sensitivity
                                  for a, b in zip(self.filtered, self.target))
        self.sx = round(self.filtered[0] * (self.width - 1))
        self.sy = round(self.filtered[1] * (self.height - 1))
        return self.sx, self.sy


def should_release_drag(drag_active, gesture, paused=False):
    return drag_active and (paused or gesture != "FAUST")


def gesture_entered(gesture, previous):
    return gesture != previous
